# Smart File Organizer

A lightweight Python CLI tool that automatically organizes files into categories and monitors directories in real time.

## Features

- Automatic file categorization by extension
- Real-time directory monitoring using Watchdog
- Organization of existing files at startup
- Duplicate filename handling
- File stability checks before moving
- Temporary download file filtering
- Symbolic link safety checks
- Error handling and logging
- Custom directory selection via CLI

## File Categories

| Category  | Extensions                |
| --------- | ------------------------- |
| Images    | JPG, PNG, JPEG, WEBP, GIF |
| Documents | PDF, TXT, DOCX, MD        |
| Videos    | MP4, MKV, MOV, AVI        |
| Audio     | MP3, WAV, FLAC            |
| Archives  | ZIP, RAR, GZ, 7Z, CBZ     |
| Others    | All other extensions      |

## Installation

```bash
git clone https://github.com/parram1386/File-Organizer.git
cd File-Organizer
pip install -r requirements.txt
```

## Usage

Organize the default Downloads directory:

```bash
python main.py
```

Organize a custom directory:

```bash
python main.py --path ~/Desktop/TestFolder
```

Display help:

```bash
python main.py --help
```

Press `Ctrl+C` to stop monitoring.

## Technologies

- Python
- Watchdog
- Pathlib
- Shutil
- Argparse
- Logging
- Queue

## Limitations

File stability
