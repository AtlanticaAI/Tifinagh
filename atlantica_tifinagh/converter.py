"""Deterministic 3-script Moroccan Tamazight converter (IRCAM Neo-Tifinagh, Latin, Arabic)."""

from __future__ import annotations

import re
import unicodedata

from .tables import (
    ARABIC_DIACRITICS_RE,
    ARABIC_RANGE,
    ARABIC_RE,
    ARABIC_TO_LATIN,
    LATIN_DIGRAPHS_TO_ARABIC,
    LATIN_DIGRAPHS_TO_TIFINAGH,
    LATIN_TO_ARABIC,
    LATIN_TO_TIFINAGH,
    LATIN_VARIANT_FOLD,
    PUNCTUATION,
    TIFINAGH_RANGE,
    TIFINAGH_RE,
    TIFINAGH_RUN_RE,
    TIFINAGH_TO_LATIN,
)


def is_tifinagh(text: str) -> bool:
    """Return True if text contains at least one IRCAM Neo-Tifinagh character."""
    return bool(TIFINAGH_RE.search(text))


def detect_script(text: str) -> str:
    """Detect the dominant Moroccan Tamazight script: 'tifinagh' | 'arabic' | 'latin'."""
    if TIFINAGH_RE.search(text):
        return "tifinagh"
    if ARABIC_RE.search(text):
        return "arabic"
    return "latin"


def script_ratios(text: str) -> tuple[float, float, float]:
    """Return (tifinagh, latin, arabic) character ratios over alphabetic tokens."""
    letters = [
        ch
        for ch in text
        if ch.isalpha()
        or TIFINAGH_RANGE[0] <= ord(ch) <= TIFINAGH_RANGE[1]
        or ARABIC_RANGE[0] <= ord(ch) <= ARABIC_RANGE[1]
    ]
    total = max(1, len(letters))
    tifinagh = sum(1 for ch in text if TIFINAGH_RANGE[0] <= ord(ch) <= TIFINAGH_RANGE[1])
    latin = sum(1 for ch in text if ch.isascii() and ch.isalpha())
    arabic = sum(1 for ch in text if ARABIC_RANGE[0] <= ord(ch) <= ARABIC_RANGE[1])
    return tifinagh / total, latin / total, arabic / total


def tifinagh_to_latin_strict(text: str, use_gh: bool = False) -> str | None:
    """Losslessly read Tifinagh into Latin; return None if an unmapped character appears."""
    out: list[str] = []
    for ch in unicodedata.normalize("NFC", text):
        if ch in TIFINAGH_TO_LATIN:
            mapped = TIFINAGH_TO_LATIN[ch]
            out.append("gh" if use_gh and ch == "ⵖ" else mapped)
        elif ch in PUNCTUATION:
            out.append(ch)
        else:
            return None
    return "".join(out)


def latin_to_tifinagh_strict(text: str, drop_schwa: bool = True) -> str | None:
    """Deterministically write Latin Tamazight as IRCAM Neo-Tifinagh; return None on unmapped chars."""
    normalized = unicodedata.normalize("NFC", text).translate(LATIN_VARIANT_FOLD).lower()
    out: list[str] = []
    i = 0
    while i < len(normalized):
        ch = normalized[i]
        if ch == "e" and drop_schwa:
            i += 1
            continue
        pair = normalized[i : i + 2]
        if pair in LATIN_DIGRAPHS_TO_TIFINAGH:
            out.append(LATIN_DIGRAPHS_TO_TIFINAGH[pair])
            i += 2
            continue
        if ch in LATIN_TO_TIFINAGH:
            out.append(LATIN_TO_TIFINAGH[ch])
        elif ch in PUNCTUATION:
            out.append(ch)
        else:
            return None
        i += 1
    return "".join(out)


def canonical_latin(text: str, drop_schwa: bool = True) -> str:
    """Canonical Latin normalization for deterministic writer round-trip comparisons."""
    normalized = unicodedata.normalize("NFC", text).lower()
    if drop_schwa:
        normalized = normalized.replace("e", "")
    return (
        normalized.replace("o", "u")
        .replace("č", "c")
        .replace("š", "c")
        .replace("ž", "z")
        .replace("ʕ", "ɛ")
        .replace("ğ", "ǧ")
        .replace("ṯ", "t")
        .replace("ḏ", "d")
        .replace("ɣ", "gh")
    )


def arabic_to_latin(text: str) -> str:
    """Transliterate Moroccan Arabic-script Tamazight into everyday Latin."""
    cleaned = ARABIC_DIACRITICS_RE.sub("", unicodedata.normalize("NFC", text))
    return "".join(ARABIC_TO_LATIN.get(ch, ch) for ch in cleaned)


def to_latin(text: str) -> str:
    """Convert Tifinagh, Arabic, or Latin Tamazight to everyday Moroccan Latin."""
    normalized = unicodedata.normalize("NFC", text).strip()
    if not normalized:
        return ""
    if is_tifinagh(normalized):
        strict = tifinagh_to_latin_strict(normalized, use_gh=True)
        if strict is not None:
            return strict
        return "".join(
            ("gh" if ch == "ⵖ" else TIFINAGH_TO_LATIN[ch]) if ch in TIFINAGH_TO_LATIN else ch
            for ch in normalized
        )
    if ARABIC_RE.search(normalized):
        return arabic_to_latin(normalized)
    return normalized.translate(LATIN_VARIANT_FOLD).replace("ɣ", "gh")


def to_tifinagh(text: str, drop_schwa: bool = True) -> str:
    """Convert Latin, Arabic, or mixed Tamazight text into IRCAM Neo-Tifinagh."""
    normalized = unicodedata.normalize("NFC", text).strip()
    if not normalized:
        return ""
    if is_tifinagh(normalized) and not re.search(r"[A-Za-z\u0600-\u06FF]", normalized):
        return normalized
    latin = to_latin(normalized)
    strict = latin_to_tifinagh_strict(latin, drop_schwa=drop_schwa)
    if strict is not None:
        return strict
    lower = latin.lower()
    out: list[str] = []
    i = 0
    while i < len(lower):
        ch = lower[i]
        if ch == "e" and drop_schwa:
            i += 1
            continue
        pair = lower[i : i + 2]
        if pair in LATIN_DIGRAPHS_TO_TIFINAGH:
            out.append(LATIN_DIGRAPHS_TO_TIFINAGH[pair])
            i += 2
            continue
        out.append(LATIN_TO_TIFINAGH.get(ch, ch))
        i += 1
    return "".join(out)


def _latin_word_to_arabic(word: str) -> str:
    w = unicodedata.normalize("NFC", word).lower()
    if not w:
        return ""
    out: list[str] = []
    i = 0
    while i < len(w):
        pair = w[i : i + 2]
        if pair in LATIN_DIGRAPHS_TO_ARABIC:
            out.append(LATIN_DIGRAPHS_TO_ARABIC[pair])
            i += 2
            continue
        ch = w[i]
        # Word-initial vowels take an initial alif carrier in Moroccan Arabic orthography.
        if i == 0 and ch == "i":
            out.append("إي" if len(w) > 1 else "إ")
            i += 1
            continue
        if i == 0 and ch in ("u", "o"):
            out.append("أو" if len(w) > 1 else "أ")
            i += 1
            continue
        if i == 0 and ch == "a":
            out.append("أ" if len(w) > 1 and w[1] != "a" else "آ")
            i += 1
            continue
        mapped = LATIN_TO_ARABIC.get(ch, ch)
        # Arabic script represents gemination via shadda (usually unwritten), not doubled consonant letters.
        if mapped and out and out[-1] == mapped and mapped not in ("ا", "و", "ي") and "\u0600" <= mapped <= "\u06FF":
            i += 1
            continue
        out.append(mapped)
        i += 1
    return "".join(out)


def to_arabic(text: str) -> str:
    """Convert Latin, Tifinagh, or Arabic Tamazight into Moroccan Arabic script."""
    normalized = unicodedata.normalize("NFC", text).strip()
    if not normalized:
        return ""
    if ARABIC_RE.search(normalized) and not is_tifinagh(normalized) and not re.search(r"[A-Za-z]", normalized):
        return normalized
    latin = to_latin(normalized)
    parts = re.split(r"(\s+)", latin)
    return "".join(
        part if (not part or part.isspace()) else _latin_word_to_arabic(part)
        for part in parts
    )


def convert(text: str, script: str = "tifinagh", *, drop_schwa: bool = True) -> str:
    """Convert Tamazight text into the requested script ('tifinagh' | 'latin' | 'arabic')."""
    target = (script or "tifinagh").strip().lower()
    if target == "tifinagh":
        return to_tifinagh(text, drop_schwa=drop_schwa)
    if target == "latin":
        return to_latin(text)
    if target == "arabic":
        return to_arabic(text)
    raise ValueError(f"Unsupported Tamazight script: {script!r} (expected tifinagh|latin|arabic)")


def all_scripts(text: str, *, drop_schwa: bool = True) -> dict[str, str]:
    """Return all three Moroccan Tamazight scripts for a given input string."""
    return {
        "latin": to_latin(text),
        "tifinagh": to_tifinagh(text, drop_schwa=drop_schwa),
        "arabic": to_arabic(text),
    }


def annotate_tifinagh(text: str) -> str:
    """Annotate inline Tifinagh spans with Latin readings, useful for LLM preprocessing."""
    def _replace(match: re.Match[str]) -> str:
        run = match.group(0)
        latin = tifinagh_to_latin_strict(run, use_gh=True)
        return f"{run} [{latin}]" if latin else run

    return TIFINAGH_RUN_RE.sub(_replace, text)
