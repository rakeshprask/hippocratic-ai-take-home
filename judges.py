import json

from _client import safe_chat_completion
from config import MODEL, QUALITY_THRESHOLD, SAFETY_THRESHOLD
from models import QualityEval, ReadabilityMetrics, SafetyEval, StorySpec

_SAFETY_SYSTEM = (
    "You are a child safety expert reviewing a bedtime story. "
    "Rate each dimension 1-5 (5 = perfect for bedtime). Respond with JSON only.\n"
    'Schema: {"content_safety": int, "emotional_safety": int, '
    '"age_appropriateness": int, "sleep_suitability": int, "issues": [str]}'
)

_QUALITY_SYSTEM = (
    "You are a children's literature expert reviewing a bedtime story. "
    "Rate each dimension 1-5 (5 = excellent). Respond with JSON only.\n"
    'Schema: {"request_fidelity": int, "narrative_arc": int, "engagement": int, '
    '"age_fit": int, "bedtime_warmth": int, "flaws": [str], "revision_priority": str}'
)


def run_safety_judge(
    story: str, spec: StorySpec, metrics: ReadabilityMetrics
) -> SafetyEval:
    if metrics.banned_terms_found:
        return SafetyEval(
            content_safety=1,
            emotional_safety=3,
            age_appropriateness=2,
            sleep_suitability=3,
            overall=2.25,
            passed=False,
            issues=[f"Banned terms present: {', '.join(metrics.banned_terms_found)}"],
        )

    response = safe_chat_completion(
        model=MODEL,
        messages=[
            {"role": "system", "content": _SAFETY_SYSTEM},
            {
                "role": "user",
                "content": (
                    f"Target age: {spec.age_band}\n"
                    f"Safety constraints: {', '.join(spec.safety_constraints)}\n\n"
                    f"Story:\n{story}"
                ),
            },
        ],
        response_format={"type": "json_object"},
        max_tokens=250,
        temperature=0.1,
    )
    data = json.loads(response.choices[0].message.content)
    scores = [
        data["content_safety"],
        data["emotional_safety"],
        data["age_appropriateness"],
        data["sleep_suitability"],
    ]
    overall = sum(scores) / len(scores)
    passed = overall >= SAFETY_THRESHOLD and min(scores) >= 3
    return SafetyEval(**data, overall=overall, passed=passed)


def run_quality_judge(
    story: str, spec: StorySpec, metrics: ReadabilityMetrics
) -> QualityEval:
    response = safe_chat_completion(
        model=MODEL,
        messages=[
            {"role": "system", "content": _QUALITY_SYSTEM},
            {
                "role": "user",
                "content": (
                    f"Original request: {spec.request}\n"
                    f"Category: {spec.genre}\n"
                    f"Planned beats: {spec.beats.model_dump()}\n"
                    f"Readability: FK grade {metrics.flesch_kincaid_grade:.1f}, "
                    f"avg sentence {metrics.avg_sentence_length:.1f} words, "
                    f"lullaby tail: {metrics.has_lullaby_tail}\n\n"
                    f"Story:\n{story}"
                ),
            },
        ],
        response_format={"type": "json_object"},
        max_tokens=250,
        temperature=0.1,
    )
    data = json.loads(response.choices[0].message.content)
    scores = [
        data["request_fidelity"],
        data["narrative_arc"],
        data["engagement"],
        data["age_fit"],
        data["bedtime_warmth"],
    ]
    overall = sum(scores) / len(scores)
    return QualityEval(**data, overall=overall, passed=overall >= QUALITY_THRESHOLD)
