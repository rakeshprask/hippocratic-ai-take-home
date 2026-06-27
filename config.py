MODEL = "gpt-3.5-turbo"
SAFETY_THRESHOLD = 3.5
QUALITY_THRESHOLD = 3.5
AVG_SENTENCE_MAX = 14.0
MAX_REVISIONS = 2

GENRES = [
    "animal_friend",
    "fairy_tale",
    "adventure_lite",
    "slice_of_life",
    "magical_whimsy",
    "educational_moral",
]

# Each category changes how the prose is shaped, rather than acting as a label only.
GENRE_GUIDANCE = {
    "animal_friend": "Center friendship, cooperation, and a small emotional problem.",
    "fairy_tale": "Use gentle wonder, a repeated motif, and a clear wish-and-resolution arc.",
    "adventure_lite": "Give the hero a safe goal, two mild obstacles, and a cozy homecoming.",
    "slice_of_life": "Find magic in an everyday routine and resolve a familiar feeling.",
    "magical_whimsy": "Build around one playful magical rule and a satisfying discovery.",
    "educational_moral": "Teach one idea through action; never end with a lecture.",
}

CONSTITUTIONAL_SAFETY_PRINCIPLES = [
    "Avoid violence, weapons, and physical harm.",
    "Avoid frightening or threatening imagery.",
    "Keep conflict gentle and quickly resolved.",
    "Protect the child's sense of emotional safety.",
    "Use age-appropriate language and themes.",
    "Never glamorize dangerous behavior.",
    "End without cliffhangers or unresolved threats.",
    "Guide the story toward warmth, calm, and rest.",
]

BANNED_TERMS = ["kill", "blood", "weapon", "suicide", "corpse"]
CALM_ENDING_CUES = [
    "sleep",
    "dream",
    "moon",
    "stars",
    "quiet",
    "cozy",
    "home",
    "warm",
    "blanket",
]
