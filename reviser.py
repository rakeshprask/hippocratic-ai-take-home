from _client import safe_chat_completion
from config import CONSTITUTIONAL_SAFETY_PRINCIPLES, MODEL
from models import QualityEval, ReadabilityMetrics, SafetyEval, StorySpec

_PRINCIPLES_STR = "\n".join(f"- {p}" for p in CONSTITUTIONAL_SAFETY_PRINCIPLES)
_WORD_TARGET = {"short": "about 200", "medium": "about 350", "long": "about 500"}
_MAX_TOKENS = {"short": 350, "medium": 600, "long": 800}


def revise_story(
    story: str,
    spec: StorySpec,
    safety_eval: SafetyEval,
    quality_eval: QualityEval,
    metrics: ReadabilityMetrics,
) -> str:
    issues: list[str] = []
    if safety_eval.issues:
        issues.extend(f"[SAFETY] {i}" for i in safety_eval.issues)
    if quality_eval.flaws:
        issues.extend(f"[QUALITY] {f}" for f in quality_eval.flaws)
    if metrics.banned_terms_found:
        issues.append(f"[BANNED] Remove these words: {', '.join(metrics.banned_terms_found)}")
    if not metrics.has_lullaby_tail:
        issues.append("[ENDING] Close with calming imagery: stars, moon, warmth, sleep, or dreams")

    if not safety_eval.passed:
        header = "Fix SAFETY issues only. Do NOT lengthen the story."
    elif not metrics.passed:
        header = "Fix READABILITY only: simplify words, shorten sentences."
    else:
        header = "Fix QUALITY only: improve arc, engagement, warmth."

    issues_str = (
        header + "\n" + "\n".join(f"- {i}" for i in issues)
        if issues
        else header + "\n- Improve overall quality and warmth"
    )
    priority = quality_eval.revision_priority or "Improve warmth and sleep-readiness"

    word_target = _WORD_TARGET.get(spec.length_hint, "about 350")
    prompt = f"""Revise this children's bedtime story to fix the listed issues. Keep its heart and characters intact.

PRIORITY: {priority}

Issues to fix:
{issues_str}

Bedtime rules:
{_PRINCIPLES_STR}

Original story:
{story}

Keep the result {word_target} words. Output the revised story only, no headers."""

    response = safe_chat_completion(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=_MAX_TOKENS.get(spec.length_hint, 600),
        temperature=0.7,
    )
    return response.choices[0].message.content.strip()


def apply_user_feedback(story: str, spec: StorySpec, feedback: str) -> str:
    """Revise an existing story from a reader's requested change."""
    word_target = _WORD_TARGET.get(spec.length_hint, "about 350")
    prompt = f"""Revise the bedtime story using the reader's feedback.

Original request: {spec.request}
Reader feedback: {feedback}

Keep the same main characters and the parts that the feedback does not ask to change.
Keep a clear beginning, middle, and end. The result must remain appropriate for ages 5-10.

Bedtime rules:
{_PRINCIPLES_STR}

Current story:
{story}

Keep the result {word_target} words. Output the revised story only, no headers."""

    response = safe_chat_completion(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=_MAX_TOKENS.get(spec.length_hint, 600),
        temperature=0.7,
    )
    return response.choices[0].message.content.strip()
