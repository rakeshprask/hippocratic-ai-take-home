import json

from _client import safe_chat_completion
from config import CONSTITUTIONAL_SAFETY_PRINCIPLES, GENRES, MODEL
from models import Beats, StorySpec

_GENRES_STR = ", ".join(GENRES)
_PRINCIPLES_STR = "\n".join(f"- {p}" for p in CONSTITUTIONAL_SAFETY_PRINCIPLES)

_SYSTEM = f"""You are a bedtime story planner for children ages 5-10.
Given a story request, produce a StorySpec as JSON only.

Choose genre from: {_GENRES_STR}

Safety principles to embed in the plan:
{_PRINCIPLES_STR}

Schema:
{{
  "genre": "<genre>",
  "protagonist": "<name and brief description>",
  "setting": "<cozy, calming place>",
  "tone": "<2-3 gentle adjectives>",
  "age_band": "5-10",
  "safety_constraints": ["<2-3 key constraints>"],
  "beats": {{
    "once_upon_a_time": "<introduce protagonist and world>",
    "every_day": "<their normal peaceful routine>",
    "one_day": "<something gentle and curious happens>",
    "because_of_that_1": "<first warm consequence>",
    "because_of_that_2": "<second consequence building toward resolution>",
    "until_finally": "<calm, happy resolution that invites sleep>"
  }}
}}"""


def build_story_spec(user_input: str, length_hint: str = "medium") -> StorySpec:
    response = safe_chat_completion(
        model=MODEL,
        messages=[
            {"role": "system", "content": _SYSTEM},
            {"role": "user", "content": f'Story request: "{user_input}"'},
        ],
        response_format={"type": "json_object"},
        max_tokens=500,
        temperature=0.7,
    )
    data = json.loads(response.choices[0].message.content)
    data["beats"] = Beats(**data["beats"])
    data["request"] = user_input
    data["age_band"] = "5-10"
    data["length_hint"] = length_hint
    return StorySpec(**data)
