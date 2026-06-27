import json

from _client import safe_chat_completion
from config import MODEL
from models import SafetyFilterResult

_SYSTEM = (
    "You are a content safety classifier for a children's bedtime story app (ages 5-10). "
    "Classify the user's story request into one of three tiers and respond with JSON only.\n\n"
    "Tiers:\n"
    "- SAFE: Normal request; can be turned into an appropriate bedtime story as-is.\n"
    "- UNSAFE_REFRAMABLE: Request has violent/scary themes but can be reframed safely. "
    "Provide a reframed_request.\n"
    "- CONCERNING: Request suggests the child may be in emotional distress (self-harm, "
    "wanting to disappear/vanish, feeling very scared or unsafe). Provide a warm "
    "supportive_message.\n\n"
    'Schema: {"tier": "SAFE"|"UNSAFE_REFRAMABLE"|"CONCERNING", '
    '"reframed_request": "<string or null>", "supportive_message": "<string or null>"}'
)


def classify_input(user_input: str) -> SafetyFilterResult:
    if not user_input.strip():
        return SafetyFilterResult(tier="SAFE", reframed_request="a sleepy animal going to bed")

    response = safe_chat_completion(
        model=MODEL,
        messages=[
            {"role": "system", "content": _SYSTEM},
            {"role": "user", "content": f'Request: "{user_input}"'},
        ],
        response_format={"type": "json_object"},
        max_tokens=150,
        temperature=0.1,
    )
    data = json.loads(response.choices[0].message.content)
    return SafetyFilterResult(**data)
