// @ts-self-types="./index.d.ts"
/**
 * @atlantica/tifinagh: Deterministic 3-script Moroccan Tamazight converter.
 * Supports IRCAM Neo-Tifinagh, everyday Moroccan Latin, and Moroccan Arabic script.
 * Zero runtime dependencies; works in Node.js, Cloudflare Workers, Deno, Bun, and browsers.
 */

export const LATIN_TO_TIFINAGH = Object.freeze({
  a: "ⴰ", b: "ⴱ", c: "ⵛ", d: "ⴷ", ḍ: "ⴹ", e: "ⴻ",
  f: "ⴼ", g: "ⴳ", ǧ: "ⴶ", ğ: "ⴶ", h: "ⵀ", ḥ: "ⵃ",
  i: "ⵉ", j: "ⵊ", k: "ⴽ", l: "ⵍ", m: "ⵎ", n: "ⵏ",
  o: "ⵓ", p: "ⵒ", q: "ⵇ", r: "ⵔ", ṛ: "ⵕ", s: "ⵙ",
  ṣ: "ⵚ", t: "ⵜ", ṭ: "ⵟ", u: "ⵓ", v: "ⵠ", w: "ⵡ",
  x: "ⵅ", y: "ⵢ", z: "ⵣ", ẓ: "ⵥ", ɛ: "ⵄ", ʕ: "ⵄ",
  ɣ: "ⵖ", ʷ: "ⵯ", ṯ: "ⵜ", ḏ: "ⴷ", č: "ⵛ", š: "ⵛ",
  ž: "ⵊ",
});

export const TIFINAGH_TO_LATIN = Object.freeze({
  "ⴰ": "a", "ⴱ": "b", "ⵛ": "c", "ⴷ": "d", "ⴹ": "ḍ", "ⴻ": "e",
  "ⴼ": "f", "ⴳ": "g", "ⴶ": "ǧ", "ⵀ": "h", "ⵃ": "ḥ", "ⵉ": "i",
  "ⵊ": "j", "ⴽ": "k", "ⵍ": "l", "ⵎ": "m", "ⵏ": "n", "ⵓ": "u",
  "ⵒ": "p", "ⵇ": "q", "ⵔ": "r", "ⵕ": "ṛ", "ⵙ": "s", "ⵚ": "ṣ",
  "ⵜ": "t", "ⵟ": "ṭ", "ⵡ": "w", "ⵅ": "x", "ⵢ": "y", "ⵣ": "z",
  "ⵥ": "ẓ", "ⵄ": "ɛ", "ⵖ": "ɣ", "ⵯ": "ʷ", "ⵠ": "v",
  // Tarifit letter outside the IRCAM set: read, but never written
  "ⵞ": "č",
});

export const LATIN_DIGRAPHS_TO_TIFINAGH = Object.freeze({
  gh: "ⵖ",
  kh: "ⵅ",
  ch: "ⵛ",
});

export const LATIN_DIGRAPHS_TO_ARABIC = Object.freeze({
  gh: "غ",
  kh: "خ",
  ch: "ش",
  sh: "ش",
  dj: "ج",
  ts: "تس",
  dz: "دز",
  "gʷ": "گو",
  "kʷ": "كو",
  gw: "گو",
  kw: "كو",
});

export const LATIN_TO_ARABIC = Object.freeze({
  a: "ا", b: "ب", c: "ش", č: "ش", š: "ش", d: "د",
  ḍ: "ض", ḏ: "د", e: "", f: "ف", g: "گ", ǧ: "ج",
  ğ: "ج", h: "ه", ḥ: "ح", i: "ي", j: "ج", k: "ك",
  l: "ل", m: "م", n: "ن", o: "و", p: "پ", q: "ق",
  r: "ر", ṛ: "ر", s: "س", ṣ: "ص", t: "ت", ṭ: "ط",
  ṯ: "ت", u: "و", v: "ڤ", w: "و", x: "خ", y: "ي",
  z: "ز", ẓ: "ز", ž: "ج", ɛ: "ع", ʕ: "ع", ɣ: "غ",
  ʷ: "و",
});

export const ARABIZI_TO_ARABIC = Object.freeze({
  3: "ع",
  7: "ح",
  9: "ق",
});

export const ARABIC_TO_LATIN = Object.freeze({
  "ا": "a", "أ": "a", "إ": "i", "آ": "a", "ب": "b", "پ": "p",
  "ت": "t", "ث": "t", "ج": "j", "ح": "ḥ", "خ": "x", "د": "d",
  "ذ": "d", "ر": "r", "ز": "z", "س": "s", "ش": "c", "ص": "ṣ",
  "ض": "ḍ", "ط": "ṭ", "ظ": "ẓ", "ع": "ɛ", "غ": "gh", "ف": "f",
  "ڤ": "v", "ق": "q", "ك": "k", "ک": "k", "گ": "g", "ڨ": "g",
  "ڭ": "g", "ݣ": "g", "ل": "l", "م": "m", "ن": "n", "ه": "h",
  "ة": "t", "و": "u", "ؤ": "u", "ي": "i", "ى": "a", "ئ": "i",
  "ء": "",
});

const VARIANT_FOLD = Object.freeze({
  Ɣ: "ɣ", ġ: "ɣ", Ġ: "ɣ", ḫ: "x", Ḫ: "x", ε: "ɛ", Ε: "ɛ",
  ž: "j", Ž: "j", "‐": "-", "‑": "-", "ꞌ": "'", "’": "'",
});

const VARIANT_FOLD_AND_GAMMA = Object.freeze({
  ...VARIANT_FOLD,
  ɣ: "gh",
  Ɣ: "gh",
  ġ: "gh",
  Ġ: "gh",
});

const CANONICAL_BASE = Object.freeze({
  o: "u",
  č: "c",
  š: "c",
  ž: "j",
  ʕ: "ɛ",
  ğ: "ǧ",
  ṯ: "t",
  ḏ: "d",
  ɣ: "gh",
  ġ: "gh",
  ḫ: "x",
  ε: "ɛ",
  "‐": "-",
  "‑": "-",
  "ꞌ": "'",
  "’": "'",
});
const CANONICAL_DROP_SCHWA = Object.freeze({ ...CANONICAL_BASE, e: "" });

const LATIN_TO_TIFINAGH_KEEP = Object.freeze({ ...LATIN_TO_TIFINAGH, ...LATIN_DIGRAPHS_TO_TIFINAGH });
const LATIN_TO_TIFINAGH_DROP = Object.freeze({ ...LATIN_TO_TIFINAGH_KEEP, e: "" });

const ARABIC_TO_LATIN_AND_DIACRITICS = (() => {
  const map = { ...ARABIC_TO_LATIN, "\u0670": "", "\u0640": "" };
  for (let cp = 0x064B; cp <= 0x065F; cp += 1) {
    map[String.fromCharCode(cp)] = "";
  }
  return Object.freeze(map);
})();

export const PUNCTUATION = new Set(
  " .,!?;:()[]{}«»\"'’‘“”…-–—/\\|@#%&*+=_~`^$،؛؟۔\r\n\t\u00A00123456789".split(""),
);

const EDGE_PUNCTUATION = new Set(
  [...PUNCTUATION].filter((ch) => ch < "0" || ch > "9"),
);

const escapeCharClass = (str) => str.replace(/[\\\]^-]/g, "\\$&");

const TIFINAGH_RE = /[\u2D30-\u2D7F]/;
const ARABIC_RE = /[\u0600-\u06FF\u0750-\u077F]/;
const ARABIC_GLOBAL_RE = /[\u0600-\u06FF\u0750-\u077F]/g;
const LETTER_RE = /\p{L}/u;
// Frozen BMP Latin letter class (Unicode Script=Latin letters + Greek ε/Ε) shared identically with Python.
const LATIN_LETTER_RE =
  /[\u0041-\u005A\u0061-\u007A\u00AA\u00BA\u00C0-\u00D6\u00D8-\u00F6\u00F8-\u02B8\u02E0-\u02E4\u0395\u03B5\u1D00-\u1D25\u1D2C-\u1D5C\u1D62-\u1D65\u1D6B-\u1D77\u1D79-\u1DBE\u1E00-\u1EFF\u2071\u207F\u2090-\u209C\u212A-\u212B\u2132\u214E\u2183-\u2184\u2C60-\u2C7F\uA722-\uA787\uA78B-\uA7DC\uA7F1-\uA7FF\uAB30-\uAB5A\uAB5C-\uAB64\uAB66-\uAB69\uFB00-\uFB06\uFF21-\uFF3A\uFF41-\uFF5A]/;

const IRCAM_TIFINAGH_CHARS = Object.keys(TIFINAGH_TO_LATIN).join("");
const IRCAM_TIFINAGH_CLASS = escapeCharClass(IRCAM_TIFINAGH_CHARS);
const TIFINAGH_RUN_RE = new RegExp(
  `[${IRCAM_TIFINAGH_CLASS}]+(?:[ \\t\\u00A0]+[${IRCAM_TIFINAGH_CLASS}]+)*`,
  "g",
);
const TIFINAGH_CHAR_GLOBAL_RE = new RegExp(`[${IRCAM_TIFINAGH_CLASS}]`, "g");
const NON_STRICT_TIFINAGH_RE = new RegExp(
  `[^${escapeCharClass(IRCAM_TIFINAGH_CHARS + [...PUNCTUATION].join(""))}]`,
);
const LATIN_TO_TIFINAGH_RE = new RegExp(
  `gh|kh|ch|[${escapeCharClass(Object.keys(LATIN_TO_TIFINAGH).join(""))}]`,
  "g",
);
const NON_STRICT_LATIN_RE = new RegExp(
  `[^${escapeCharClass(Object.keys(LATIN_TO_TIFINAGH).join("") + [...PUNCTUATION].join(""))}]`,
);
const FOLD_VARIANTS_RE = /[šŠ](?![hH])|[ƔġĠḫḪεΕžŽ‐‑ꞌ’]/g;
const FOLD_VARIANTS_AND_GAMMA_RE = /[šŠ](?![hH])|[ƔġĠḫḪεΕžŽ‐‑ꞌ’ɣ]/g;
const CANONICAL_KEEP_RE = /[očšžʕğṯḏɣġḫε‐‑ꞌ’]/g;
const CANONICAL_DROP_RE = /[eočšžʕğṯḏɣġḫε‐‑ꞌ’]/g;
const WHITESPACE_SPLIT_RE = /(\s+)/;
const WHITESPACE_ONLY_RE = /^\s+$/;
const HYPHEN_SPLIT_RE = /(-+)/;

// š becomes c, except before h: "ch" would read as one sound
const foldVariants = (text) =>
  text.replace(FOLD_VARIANTS_RE, (ch) => VARIANT_FOLD[ch] ?? "c");

const foldVariantsAndGamma = (text) =>
  text.replace(FOLD_VARIANTS_AND_GAMMA_RE, (ch) => VARIANT_FOLD_AND_GAMMA[ch] ?? "c");

const isLatinLetter = (ch) => ch.length === 1 && LATIN_LETTER_RE.test(ch);

const hasLatinLetter = (text) => LATIN_LETTER_RE.test(text);

function splitEdgePunctuation(word) {
  let start = 0;
  let end = word.length;
  while (start < end && EDGE_PUNCTUATION.has(word[start])) {
    start += 1;
  }
  while (end > start && EDGE_PUNCTUATION.has(word[end - 1])) {
    end -= 1;
  }
  return [word.slice(0, start), word.slice(start, end), word.slice(end)];
}

export function isTifinagh(text) {
  return TIFINAGH_RE.test(text);
}

export function detectScript(text) {
  if (TIFINAGH_RE.test(text)) return "tifinagh";
  if (ARABIC_RE.test(text)) return "arabic";
  return "latin";
}

export function scriptRatios(text) {
  const normalized = text.normalize("NFC");
  let total = 0;
  let tifinagh = 0;
  let latin = 0;
  let arabic = 0;
  for (const ch of normalized) {
    const code = ch.codePointAt(0);
    const isTif = code >= 0x2D30 && code <= 0x2D7F;
    const isArab = (code >= 0x0600 && code <= 0x06FF) || (code >= 0x0750 && code <= 0x077F);
    const isLat = isLatinLetter(ch);
    if (isTif || isArab || isLat || LETTER_RE.test(ch)) {
      total += 1;
    }
    if (isTif) tifinagh += 1;
    if (isLat) latin += 1;
    if (isArab) arabic += 1;
  }
  const denom = Math.max(1, total);
  return {
    tifinagh: tifinagh / denom,
    latin: latin / denom,
    arabic: arabic / denom,
  };
}

export function tifinaghToLatinStrict(text, { useGh = false } = {}) {
  const normalized = text.normalize("NFC");
  if (NON_STRICT_TIFINAGH_RE.test(normalized)) return null;
  return normalized.replace(TIFINAGH_CHAR_GLOBAL_RE, (ch) =>
    useGh && ch === "ⵖ" ? "gh" : TIFINAGH_TO_LATIN[ch],
  );
}

export function latinToTifinaghStrict(text, { dropSchwa = true } = {}) {
  const normalized = foldVariants(text.normalize("NFC")).toLowerCase();
  if (NON_STRICT_LATIN_RE.test(normalized)) return null;
  const table = dropSchwa ? LATIN_TO_TIFINAGH_DROP : LATIN_TO_TIFINAGH_KEEP;
  return normalized.replace(LATIN_TO_TIFINAGH_RE, (tok) => table[tok]);
}

export function canonicalLatin(text, { dropSchwa = true } = {}) {
  const normalized = text.normalize("NFC").toLowerCase();
  if (dropSchwa) {
    return normalized.replace(CANONICAL_DROP_RE, (ch) => CANONICAL_DROP_SCHWA[ch]);
  }
  return normalized.replace(CANONICAL_KEEP_RE, (ch) => CANONICAL_BASE[ch]);
}

export function arabicToLatin(text) {
  return text
    .normalize("NFC")
    .replace(ARABIC_GLOBAL_RE, (ch) => ARABIC_TO_LATIN_AND_DIACRITICS[ch] ?? ch);
}

export function toLatin(text) {
  let normalized = text.normalize("NFC").trim();
  if (!normalized) return "";
  if (TIFINAGH_RE.test(normalized)) {
    const strict = !NON_STRICT_TIFINAGH_RE.test(normalized);
    normalized = normalized.replace(TIFINAGH_CHAR_GLOBAL_RE, (ch) =>
      ch === "ⵖ" ? "gh" : TIFINAGH_TO_LATIN[ch],
    );
    if (strict) return normalized;
  }
  if (ARABIC_RE.test(normalized)) {
    normalized = normalized.replace(
      ARABIC_GLOBAL_RE,
      (ch) => ARABIC_TO_LATIN_AND_DIACRITICS[ch] ?? ch,
    );
  }
  return foldVariantsAndGamma(normalized);
}

export function toTifinagh(text, { dropSchwa = true } = {}) {
  const normalized = text.normalize("NFC").trim();
  if (!normalized) return "";
  if (TIFINAGH_RE.test(normalized) && !ARABIC_RE.test(normalized) && !hasLatinLetter(normalized)) {
    return normalized;
  }
  const latin = toLatin(normalized);
  const table = dropSchwa ? LATIN_TO_TIFINAGH_DROP : LATIN_TO_TIFINAGH_KEEP;
  return latin.toLowerCase().replace(LATIN_TO_TIFINAGH_RE, (tok) => table[tok]);
}

function latinSegmentToArabic(segment, { arabizi = false } = {}) {
  const w = segment.toLowerCase();
  const out = [];
  const n = w.length;
  for (let i = 0; i < n; ) {
    if (i === 0) {
      const ch0 = w[0];
      if (ch0 === "i") {
        out.push("إ");
        if (n > 1) out.push("ي");
        i = 1;
        continue;
      }
      if (ch0 === "u" || ch0 === "o") {
        out.push("أ");
        if (n > 1) out.push("و");
        i = 1;
        continue;
      }
      if (ch0 === "a") {
        if (n > 1 && w[1] === "a") {
          out.push("آ");
          i = 2;
        } else {
          out.push("أ");
          i = 1;
        }
        continue;
      }
    }
    const pair = i + 1 < n ? w.slice(i, i + 2) : "";
    let mapped;
    if (pair && pair in LATIN_DIGRAPHS_TO_ARABIC) {
      mapped = LATIN_DIGRAPHS_TO_ARABIC[pair];
      i += 2;
    } else {
      const ch = w[i];
      mapped =
        arabizi && ch in ARABIZI_TO_ARABIC
          ? ARABIZI_TO_ARABIC[ch]
          : ch in LATIN_TO_ARABIC
            ? LATIN_TO_ARABIC[ch]
            : ch;
      i += 1;
    }
    for (let j = 0; j < mapped.length; j += 1) {
      const mch = mapped[j];
      if (
        out.length &&
        out[out.length - 1] === mch &&
        mch !== "ا" &&
        mch !== "و" &&
        mch !== "ي" &&
        ARABIC_RE.test(mch)
      ) {
        continue;
      }
      out.push(mch);
    }
  }
  return out.join("");
}

function latinWordToArabic(word, { arabizi = false } = {}) {
  if (!word) return "";
  const [prefix, core, suffix] = splitEdgePunctuation(word);
  if (!core) return word;
  const converted = core.includes("-")
    ? core
        .split(HYPHEN_SPLIT_RE)
        .map((part) => (!part || part[0] === "-" ? part : latinSegmentToArabic(part, { arabizi })))
        .join("")
    : latinSegmentToArabic(core, { arabizi });
  return prefix + converted + suffix;
}

export function toArabic(text, { arabizi = false } = {}) {
  const normalized = text.normalize("NFC").trim();
  if (!normalized) return "";
  if (ARABIC_RE.test(normalized) && !TIFINAGH_RE.test(normalized) && !hasLatinLetter(normalized)) {
    return normalized;
  }
  const latin = toLatin(normalized);
  return latin
    .split(WHITESPACE_SPLIT_RE)
    .map((part) => (!part || WHITESPACE_ONLY_RE.test(part) ? part : latinWordToArabic(part, { arabizi })))
    .join("");
}

export function convert(text, script = "tifinagh", options = {}) {
  const target = String(script || "tifinagh").trim().toLowerCase();
  if (target === "tifinagh") return toTifinagh(text, options);
  if (target === "latin") return toLatin(text);
  if (target === "arabic") return toArabic(text, options);
  throw new RangeError(`Unsupported Tamazight script: ${script} (expected tifinagh|latin|arabic)`);
}

export function allScripts(text, options = {}) {
  return {
    latin: toLatin(text),
    tifinagh: toTifinagh(text, options),
    arabic: toArabic(text, options),
  };
}

export function annotateTifinagh(text) {
  return text.replace(TIFINAGH_RUN_RE, (run) => {
    const latin = tifinaghToLatinStrict(run, { useGh: true });
    return latin ? `${run} [${latin}]` : run;
  });
}
