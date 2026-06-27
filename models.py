from typing import Literal

from pydantic import BaseModel, Field


class SafetyFilterResult(BaseModel):
    tier: Literal["SAFE", "UNSAFE_REFRAMABLE", "CONCERNING"]
    reframed_request: str | None = None
    supportive_message: str | None = None


class Beats(BaseModel):
    once_upon_a_time: str
    every_day: str
    one_day: str
    because_of_that_1: str
    because_of_that_2: str
    until_finally: str


class StorySpec(BaseModel):
    request: str
    genre: str
    protagonist: str
    setting: str
    tone: str
    age_band: str
    safety_constraints: list[str]
    beats: Beats
    length_hint: Literal["short", "medium", "long"] = "medium"


class SafetyEval(BaseModel):
    content_safety: int = Field(ge=1, le=5)
    emotional_safety: int = Field(ge=1, le=5)
    age_appropriateness: int = Field(ge=1, le=5)
    sleep_suitability: int = Field(ge=1, le=5)
    overall: float = 0.0
    passed: bool
    issues: list[str] = Field(default_factory=list)


class QualityEval(BaseModel):
    request_fidelity: int = Field(ge=1, le=5)
    narrative_arc: int = Field(ge=1, le=5)
    engagement: int = Field(ge=1, le=5)
    age_fit: int = Field(ge=1, le=5)
    bedtime_warmth: int = Field(ge=1, le=5)
    overall: float = 0.0
    passed: bool
    flaws: list[str] = Field(default_factory=list)
    revision_priority: str = ""


class ReadabilityMetrics(BaseModel):
    word_count: int
    flesch_kincaid_grade: float
    avg_sentence_length: float
    has_lullaby_tail: bool
    banned_terms_found: list[str] = Field(default_factory=list)
    passed: bool


class PipelineResult(BaseModel):
    story: str
    tier: Literal["SAFE", "UNSAFE_REFRAMABLE", "CONCERNING"]
    spec: StorySpec | None = None
    metrics: ReadabilityMetrics | None = None
    safety_eval: SafetyEval | None = None
    quality_eval: QualityEval | None = None
    revision_count: int = 0
