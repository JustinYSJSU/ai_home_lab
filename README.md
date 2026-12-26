# AI Home Lab

A small home lab on a Raspberry Pi that combines local media serving with an AI agent you can talk to. It explores how an agent can help maintain a system and answer questions on demand through a microphone and speaker.

## Capabilities

| Capability | Summary |
| --- | --- |
| Media server | Serves media on the local network |
| [AI agent](#ai-agent) | Diagnoses the system, changes scripts and carries out tasks |
| [Voice assistant](#voice-assistant) | Takes spoken requests and reads replies aloud |

## Architecture

```mermaid
flowchart TB
    Mic[Microphone] --> STT
    TTS --> Spk[Speaker]

    subgraph Pi[Raspberry Pi]
        STT[Vosk<br/>speech to text] --> VC[voice_claw.py]
        VC --> TTS[Piper<br/>text to speech]
        VC <--> Agent[OpenClaw agent]
        Agent --> Sys[System and scripts]
        Media[Media server]
    end

    Agent <--> Gemini[Google Gemini 3.5 Flash]
    Media --> Devices[Devices on local network]
```

## AI agent

[OpenClaw](https://github.com/openclaw/openclaw), running on Google Gemini 3.5 Flash, acts as the lab's agent and can work autonomously.

## Voice assistant

The assistant listens for the wake word, **“computer”** by default. A request can follow in the same breath, or after the assistant answers “Yes?”. A two-note chime confirms the request was heard, and the agent is asked to reply in one or two short sentences.

The microphone is turned off while the assistant speaks, so it doesn't hear itself.

## Components

| Component | Role |
| --- | --- |
| `voice/voice_claw.py` | Connects the microphone, agent and speaker |
| [Vosk](https://alphacephei.com/vosk/) (`vosk-model-small-en-us-0.15`) | English speech recognition |
| [Piper](https://github.com/OHF-Voice/piper1-gpl) (`en_US-lessac-medium`) | Speech synthesis |
| ALSA (`arecord`, `aplay`) | Audio recording and playback |

## Testing

Unit tests in `tests/test_voice_claw.py` cover the chime, speech output, agent error handling and wake word behavior. Piper, Vosk and the audio commands are faked, so the tests need no models or audio hardware.

## Privacy and security

Speech recognition and synthesis run on the Pi. The agent's model is hosted by Google, so transcribed requests leave the local network.

The agent can act on the system, and anyone within earshot of the microphone can give it requests.

## AI-generated code

All code in this repository was initially generated with an LLM, with final human approval (Google Gemini 3.5 Flash & Claude Sonnet).
