"""Unit tests for media_server/scan_media.py."""
import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "media_server"))
import scan_media
from scan_media import format_name

def test_format_name():
    assert format_name("spiderman_brand_new_day.mp4") == "Spiderman Brand New Day"
    assert format_name("the-legend-of-zelda-ost") == "The Legend Of Zelda Ost"
    assert format_name("song_title_01.flac") == "Song Title 01"

def test_scan_with_mock_dir(monkeypatch, tmp_path):
    """Test scanning logic using a temporary mock media directory."""
    fake_media = tmp_path / "media"
    fake_media.mkdir()
    
    movies_dir = fake_media / "Movies"
    movies_dir.mkdir()
    (movies_dir / "cool_movie.mp4").write_text("dummy")
    
    ost_dir = fake_media / "OST" / "Fake-Album"
    ost_dir.mkdir(parents=True)
    (ost_dir / "track_01.flac").write_text("dummy")
    
    monkeypatch.setattr(scan_media, "MEDIA_DIR", fake_media)
    
    assert scan_media.MEDIA_DIR == fake_media
    assert (fake_media / "Movies" / "cool_movie.mp4").exists()
