"""WebSocket client for Interhuman streaming API."""

import logging
from typing import Optional

from vision_agents.core.events import PluginBaseEvent
from vision_agents.plugins.interhuman.events import (
    ConversationQualityScores,
    ConversationQualityWindow,
    InterhumanConversationQualityEvent,
    InterhumanEngagementEvent,
    InterhumanRawEvent,
    InterhumanSignalEvent,
)

logger = logging.getLogger(__name__)


_SIGNAL_PHASES = {
    "signal.detected": "detected",
    "signal.updated": "updated",
    "signal.ended": "ended",
}


def parse_server_event(msg: dict, plugin_name: str) -> list[PluginBaseEvent]:
    """Parse one Interhuman server message into a list of typed events.

    Args:
        msg: Raw decoded JSON message from the server.
        plugin_name: Plugin name to attach to emitted events.

    Returns:
        List of typed events. May be empty (e.g. for ``session.ready``).
    """
    msg_type = msg.get("type", "")
    correlation_id = msg.get("correlation_id", "")
    data = msg.get("data", {}) or {}

    if msg_type in _SIGNAL_PHASES:
        return [
            InterhumanSignalEvent(
                plugin_name=plugin_name,
                phase=_SIGNAL_PHASES[msg_type],
                signal_type=data.get("signal_type", ""),
                start=float(data.get("start", 0.0)),
                end=(float(data["end"]) if data.get("end") is not None else None),
                probability=data.get("probability"),
                rationale=data.get("rationale", ""),
                correlation_id=correlation_id,
            )
        ]

    if msg_type == "engagement.updated":
        return [
            InterhumanEngagementEvent(
                plugin_name=plugin_name,
                state=data.get("state", "neutral"),
                start=float(data.get("start", 0.0)),
                correlation_id=correlation_id,
            )
        ]

    if msg_type == "conversation_quality.updated":
        overall: Optional[ConversationQualityScores] = None
        if "overall" in data and data["overall"]:
            overall = ConversationQualityScores(**data["overall"])
        timeline = [
            ConversationQualityWindow(
                start=float(w["start"]),
                end=float(w["end"]),
                values=ConversationQualityScores(**w["values"]),
            )
            for w in data.get("timeline", [])
        ]
        return [
            InterhumanConversationQualityEvent(
                plugin_name=plugin_name,
                overall=overall,
                timeline=timeline,
                correlation_id=correlation_id,
            )
        ]

    if msg_type in ("session.ready", "session.updated"):
        if logger.isEnabledFor(logging.DEBUG):
            logger.debug("Interhuman %s: %s", msg_type, data)
        return []

    if msg_type == "error":
        logger.error("Interhuman server error: %s", data)
        return [InterhumanRawEvent(plugin_name=plugin_name, payload=msg)]

    return [InterhumanRawEvent(plugin_name=plugin_name, payload=msg)]
