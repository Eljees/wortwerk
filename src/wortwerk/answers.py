"""Tolerant answer checking for German vocabulary practice."""

from __future__ import annotations

import re
import unicodedata

_TRANSLITERATION = {
    "ä": "ae",
    "ö": "oe",
    "ü": "ue",
    "ß": "ss",
}

_ARTICLES = {"der", "die", "das"}


def normalize(text: str) -> str:
    """Normalize an answer for comparison.

    Lower-cases, trims and collapses whitespace, strips surrounding
    punctuation, removes accents from Latin letters, and transliterates
    German umlauts and ß (ä→ae, ö→oe, ü→ue, ß→ss) so that, for example,
    ``" Straße "``, ``"strasse"`` and ``"STRASSE"`` all compare equal.
    """

    value = text.strip().lower()
    for source, replacement in _TRANSLITERATION.items():
        value = value.replace(source, replacement)
    # Drop remaining diacritics (é -> e, etc.) without touching the
    # transliterations produced above.
    value = unicodedata.normalize("NFKD", value)
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    value = re.sub(r"[^a-z0-9 ]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def check_article(answer: str, expected_article: str) -> bool:
    """Return True if *answer* is the expected definite article."""

    return normalize(answer) == normalize(expected_article) and normalize(answer) in _ARTICLES


def meaning_alternatives(meaning: str) -> list[str]:
    """Split a stored meaning into acceptable alternatives.

    Meanings may list alternatives separated by ``/`` or ``;`` and may
    carry a parenthetical clarification, which is optional in an answer.
    """

    alternatives: list[str] = []
    for part in re.split(r"[/;]", meaning):
        cleaned = part.strip()
        if not cleaned:
            continue
        alternatives.append(cleaned)
        without_parens = re.sub(r"\([^)]*\)", "", cleaned).strip()
        if without_parens and without_parens != cleaned:
            alternatives.append(without_parens)
    return alternatives


def check_translation(answer: str, meaning: str) -> bool:
    """Return True if *answer* matches any accepted meaning."""

    normalized = normalize(answer)
    if not normalized:
        return False
    # Learners sometimes include the article in a noun answer; ignore a
    # leading article so "das Haus" style answers are not penalised when
    # the expected answer is a bare word.
    words = normalized.split()
    if len(words) > 1 and words[0] in _ARTICLES:
        normalized = " ".join(words[1:])
    return any(normalized == normalize(alt) for alt in meaning_alternatives(meaning))


def check_word(answer: str, expected_word: str) -> bool:
    """Return True if *answer* matches a German word, article optional."""

    normalized = normalize(answer)
    words = normalized.split()
    if len(words) > 1 and words[0] in _ARTICLES:
        normalized = " ".join(words[1:])
    return bool(normalized) and normalized == normalize(expected_word)
