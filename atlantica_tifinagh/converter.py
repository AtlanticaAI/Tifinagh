"""Deterministic 3-script Moroccan Tamazight converter (IRCAM Neo-Tifinagh, Latin, Arabic)."""

from __future__ import annotations

import re
import unicodedata

from .tables import (
    ARABIC_RANGE,
    ARABIC_RE,
    ARABIC_SUPPLEMENT_RANGE,
    ARABIC_TO_LATIN,
    ARABIZI_TO_ARABIC,
    LATIN_DIGRAPHS_TO_ARABIC,
    LATIN_DIGRAPHS_TO_TIFINAGH,
    LATIN_LETTER_RE,
    LATIN_TO_ARABIC,
    LATIN_TO_TIFINAGH,
    LATIN_VARIANT_FOLD,
    LATIN_VARIANT_FOLD_MAP,
    PUNCTUATION,
    TIFINAGH_RANGE,
    TIFINAGH_RE,
    TIFINAGH_RUN_RE,
    TIFINAGH_TO_LATIN,
    WHITESPACE,
)

_EDGE_PUNCTUATION: frozenset[str] = frozenset(ch for ch in PUNCTUATION if not ("0" <= ch <= "9"))
_SH_NOT_H_RE = re.compile(r"[šŠ](?![hH])")
_WHITESPACE_SPLIT_RE = re.compile(rf"([{WHITESPACE}]+)")
_HYPHEN_SPLIT_RE = re.compile(r"(-+)")

# Single-pass C-level translation tables and compiled matchers.
_TIFINAGH_TO_LATIN_TRANS = str.maketrans(TIFINAGH_TO_LATIN)
_TIFINAGH_TO_LATIN_GH_TRANS = str.maketrans(
    {k: ("gh" if k == "ⵖ" else v) for k, v in TIFINAGH_TO_LATIN.items()}
)
_NON_STRICT_TIFINAGH_RE = re.compile(
    rf"[^{re.escape(''.join(TIFINAGH_TO_LATIN) + ''.join(PUNCTUATION))}]"
)
_ARABIC_TO_LATIN_TRANS = str.maketrans(
    {
        **ARABIC_TO_LATIN,
        **{chr(cp): "" for cp in range(0x064B, 0x0660)},
        "\u0670": "",
        "\u0640": "",
    }
)
_TO_LATIN_ALL_TRANS = str.maketrans(
    {
        **{k: ("gh" if k == "ⵖ" else v) for k, v in TIFINAGH_TO_LATIN.items()},
        **ARABIC_TO_LATIN,
        **{chr(cp): "" for cp in range(0x064B, 0x0660)},
        "\u0670": "",
        "\u0640": "",
        **LATIN_VARIANT_FOLD_MAP,
        "ɣ": "gh",
        "Ɣ": "gh",
        "ġ": "gh",
        "Ġ": "gh",
    }
)
_CANONICAL_BASE_MAP: dict[str, str] = {
    "o": "u",
    "č": "c",
    "š": "c",
    "ž": "j",
    "ʕ": "ɛ",
    "ğ": "ǧ",
    "ṯ": "t",
    "ḏ": "d",
    "ɣ": "gh",
    "ġ": "gh",
    "ḫ": "x",
    "ε": "ɛ",
    "‐": "-",
    "‑": "-",
    "ꞌ": "'",
    "’": "'",
}
_CANONICAL_KEEP_SCHWA_TRANS = str.maketrans(_CANONICAL_BASE_MAP)
_CANONICAL_DROP_SCHWA_TRANS = str.maketrans({**_CANONICAL_BASE_MAP, "e": ""})

_LATIN_TO_TIFINAGH_KEEP_TRANS = str.maketrans(LATIN_TO_TIFINAGH)
_LATIN_TO_TIFINAGH_DROP_TRANS = str.maketrans({**LATIN_TO_TIFINAGH, "e": ""})
_NON_STRICT_LATIN_RE = re.compile(
    rf"[^{re.escape(''.join(LATIN_TO_TIFINAGH) + ''.join(PUNCTUATION))}]"
)


def _nfc(text: str) -> str:
    return text if text.isascii() else unicodedata.normalize("NFC", text)


def _latin_lower_to_tifinagh(lower: str, *, drop_schwa: bool = True) -> str:
    # gh, kh, ch all end in 'h' and start with distinct non-'h' letters, so they never overlap.
    if "h" in lower:
        lower = lower.replace("gh", "ⵖ").replace("kh", "ⵅ").replace("ch", "ⵛ")
    return lower.translate(_LATIN_TO_TIFINAGH_DROP_TRANS if drop_schwa else _LATIN_TO_TIFINAGH_KEEP_TRANS)


def _fold_variants(text: str) -> str:
    """Fold spelling variants. ``š`` becomes ``c``, except before ``h``: ``ch`` would read as one sound."""
    if "š" in text or "Š" in text:
        text = _SH_NOT_H_RE.sub("c", text)
    return text.translate(LATIN_VARIANT_FOLD)


def _is_arabic_char(ch: str) -> bool:
    code = ord(ch)
    return (
        ARABIC_RANGE[0] <= code <= ARABIC_RANGE[1]
        or ARABIC_SUPPLEMENT_RANGE[0] <= code <= ARABIC_SUPPLEMENT_RANGE[1]
    )


def _is_latin_letter(ch: str) -> bool:
    """Return True if ch is a BMP Latin letter (matching JS isLatinLetter across all 65,536 BMP code points)."""
    return len(ch) == 1 and bool(LATIN_LETTER_RE.match(ch))


def _has_latin_letter(text: str) -> bool:
    return bool(LATIN_LETTER_RE.search(text))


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
    normalized = _nfc(text)
    total = 0
    tifinagh = 0
    latin = 0
    arabic = 0
    tif_lo, tif_hi = TIFINAGH_RANGE
    ar_lo, ar_hi = ARABIC_RANGE
    ars_lo, ars_hi = ARABIC_SUPPLEMENT_RANGE
    match_latin = LATIN_LETTER_RE.match
    for ch in normalized:
        code = ord(ch)
        if code < 128:
            if (65 <= code <= 90) or (97 <= code <= 122):
                total += 1
                latin += 1
            continue
        is_tif = tif_lo <= code <= tif_hi
        is_arab = (ar_lo <= code <= ar_hi) or (ars_lo <= code <= ars_hi)
        is_lat = bool(match_latin(ch))
        if is_tif or is_arab or is_lat or ch.isalpha():
            total += 1
        if is_tif:
            tifinagh += 1
        if is_lat:
            latin += 1
        if is_arab:
            arabic += 1
    denom = max(1, total)
    return tifinagh / denom, latin / denom, arabic / denom


def tifinagh_to_latin_strict(text: str, use_gh: bool = False) -> str | None:
    """Losslessly read Tifinagh into Latin; return None if an unmapped character appears."""
    normalized = _nfc(text)
    if _NON_STRICT_TIFINAGH_RE.search(normalized):
        return None
    return normalized.translate(_TIFINAGH_TO_LATIN_GH_TRANS if use_gh else _TIFINAGH_TO_LATIN_TRANS)


def latin_to_tifinagh_strict(text: str, drop_schwa: bool = True) -> str | None:
    """Deterministically write Latin Tamazight as IRCAM Neo-Tifinagh; return None on unmapped chars."""
    normalized = _fold_variants(_nfc(text)).lower()
    if _NON_STRICT_LATIN_RE.search(normalized):
        return None
    return _latin_lower_to_tifinagh(normalized, drop_schwa=drop_schwa)


def canonical_latin(text: str, drop_schwa: bool = True) -> str:
    """Canonical Latin normalization for deterministic writer round-trip comparisons."""
    normalized = _nfc(text).lower()
    return normalized.translate(_CANONICAL_DROP_SCHWA_TRANS if drop_schwa else _CANONICAL_KEEP_SCHWA_TRANS)


def arabic_to_latin(text: str) -> str:
    """Transliterate Moroccan Arabic-script Tamazight into everyday Latin."""
    return _nfc(text).translate(_ARABIC_TO_LATIN_TRANS)


def _to_latin_normalized(normalized: str) -> str:
    if not normalized.isascii():
        normalized = normalized.translate(_TO_LATIN_ALL_TRANS)
        if "š" in normalized or "Š" in normalized:
            normalized = _SH_NOT_H_RE.sub("c", normalized)
    return normalized


def to_latin(text: str) -> str:
    """Convert Tifinagh, Arabic, or Latin Tamazight to everyday Moroccan Latin."""
    normalized = _nfc(text).strip(WHITESPACE)
    if not normalized:
        return ""
    return _to_latin_normalized(normalized)


def to_tifinagh(text: str, drop_schwa: bool = True) -> str:
    """Convert Latin, Arabic, or mixed Tamazight text into IRCAM Neo-Tifinagh."""
    normalized = _nfc(text).strip(WHITESPACE)
    if not normalized:
        return ""
    if not normalized.isascii():
        if TIFINAGH_RE.search(normalized) and not ARABIC_RE.search(normalized) and not LATIN_LETTER_RE.search(normalized):
            return normalized
    latin = _to_latin_normalized(normalized)
    return _latin_lower_to_tifinagh(latin.lower(), drop_schwa=drop_schwa)


def _latin_segment_to_arabic(segment: str, *, arabizi: bool = False) -> str:
    w = segment.lower()
    out: list[str] = []
    i = 0
    n = len(w)
    while i < n:
        # Word-initial vowels take an initial alif carrier in Moroccan Arabic orthography.
        if i == 0:
            ch0 = w[0]
            if ch0 == "i":
                out.append("إ")
                if n > 1:
                    out.append("ي")
                i = 1
                continue
            if ch0 in ("u", "o"):
                out.append("أ")
                if n > 1:
                    out.append("و")
                i = 1
                continue
            if ch0 == "a":
                if n > 1 and w[1] == "a":
                    out.append("آ")
                    i = 2
                else:
                    out.append("أ")
                    i = 1
                continue
        pair = w[i : i + 2]
        if pair in LATIN_DIGRAPHS_TO_ARABIC:
            mapped = LATIN_DIGRAPHS_TO_ARABIC[pair]
            i += 2
        else:
            ch = w[i]
            if arabizi and ch in ARABIZI_TO_ARABIC:
                mapped = ARABIZI_TO_ARABIC[ch]
            else:
                mapped = LATIN_TO_ARABIC.get(ch, ch)
            i += 1
        # Arabic script represents gemination via shadda (usually unwritten), not doubled consonant letters.
        for mch in mapped:
            if out and out[-1] == mch and mch not in ("ا", "و", "ي") and _is_arabic_char(mch):
                continue
            out.append(mch)
    return "".join(out)


def _latin_word_to_arabic(word: str, *, arabizi: bool = False) -> str:
    if not word:
        return ""
    prefix, core, suffix = _split_edge_punctuation(word)
    if not core:
        return word
    if "-" in core:
        converted = "".join(
            part if part.startswith("-") else _latin_segment_to_arabic(part, arabizi=arabizi)
            for part in _HYPHEN_SPLIT_RE.split(core)
            if part
        )
    else:
        converted = _latin_segment_to_arabic(core, arabizi=arabizi)
    return prefix + converted + suffix


def to_arabic(text: str, *, arabizi: bool = False) -> str:
    """Convert Latin, Tifinagh, or Arabic Tamazight into Moroccan Arabic script."""
    normalized = _nfc(text).strip(WHITESPACE)
    if not normalized:
        return ""
    if not normalized.isascii():
        if ARABIC_RE.search(normalized) and not TIFINAGH_RE.search(normalized) and not LATIN_LETTER_RE.search(normalized):
            return normalized
    latin = _to_latin_normalized(normalized)
    parts = _WHITESPACE_SPLIT_RE.split(latin)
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
