"""Deterministic 3-script Moroccan Tamazight converter (IRCAM Neo-Tifinagh, Latin, Arabic)."""

from __future__ import annotations

import re
import unicodedata

from .tables import (
    ARABIC_DIACRITICS_RE,
    ARABIC_RANGE,
    ARABIC_RE,
    ARABIC_TO_LATIN,
    ARABIZI_TO_ARABIC,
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
    WHITESPACE,
)

_EDGE_PUNCTUATION: frozenset[str] = frozenset(ch for ch in PUNCTUATION if not ("0" <= ch <= "9"))


def _fold_variants(text: str) -> str:
    """Fold spelling variants. ``š`` becomes ``c``, except before ``h``: ``ch`` would read as one sound."""
    return re.sub("[šŠ](?![hH])", "c", text).translate(LATIN_VARIANT_FOLD)


def _is_latin_letter(ch: str) -> bool:
    """Return True if ch is an ASCII or extended Latin letter used in Tamazight orthography."""
    if not ch.isalpha():
        return False
    if ch.isascii():
        return True
    return "LATIN" in unicodedata.name(ch, "") or ch in ("ʷ", "ε", "Ε", "ª", "º")


def _has_latin_letter(text: str) -> bool:
    return any(_is_latin_letter(ch) for ch in text)


def _split_edge_punctuation(word: str) -> tuple[str, str, str]:
    start = 0
    end = len(word)
    while start < end and word[start] in _EDGE_PUNCTUATION:
        start += 1
    while end > start and word[end - 1] in _EDGE_PUNCTUATION:
        end -= 1
    return word[:start], word[start:end], word[end:]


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
    normalized = unicodedata.normalize("NFC", text)
    letters = [
        ch
        for ch in normalized
        if ch.isalpha()
        or TIFINAGH_RANGE[0] <= ord(ch) <= TIFINAGH_RANGE[1]
        or ARABIC_RANGE[0] <= ord(ch) <= ARABIC_RANGE[1]
    ]
    total = max(1, len(letters))
    tifinagh = sum(1 for ch in normalized if TIFINAGH_RANGE[0] <= ord(ch) <= TIFINAGH_RANGE[1])
    latin = sum(1 for ch in normalized if _is_latin_letter(ch))
    arabic = sum(1 for ch in normalized if ARABIC_RANGE[0] <= ord(ch) <= ARABIC_RANGE[1])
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
    normalized = _fold_variants(unicodedata.normalize("NFC", text)).lower()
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
    normalized = _fold_variants(unicodedata.normalize("NFC", text)).lower()
    if drop_schwa:
        normalized = normalized.replace("e", "")
    return (
        normalized.replace("o", "u")
        .replace("č", "c")
        .replace("š", "c")
        .replace("ž", "j")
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
    normalized = unicodedata.normalize("NFC", text).strip(WHITESPACE)
    if not normalized:
        return ""
    if is_tifinagh(normalized):
        strict = tifinagh_to_latin_strict(normalized, use_gh=True)
        if strict is not None:
            return strict
        normalized = "".join(
            ("gh" if ch == "ⵖ" else TIFINAGH_TO_LATIN[ch]) if ch in TIFINAGH_TO_LATIN else ch
            for ch in normalized
        )
    if ARABIC_RE.search(normalized):
        normalized = arabic_to_latin(normalized)
    return _fold_variants(normalized).replace("ɣ", "gh")


def to_tifinagh(text: str, drop_schwa: bool = True) -> str:
    """Convert Latin, Arabic, or mixed Tamazight text into IRCAM Neo-Tifinagh."""
    normalized = unicodedata.normalize("NFC", text).strip(WHITESPACE)
    if not normalized:
        return ""
    if is_tifinagh(normalized) and not ARABIC_RE.search(normalized) and not _has_latin_letter(normalized):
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


def _latin_word_to_arabic(word: str, *, arabizi: bool = False) -> str:
    normalized = unicodedata.normalize("NFC", word)
    if not normalized:
        return ""
    prefix, core, suffix = _split_edge_punctuation(normalized)
    if not core:
        return normalized
    w = core.lower()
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
            if len(w) > 1 and w[1] == "a":
                out.append("آ")
                i += 2
            else:
                out.append("أ")
                i += 1
            continue
        if arabizi and ch in ARABIZI_TO_ARABIC:
            mapped = ARABIZI_TO_ARABIC[ch]
        else:
            mapped = LATIN_TO_ARABIC.get(ch, ch)
        # Arabic script represents gemination via shadda (usually unwritten), not doubled consonant letters.
        if mapped and out and out[-1] == mapped and mapped not in ("ا", "و", "ي") and "\u0600" <= mapped <= "\u06FF":
            i += 1
            continue
        out.append(mapped)
        i += 1
    return prefix + "".join(out) + suffix


def to_arabic(text: str, *, arabizi: bool = False) -> str:
    """Convert Latin, Tifinagh, or Arabic Tamazight into Moroccan Arabic script."""
    normalized = unicodedata.normalize("NFC", text).strip(WHITESPACE)
    if not normalized:
        return ""
    if ARABIC_RE.search(normalized) and not is_tifinagh(normalized) and not _has_latin_letter(normalized):
        return normalized
    latin = to_latin(normalized)
    parts = re.split(rf"([{WHITESPACE}]+)", latin)
    return "".join(
        part if not part.strip(WHITESPACE) else _latin_word_to_arabic(part, arabizi=arabizi)
        for part in parts
    )


def convert(text: str, script: str = "tifinagh", *, drop_schwa: bool = True, arabizi: bool = False) -> str:
    """Convert Tamazight text into the requested script ('tifinagh' | 'latin' | 'arabic')."""
    target = (script or "tifinagh").strip().lower()
    if target == "tifinagh":
        return to_tifinagh(text, drop_schwa=drop_schwa)
    if target == "latin":
        return to_latin(text)
    if target == "arabic":
        return to_arabic(text, arabizi=arabizi)
    raise ValueError(f"Unsupported Tamazight script: {script!r} (expected tifinagh|latin|arabic)")


def all_scripts(text: str, *, drop_schwa: bool = True, arabizi: bool = False) -> dict[str, str]:
    """Return all three Moroccan Tamazight scripts for a given input string."""
    return {
        "latin": to_latin(text),
        "tifinagh": to_tifinagh(text, drop_schwa=drop_schwa),
        "arabic": to_arabic(text, arabizi=arabizi),
    }


def annotate_tifinagh(text: str) -> str:
    """Annotate inline Tifinagh spans with Latin readings, useful for LLM preprocessing."""
    def _replace(match: re.Match[str]) -> str:
        run = match.group(0)
        latin = tifinagh_to_latin_strict(run, use_gh=True)
        return f"{run} [{latin}]" if latin else run

    return TIFINAGH_RUN_RE.sub(_replace, text)
