"""Command-line interface for atlantica-tifinagh."""

from __future__ import annotations

import argparse
import json
import sys

from .converter import all_scripts, annotate_tifinagh, convert, detect_script


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="atlantica-tifinagh",
        description="Deterministic 3-script Moroccan Tamazight converter (IRCAM Neo-Tifinagh, Latin, Arabic).",
    )
    parser.add_argument(
        "text",
        nargs="?",
        help="Input Tamazight text. If omitted, reads from stdin.",
    )
    parser.add_argument(
        "--to",
        choices=("tifinagh", "latin", "arabic", "all", "annotate"),
        default="all",
        help="Target output mode (default: all).",
    )
    parser.add_argument(
        "--keep-schwa",
        action="store_true",
        help="Write Latin schwa 'e' as ⴻ when converting to Tifinagh instead of dropping it per IRCAM orthography.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit structured JSON output.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.text is not None:
        text = args.text
    elif sys.stdin.isatty():
        parser.error("Provide input text as an argument or via stdin.")
    else:
        text = sys.stdin.read().strip()
    if not text:
        parser.error("Provide input text as an argument or via stdin.")

    drop_schwa = not args.keep_schwa
    if args.to == "all":
        result = {
            "detected_script": detect_script(text),
            **all_scripts(text, drop_schwa=drop_schwa),
        }
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print(f"Detected: {result['detected_script']}")
            print(f"Tifinagh: {result['tifinagh']}")
            print(f"Latin:    {result['latin']}")
            print(f"Arabic:   {result['arabic']}")
        return 0

    output = annotate_tifinagh(text) if args.to == "annotate" else convert(text, args.to, drop_schwa=drop_schwa)
    if args.json:
        print(json.dumps({"input": text, "target": args.to, "output": output}, ensure_ascii=False))
    else:
        print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
