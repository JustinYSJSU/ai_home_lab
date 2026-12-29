# AI Home Lab

A small home lab on a Raspberry Pi that combines local media serving, scheduled system checks and an AI agent you can talk to. It explores how an agent can help maintain a system and answer questions on demand through a microphone and speaker.

## Capabilities

| Capability | Summary |
| --- | --- |
| Media server | Serves media on the local network and summarizes the library |
| [System checks](#system-checks) | Monitors Pi, network and external SSD health on a schedule and alerts on problems |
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
        Cron[Local cron] --> Checks[Health check scripts]
        Checks -->|issue found| Claw[OpenClaw messaging]
        Media[Media server]
        Scan[scan_media.py] --> Library[(Media drive)]
        Checks --> SSD[(External SSD)]
    end

    Agent <--> Gemini[Google Gemini 3.5 Flash]
    Claw --> Alert[Alert to chat channel]
    Media --> Devices[Devices on local network]
```

## Hardware

The lab runs on a CanaKit Raspberry Pi 4 4GB Starter Kit - 32GB (`PI4-4GB-STR32F-C4-BLK`).

| Part | Specification |
| --- | --- |
| Board | Raspberry Pi 4 Model B |
| Processor | Broadcom BCM2711, quad-core Cortex-A72 (64-bit ARM) |
| Memory | 4 GB LPDDR4 |
| Storage | 32 GB microSD card |
| Networking | Gigabit Ethernet, dual-band Wi-Fi, Bluetooth 5.0 |
| Ports | 2 x USB 3.0, 2 x USB 2.0, 2 x micro HDMI, USB-C power |
| Kit extras | Case, fan, heat sinks, USB-C power supply |
| Audio | External microphone and speaker |

## Media server

The lab serves media to devices on the local network. `media_server/scan_media.py` summarizes the library on the drive at `/mnt/media`: movies are listed by readable title, and other folders, such as music, are summarized with file counts.

## System checks

A local cron job runs the health check scripts on the Pi. The checks themselves are plain shell scripts, and OpenClaw is only used to escalate when there is an issue, by sending an alert to a chat channel.

| Check | Escalates when |
| --- | --- |
| Pi health | Temperature is 75 °C or higher, disk use is 85% or higher, available memory is 10% or lower, or a system service has failed |
| Network health | The speed test fails, download is under 50 Mbit/s, upload is under 10 Mbit/s, ping is over 100 ms, or packet loss is over 5% |
| External SSD health | The drive is not mounted, is 85% full or more, fails a write test, or the kernel log shows disk or USB errors in the last 24 hours |

The network check also logs every run to `~/net-log.csv`. Each script can be run with `test` to confirm that messages arrive.

## AI agent

[OpenClaw](https://github.com/openclaw/openclaw), running on Google Gemini 3.5 Flash, acts as the lab's agent and can work autonomously.

## Voice assistant

The assistant listens for the wake word, **“computer”** by default. A request can follow in the same breath, or after the assistant answers “Yes?”. A two-note chime confirms the request was heard, and the agent is asked to reply in one or two short sentences.

The microphone is turned off while the assistant speaks, so it doesn't hear itself.

## Components

| Component | Role |
| --- | --- |
| `system_checks/pi_health.sh` | Checks temperature, disk, memory and services |
| `system_checks/network_health.sh` | Checks speed, ping and packet loss |
| `system_checks/external_ssd_health.sh` | Checks the SSD's mount, free space, writability and errors |
| `media_server/scan_media.py` | Summarizes the media library |
| `voice/voice_claw.py` | Connects the microphone, agent and speaker |
| [Vosk](https://alphacephei.com/vosk/) (`vosk-model-small-en-us-0.15`) | English speech recognition |
| [Piper](https://github.com/OHF-Voice/piper1-gpl) (`en_US-lessac-medium`) | Speech synthesis |
| ALSA (`arecord`, `aplay`) | Audio recording and playback |

## Testing

Unit tests in `tests/test_voice_claw.py` cover the chime, speech output, agent error handling and wake word behavior. Piper, Vosk and the audio commands are faked, so the tests need no models or audio hardware.

`tests/test_scan_media.py` covers title formatting, file type filtering, grouping and counting, using temporary folders in place of the media drive.

The health check scripts do not have automated tests yet.

## Privacy and security

Speech recognition and synthesis run on the Pi. The agent's model is hosted by Google, so transcribed requests leave the local network. Health alerts also leave it, through the configured chat channel.

The agent can act on the system, and anyone within earshot of the microphone can give it requests.

## AI-generated code

All code in this repository was initially generated with an LLM, with final human approval (Google Gemini 3.5 Flash & Claude Sonnet).
