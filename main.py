import time
import queue
import logging
import argparse
from pathlib import Path
import shutil
from watchdog.events import FileSystemEventHandler, FileSystemEvent
from watchdog.observers import Observer

# ==========================
# logging
# ==========================
p = Path.home() / "Downloads"

logging.basicConfig(filename="app.log", level=logging.DEBUG,
                    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", encoding="UTF-8")
logger = logging.getLogger("FileOrganizer")
logger.info("File Organizer started")

# ==========================
# CLI
# ==========================


def arg_parse():
    parser = argparse.ArgumentParser(
        prog="sm-fo",
        description="File organizer"
    )

    parser.add_argument(
        "--path",
        help="Path to the directory to organize",
        type=Path,
        default=p
    )

    args = parser.parse_args()

    try:
        path = args.path.expanduser().resolve()

        if not path.exists():
            parser.error(f"Directory does not exist: {path}")

        if not path.is_dir():
            parser.error(f"Path is not a directory: {path}")

        args.path = path

    except PermissionError as e:
        logger.error(f"Permission denied: {e}")
        parser.error(f"Permission denied: {e}")

    except FileNotFoundError as e:
        logger.error(f"Path not found: {e}")
        parser.error(f"Path not found: {e}")

    except RuntimeError as e:
        logger.error(f"Path resolution error: {e}")
        parser.error(f"Path resolution error: {e}")

    except ValueError as e:
        logger.error(f"Invalid path: {e}")
        parser.error(f"Invalid path: {e}")

    except OSError as e:
        logger.error(f"OS error: {e}")
        parser.error(f"OS error: {e}")

    return args


args = arg_parse()
p = args.path

# ==========================
# Check for Downloads Folder
# ==========================
file_queue = queue.Queue()


file_type = {
    "Images": [".jpg", ".png", ".jpeg", ".webp", ".gif"],
    "Documents": [".pdf", ".txt", ".docx", ".md"],
    "Videos": [".mp4", ".mkv", ".mov", ".avi"],
    "Audio": [".mp3", ".wav", ".flac"],
    "Archives": [".zip", ".rar", ".gz", ".7z", ".cbz"],
}
temporary_extensions = {
    ".part",
    ".crdownload",
    ".tmp",
    ".download"
}


class OrganizerHandler(FileSystemEventHandler):
    def on_created(self, event):
        suffix = Path(event.src_path).suffix.lower()
        if (suffix not in temporary_extensions):
            if not (event.is_directory):
                path_event = Path(event.src_path)
                file_queue.put(path_event)
                logger.info(f"File created:{path_event}")

    def on_moved(self, event):
        suffix = Path(event.dest_path).suffix.lower()
        if (suffix not in temporary_extensions):
            if not (event.is_directory):
                path = Path(event.dest_path)
                file_queue.put(path)

                print(path)
                logger.info(f"Moved File :{path}")


def process_queue():
    try:
        x = file_queue.get(timeout=1)

    except queue.Empty:
        return

    try:
        if (
            not x.exists()
            or not x.is_file()
            or x.is_symlink()
            or x.parent != p
            or x.suffix.lower() in temporary_extensions
            or x == Path("app.log").resolve()
        ):
            return

        ready = is_file_ready(x)

        if (
            not x.exists()
            or not x.is_file()
            or x.is_symlink()
            or x.parent != p
        ):
            return

        if ready:
            organize_file(x)
        else:
            file_queue.put(x)

    except FileNotFoundError as e:
        logger.warning(f"File disappeared: {x} | {e}")

    except PermissionError as e:
        logger.error(f"Permission denied: {x} | {e}")

    except RuntimeError as e:
        logger.error(f"Path resolution error: {x} | {e}")

    except OSError as e:
        logger.error(f"OS error: {x} | {e}")

    finally:
        file_queue.task_done()
        logger.debug(f"Queue task completed: {x}")


def extract_dir():
    for x in p.iterdir():
        if (x.is_file() and not x.is_symlink() and not x.suffix.lower() in temporary_extensions):
            file_queue.put(x)
        else:
            logger.debug(f"Ignored File: {x}")


def is_file_ready(x):
    first_stat = x.stat()

    time.sleep(2)

    second_stat = x.stat()

    ready = (
        first_stat.st_size == second_stat.st_size
        and first_stat.st_mtime_ns == second_stat.st_mtime_ns
    )

    if not ready:
        logger.warning(f"Unstable file: {x}")

    return ready


def organize_file(x):
    x_suffix = x.suffix.lower()
    selected_category = "Others"
    for category, extensions in file_type.items():
        if (x_suffix in extensions):
            selected_category = category
            break
    print("\nCategory:", selected_category, x.name)
    file_name = x.name
    logger.info(f"Categorized: {x.name} -> {selected_category}")
    destination_dir = make_dir(selected_category)
    move_file(x, destination_dir, file_name)

# ==========================
# Make diractory
# ==========================


def make_dir(category):
    destination_dir = p / category

    if destination_dir.is_symlink():
        raise OSError(f"Unsafe destination symlink: {destination_dir}")

    destination_dir.mkdir(exist_ok=True)

    if not destination_dir.is_dir():
        raise NotADirectoryError(f"Invalid destination: {destination_dir}")

    if destination_dir.is_symlink() or destination_dir.resolve().parent != p:
        raise OSError(f"Unsafe destination: {destination_dir}")

    logger.debug(f"Directory ready: {destination_dir}")

    return destination_dir

# ==========================
# Move file & check for same named files
# ==========================


def move_file(x, destination_dir, file_name):
    try:
        if x.is_symlink() or not x.is_file():
            logger.warning(f"Invalid source: {x}")
            return

        if x.parent != p:
            raise OSError(f"Unsafe source path: {x}")

        if (
            destination_dir.is_symlink()
            or not destination_dir.is_dir()
            or destination_dir.resolve().parent != p
        ):
            raise OSError(f"Unsafe destination: {destination_dir}")

        destination_file = destination_dir / file_name
        i = 1

        while destination_file.exists() or destination_file.is_symlink():
            destination_file = (
                destination_dir / f"{x.stem}_{i}{x.suffix}"
            )
            i += 1

        shutil.move(x, destination_file)

        print(f"File moved: {destination_file}")

        logger.info(f"File moved: {x} -> {destination_file}")

    except PermissionError as e:
        logger.error(f"Permission denied: {x} | {e}")
        print(e)

    except FileNotFoundError as e:
        logger.error(f"File not found: {x} | {e}")
        print(e)

    except shutil.Error as e:
        logger.error(f"Transfer error: {x} | {e}")
        print(e)

    except RuntimeError as e:
        logger.error(f"Path resolution error: {x} | {e}")
        print(e)

    except OSError as e:
        logger.error(f"OS error: {x} | {e}")
        print(e)


def main():
    extract_dir()


event_handler = OrganizerHandler()
observer = Observer()
try:
    observer.schedule(event_handler, p, recursive=False)
    observer.start()
    logger.info(f"Monitoring started: {p}")
    main()

    while True:
        process_queue()

except KeyboardInterrupt:
    print("\nFile Organizer stopped by user.")
    logger.info("Stopped by user")

except OSError as e:
    logger.error(f"OS error: {e}")
    print(e)

finally:
    if observer.is_alive():
        observer.stop()
        observer.join()
        logger.info("Monitoring stopped")
