"""Tests for scan_media.py. Run with: pytest test_scan_media.py"""
import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "media_server"))
import scan_media


@pytest.fixture
def media(tmp_path, monkeypatch):
    """Point MEDIA_DIR at an empty temporary folder and return it."""
    monkeypatch.setattr(scan_media, "MEDIA_DIR", tmp_path)
    return tmp_path


def make(root, *paths):
    """Create empty files at the given paths under root, with parent folders."""
    for p in paths:
        f = root / p
        f.parent.mkdir(parents=True, exist_ok=True)
        f.touch()


def run(capsys):
    """Run scan() and return what it printed."""
    scan_media.scan()
    return capsys.readouterr().out


@pytest.mark.parametrize("raw, expected", [
    ("the-matrix.mkv", "The Matrix"),
    ("blade_runner.mp4", "Blade Runner"),
    ("some-mixed_name.avi", "Some Mixed Name"),
    ("ALL-CAPS.mov", "All Caps"),
    ("Pink Floyd", "Pink Floyd"),
])
def test_format_name(raw, expected):
    """Separators become spaces and words are capitalized."""
    assert scan_media.format_name(raw) == expected


def test_missing_directory(media, monkeypatch, capsys):
    """A missing drive prints a message and skips the summary."""
    monkeypatch.setattr(scan_media, "MEDIA_DIR", media / "nope")
    out = run(capsys)
    assert "does not exist or drive is not mounted" in out
    assert "Found" not in out


def test_empty_directory(media, capsys):
    """An empty drive reports zero items."""
    assert run(capsys) == "Found 0 media items:\n"


@pytest.mark.parametrize("ext", sorted(scan_media.EXTENSIONS))
def test_supported_extensions_any_case(media, capsys, ext):
    """Each supported extension is counted in lower and upper case."""
    make(media, f"a{ext}", f"b{ext.upper()}")
    assert "Found 2 media items" in run(capsys)


def test_ignores_other_files_and_media_named_directories(media, capsys):
    """Other file types, and folders named like media, are not counted."""
    make(media, "notes.txt", "poster.jpg", "movies/film.srt")
    (media / "folder.mp4").mkdir()
    assert "Found 0 media items" in run(capsys)


@pytest.mark.parametrize("folder", ["movies", "Movies", "MOVIES"])
def test_movies_listed_individually_and_sorted(media, capsys, folder):
    """Movies are listed by title in order, whatever the folder's case."""
    make(media, f"{folder}/zodiac.mkv", f"{folder}/sci-fi/alien.mp4")
    out = run(capsys)
    assert "[Movies] (2 items)" in out
    assert out.index("• Alien") < out.index("• Zodiac")
    assert "📁" not in out


def test_groups_and_counts_by_subfolder(media, capsys):
    """Files are counted per subfolder, including nested ones."""
    make(media,
         "music/pink-floyd/animals/01.flac",
         "music/pink-floyd/02.flac",
         "music/abba/01.mp3")
    out = run(capsys)
    assert "[Music] (3 files)" in out
    assert "• Pink Floyd (2 tracks)" in out
    assert "• Abba (1 tracks)" in out
    assert out.index("Abba") < out.index("Pink Floyd")


def test_loose_file_in_root(media, capsys):
    """A file at the top level is grouped under Root."""
    make(media, "intro.mp3")
    out = run(capsys)
    assert "[Root] (1 files)" in out
    assert "• Intro (1 tracks)" in out


# Regression tests

def test_folder_name_with_dot(media, capsys):
    """A dot in a folder name does not truncate the name."""
    make(media, "music/Vol. 2/song.mp3")
    assert "Vol. 2" in run(capsys)


def test_apostrophe():
    """The letter after an apostrophe stays lowercase."""
    assert scan_media.format_name("ocean's-eleven.mkv") == "Ocean's Eleven"


def test_ignores_appledouble_files(media, capsys):
    """macOS '._' metadata files are not counted."""
    make(media, "movies/heat.mkv", "movies/._heat.mkv")
    assert "Found 1 media items" in run(capsys)


def test_loose_file_in_category(media, capsys):
    """A file directly in a category is listed by its own name."""
    make(media, "music/loose_song.mp3")
    assert "Loose Song" in run(capsys)
