import time
import queue
from pathlib import Path
import shutil
from watchdog.events import FileSystemEventHandler, FileSystemEvent
from watchdog.observers import Observer

# ==========================
# Check for Downloads Folder
# ==========================
file_queue = queue.Queue()
p_download = Path.home() / "Downloads"
if (p_download.is_dir() and p_download.exists()):
    print("The folder exists!")
else:
    print("The folder does not exists!!")

p = Path(p_download / "organizer-test-folder")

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
                print(f"File created:{path_event}")

    def on_moved(self, event):
        suffix = Path(event.dest_path).suffix.lower()
        if (suffix not in temporary_extensions):
            if not (event.is_directory):
                path = Path(event.dest_path)
                file_queue.put(path)

                print(path)


def process_queue():
    try:
        x = file_queue.get(timeout=1)
        try:
            if (x.exists() and x.is_file() and not (x.is_symlink()) and x.parent == p):
                print(x)
        finally:
            file_queue.task_done()
    except queue.Empty as e:
        return


def extract_dir():
    for x in p.iterdir():
        if (x.is_file() and not x.suffix.lower() in temporary_extensions):
            if (is_file_ready(x)):
                organize_file(x)

        else:
            print("Not a File!!")


def is_file_ready(x):

    file_size, file_time = Path.stat(x).st_size, Path.stat(x).st_mtime
    time.sleep(2)
    new_file_size, new_file_time = Path.stat(x).st_size, Path.stat(x).st_mtime

    print(f"File Time:{new_file_time}\tFile Size:{new_file_size}")
    if (file_size == new_file_size and file_time == new_file_time):
        return True
    else:
        return False


def organize_file(x):
    x_suffix = x.suffix.lower()
    selected_category = "Others"
    for category, extensions in file_type.items():
        if (x_suffix in extensions):
            selected_category = category
            break
    print("\nCategory:", selected_category, x.name)
    file_name = x.name
    destination_dir = make_dir(selected_category)
    move_file(x, destination_dir, file_name)

# ==========================
# Make diractory
# ==========================


def make_dir(category):
    destination_dir = Path(p / category)
    Path.mkdir(destination_dir, exist_ok=True)
    print(f"Folders created:")
    return destination_dir


# ==========================
# Move file & check for same named files
# ==========================

def move_file(x, destination_dir, file_name):
    try:
        if not (destination_dir / file_name).exists():
            shutil.move(x, destination_dir)
            print(f"Files moved:")

        else:
            i = 1
            file_name_alt = f"{x.stem}_{i}{x.suffix}"
            destination_file = destination_dir / file_name_alt

            while destination_file.exists():
                i += 1
                file_name_alt = f"{x.stem}_{i}{x.suffix}"
                destination_file = destination_dir / file_name_alt

            shutil.move(x, destination_file)
            print(f"Renamed: {file_name} -> {file_name_alt}")

    except PermissionError as e:
        print(e)
    except shutil.Error as e:
        print(e)
    except OSError as e:
        print(e)


def main():
    extract_dir()


event_handler = OrganizerHandler()
observer = Observer()
observer.schedule(event_handler, p, recursive=False)
observer.start()

try:
    while True:
        process_queue()
finally:
    observer.stop()
    observer.join()
