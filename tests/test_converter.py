import io
import json
import unittest
from contextlib import redirect_stdout

from atlantica_tifinagh import (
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

    def test_arabic_to_latin_and_tifinagh(self):
        self.assertEqual(to_latin("أزول"), "azul")
        self.assertEqual(to_tifinagh("أمان"), "ⴰⵎⴰⵏ")
        self.assertEqual(to_tifinagh("أغروم"), "ⴰⵖⵔⵓⵎ")

    def test_asr_variant_folding(self):
        # Folds omniASR / academic glyphs cleanly before conversion
        self.assertEqual(to_latin("tamaziġt"), "tamazight")
        self.assertEqual(to_tifinagh("tamaziġt"), "ⵜⴰⵎⴰⵣⵉⵖⵜ")
        self.assertEqual(to_tifinagh("εafak"), "ⵄⴰⴼⴰⴽ")

    def test_all_scripts_and_detection(self):
        self.assertEqual(detect_script("ⴰⵣⵓⵍ"), "tifinagh")
        self.assertEqual(detect_script("أزول"), "arabic")
        self.assertEqual(detect_script("azul"), "latin")
        self.assertTrue(is_tifinagh("ⴰⵣⵓⵍ"))
        self.assertFalse(is_tifinagh("azul"))
        out = all_scripts("azul fellawen, manik a tgit?")
        self.assertEqual(out["latin"], "azul fellawen, manik a tgit?")
        self.assertEqual(out["tifinagh"], "ⴰⵣⵓⵍ ⴼⵍⵍⴰⵡⵏ, ⵎⴰⵏⵉⴽ ⴰ ⵜⴳⵉⵜ?")
        self.assertEqual(out["arabic"], "أزول فلاون, مانيك آ تگيت?")

    def test_annotate_tifinagh_for_llm_preprocessing(self):
        prompt = "What does ⴰⵖⵔⵓⵎ mean in English?"
        self.assertEqual(annotate_tifinagh(prompt), "What does ⴰⵖⵔⵓⵎ [aghrum] mean in English?")

    def test_strict_and_ratios_and_canonical(self):
        self.assertIsNone(latin_to_tifinagh_strict("azul مرحبا"))
        self.assertEqual(canonical_latin("Azol Ɣer"), "azul ghr")
        t, l, a = script_ratios("ⴰⵣⵓⵍ")
        self.assertEqual((t, l, a), (1.0, 0.0, 0.0))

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


if __name__ == "__main__":
    unittest.main()
