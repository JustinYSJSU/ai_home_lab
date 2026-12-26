# AI Home Lab

A small home lab on a Raspberry Pi that combines local media serving, scheduled system checks and an AI agent you can talk to. It explores how an agent can help maintain a system and answer questions on demand through a microphone and speaker.

<details>
<summary><h2>Capabilities</h2></summary>

| Capability | Summary |
| --- | --- |
| Media server | Serves media on the local network |
| [System checks](#system-checks) | Monitors Pi and network health on a schedule and alerts on problems |
| [AI agent](#ai-agent) | Diagnoses the system, changes scripts and carries out tasks |
| [Voice assistant](#voice-assistant) | Takes spoken requests and reads replies aloud |

</details>

<details>
<summary><h2>Architecture</h2></summary>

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
    end

    Agent <--> Gemini[Google Gemini 3.5 Flash]
    Claw --> Alert[Alert to chat channel]
    Media --> Devices[Devices on local network]
```

</details>

<details>
<summary><h2>Hardware</h2></summary>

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

</details>

<details>
<summary><h2>System checks</h2></summary>

A local cron job runs the health check scripts on the Pi. The checks themselves are plain shell scripts, and OpenClaw is only used to escalate when there is an issue, by sending an alert to a chat channel.

| Check | Escalates when |
| --- | --- |
| Pi health | Temperature is 75 °C or higher, disk use is 85% or higher, available memory is 10% or lower, or a system service has failed |
| Network health | The speed test fails, download is under 50 Mbit/s, upload is under 10 Mbit/s, ping is over 100 ms, or packet loss is over 5% |

The network check also logs every run to `~/net-log.csv`. Either script can be run with `test` to confirm that messages arrive.

</details>

<details>
<summary><h2>AI agent</h2></summary>

[OpenClaw](https://github.com/openclaw/openclaw), running on Google Gemini 3.5 Flash, acts as the lab's agent and can work autonomously.

</details>

<details>
<summary><h2>Voice assistant</h2></summary>

The assistant listens for the wake word, **“computer”** by default. A request can follow in the same breath, or after the assistant answers “Yes?”. A two-note chime confirms the request was heard, and the agent is asked to reply in one or two short sentences.

The microphone is turned off while the assistant speaks, so it doesn't hear itself.

</details>

<details>
<summary><h2>Components</h2></summary>

| Component | Role |
| --- | --- |
| `system_checks/pi_health.sh` | Checks temperature, disk, memory and services |
| `system_checks/network_health.sh` | Checks speed, ping and packet loss |
| `voice/voice_claw.py` | Connects the microphone, agent and speaker |
| [Vosk](https://alphacephei.com/vosk/) (`vosk-model-small-en-us-0.15`) | English speech recognition |
| [Piper](https://github.com/OHF-Voice/piper1-gpl) (`en_US-lessac-medium`) | Speech synthesis |
| ALSA (`arecord`, `aplay`) | Audio recording and playback |

</details>

<details>
<summary><h2>Testing</h2></summary>

Unit tests in `tests/test_voice_claw.py` cover the chime, speech output, agent error handling and wake word behavior. Piper, Vosk and the audio commands are faked, so the tests need no models or audio hardware. The health check scripts do not have automated tests yet.

</details>

<details>
<summary><h2>Privacy and security</h2></summary>

Speech recognition and synthesis run on the Pi. The agent's model is hosted by Google, so transcribed requests leave the local network. Health alerts also leave it, through the configured chat channel.

The agent can act on the system, and anyone within earshot of the microphone can give it requests.

</details>

<details>
<summary><h2>AI-generated code</h2></summary>

All code in this repository was initially generated with an LLM, with final human approval (Google Gemini 3.5 Flash & Claude Sonnet).

</details>
