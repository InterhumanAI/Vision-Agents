# Interhuman Plugin

Interhuman adds social intelligence to your Vision Agent — real-time detection of confusion, hesitation, agreement, and 10 other behavioral signals from video and audio, plus engagement tracking and conversation quality scoring. Your agent reads the room and adapts.

The plugin provides two capabilities:

- **Real-time streaming** — `InterhumanProcessor` analyzes a live call participant and emits typed events as signals are detected
- **Post-session analysis** — `AnalysisClient` uploads a recorded video and returns the full behavioral breakdown

## What you can build

- **Adaptive AI tutors** that slow down when a student shows confusion and accelerate on agreement
- **Interview and sales coaching** that scores communication quality (clarity, authority, energy, rapport) live
- **Empathetic support agents** that detect frustration or disengagement and adjust tone in the moment
- **Conversation analytics** with per-window quality timelines and an overall Conversation Quality Index (0–100)
- **Post-session reports** with timestamped behavioral insights from recorded agent calls

## Installation

```bash
uv add "vision-agents[interhuman]"
# or
uv add vision-agents-plugins-interhuman
```

You need an Interhuman API key. Create one for free at [platform.interhuman.ai](https://platform.interhuman.ai/) and export it:

```bash
export INTERHUMAN_API_KEY=...
```

## Quick start

```python
from vision_agents.core import Agent
from vision_agents.plugins import interhuman

processor = interhuman.InterhumanProcessor(
    include=[
        "conversation_quality_overall",
        "conversation_quality_timeline",
    ],
    window_seconds=5.0,
)

agent = Agent(processors=[processor], ...)

@agent.events.subscribe
async def on_signal(event: interhuman.InterhumanSignalEvent) -> None:
    if event.phase == "detected" and event.signal_type == "confusion":
        # The user looks confused — slow down or rephrase.
        ...

@agent.events.subscribe
async def on_engagement(event: interhuman.InterhumanEngagementEvent) -> None:
    if event.state == "disengaged":
        # Re-engage: ask a question, change topic, or adjust pace.
        ...

@agent.events.subscribe
async def on_quality(event: interhuman.InterhumanConversationQualityEvent) -> None:
    if event.overall:
        print(f"CQI: {event.overall.quality_index}/100")
```

## Signals detected

Interhuman detects 10 social signals plus engagement state, each with timestamps, confidence level (`high` / `medium` / `low`), and a human-readable rationale:

| Category | Signals |
| --- | --- |
| **Alignment** | agreement, disagreement |
| **Comprehension** | confusion, uncertainty |
| **Emotional state** | frustration, stress |
| **Decision state** | hesitation, confidence, skepticism |
| **Engagement** | interest |

Engagement state is tracked separately: `engaged`, `neutral`, `disengaged`.

## How it works

The processor subscribes to one participant's audio and video, fuses each fixed-length window into a WebM segment (VP8 + Opus), and streams it to Interhuman's API over a single long-lived WebSocket. Server events are re-emitted as typed events on the agent's event bus.

```
participant audio → process_audio ─┐
                                    ├─ SegmentBuilder ─ flush every N s ─ WSClient ─ wss://api.interhuman.ai
participant video → process_video ─┘                                           ↑
                                                                                │
                                                          Interhuman API events ┘
                                                          → InterhumanSignalEvent
                                                          → InterhumanEngagementEvent
                                                          → InterhumanConversationQualityEvent
```

## Events

| Event | When |
| --- | --- |
| `InterhumanSignalEvent` | A social signal starts (`phase="detected"`), updates (`updated`), or ends (`ended`). Includes `signal_type`, `probability`, and `rationale`. |
| `InterhumanEngagementEvent` | Engagement state transitions: `engaged`, `neutral`, `disengaged`. |
| `InterhumanConversationQualityEvent` | Cumulative CQI plus per-window timeline scores (only when `include` requests them). |
| `InterhumanRawEvent` | Forward-compat fallback for any server event the plugin doesn't model yet. |

## Configuration

| Argument | Default | Notes |
| --- | --- | --- |
| `api_key` | `None` | Falls back to `INTERHUMAN_API_KEY`. |
| `base_url` | `wss://api.interhuman.ai` | Override for staging environments. |
| `include` | `[]` | `conversation_quality_overall`, `conversation_quality_timeline`. |
| `window_seconds` | `5.0` | Range 3.0–30.0. Server enforces 3 s minimum. |
| `video_fps` | `15` | Encoder fps and forwarder rate. |
| `video_width` / `video_height` | `640` / `360` | Output resolution into VP8. |
| `video_bitrate` | `1_000_000` | VP8 target. |
| `audio_bitrate` | `64_000` | Opus target. |
| `target_participant_id` | `None` | Lock to a specific participant. Otherwise locks onto the first non-agent participant. |
| `max_outbox_age_seconds` | `30.0` | Drop queued segments older than this when disconnected. |

## Single-subject by design

Interhuman analyzes one subject at a time. The plugin locks onto the first non-agent participant and ignores video/audio from anyone else for the rest of the session. To target a specific participant, pass `target_participant_id`.

## Post-session analysis

For recorded conversations, use `AnalysisClient` to upload a video and get the full behavioral breakdown:

```python
from vision_agents.plugins import interhuman

client = interhuman.AnalysisClient()  # reads INTERHUMAN_API_KEY from env

result = await client.analyze(
    "session.mp4",
    include=["conversation_quality_overall", "conversation_quality_timeline"],
)

for signal in result.signals:
    print(signal.start, signal.signal_type, signal.probability, signal.rationale)

if result.conversation_quality and result.conversation_quality.overall:
    print(f"CQI: {result.conversation_quality.overall.quality_index}/100")
```

Accepts `mp4`, `mov`, `webm`, `mkv`, `avi`, `mpeg-ts` — 10 KB to 32 MB, at least ~3 seconds.

## Testing

```bash
# unit tests
uv run --no-sync pytest plugins/interhuman/tests/ -m "not integration"

# integration test (requires INTERHUMAN_API_KEY)
uv run --no-sync pytest plugins/interhuman/tests/test_integration.py -m integration
```

## Links

- [Interhuman docs](https://docs.interhuman.ai/)
- [Interhuman streaming reference](https://docs.interhuman.ai/api-reference/stream-analyze)
- [Vision Agents docs](https://visionagents.ai/)
- [Vision Agents repo](https://github.com/GetStream/vision-agents)
