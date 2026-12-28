"""Unit tests for media_server/scan_media.py."""
import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "media_server"))
from scan_media import format_name

def test_format_name():
    assert format_name("spiderman_brand_new_day.mp4") == "Spiderman Brand New Day"
    assert format_name("the-legend-of-zelda-ost") == "The Legend Of Zelda Ost"
    assert format_name("song_title_01.flac") == "Song Title 01"
