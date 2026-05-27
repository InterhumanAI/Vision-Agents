"""Interhuman plugin for Vision Agents.

Social intelligence for Vision Agents — real-time behavioral signal detection,
engagement tracking, and conversation quality scoring from video and audio.
Also includes a post-session analysis client for recorded conversations.
"""

__path__ = __import__("pkgutil").extend_path(__path__, __name__)

from vision_agents.plugins.interhuman.analysis_client import (
    AnalysisClient,
    InterhumanError,
)
from vision_agents.plugins.interhuman.analysis_types import (
    AnalysisConversationQuality,
    AnalysisConversationQualityScores,
    AnalysisConversationQualityWindow,
    AnalysisEngagementWindow,
    AnalysisResult,
    AnalysisSignal,
    EngagementState,
    Probability,
    SignalType,
)
from vision_agents.plugins.interhuman.events import (
    ConversationQualityScores,
    ConversationQualityWindow,
    InterhumanConversationQualityEvent,
    InterhumanEngagementEvent,
    InterhumanRawEvent,
    InterhumanSignalEvent,
)
from vision_agents.plugins.interhuman.processor import InterhumanProcessor

__all__ = [
    # Streaming (real-time)
    "ConversationQualityScores",
    "ConversationQualityWindow",
    "InterhumanConversationQualityEvent",
    "InterhumanEngagementEvent",
    "InterhumanProcessor",
    "InterhumanRawEvent",
    "InterhumanSignalEvent",
    # Analysis (post-processing)
    "AnalysisClient",
    "AnalysisConversationQuality",
    "AnalysisConversationQualityScores",
    "AnalysisConversationQualityWindow",
    "AnalysisEngagementWindow",
    "AnalysisResult",
    "AnalysisSignal",
    "EngagementState",
    "InterhumanError",
    "Probability",
    "SignalType",
]
