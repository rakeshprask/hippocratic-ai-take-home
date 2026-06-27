from _client import safe_chat_completion
from config import CONSTITUTIONAL_SAFETY_PRINCIPLES, GENRE_GUIDANCE, MODEL
from models import StorySpec

_PRINCIPLES_STR = "\n".join(f"- {p}" for p in CONSTITUTIONAL_SAFETY_PRINCIPLES)

_WORD_TARGET = {"short": "around 200", "medium": "around 350", "long": "around 500"}
_MAX_TOKENS = {"short": 350, "medium": 600, "long": 800}


def generate_story(spec: StorySpec) -> str:
    beats = spec.beats
    word_target = _WORD_TARGET.get(spec.length_hint, "around 350")
    category_strategy = GENRE_GUIDANCE.get(spec.genre, "Follow a clear beginning, middle, and end.")
    prompt = f"""Write a bedtime story for children ages {spec.age_band} using the plan below.

Genre: {spec.genre}
Category strategy: {category_strategy}
Protagonist: {spec.protagonist}
Setting: {spec.setting}
Tone: {spec.tone}
Safety constraints: {", ".join(spec.safety_constraints)}

Story beats (follow in order):
1. Once upon a time: {beats.once_upon_a_time}
2. Every day: {beats.every_day}
3. One day: {beats.one_day}
4. Because of that: {beats.because_of_that_1}
5. Because of that: {beats.because_of_that_2}
6. Until finally: {beats.until_finally}

Rules:
{_PRINCIPLES_STR}

Write {word_target} words. Use simple, warm language. Do not use em-dashes. \
End with a gentle, sleepy closing sentence that helps children drift off. \
Output the story text only, no title or headers."""

    response = safe_chat_completion(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=_MAX_TOKENS.get(spec.length_hint, 600),
        temperature=0.8,
    )
    return response.choices[0].message.content.strip()
