from pathlib import Path
# ==========================
# Check for Downloads Folder
# ==========================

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


def extract_dir():
    for x in p.iterdir():
        if (x.is_file()):
            x_suffix = x.suffix.lower()
            selected_category = "Others"
            for category, extensions in file_type.items():
                if (x_suffix in extensions):
                    selected_category = category
                    break
            print("\nCategory:", selected_category, x.name)
            make_dir(selected_category)
        else:
            print("Not a File!")


# ==========================
# Make diractory
# ==========================

def make_dir(category):
    destination_dir = Path(p / category)
    Path.mkdir(destination_dir, exist_ok=True)
    return destination_dir


def main():
    extract_dir()


main()
