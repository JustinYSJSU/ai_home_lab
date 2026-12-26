"""Unit tests for voice/voice_claw.py.

Piper, Vosk and the audio commands are faked, so no hardware is needed.
Run from ai_home_lab: python3 -m pytest tests
"""
import json
import subprocess
import sys
import types
import wave
from pathlib import Path
from unittest.mock import MagicMock

import pytest

# Fake the speech libraries so tests need no models or audio hardware
sys.modules["piper_tts"] = types.SimpleNamespace(PiperVoice=MagicMock())
sys.modules["vosk"] = types.SimpleNamespace(
    KaldiRecognizer=MagicMock(), Model=MagicMock(), SetLogLevel=MagicMock())

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "voice"))
import voice_claw as vc


@pytest.fixture
def run(monkeypatch):
    """Replace subprocess.run with a mock that returns a successful reply."""
    mock = MagicMock(return_value=subprocess.CompletedProcess([], 0, "Hi", ""))
    monkeypatch.setattr(vc.subprocess, "run", mock)
    return mock


def test_chime_sends_audio_to_speaker(run):
    """The chime pipes two notes of 16-bit audio to aplay."""
    vc.chime()
    assert run.call_args.args[0][0] == "aplay"
    assert len(run.call_args.kwargs["input"]) == int(22050 * 0.12) * 2 * 2


def test_speak_strips_markdown(run, monkeypatch, tmp_path):
    """Markdown symbols are removed before speech is synthesized."""
    monkeypatch.setattr(vc, "REPLY_WAV", str(tmp_path / "r.wav"))
    heard = []

    def synth(text, wav):
        """Record the text and write one silent frame, standing in for Piper."""
        heard.append(text)
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(22050)
        wav.writeframes(b"\0\0")

    vc.speak(MagicMock(synthesize_wav=synth), "**Hi** `there` #1")
    assert heard == ["Hi there 1"]
    assert run.call_args.args[0][-1] == vc.REPLY_WAV


def test_ask_returns_clean_reply(run):
    """ANSI color codes and whitespace are removed from the reply."""
    run.return_value.stdout = "\x1b[32mDone.\x1b[0m\n"
    assert vc.ask("pause") == "Done."
    assert run.call_args.args[0][-1].startswith("pause (")


@pytest.mark.parametrize("effect, expected", [
    (subprocess.TimeoutExpired("x", 1), "Sorry, that took too long."),
    (FileNotFoundError(), "I could not start Open Claw."),
])
def test_ask_exceptions(run, effect, expected):
    """A timeout or a missing binary produces a spoken error message."""
    run.side_effect = effect
    assert vc.ask("hi") == expected


@pytest.mark.parametrize("code, out, expected", [
    (1, "", "Sorry, something went wrong."),
    (0, "  \n", "I got no reply."),
])
def test_ask_bad_results(run, code, out, expected):
    """A failed command or an empty reply produces a fallback message."""
    run.return_value = subprocess.CompletedProcess([], code, out, "err")
    assert vc.ask("hi") == expected


def drive(monkeypatch, phrases, times=None):
    """Feed recognized phrases to main(), stop it, and return the fakes.

    times, if given, supplies the successive values of time.time().
    """
    """Feed recognized phrases to main(), then stop it like Ctrl+C."""
    rec = MagicMock()
    rec.AcceptWaveform.return_value = True
    rec.Result.side_effect = [json.dumps({"text": p}) for p in phrases]
    mic = MagicMock()
    mic.stdout.read.side_effect = [b"x"] * len(phrases) + [KeyboardInterrupt]
    monkeypatch.setattr(vc, "KaldiRecognizer", lambda *a: rec)
    monkeypatch.setattr(vc, "start_mic", lambda: mic)
    fakes = types.SimpleNamespace(
        ask=MagicMock(return_value="ok"), speak=MagicMock(), chime=MagicMock())
    for name in ("ask", "speak", "chime"):
        monkeypatch.setattr(vc, name, getattr(fakes, name))
    if times:
        monkeypatch.setattr(vc.time, "time", MagicMock(side_effect=times))
    vc.main()
    assert mic.terminate.called
    return fakes


def test_ignores_speech_without_wake_word(monkeypatch):
    """Speech without the exact wake word is never sent to OpenClaw."""
    f = drive(monkeypatch, ["", "hello there", "computers are fun"])
    f.ask.assert_not_called()


def test_wake_word_and_command_together(monkeypatch):
    """A command in the same phrase as the wake word is sent at once."""
    f = drive(monkeypatch, ["hey computer pause the movie"])
    f.ask.assert_called_once_with("pause the movie")
    f.chime.assert_called_once()


def test_command_after_wake_word(monkeypatch):
    """A command within the follow-up window is accepted."""
    f = drive(monkeypatch, ["computer", "what time is it"], times=[100, 105])
    f.ask.assert_called_once_with("what time is it")


def test_command_too_late_is_ignored(monkeypatch):
    """A command after the follow-up window is dropped."""
    f = drive(monkeypatch, ["computer", "what time is it"], times=[100, 111])
    f.ask.assert_not_called()


def test_dead_mic_exits(monkeypatch):
    """An empty microphone read exits with an error and stops the mic."""
    mic = MagicMock()
    mic.stdout.read.return_value = b""
    monkeypatch.setattr(vc, "start_mic", lambda: mic)
    with pytest.raises(SystemExit, match="Microphone stopped"):
        vc.main()
    mic.terminate.assert_called_once()
