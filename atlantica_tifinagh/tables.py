"""Canonical Moroccan Tamazight script mapping tables (IRCAM Neo-Tifinagh, Latin, Arabic)."""

from __future__ import annotations

import re

TIFINAGH_RANGE = (0x2D30, 0x2D7F)
ARABIC_RANGE = (0x0600, 0x06FF)
ARABIC_SUPPLEMENT_RANGE = (0x0750, 0x077F)

TIFINAGH_RE = re.compile(r"[\u2D30-\u2D7F]")
ARABIC_RE = re.compile(r"[\u0600-\u06FF\u0750-\u077F]")
LATIN_RE = re.compile(r"[A-Za-z]")
# Frozen BMP Latin letter class (Unicode Script=Latin letters + Greek ε/Ε) shared identically with JS.
LATIN_LETTER_RE = re.compile(
    r"[\u0041-\u005A\u0061-\u007A\u00AA\u00BA\u00C0-\u00D6\u00D8-\u00F6\u00F8-\u02B8"
    r"\u02E0-\u02E4\u0395\u03B5\u1D00-\u1D25\u1D2C-\u1D5C\u1D62-\u1D65\u1D6B-\u1D77"
    r"\u1D79-\u1DBE\u1E00-\u1EFF\u2071\u207F\u2090-\u209C\u212A-\u212B\u2132\u214E"
    r"\u2183-\u2184\u2C60-\u2C7F\uA722-\uA787\uA78B-\uA7DC\uA7F1-\uA7FF\uAB30-\uAB5A"
    r"\uAB5C-\uAB64\uAB66-\uAB69\uFB00-\uFB06\uFF21-\uFF3A\uFF41-\uFF5A]"
)
# The characters JavaScript treats as whitespace, so both runtimes trim and split alike.
WHITESPACE = "\t\n\v\f\r \u00A0\u1680" + "".join(map(chr, range(0x2000, 0x200B))) + "\u2028\u2029\u202F\u205F\u3000\uFEFF"
ARABIC_DIACRITICS_RE = re.compile(r"[\u064B-\u065F\u0670\u0640]")

# Canonical IRCAM Neo-Tifinagh <-> Latin inventory.
LATIN_TO_TIFINAGH: dict[str, str] = {
    "a": "ⴰ", "b": "ⴱ", "c": "ⵛ", "d": "ⴷ", "ḍ": "ⴹ", "e": "ⴻ",
    "f": "ⴼ", "g": "ⴳ", "ǧ": "ⴶ", "ğ": "ⴶ", "h": "ⵀ", "ḥ": "ⵃ",
    "i": "ⵉ", "j": "ⵊ", "k": "ⴽ", "l": "ⵍ", "m": "ⵎ", "n": "ⵏ",
    "o": "ⵓ", "p": "ⵒ", "q": "ⵇ", "r": "ⵔ", "ṛ": "ⵕ", "s": "ⵙ",
    "ṣ": "ⵚ", "t": "ⵜ", "ṭ": "ⵟ", "u": "ⵓ", "v": "ⵠ", "w": "ⵡ",
    "x": "ⵅ", "y": "ⵢ", "z": "ⵣ", "ẓ": "ⵥ", "ɛ": "ⵄ", "ʕ": "ⵄ",
    "ɣ": "ⵖ", "ʷ": "ⵯ", "ṯ": "ⵜ", "ḏ": "ⴷ", "č": "ⵛ", "š": "ⵛ",
    "ž": "ⵊ",
}

TIFINAGH_TO_LATIN: dict[str, str] = {
    "ⴰ": "a", "ⴱ": "b", "ⵛ": "c", "ⴷ": "d", "ⴹ": "ḍ", "ⴻ": "e",
    "ⴼ": "f", "ⴳ": "g", "ⴶ": "ǧ", "ⵀ": "h", "ⵃ": "ḥ", "ⵉ": "i",
    "ⵊ": "j", "ⴽ": "k", "ⵍ": "l", "ⵎ": "m", "ⵏ": "n", "ⵓ": "u",
    "ⵒ": "p", "ⵇ": "q", "ⵔ": "r", "ⵕ": "ṛ", "ⵙ": "s", "ⵚ": "ṣ",
    "ⵜ": "t", "ⵟ": "ṭ", "ⵡ": "w", "ⵅ": "x", "ⵢ": "y", "ⵣ": "z",
    "ⵥ": "ẓ", "ⵄ": "ɛ", "ⵖ": "ɣ", "ⵯ": "ʷ", "ⵠ": "v",
    # Tarifit letter outside the IRCAM set: read, but never written
    "ⵞ": "č",
}

_IRCAM_TIFINAGH_CLASS = re.escape("".join(TIFINAGH_TO_LATIN.keys()))
TIFINAGH_RUN_RE = re.compile(rf"[{_IRCAM_TIFINAGH_CLASS}]+(?:[ \t\u00A0]+[{_IRCAM_TIFINAGH_CLASS}]+)*")

# Longest Latin digraphs matched before single letters when writing Tifinagh.
LATIN_DIGRAPHS_TO_TIFINAGH: dict[str, str] = {
    "gh": "ⵖ",
    "kh": "ⵅ",
    "ch": "ⵛ",
}

# Variant Latin characters folded before conversion (e.g. ASR / academic transcriptions).
LATIN_VARIANT_FOLD_MAP: dict[str, str] = {
    "Ɣ": "ɣ",
    "ġ": "ɣ",
    "Ġ": "ɣ",
    "ḫ": "x",
    "Ḫ": "x",
    "ε": "ɛ",
    "Ε": "ɛ",
    "ž": "j",
    "Ž": "j",
    "‐": "-",
    "‑": "-",
    "ꞌ": "'",
    "’": "'",
}
LATIN_VARIANT_FOLD = str.maketrans(LATIN_VARIANT_FOLD_MAP)

# Digraphs matched before single letters when writing Moroccan Arabic-script Tamazight.
LATIN_DIGRAPHS_TO_ARABIC: dict[str, str] = {
    "gh": "غ",
    "kh": "خ",
    "ch": "ش",
    "sh": "ش",
    "dj": "ج",
    "ts": "تس",
    "dz": "دز",
    "gʷ": "گو",
    "kʷ": "كو",
    "gw": "گو",
    "kw": "كو",
}

LATIN_TO_ARABIC: dict[str, str] = {
    "a": "ا", "b": "ب", "c": "ش", "č": "ش", "š": "ش", "d": "د",
    "ḍ": "ض", "ḏ": "د", "e": "", "f": "ف", "g": "گ", "ǧ": "ج",
    "ğ": "ج", "h": "ه", "ḥ": "ح", "i": "ي", "j": "ج", "k": "ك",
    "l": "ل", "m": "م", "n": "ن", "o": "و", "p": "پ", "q": "ق",
    "r": "ر", "ṛ": "ر", "s": "س", "ṣ": "ص", "t": "ت", "ṭ": "ط",
    "ṯ": "ت", "u": "و", "v": "ڤ", "w": "و", "x": "خ", "y": "ي",
    "z": "ز", "ẓ": "ز", "ž": "ج", "ɛ": "ع", "ʕ": "ع", "ɣ": "غ",
    "ʷ": "و",
}

# Optional Arabizi digit transliteration (only applied when arabizi=True).
ARABIZI_TO_ARABIC: dict[str, str] = {
    "3": "ع",
    "7": "ح",
    "9": "ق",
}

ARABIC_TO_LATIN: dict[str, str] = {
    "ا": "a", "أ": "a", "إ": "i", "آ": "a", "ب": "b", "پ": "p",
    "ت": "t", "ث": "t", "ج": "j", "ح": "ḥ", "خ": "x", "د": "d",
    "ذ": "d", "ر": "r", "ز": "z", "س": "s", "ش": "c", "ص": "ṣ",
    "ض": "ḍ", "ط": "ṭ", "ظ": "ẓ", "ع": "ɛ", "غ": "gh", "ف": "f",
    "ڤ": "v", "ق": "q", "ك": "k", "ک": "k", "گ": "g", "ڨ": "g",
    "ڭ": "g", "ݣ": "g", "ل": "l", "م": "m", "ن": "n", "ه": "h",
    "ة": "t", "و": "u", "ؤ": "u", "ي": "i", "ى": "a", "ئ": "i",
    "ء": "",
}

PUNCTUATION: set[str] = set(
    " .,!?;:()[]{}«»\"'’‘“”…-–—/\\|@#%&*+=_~`^$،؛؟۔\r\n\t\u00A00123456789"
)
