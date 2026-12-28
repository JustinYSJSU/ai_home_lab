#!/usr/bin/env python3
"""Scan external drive at /mnt/media and list all media files."""
import os
from pathlib import Path

MEDIA_DIR = Path("/mnt/media")
EXTENSIONS = {".mp4", ".mkv", ".avi", ".mov", ".m4v", ".mp3", ".flac", ".m4a", ".wav"}

def scan():
    if not MEDIA_DIR.exists():
        print(f"Media directory {MEDIA_DIR} does not exist or drive is not mounted.")
        return
    
    count = 0
    print(f"Scanning {MEDIA_DIR} for media files...")
    for path in MEDIA_DIR.rglob("*"):
        if path.is_file() and path.suffix.lower() in EXTENSIONS:
            print(path)
            count += 1
    print(f"Total media files found: {count}")

if __name__ == "__main__":
    scan()
