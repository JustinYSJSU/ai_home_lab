#!/usr/bin/env python3
"""Scan external drive at /mnt/media and summarize media with human-readable titles."""
import os
from collections import defaultdict
from pathlib import Path

MEDIA_DIR = Path("/mnt/media")
EXTENSIONS = {".mp4", ".mkv", ".avi", ".mov", ".m4v", ".mp3", ".flac", ".m4a", ".wav"}

def format_name(name):
    # Remove extension if file, replace hyphens/underscores with spaces, and title case
    base = Path(name).stem
    return base.replace("-", " ").replace("_", " ").title()

def scan():
    if not MEDIA_DIR.exists():
        print(f"Media directory {MEDIA_DIR} does not exist or drive is not mounted.")
        return
    
    categories = defaultdict(lambda: defaultdict(int))
    movie_files = []
    total_files = 0
    
    for path in MEDIA_DIR.rglob("*"):
        if path.is_file() and path.suffix.lower() in EXTENSIONS:
            rel = path.relative_to(MEDIA_DIR)
            parts = rel.parts
            category = parts[0] if len(parts) > 1 else "Root"
            
            if category.lower() == "movies":
                movie_files.append(path.name)
            else:
                subfolder = parts[1] if len(parts) > 2 else parts[0]
                categories[category][subfolder] += 1
            total_files += 1

    print(f"Found {total_files} media items:")
    if movie_files:
        print(f"\n🎬 [Movies] ({len(movie_files)} items):")
        for m in sorted(movie_files):
            print(f"  • {format_name(m)}")
            
    for cat, subfolders in sorted(categories.items()):
        if cat.lower() == "movies":
            continue
        print(f"\n📁 [{cat.title()}] ({sum(subfolders.values())} files):")
        for sub, count in sorted(subfolders.items()):
            print(f"  • {format_name(sub)} ({count} tracks)")

if __name__ == "__main__":
    scan()
