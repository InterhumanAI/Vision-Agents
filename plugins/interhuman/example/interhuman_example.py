"""Run a Vision Agents bot with Interhuman analysis enabled.

Usage:
    cd plugins/interhuman/example
    cp env.example .env  # fill in keys
    uv run interhuman_example.py
"""

import asyncio
import logging

from dotenv import load_dotenv
from vision_agents.core import Agent
from vision_agents.core.agents.user import User
from vision_agents.plugins import (
    deepgram,
    elevenlabs,
    getstream,
    interhuman,
    openai,
)

logging.basicConfig(level=logging.INFO)


async def main() -> None:
    load_dotenv()

    interhuman_processor = interhuman.InterhumanProcessor(
        include=[
            "conversation_quality_overall",
            "conversation_quality_timeline",
        ],
        window_seconds=5.0,
    )

    agent = Agent(
        edge=getstream.Edge(),
        agent_user=User(name="Interhuman Demo Bot", id="interhuman-bot"),
        instructions=(
            "You are an empathetic conversation partner. When the user shows "
            "confusion, slow down and clarify. When they show agreement, build "
            "on their last point."
        ),
        llm=openai.LLM(model="gpt-4o-mini"),
        stt=deepgram.STT(),
        tts=elevenlabs.TTS(),
        processors=[interhuman_processor],
    )

    @agent.events.subscribe
    async def on_signal(event: interhuman.InterhumanSignalEvent) -> None:
        if event.phase == "detected":
            logging.info(
                "Interhuman signal: %s (%s) at %.1fs — %s",
                event.signal_type,
                event.probability,
                event.start,
                event.rationale,
            )

    @agent.events.subscribe
    async def on_engagement(event: interhuman.InterhumanEngagementEvent) -> None:
        logging.info("Interhuman engagement: %s at %.1fs", event.state, event.start)

    @agent.events.subscribe
    async def on_quality(event: interhuman.InterhumanConversationQualityEvent) -> None:
        if event.overall is not None:
            logging.info(
                "CQI: %d (clarity=%d authority=%d energy=%d rapport=%d learning=%d)",
                event.overall.quality_index,
                event.overall.clarity,
                event.overall.authority,
                event.overall.energy,
                event.overall.rapport,
                event.overall.learning,
            )

    await agent.create_user()
    call = agent.edge.client.video.call("default", "interhuman-demo")
    await agent.join(call)
    await agent.finish()


if __name__ == "__main__":
    asyncio.run(main())
