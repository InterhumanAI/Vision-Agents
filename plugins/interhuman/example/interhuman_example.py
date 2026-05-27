"""Run a behavior-aware Vision Agent with Interhuman social intelligence.

The agent reacts to detected social signals in real time:
- Slows down and simplifies when confusion is detected
- Asks engaging questions when the user disengages
- Builds on momentum when agreement is detected

Usage:
    cd plugins/interhuman/example
    cp env.example .env  # fill in keys
    uv run interhuman_example.py run
"""

import asyncio
import logging

from dotenv import load_dotenv
from vision_agents.core import Agent, Runner, User
from vision_agents.core.agents import AgentLauncher
from vision_agents.plugins import (
    deepgram,
    elevenlabs,
    getstream,
    interhuman,
    openai,
)

logger = logging.getLogger(__name__)

load_dotenv()


async def create_agent(**kwargs) -> Agent:
    """Create a behavior-aware agent with Interhuman social intelligence."""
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
            "You are a friendly, adaptive conversation partner demonstrating "
            "social intelligence. You adjust your communication style based on "
            "how the user is responding:\n"
            "- If they seem confused, slow down and use simpler language\n"
            "- If they seem disengaged, ask an interesting question or change approach\n"
            "- If they show agreement, build on their point and go deeper\n"
            "- If they show hesitation, give them space and encourage\n\n"
            "Start by greeting the user warmly and asking what they'd like to discuss."
        ),
        llm=openai.LLM(model="gpt-4o-mini"),
        stt=deepgram.STT(),
        tts=elevenlabs.TTS(),
        processors=[interhuman_processor],
    )

    @agent.events.subscribe
    async def on_signal(event: interhuman.InterhumanSignalEvent) -> None:
        if event.phase != "detected":
            return
        logger.info(
            "Signal: %s (%s) at %.1fs — %s",
            event.signal_type,
            event.probability,
            event.start,
            event.rationale,
        )
        if event.signal_type == "confusion" and event.probability == "high":
            await agent.send_text_backchannel(
                "[SYSTEM: The user appears confused. Simplify your explanation.]"
            )
        elif event.signal_type == "frustration" and event.probability == "high":
            await agent.send_text_backchannel(
                "[SYSTEM: The user is frustrated. Acknowledge this and try a different approach.]"
            )

    @agent.events.subscribe
    async def on_engagement(event: interhuman.InterhumanEngagementEvent) -> None:
        logger.info("Engagement: %s at %.1fs", event.state, event.start)
        if event.state == "disengaged":
            await agent.send_text_backchannel(
                "[SYSTEM: The user has disengaged. Ask an engaging question or change topic.]"
            )

    @agent.events.subscribe
    async def on_quality(event: interhuman.InterhumanConversationQualityEvent) -> None:
        if event.overall is not None:
            logger.info(
                "CQI: %d/100 (clarity=%d authority=%d energy=%d rapport=%d learning=%d)",
                event.overall.quality_index,
                event.overall.clarity,
                event.overall.authority,
                event.overall.energy,
                event.overall.rapport,
                event.overall.learning,
            )

    return agent


async def join_call(agent: Agent, call_type: str, call_id: str, **kwargs) -> None:
    """Join the call and greet the user."""
    call = await agent.create_call(call_type, call_id)

    @agent.events.subscribe
    async def on_participant_joined(event):
        if hasattr(event, "participant") and event.participant.user.id != "interhuman-bot":
            await asyncio.sleep(2)
            await agent.simple_response(
                "Greet the user warmly and ask what they'd like to discuss."
            )

    async with agent.join(call):
        await agent.finish()


if __name__ == "__main__":
    Runner(AgentLauncher(create_agent=create_agent, join_call=join_call)).cli()
