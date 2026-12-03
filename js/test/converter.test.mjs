import test from "node:test";
import assert from "node:assert/strict";
import {
  allScripts,
  annotateTifinagh,
  convert,
  detectScript,
  isTifinagh,
  latinToTifinaghStrict,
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

test("Variant folding, detection, allScripts & LLM annotation", () => {
  assert.equal(toTifinagh("tamaziġt"), "ⵜⴰⵎⴰⵣⵉⵖⵜ");
  assert.equal(toTifinagh("εafak"), "ⵄⴰⴼⴰⴽ");
  assert.equal(detectScript("ⴰⵣⵓⵍ"), "tifinagh");
  assert.equal(detectScript("أزول"), "arabic");
  assert.equal(detectScript("azul"), "latin");
  assert.equal(isTifinagh("ⴰⵣⵓⵍ"), true);
  assert.equal(latinToTifinaghStrict("azul مرحبا"), null);

  const all = allScripts("azul fellawen, manik a tgit?");
  assert.deepEqual(all, {
    latin: "azul fellawen, manik a tgit?",
    tifinagh: "ⴰⵣⵓⵍ ⴼⵍⵍⴰⵡⵏ, ⵎⴰⵏⵉⴽ ⴰ ⵜⴳⵉⵜ?",
    arabic: "أزول فلاون, مانيك آ تگيت?",
  });

  assert.equal(
    annotateTifinagh("What does ⴰⵖⵔⵓⵎ mean in English?"),
    "What does ⴰⵖⵔⵓⵎ [aghrum] mean in English?",
  );

  assert.equal(convert("azul", "tifinagh"), "ⴰⵣⵓⵍ");
  assert.throws(() => convert("azul", "cyrillic"), RangeError);
});
