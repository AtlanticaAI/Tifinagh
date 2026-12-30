import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import {
  LATIN_TO_ARABIC,
  LATIN_TO_TIFINAGH,
  allScripts,
  annotateTifinagh,
  canonicalLatin,
  convert,
  detectScript,
  isTifinagh,
  latinToTifinaghStrict,
  scriptRatios,
  tifinaghToLatinStrict,
  toArabic,
  toLatin,
  toTifinagh,
} from "../src/index.mjs";

test("Latin -> IRCAM Neo-Tifinagh rules", () => {
  assert.equal(toTifinagh("azul fellawen"), "ⴰⵣⵓⵍ ⴼⵍⵍⴰⵡⵏ");
  assert.equal(toTifinagh("tamazight"), "ⵜⴰⵎⴰⵣⵉⵖⵜ");
  assert.equal(toTifinagh("aghrum"), "ⴰⵖⵔⵓⵎ");
  assert.equal(toTifinagh("azul fellawen", { dropSchwa: false }), "ⴰⵣⵓⵍ ⴼⴻⵍⵍⴰⵡⴻⵏ");
});

test("Tifinagh -> Latin strict & everyday reading", () => {
  assert.equal(toLatin("ⵜⴰⵎⴰⵣⵉⵖⵜ"), "tamazight");
  assert.equal(tifinaghToLatinStrict("ⵜⴰⵎⴰⵣⵉⵖⵜ", { useGh: false }), "tamaziɣt");
  assert.equal(tifinaghToLatinStrict("ⵜⴰⵎⴰⵣⵉⵖⵜ", { useGh: true }), "tamazight");
  assert.equal(tifinaghToLatinStrict("ⵜⴰⵎⴰⵣⵉⵖⵜ hello"), null);
});

test("Latin/Tifinagh <-> Moroccan Arabic script", () => {
  assert.equal(toArabic("azul fellawen"), "أزول فلاون");
  assert.equal(toArabic("aman"), "أمان");
  assert.equal(toArabic("imazighen"), "إيمازيغن");
  assert.equal(toArabic("ul"), "أول");
  assert.equal(toLatin("أزول"), "azul");
  assert.equal(toTifinagh("أغروم"), "ⴰⵖⵔⵓⵎ");
});

test("Arabic digit preservation, Arabizi opt-in, leading punctuation & initial a rules", () => {
  assert.equal("3" in LATIN_TO_ARABIC, false);
  assert.equal("7" in LATIN_TO_ARABIC, false);
  assert.equal("9" in LATIN_TO_ARABIC, false);
  assert.equal(toArabic("2023"), "2023");
  assert.equal(toArabic("1997"), "1997");
  assert.equal(toArabic("azul 2023"), "أزول 2023");
  assert.equal(toArabic("3afak", { arabizi: true }), "عافاك");
  assert.equal(toArabic("7med", { arabizi: true }), "حمد");
  assert.equal(toArabic("9dim", { arabizi: true }), "قديم");
  assert.equal(convert("3afak", "arabic", { arabizi: true }), "عافاك");

  assert.equal(toArabic("(aman)"), "(أمان)");
  assert.equal(toArabic('"imazighen"'), '"إيمازيغن"');
  assert.equal(toArabic("(ul!)"), "(أول!)");
  assert.equal(toArabic("(a)"), "(أ)");
  assert.equal(toArabic("(i)"), "(إ)");
  assert.equal(toArabic("..."), "...");
  assert.equal(toArabic("a"), "أ");
  assert.equal(toArabic("aa"), "آ");
  assert.equal(toArabic("aaman"), "آمان");
  assert.equal(toArabic("(aaman)"), "(آمان)");
});

test("Mixed Arabic + Tifinagh conversion, consistent ž & uppercase Ɣ", () => {
  assert.equal(toLatin("ⴰⵣⵓⵍ أمان"), "azul aman");
  assert.equal(toTifinagh("ⴰⵣⵓⵍ أمان"), "ⴰⵣⵓⵍ ⴰⵎⴰⵏ");
  assert.equal(toArabic("ⴰⵣⵓⵍ أمان"), "أزول أمان");
  assert.equal(toLatin("ⴰⵣⵓⵍ أمان Ɣer"), "azul aman gher");
  assert.equal(toTifinagh("ⴰⵣⵓⵍ أمان Ɣer"), "ⴰⵣⵓⵍ ⴰⵎⴰⵏ ⵖⵔ");

  assert.equal(LATIN_TO_TIFINAGH["ž"], "ⵊ");
  assert.equal(toLatin("aždir"), "ajdir");
  assert.equal(toLatin("Ž"), "j");
  assert.equal(toTifinagh("aždir"), "ⴰⵊⴷⵉⵔ");
  assert.equal(toTifinagh("aždir 🚀"), "ⴰⵊⴷⵉⵔ 🚀");
  assert.equal(canonicalLatin("aždir"), "ajdir");
  assert.equal(toArabic("aždir"), "أجدير");

  assert.equal(toLatin("Ɣer"), "gher");
  assert.equal(toTifinagh("Ɣer"), "ⵖⵔ");
  assert.equal(toArabic("Ɣer"), "غر");
  assert.equal(canonicalLatin("Azol Ɣer"), "azul ghr");
});

test("Variant folding, detection, scriptRatios, allScripts & LLM annotation", () => {
  assert.equal(toTifinagh("tamaziġt"), "ⵜⴰⵎⴰⵣⵉⵖⵜ");
  assert.equal(toTifinagh("εafak"), "ⵄⴰⴼⴰⴽ");
  assert.equal(detectScript("ⴰⵣⵓⵍ"), "tifinagh");
  assert.equal(detectScript("أزول"), "arabic");
  assert.equal(detectScript("azul"), "latin");
  assert.equal(isTifinagh("ⴰⵣⵓⵍ"), true);
  assert.equal(latinToTifinaghStrict("azul مرحبا"), null);

  assert.deepEqual(scriptRatios("ⴰⵣⵓⵍ"), { tifinagh: 1, latin: 0, arabic: 0 });
  assert.deepEqual(scriptRatios("tamaziɣt"), { tifinagh: 0, latin: 1, arabic: 0 });
  assert.deepEqual(scriptRatios("ḍṛṣṭẓḥɛɣǧƔ"), { tifinagh: 0, latin: 1, arabic: 0 });
  assert.deepEqual(scriptRatios("ⴰⵣⵓⵍ ḍṛṣṭ"), { tifinagh: 0.5, latin: 0.5, arabic: 0 });

  const all = allScripts("azul fellawen, manik a tgit?");
  assert.deepEqual(all, {
    latin: "azul fellawen, manik a tgit?",
    tifinagh: "ⴰⵣⵓⵍ ⴼⵍⵍⴰⵡⵏ, ⵎⴰⵏⵉⴽ ⴰ ⵜⴳⵉⵜ?",
    arabic: "أزول فلاون, مانيك أ تگيت?",
  });

  assert.equal(
    annotateTifinagh("What does ⴰⵖⵔⵓⵎ mean in English?"),
    "What does ⴰⵖⵔⵓⵎ [aghrum] mean in English?",
  );
  assert.equal(annotateTifinagh("ⴰⵣⵓⵍ⵰ ⴰⵎⴰⵏ"), "ⴰⵣⵓⵍ [azul]⵰ ⴰⵎⴰⵏ [aman]");
  assert.equal(annotateTifinagh("ⴰⵣⵓⵍ ⵦ ⴰⵎⴰⵏ"), "ⴰⵣⵓⵍ [azul] ⵦ ⴰⵎⴰⵏ [aman]");

  assert.equal(convert("azul", "tifinagh"), "ⴰⵣⵓⵍ");
  assert.throws(() => convert("azul", "cyrillic"), RangeError);
});

test("Parity with Python", () => {
  // tests/test_converter.py checks the same file, so the two runtimes cannot drift apart
  const rows = JSON.parse(fs.readFileSync(new URL("../../tests/parity.json", import.meta.url), "utf8"));
  const round = (x) => Math.round(x * 1e6) / 1e6;
  for (const { input, latin, tifinagh, arabic, arabizi, schwa, annotated, ratios } of rows) {
    assert.deepEqual(allScripts(input), { latin, tifinagh, arabic });
    assert.equal(toArabic(input, { arabizi: true }), arabizi);
    assert.equal(toTifinagh(input, { dropSchwa: false }), schwa);
    assert.equal(annotateTifinagh(input), annotated);
    const r = scriptRatios(input);
    assert.deepEqual([r.tifinagh, r.latin, r.arabic].map(round), ratios);
  }
});

test("Tarifit yach is read, and sh is not a Tifinagh digraph", () => {
  assert.equal(toLatin("ⴰⵞ"), "ač");
  assert.equal(annotateTifinagh("ⴰⵞ"), "ⴰⵞ [ač]");
  // s + h is a real sequence, and Arabic سه reads as "sh" too
  assert.equal(toTifinagh("سهل"), "ⵙⵀⵍ");
  assert.equal(toTifinagh("achelhi"), "ⴰⵛⵍⵀⵉ");
});

test("annotateTifinagh handles CRLF, LF, and NBSP", () => {
  assert.equal(annotateTifinagh("ⴰⵎⴰⵏ\u00a0ⴰⵖⵔⵓⵎ"), "ⴰⵎⴰⵏ\u00a0ⴰⵖⵔⵓⵎ [aman\u00a0aghrum]");
  assert.equal(annotateTifinagh("ⴰⵎⴰⵏ\r\nⴰⵖⵔⵓⵎ"), "ⴰⵎⴰⵏ [aman]\r\nⴰⵖⵔⵓⵎ [aghrum]");
  assert.equal(annotateTifinagh("ⴰⵎⴰⵏ\nⴰⵖⵔⵓⵎ"), "ⴰⵎⴰⵏ [aman]\nⴰⵖⵔⵓⵎ [aghrum]");
  assert.equal(tifinaghToLatinStrict("ⴰⵎⴰⵏ\r\nⴰⵖⵔⵓⵎ"), "aman\r\naɣrum");
  assert.equal(tifinaghToLatinStrict("ⴰⵎⴰⵏ\u00a0ⴰⵖⵔⵓⵎ"), "aman\u00a0aɣrum");
});

test("Moroccan ڭ/ݣ and Arabic Supplement U+0750..U+077F", () => {
  assert.equal(detectScript("ݣ"), "arabic");
  assert.equal(detectScript("ڭ"), "arabic");
  assert.equal(detectScript("\u0750"), "arabic");
  assert.deepEqual(scriptRatios("ݣ"), { tifinagh: 0, latin: 0, arabic: 1 });
  assert.deepEqual(scriptRatios("أڭادير أݣادير"), { tifinagh: 0, latin: 0, arabic: 1 });
  assert.equal(toLatin("أڭادير أݣادير تݣيت"), "agadir agadir tgit");
  assert.equal(toTifinagh("أڭادير أݣادير تݣيت"), "ⴰⴳⴰⴷⵉⵔ ⴰⴳⴰⴷⵉⵔ ⵜⴳⵉⵜ");
  assert.equal(toArabic("أڭادير أݣادير تݣيت"), "أڭادير أݣادير تݣيت");
});

test("toArabic digraph gemination and hyphenated initial alif", () => {
  assert.equal(toArabic("akkʷ"), "أكو");
  assert.equal(toArabic("aggʷa"), "أگوا");
  assert.equal(toArabic("ghgh khkh chch shsh djdj"), "غ خ ش ش ج");
  assert.equal(toArabic("tts ddz"), "تس دز");
  assert.equal(
    toArabic("n-aman d-imazighen g-ul a-tgit i-waman b-aaman"),
    "ن-أمان د-إيمازيغن گ-أول أ-تگيت إ-وامان ب-آمان",
  );
  assert.equal(toArabic("l-išhar"), "ل-إيشهار");
  assert.equal(toArabic("n--aman"), "ن--أمان");
});

test("BMP isLatinLetter matches Python across 0x0000..0xFFFF with 0 divergences", () => {
  const pySrc = fs.readFileSync(new URL("../../atlantica_tifinagh/tables.py", import.meta.url), "utf8");
  const jsSrc = fs.readFileSync(new URL("../src/index.mjs", import.meta.url), "utf8");
  const pyBlock = pySrc.match(/LATIN_LETTER_RE = re\.compile\(([\s\S]*?)\)/);
  assert.ok(pyBlock, "LATIN_LETTER_RE not found in tables.py");
  const pyPattern = [...pyBlock[1].matchAll(/r"([^"]+)"/g)].map((m) => m[1]).join("");
  const jsMatch = jsSrc.match(/const LATIN_LETTER_RE =\s*\/([^/]+)\/;/);
  assert.ok(jsMatch, "LATIN_LETTER_RE not found in js/src/index.mjs");
  assert.equal(jsMatch[1], pyPattern);

  let count = 0;
  for (let cp = 0; cp < 0x10000; cp += 1) {
    if (cp >= 0xd800 && cp <= 0xdfff) continue;
    if (scriptRatios(String.fromCharCode(cp)).latin > 0) count += 1;
  }
  assert.equal(count, 1361);
});
