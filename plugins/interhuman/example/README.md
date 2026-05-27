# Interhuman Example — Behavior-Aware Agent

A Vision Agent that uses Interhuman social intelligence to adapt its responses in real time. The agent detects confusion, frustration, disengagement, and other behavioral signals — then adjusts its communication style accordingly.

## What it demonstrates

- Real-time social signal detection from the participant's video and audio
- Adaptive agent behavior: simplifying on confusion, re-engaging on disengagement
- Conversation Quality Index (CQI) scoring throughout the session
- Text backchannel for injecting behavioral context into the LLM

## Setup

1. Copy the environment template and fill in your keys:

```bash
cp env.example .env
```

You need:
- `INTERHUMAN_API_KEY` — free at [platform.interhuman.ai](https://platform.interhuman.ai/)
- `STREAM_API_KEY` / `STREAM_API_SECRET` — free at [getstream.io](https://getstream.io/try-for-free/)
- `OPENAI_API_KEY` — [platform.openai.com](https://platform.openai.com/)
- `ELEVENLABS_API_KEY` — [elevenlabs.io](https://elevenlabs.io/)
- `DEEPGRAM_API_KEY` — [deepgram.com](https://deepgram.com/)

2. Install dependencies:

```bash
uv sync
```

3. Run the agent:

```bash
uv run interhuman_example.py run
```

The agent will join the call, greet the participant, and begin detecting behavioral signals. Watch the logs to see signals being detected and the agent adapting in real time.

## Customization

Adjust `window_seconds` to control analysis frequency (shorter = more responsive, longer = more stable):

```python
interhuman.InterhumanProcessor(window_seconds=3.0)  # faster reactions
interhuman.InterhumanProcessor(window_seconds=10.0)  # smoother, less reactive
```

Change which signals trigger adaptations by modifying the event handlers in `create_agent()`.
