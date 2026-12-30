import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from atlantica_tifinagh import (
    LATIN_TO_ARABIC,
    LATIN_TO_TIFINAGH,
    all_scripts,
    annotate_tifinagh,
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
from atlantica_tifinagh.cli import main as cli_main


class TifinaghConverterTests(unittest.TestCase):
    def test_latin_to_tifinagh_ircam_rules(self):
        self.assertEqual(to_tifinagh("azul fellawen"), "ⴰⵣⵓⵍ ⴼⵍⵍⴰⵡⵏ")
        self.assertEqual(to_tifinagh("tamazight"), "ⵜⴰⵎⴰⵣⵉⵖⵜ")
        self.assertEqual(to_tifinagh("aghrum"), "ⴰⵖⵔⵓⵎ")
        self.assertEqual(to_tifinagh("tanemmirt"), "ⵜⴰⵏⵎⵎⵉⵔⵜ")
        # keep schwa explicitly when requested
        self.assertEqual(to_tifinagh("azul fellawen", drop_schwa=False), "ⴰⵣⵓⵍ ⴼⴻⵍⵍⴰⵡⴻⵏ")

    def test_tifinagh_to_latin_roundtrip(self):
        self.assertEqual(to_latin("ⴰⵣⵓⵍ ⴼⵍⵍⴰⵡⵏ"), "azul fllawn")
        self.assertEqual(to_latin("ⵜⴰⵎⴰⵣⵉⵖⵜ"), "tamazight")
        self.assertEqual(tifinagh_to_latin_strict("ⵜⴰⵎⴰⵣⵉⵖⵜ", use_gh=False), "tamaziɣt")
        self.assertEqual(tifinagh_to_latin_strict("ⵜⴰⵎⴰⵣⵉⵖⵜ", use_gh=True), "tamazight")
        self.assertIsNone(tifinagh_to_latin_strict("ⵜⴰⵎⴰⵣⵉⵖⵜ hello"))

    def test_latin_to_arabic_moroccan_orthography(self):
        self.assertEqual(to_arabic("azul fellawen"), "أزول فلاون")
        self.assertEqual(to_arabic("aman"), "أمان")
        self.assertEqual(to_arabic("imazighen"), "إيمازيغن")
        self.assertEqual(to_arabic("ul"), "أول")
        self.assertEqual(to_arabic("aghrum"), "أغروم")

    def test_to_arabic_digits_and_optional_arabizi(self):
        for digit in ("3", "7", "9"):
            self.assertNotIn(digit, LATIN_TO_ARABIC)
        self.assertEqual(to_arabic("2023"), "2023")
        self.assertEqual(to_arabic("1997"), "1997")
        self.assertEqual(to_arabic("azul 2023"), "أزول 2023")
        self.assertEqual(to_arabic("3afak", arabizi=True), "عافاك")
        self.assertEqual(to_arabic("7med", arabizi=True), "حمد")
        self.assertEqual(to_arabic("9dim", arabizi=True), "قديم")
        self.assertEqual(convert("3afak", "arabic", arabizi=True), "عافاك")

    def test_to_arabic_leading_punctuation_and_initial_a(self):
        self.assertEqual(to_arabic("(aman)"), "(أمان)")
        self.assertEqual(to_arabic('"imazighen"'), '"إيمازيغن"')
        self.assertEqual(to_arabic("(ul!)"), "(أول!)")
        self.assertEqual(to_arabic("(a)"), "(أ)")
        self.assertEqual(to_arabic("(i)"), "(إ)")
        self.assertEqual(to_arabic("..."), "...")
        # Standalone 'a' emits أ, double 'aa' emits آ without extra ا
        self.assertEqual(to_arabic("a"), "أ")
        self.assertEqual(to_arabic("aa"), "آ")
        self.assertEqual(to_arabic("aaman"), "آمان")
        self.assertEqual(to_arabic("(aaman)"), "(آمان)")

    def test_arabic_to_latin_and_tifinagh(self):
        self.assertEqual(to_latin("أزول"), "azul")
        self.assertEqual(to_tifinagh("أمان"), "ⴰⵎⴰⵏ")
        self.assertEqual(to_tifinagh("أغروم"), "ⴰⵖⵔⵓⵎ")

    def test_mixed_arabic_and_tifinagh_conversion(self):
        self.assertEqual(to_latin("ⴰⵣⵓⵍ أمان"), "azul aman")
        self.assertEqual(to_tifinagh("ⴰⵣⵓⵍ أمان"), "ⴰⵣⵓⵍ ⴰⵎⴰⵏ")
        self.assertEqual(to_arabic("ⴰⵣⵓⵍ أمان"), "أزول أمان")
        self.assertEqual(to_latin("ⴰⵣⵓⵍ أمان Ɣer"), "azul aman gher")
        self.assertEqual(to_tifinagh("ⴰⵣⵓⵍ أمان Ɣer"), "ⴰⵣⵓⵍ ⴰⵎⴰⵏ ⵖⵔ")

    def test_asr_variant_folding_and_z_caron_and_upper_gamma(self):
        # Folds omniASR / academic glyphs cleanly before conversion
        self.assertEqual(to_latin("tamaziġt"), "tamazight")
        self.assertEqual(to_tifinagh("tamaziġt"), "ⵜⴰⵎⴰⵣⵉⵖⵜ")
        self.assertEqual(to_tifinagh("εafak"), "ⵄⴰⴼⴰⴽ")
        # ž consistently maps to j / ⵊ / ج everywhere
        self.assertEqual(LATIN_TO_TIFINAGH["ž"], "ⵊ")
        self.assertEqual(to_latin("aždir"), "ajdir")
        self.assertEqual(to_latin("Ž"), "j")
        self.assertEqual(to_tifinagh("aždir"), "ⴰⵊⴷⵉⵔ")
        self.assertEqual(to_tifinagh("aždir 🚀"), "ⴰⵊⴷⵉⵔ 🚀")
        self.assertEqual(canonical_latin("aždir"), "ajdir")
        self.assertEqual(to_arabic("aždir"), "أجدير")
        # Uppercase Ɣ (U+0194) handled in to_latin and downstream conversions
        self.assertEqual(to_latin("Ɣer"), "gher")
        self.assertEqual(to_tifinagh("Ɣer"), "ⵖⵔ")
        self.assertEqual(to_arabic("Ɣer"), "غر")
        self.assertEqual(canonical_latin("Ɣer"), "ghr")

    def test_all_scripts_and_detection(self):
        self.assertEqual(detect_script("ⴰⵣⵓⵍ"), "tifinagh")
        self.assertEqual(detect_script("أزول"), "arabic")
        self.assertEqual(detect_script("azul"), "latin")
        self.assertTrue(is_tifinagh("ⴰⵣⵓⵍ"))
        self.assertFalse(is_tifinagh("azul"))
        out = all_scripts("azul fellawen, manik a tgit?")
        self.assertEqual(out["latin"], "azul fellawen, manik a tgit?")
        self.assertEqual(out["tifinagh"], "ⴰⵣⵓⵍ ⴼⵍⵍⴰⵡⵏ, ⵎⴰⵏⵉⴽ ⴰ ⵜⴳⵉⵜ?")
        self.assertEqual(out["arabic"], "أزول فلاون, مانيك أ تگيت?")

    def test_annotate_tifinagh_for_llm_preprocessing(self):
        prompt = "What does ⴰⵖⵔⵓⵎ mean in English?"
        self.assertEqual(annotate_tifinagh(prompt), "What does ⴰⵖⵔⵓⵎ [aghrum] mean in English?")
        # Extended Tifinagh / separator characters should not suppress annotation of IRCAM spans
        self.assertEqual(annotate_tifinagh("ⴰⵣⵓⵍ⵰ ⴰⵎⴰⵏ"), "ⴰⵣⵓⵍ [azul]⵰ ⴰⵎⴰⵏ [aman]")
        self.assertEqual(annotate_tifinagh("ⴰⵣⵓⵍ ⵦ ⴰⵎⴰⵏ"), "ⴰⵣⵓⵍ [azul] ⵦ ⴰⵎⴰⵏ [aman]")

    def test_strict_and_ratios_and_canonical(self):
        self.assertIsNone(latin_to_tifinagh_strict("azul مرحبا"))
        self.assertEqual(canonical_latin("Azol Ɣer"), "azul ghr")
        t, l, a = script_ratios("ⴰⵣⵓⵍ")
        self.assertEqual((t, l, a), (1.0, 0.0, 0.0))
        # Non-ASCII extended Latin letters must count toward Latin ratio
        self.assertEqual(script_ratios("tamaziɣt"), (0.0, 1.0, 0.0))
        self.assertEqual(script_ratios("ḍṛṣṭẓḥɛɣǧƔ"), (0.0, 1.0, 0.0))
        self.assertEqual(script_ratios("ⴰⵣⵓⵍ ḍṛṣṭ"), (0.5, 0.5, 0.0))

    def test_parity_with_javascript(self):
        # js/test/converter.test.mjs checks the same file, so the two runtimes cannot drift apart
        rows = json.loads((Path(__file__).parent / "parity.json").read_text(encoding="utf-8"))
        for row in rows:
            text = row["input"]
            with self.subTest(text=text):
                self.assertEqual(all_scripts(text), {key: row[key] for key in ("latin", "tifinagh", "arabic")})
                self.assertEqual(to_arabic(text, arabizi=True), row["arabizi"])
                self.assertEqual(to_tifinagh(text, drop_schwa=False), row["schwa"])
                self.assertEqual(annotate_tifinagh(text), row["annotated"])
                self.assertEqual([round(x, 6) for x in script_ratios(text)], row["ratios"])

    def test_tarifit_yach_is_read_and_sh_is_not_a_tifinagh_digraph(self):
        self.assertEqual(to_latin("ⴰⵞ"), "ač")
        self.assertEqual(annotate_tifinagh("ⴰⵞ"), "ⴰⵞ [ač]")
        # s + h is a real sequence, and Arabic سه reads as "sh" too
        self.assertEqual(to_tifinagh("سهل"), "ⵙⵀⵍ")
        self.assertEqual(to_tifinagh("achelhi"), "ⴰⵛⵍⵀⵉ")

    def test_convert_validation(self):
        self.assertEqual(convert("azul", "tifinagh"), "ⴰⵣⵓⵍ")
        self.assertEqual(convert("ⴰⵣⵓⵍ", "latin"), "azul")
        self.assertEqual(convert("azul", "arabic"), "أزول")
        with self.assertRaises(ValueError):
            convert("azul", "cyrillic")

    def test_cli_json_output(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = cli_main(["--to", "all", "--json", "azul fellawen"])
        self.assertEqual(code, 0)
        payload = json.loads(buf.getvalue())
        self.assertEqual(payload["detected_script"], "latin")
        self.assertEqual(payload["tifinagh"], "ⴰⵣⵓⵍ ⴼⵍⵍⴰⵡⵏ")
        self.assertEqual(payload["arabic"], "أزول فلاون")

    def test_cli_tty_exits_without_hanging(self):
        class FakeTTY:
            def isatty(self) -> bool:
                return True

            def read(self) -> str:
                raise AssertionError("CLI should not block reading an interactive TTY")

        err = io.StringIO()
        with patch("atlantica_tifinagh.cli.sys.stdin", FakeTTY()), redirect_stderr(err):
            with self.assertRaises(SystemExit) as ctx:
                cli_main([])
        self.assertNotEqual(ctx.exception.code, 0)
        self.assertIn("usage:", err.getvalue())

    def test_cli_piped_stdin(self):
        buf = io.StringIO()
        with patch("atlantica_tifinagh.cli.sys.stdin", io.StringIO("ⵜⴰⵎⴰⵣⵉⵖⵜ\n")), redirect_stdout(buf):
            code = cli_main(["--to", "latin"])
        self.assertEqual(code, 0)
        self.assertEqual(buf.getvalue().strip(), "tamazight")

    def test_annotate_tifinagh_crlf_lf_and_nbsp(self):
        self.assertEqual(
            annotate_tifinagh("ⴰⵎⴰⵏ\u00a0ⴰⵖⵔⵓⵎ"),
            "ⴰⵎⴰⵏ\u00a0ⴰⵖⵔⵓⵎ [aman\u00a0aghrum]",
        )
        self.assertEqual(
            annotate_tifinagh("ⴰⵎⴰⵏ\r\nⴰⵖⵔⵓⵎ"),
            "ⴰⵎⴰⵏ [aman]\r\nⴰⵖⵔⵓⵎ [aghrum]",
        )
        self.assertEqual(
            annotate_tifinagh("ⴰⵎⴰⵏ\nⴰⵖⵔⵓⵎ"),
            "ⴰⵎⴰⵏ [aman]\nⴰⵖⵔⵓⵎ [aghrum]",
        )
        self.assertEqual(tifinagh_to_latin_strict("ⴰⵎⴰⵏ\r\nⴰⵖⵔⵓⵎ"), "aman\r\naɣrum")
        self.assertEqual(tifinagh_to_latin_strict("ⴰⵎⴰⵏ\u00a0ⴰⵖⵔⵓⵎ"), "aman\u00a0aɣrum")

    def test_moroccan_gaf_and_arabic_supplement(self):
        self.assertEqual(detect_script("ݣ"), "arabic")
        self.assertEqual(detect_script("ڭ"), "arabic")
        self.assertEqual(detect_script("\u0750"), "arabic")
        self.assertEqual(script_ratios("ݣ"), (0.0, 0.0, 1.0))
        self.assertEqual(script_ratios("أڭادير أݣادير"), (0.0, 0.0, 1.0))
        self.assertEqual(to_latin("أڭادير أݣادير تݣيت"), "agadir agadir tgit")
        self.assertEqual(to_tifinagh("أڭادير أݣادير تݣيت"), "ⴰⴳⴰⴷⵉⵔ ⴰⴳⴰⴷⵉⵔ ⵜⴳⵉⵜ")
        self.assertEqual(to_arabic("أڭادير أݣادير تݣيت"), "أڭادير أݣادير تݣيت")

    def test_to_arabic_digraph_gemination_and_hyphenated_initial_alif(self):
        self.assertEqual(to_arabic("akkʷ"), "أكو")
        self.assertEqual(to_arabic("aggʷa"), "أگوا")
        self.assertEqual(to_arabic("ghgh khkh chch shsh djdj"), "غ خ ش ش ج")
        self.assertEqual(to_arabic("tts ddz"), "تس دز")
        self.assertEqual(
            to_arabic("n-aman d-imazighen g-ul a-tgit i-waman b-aaman"),
            "ن-أمان د-إيمازيغن گ-أول أ-تگيت إ-وامان ب-آمان",
        )
        self.assertEqual(to_arabic("l-išhar"), "ل-إيشهار")
        self.assertEqual(to_arabic("n--aman"), "ن--أمان")

    def test_bmp_is_latin_letter_zero_divergences_with_js(self):
        import re
        import shutil
        import subprocess
        from atlantica_tifinagh.converter import _is_latin_letter
        from atlantica_tifinagh.tables import LATIN_LETTER_RE

        js_src = (Path(__file__).parent.parent / "js" / "src" / "index.mjs").read_text(encoding="utf-8")
        m = re.search(r"const LATIN_LETTER_RE =\s*/([^/]+)/;", js_src)
        self.assertIsNotNone(m, "LATIN_LETTER_RE not found in js/src/index.mjs")
        self.assertEqual(LATIN_LETTER_RE.pattern, m.group(1))

        py_bmp = [cp for cp in range(0x10000) if _is_latin_letter(chr(cp))]
        self.assertEqual(len(py_bmp), 1361)

        if shutil.which("node"):
            js_script = (
                'import { scriptRatios } from "./js/src/index.mjs";'
                "const out = [];"
                "for (let cp = 0; cp < 0x10000; cp++) {"
                "  if (cp >= 0xD800 && cp <= 0xDFFF) continue;"
                "  if (scriptRatios(String.fromCharCode(cp)).latin > 0) out.push(cp);"
                "}"
                "console.log(JSON.stringify(out));"
            )
            raw = subprocess.check_output(
                ["node", "--input-type=module", "-e", js_script],
                cwd=Path(__file__).parent.parent,
                text=True,
            )
            js_bmp = json.loads(raw)
            self.assertEqual(py_bmp, js_bmp)

    def test_py_typed_marker_exists(self):
        marker = Path(__file__).parent.parent / "atlantica_tifinagh" / "py.typed"
        self.assertTrue(marker.is_file())


if __name__ == "__main__":
    unittest.main()
