"""Parse free-text questions like "Bali in March" against the bundled places.

Pure logic, no I/O: `parse_query(text, places)` returns a Query or None.
"""
import re
import unicodedata
from dataclasses import dataclass

MONTHS = {
    "january": 1, "jan": 1, "february": 2, "feb": 2, "march": 3, "mar": 3,
    "april": 4, "apr": 4, "may": 5, "june": 6, "jun": 6, "july": 7, "jul": 7,
    "august": 8, "aug": 8, "september": 9, "sep": 9, "sept": 9,
    "october": 10, "oct": 10, "november": 11, "nov": 11, "december": 12, "dec": 12,
}
MONTH_NAMES = ["January", "February", "March", "April", "May", "June", "July",
               "August", "September", "October", "November", "December"]

# Extra names people actually type, mapped to dataset slugs.
ALIASES = {
    "new york": "new-york-city",
    "nyc": "new-york-city",
    "la": "los-angeles",
    "denpasar": "bali",
    "ho chi minh": "ho-chi-minh-city",
    "saigon": "ho-chi-minh-city",
}


@dataclass
class Query:
    place: dict
    month: int | None = None        # 1-12, or None for "best time" questions
    kind: str = "month"              # "month" | "best"


def normalize(text):
    text = unicodedata.normalize("NFD", text or "")
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def _place_phrases(places):
    """(normalized phrase, place) pairs, longest first so 'new york city'
    wins over 'new york' and 'bora bora' over a shorter partial name."""
    by_slug = {p["slug"]: p for p in places}
    phrases = []
    for place in places:
        phrases.append((normalize(place["name"]), place))
        phrases.append((normalize(place["slug"]), place))
    for alias, slug in ALIASES.items():
        if slug in by_slug:
            phrases.append((alias, by_slug[slug]))
    phrases.sort(key=lambda pair: len(pair[0]), reverse=True)
    return phrases


def find_place(text, places):
    """Longest place name appearing as whole words in the normalized text."""
    padded = f" {normalize(text)} "
    for phrase, place in _place_phrases(places):
        if phrase and f" {phrase} " in padded:
            return place
    return None


def find_month(text):
    for word in normalize(text).split():
        if word in MONTHS:
            return MONTHS[word]
    return None


def parse_query(text, places):
    """Return a Query, or None if no known place is mentioned.

    Handles: "Bali in March", "March in Bali", "Bali March weather",
    "/weather Bali March", "best time to visit Bali", "/best Bali",
    and a bare place name (answered with its best months).
    """
    if not text:
        return None
    place = find_place(text, places)
    if place is None:
        return None
    month = find_month(text)
    lowered = normalize(text)
    wants_best = any(phrase in lowered for phrase in
                     ("best time", "best month", "when to", "when should", "best"))
    if month is not None and not wants_best:
        return Query(place=place, month=month, kind="month")
    if wants_best or month is None:
        return Query(place=place, month=month, kind="best")
    return Query(place=place, month=month, kind="month")


def suggestions(text, places, limit=3):
    """Near-miss place names for an unknown query (shared word prefixes)."""
    words = [w for w in normalize(text).split() if len(w) >= 3 and w not in MONTHS]
    scored = []
    for place in places:
        name = normalize(place["name"])
        score = sum(1 for w in words
                    if any(part.startswith(w[:4]) for part in name.split()))
        if score:
            scored.append((score, place["name"]))
    scored.sort(reverse=True)
    return [name for _, name in scored[:limit]]
