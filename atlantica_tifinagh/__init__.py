"""Atlantica Tifinagh: deterministic 3-script Moroccan Tamazight converter."""

from .converter import (
    all_scripts,
    annotate_tifinagh,
    arabic_to_latin,
    canonical_latin,
    convert,
    detect_script,
    is_tifinagh,
    latin_to_tifinagh_strict,
    script_ratios,
    tifinagh_to_latin_strict,
    to_arabic,
    to_latin,
    to_tifinagh,
)
from .tables import (
    ARABIC_TO_LATIN,
    ARABIZI_TO_ARABIC,
    LATIN_DIGRAPHS_TO_ARABIC,
    LATIN_DIGRAPHS_TO_TIFINAGH,
    LATIN_TO_ARABIC,
    LATIN_TO_TIFINAGH,
    PUNCTUATION,
    TIFINAGH_TO_LATIN,
)

__version__ = "0.1.0"

__all__ = [
    "ARABIC_TO_LATIN",
    "ARABIZI_TO_ARABIC",
    "LATIN_DIGRAPHS_TO_ARABIC",
    "LATIN_DIGRAPHS_TO_TIFINAGH",
    "LATIN_TO_ARABIC",
    "LATIN_TO_TIFINAGH",
    "PUNCTUATION",
    "TIFINAGH_TO_LATIN",
    "__version__",
    "all_scripts",
    "annotate_tifinagh",
    "arabic_to_latin",
    "canonical_latin",
    "convert",
    "detect_script",
    "is_tifinagh",
    "latin_to_tifinagh_strict",
    "script_ratios",
    "tifinagh_to_latin_strict",
    "to_arabic",
    "to_latin",
    "to_tifinagh",
]
