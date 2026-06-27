import json

from openai import APIError
from pydantic import ValidationError
from tenacity import RetryError

from config import MAX_REVISIONS
from judges import run_quality_judge, run_safety_judge
from metrics import compute_metrics
from models import PipelineResult, StorySpec
from planner import build_story_spec
from reviser import apply_user_feedback, revise_story
from safety_filter import classify_input
from storyteller import generate_story

# Named, expected failure modes. Anything else (a real bug) is left to surface.
_PIPELINE_ERRORS = (
    RetryError,
    APIError,
    json.JSONDecodeError,
    ValidationError,
    KeyError,
    TypeError,
)

# No em-dashes, no banned terms, calm lullaby tail. Used only if generation fails.
_FALLBACK_STORY = (
    "Tonight, let us imagine a quiet, cozy room. A soft blanket keeps you warm. "
    "Outside, the moon glows in a calm sky. The stars blink a slow hello. "
    "Breathe in, breathe out, nice and slow. Everything is calm and safe. "
    "Close your eyes now, little one. Sleep well and dream of gentle, bright stars."
)


def _judge_and_revise(story: str, spec: StorySpec, tier: str) -> PipelineResult:
    revision_count = 0
    while True:
        metrics = compute_metrics(story)
        safety_eval = run_safety_judge(story, spec, metrics)
        quality_eval = run_quality_judge(story, spec, metrics)
        passed = metrics.passed and safety_eval.passed and quality_eval.passed
        if passed or revision_count >= MAX_REVISIONS:
            break
        story = revise_story(story, spec, safety_eval, quality_eval, metrics)
        revision_count += 1

    if not safety_eval.passed:
        return PipelineResult(
            story=_FALLBACK_STORY,
            tier=tier,
            spec=spec,
            metrics=compute_metrics(_FALLBACK_STORY),
            revision_count=revision_count,
        )
    return PipelineResult(
        story=story,
        tier=tier,
        spec=spec,
        metrics=metrics,
        safety_eval=safety_eval,
        quality_eval=quality_eval,
        revision_count=revision_count,
    )


def run_pipeline(user_input: str, length_hint: str = "medium") -> PipelineResult:
    # Fail closed: if we cannot screen the input, we do NOT generate a story.
    try:
        safety_filter = classify_input(user_input)
    except _PIPELINE_ERRORS:
        return PipelineResult(
            story="I am having trouble dreaming up a story right now. "
                  "Let's try again in a little while.",
            tier="SAFE",
        )

    if safety_filter.tier == "CONCERNING":
        message = safety_filter.supportive_message or (
            "It sounds like you might be having a hard time right now. "
            "Please talk to a grown-up you trust who can help."
        )
        return PipelineResult(story=message, tier=safety_filter.tier)

    effective_input = safety_filter.reframed_request or user_input
    try:
        spec = build_story_spec(effective_input, length_hint=length_hint)
        story = generate_story(spec)
        return _judge_and_revise(story, spec, safety_filter.tier)
    except _PIPELINE_ERRORS:
        # Generation failed after retries. Return a safe, pre-vetted story so a
        # child is never left with a stack trace.
        return PipelineResult(story=_FALLBACK_STORY, tier=safety_filter.tier)


def revise_from_feedback(story: str, spec: StorySpec, feedback: str) -> PipelineResult:
    """Apply reader feedback, then run the same judge-and-revise loop."""
    try:
        safety_filter = classify_input(feedback)
    except _PIPELINE_ERRORS:
        return PipelineResult(
            story="I am having trouble revising the story right now. Let's try again later.",
            tier="SAFE",
            spec=spec,
        )

    if safety_filter.tier == "CONCERNING":
        message = safety_filter.supportive_message or (
            "It sounds like you might be having a hard time right now. "
            "Please talk to a grown-up you trust who can help."
        )
        return PipelineResult(story=message, tier="CONCERNING")

    safe_feedback = safety_filter.reframed_request or feedback
    try:
        revised = apply_user_feedback(story, spec, safe_feedback)
        return _judge_and_revise(revised, spec, safety_filter.tier)
    except _PIPELINE_ERRORS:
        return PipelineResult(story=_FALLBACK_STORY, tier=safety_filter.tier, spec=spec)
