"""Typed result objects for the Interhuman upload-analysis API."""

from dataclasses import dataclass, field
from typing import Literal, Optional


SignalType = Literal[
    "agreement",
    "confidence",
    "confusion",
    "disagreement",
    "disengagement",
    "engagement",
    "frustration",
    "hesitation",
    "interest",
    "skepticism",
    "stress",
    "uncertainty",
]
EngagementState = Literal["engaged", "neutral", "disengaged"]
Probability = Literal["high", "medium", "low"]


@dataclass
class AnalysisConversationQualityScores:
    """Five-dimension behavioral quality scores plus the aggregated CQI."""

    quality_index: int = 0
    clarity: int = 0
    authority: int = 0
    energy: int = 0
    rapport: int = 0
    learning: int = 0


@dataclass
class AnalysisConversationQualityWindow:
    """Time-bounded conversation quality scores."""

    start: float
    end: float
    values: AnalysisConversationQualityScores


@dataclass
class AnalysisConversationQuality:
    """Aggregate plus per-window conversation quality from upload analysis."""

    overall: Optional[AnalysisConversationQualityScores] = None
    timeline: list[AnalysisConversationQualityWindow] = field(default_factory=list)


@dataclass
class AnalysisSignal:
    """A single detected social signal."""

    signal_type: SignalType
    start: float
    end: float
    probability: Probability
    rationale: str = ""


@dataclass
class AnalysisEngagementWindow:
    """A time-bounded engagement state."""

    start: float
    end: float
    state: EngagementState


@dataclass
class AnalysisResult:
    """Complete Interhuman upload analysis response."""

    signals: list[AnalysisSignal] = field(default_factory=list)
    engagement_state: list[AnalysisEngagementWindow] = field(default_factory=list)
    conversation_quality: Optional[AnalysisConversationQuality] = None
    correlation_id: str = ""
