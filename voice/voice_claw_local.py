#!/usr/bin/env python3
"""Wake word -> OpenClaw -> spoken reply. Recognition (Vosk) and speech (Piper) run on the Pi."""
import json
import math
import os
import re
import subprocess
import time
import wave

from piper_tts import PiperVoice
from vosk import KaldiRecognizer, Model, SetLogLevel

WAKE_WORD = os.getenv("WAKE_WORD", "computer")
MIC = os.getenv("MIC_DEVICE", "default")  # e.g. plughw:1,0
SPEAKER = os.getenv("SPEAKER_DEVICE", "default")
OPENCLAW = os.path.expanduser(os.getenv("OPENCLAW_BIN", "~/.npm-global/bin/openclaw"))
MODEL_DIR = os.path.expanduser(
    os.getenv("VOSK_MODEL", "~/voice/vosk-model-small-en-us-0.15"))
PIPER_MODEL = os.path.expanduser(
    os.getenv("PIPER_VOICE", "~/voice/en_US-lessac-medium.onnx"))
REPLY_WAV = "/tmp/voice_claw_reply.wav"
RATE = 16000
COMMAND_WAIT = 10  # seconds to start a request after the wake word


def chime():
    """Two rising notes: the request was heard."""
    rate = 22050
    frames = bytearray()
    for freq in (880, 1320):
        count = int(rate * 0.12)
        for i in range(count):
            fade = min(1, i / 200, (count - i) / 1000)
            sample = int(9000 * fade * math.sin(2 * math.pi * freq * i / rate))
            frames += sample.to_bytes(2, "little", signed=True)
    subprocess.run(
        ["aplay", "-q", "-D", SPEAKER, "-t", "raw", "-f", "S16_LE",
         "-r", str(rate), "-c", "1"],
        input=bytes(frames))


def speak(voice, text):
    """Synthesize text to audio using Piper and play it via aplay."""
    # Drop markdown symbols so they are not read aloud
    text = re.sub(r"[*_`#|>]", "", text)
    with wave.open(REPLY_WAV, "wb") as wav:
        voice.synthesize_wav(text, wav)
    subprocess.run(["aplay", "-q", "-D", SPEAKER, REPLY_WAV])


def ask(message):
    """Send a message to the OpenClaw agent and return the reply."""
    try:
        result = subprocess.run(
            [OPENCLAW, "agent", "--agent", "main", "--message",
             message + " (Answer in one or two short spoken sentences.)"],
            capture_output=True, text=True, timeout=180)
    except subprocess.TimeoutExpired:
        return "Sorry, that took too long."
    except OSError as error:
        print(error, flush=True)
        return "I could not start Open Claw."
    if result.returncode != 0:
        print(result.stderr, flush=True)
        return "Sorry, something went wrong."
    reply = re.sub(r"\x1b\[[0-9;]*m", "", result.stdout).strip()
    return reply or "I got no reply."


def start_mic():
    """Start recording audio from the microphone subprocess."""
    return subprocess.Popen(
        ["arecord", "-q", "-D", MIC, "-f", "S16_LE", "-r", str(RATE),
         "-c", "1", "-t", "raw"],
        stdout=subprocess.PIPE)


def stop_mic(mic):
    """Terminate and wait for the microphone subprocess."""
    mic.terminate()
    mic.wait()


def main():
    """Main loop: listen for wake word, capture commands, query OpenClaw, and speak replies."""
    SetLogLevel(-1)
    model = Model(MODEL_DIR)
    voice = PiperVoice.load(PIPER_MODEL)
    recognizer = KaldiRecognizer(model, RATE)
    mic = start_mic()
    awake_until = 0
    print(f"Listening for '{WAKE_WORD}'...", flush=True)

    try:
        while True:
            data = mic.stdout.read(4000)
            if not data:
                raise SystemExit("Microphone stopped. Check MIC_DEVICE.")
            if not recognizer.AcceptWaveform(data):
                continue
            heard = json.loads(recognizer.Result()).get("text", "")
            if not heard:
                continue

            match = re.search(rf"\b{re.escape(WAKE_WORD)}\b", heard)
            if match:
                command = heard[match.end():].strip()
            elif time.time() < awake_until:
                command = heard
            else:
                continue

            # Mic is off while speaking, so it does not hear itself
            stop_mic(mic)
            if command:
                awake_until = 0
                print("You:", command, flush=True)
                chime()
                reply = ask(command)
                print("Claw:", reply, flush=True)
                speak(voice, reply)
            else:
                speak(voice, "Yes?")
                awake_until = time.time() + COMMAND_WAIT
            recognizer.Reset()
            mic = start_mic()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        stop_mic(mic)


if __name__ == "__main__":
    main()
