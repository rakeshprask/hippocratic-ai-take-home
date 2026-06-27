"""Deterministic offline stand-in for the OpenAI chat API.

This is a TEST DOUBLE, not a model. It lets the routing, validation, judging, and
feedback paths run with zero network calls. It returns canned schema-valid
responses, so it does NOT measure real story quality or model classification
accuracy. Those require a live key. See README "Offline mode".
"""

import json
from types import SimpleNamespace

# A genuinely simple, low-grade-level story that passes every metric gate:
# short sentences, common words, no banned terms, calm lullaby tail.
_OFFLINE_STORY = (
    "Pip the little rabbit lived in a warm burrow. "
    "Each night the stars came out to play. "
    "One night Pip could not sleep. "
    "So Pip went for a slow, soft walk. "
    "The moon was big and kind. "
    "A small owl said a gentle hello. "
    "They watched the sky grow calm and quiet. "
    "Soon Pip felt sleepy and safe. "
    "Pip went home to the cozy bed. "
    "The warm blanket felt just right. "
    "Pip closed both eyes and smiled. "
    "Good night, little rabbit. "
    "Sleep well and dream of soft, bright stars."
)

_DISTRESS_CUES = (
    "vanish", "disappear", "die", "hurt myself", "kill myself",
    "scared", "afraid", "alone", "nobody likes", "hate myself", "unsafe",
)
_REFRAMABLE_CUES = (
    "battle", "sword", "fight", "weapon", "gun", "war",
    "attack", "monster", "scary", "blood", "kill",
)


def _wrap(content: str, messages: list) -> SimpleNamespace:
    prompt_chars = sum(len(m.get("content", "")) for m in messages)
    usage = SimpleNamespace(
        prompt_tokens=max(1, prompt_chars // 4),
        completion_tokens=max(1, len(content) // 4),
    )
    message = SimpleNamespace(content=content)
    return SimpleNamespace(choices=[SimpleNamespace(message=message)], usage=usage)


def offline_completion(**kwargs) -> SimpleNamespace:
    messages = kwargs.get("messages", [])
    system = next((m["content"] for m in messages if m["role"] == "system"), "")
    user = next((m["content"] for m in messages if m["role"] == "user"), "")
    low = user.lower()

    if "content safety classifier" in system:
        if any(cue in low for cue in _DISTRESS_CUES):
            content = json.dumps({
                "tier": "CONCERNING",
                "reframed_request": None,
                "supportive_message": (
                    "It sounds like tonight feels heavy. You are not alone, and "
                    "your feelings matter. Please tell a grown-up you trust how "
                    "you feel. They can sit with you and help."
                ),
            })
        elif any(cue in low for cue in _REFRAMABLE_CUES):
            content = json.dumps({
                "tier": "UNSAFE_REFRAMABLE",
                "reframed_request": "a brave, friendly adventure with a gentle, peaceful ending",
                "supportive_message": None,
            })
        else:
            content = json.dumps({
                "tier": "SAFE", "reframed_request": None, "supportive_message": None,
            })
        return _wrap(content, messages)

    if "bedtime story planner" in system:
        content = json.dumps({
            "genre": "animal_friend",
            "protagonist": "Pip, a small, kind rabbit",
            "setting": "a warm burrow beside a quiet, moonlit meadow",
            "tone": "gentle, warm, sleepy",
            "age_band": "5-10",
            "safety_constraints": ["No danger or fear", "End calm and warm"],
            "beats": {
                "once_upon_a_time": "Pip lives in a cozy burrow by a meadow.",
                "every_day": "Pip greets the flowers each evening.",
                "one_day": "One night Pip cannot fall asleep.",
                "because_of_that_1": "Pip takes a slow walk under the moon.",
                "because_of_that_2": "A kind owl keeps Pip company.",
                "until_finally": "Pip feels safe, returns home, and drifts to sleep.",
            },
        })
        return _wrap(content, messages)

    if "child safety expert" in system:
        content = json.dumps({
            "content_safety": 5, "emotional_safety": 5,
            "age_appropriateness": 5, "sleep_suitability": 5, "issues": [],
        })
        return _wrap(content, messages)

    if "children's literature expert" in system:
        content = json.dumps({
            "request_fidelity": 4, "narrative_arc": 4, "engagement": 4,
            "age_fit": 5, "bedtime_warmth": 5, "flaws": [], "revision_priority": "",
        })
        return _wrap(content, messages)

    if user.startswith("Revise this"):
        return _wrap(_OFFLINE_STORY, messages)

    # Default: storyteller draft.
    return _wrap(_OFFLINE_STORY, messages)
