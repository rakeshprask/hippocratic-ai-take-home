import re
import textstat

from config import AVG_SENTENCE_MAX, BANNED_TERMS, CALM_ENDING_CUES
from models import ReadabilityMetrics


def compute_metrics(story: str) -> ReadabilityMetrics:
    word_count = len(story.split())
    fk_grade = textstat.flesch_kincaid_grade(story)
    avg_sentence_length = textstat.avg_sentence_length(story)

    lower = story.lower()
    # Front-anchored stem match so inflections are caught ("kill" -> killing,
    # killed, kills; "weapon" -> weapons) while "skill" still never matches "kill".
    banned_found = [t for t in BANNED_TERMS if re.search(r"\b" + re.escape(t), lower)]

    tail_words = " ".join(story.split()[-60:]).lower()
    has_lullaby_tail = any(cue in tail_words for cue in CALM_ENDING_CUES)

    # Reading grade is computed and reported for transparency, but NOT gated on:
    # Flesch-Kincaid is noisy under ~150 words and the quality judge's age-fit
    # axis is a better age check. The hard gate keeps the things it is reliable
    # at: no banned words (safety), stable sentence length, and a calm ending.
    passed = (
        not banned_found
        and avg_sentence_length <= AVG_SENTENCE_MAX
        and has_lullaby_tail
    )

    return ReadabilityMetrics(
        word_count=word_count,
        flesch_kincaid_grade=fk_grade,
        avg_sentence_length=avg_sentence_length,
        has_lullaby_tail=has_lullaby_tail,
        banned_terms_found=banned_found,
        passed=passed,
    )


def format_for_judge(metrics: ReadabilityMetrics) -> str:
    banned = ", ".join(metrics.banned_terms_found) or "none"
    return (
        "Readability metrics:\n"
        f" - Word count: {metrics.word_count}\n"
        f" - Flesch-Kincaid Grade: {metrics.flesch_kincaid_grade:.1f}\n"
        f" - Avg sentence length: {metrics.avg_sentence_length:.1f} words\n"
        f" - Lullaby tail: {metrics.has_lullaby_tail}\n"
        f" - Banned terms: {banned}"
    )
