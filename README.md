# Atlantica Tifinagh (`atlantica-tifinagh`)

**A fast, deterministic, zero-dependency 3-script Moroccan Tamazight converter for Python and JavaScript/TypeScript.**

Converts reliably across all three scripts used by Moroccan Tamazight speakers (Tachelhit, Tarifit, Central Atlas, and Standard Moroccan Amazigh):

- **IRCAM Neo-Tifinagh** (`ⵜⵉⴼⵉⵏⴰⵖ`, Unicode `U+2D30..U+2D7F`)
- **Moroccan Latin Tamazight** (`tamazight`, `azul fellawen`, everyday `gh`/`kh`/`ch` + academic `ɣ`/`ɛ`/`ḍ`/`ṛ`/`ṣ`/`ṭ`/`ẓ`)
- **Moroccan Arabic-script Tamazight** (`أزول فلاون`, `أمان`, `إيمازيغن`, `تگيت`)

Built and maintained by the [Atlantica Team](https://atlantica.ma) · Licensed under **Apache 2.0**.

---

## Why deterministic conversion?

Large language models and multilingual tokenizers routinely split Tifinagh code points into multi-byte fragments, misspell digraphs (`gh`, `kh`, `ch`), or hallucinate schwa `ⴻ` characters.

**`atlantica-tifinagh`** powers both the **Atlantica 1.0** Tifinagh reader layer (`annotate_tifinagh`) and **Atlantica ASR**'s 3-script Tamazight speech output (`latin`, `tifinagh`, `arabic`) with zero runtime dependencies and sub-millisecond latency.

### Orthographic rules

| Rule | Input | IRCAM Neo-Tifinagh | Moroccan Arabic |
|---|---|---|---|
| Digraphs | `gh`, `kh`, `ch` | `ⵖ`, `ⵅ`, `ⵛ` | `غ`, `خ`, `ش` |
| Schwa `e` | `fellawen` | `ⴼⵍⵍⴰⵡⵏ` (omitted by default; optional `--keep-schwa`) | `فلاون` |
| Labialization | `gʷ`, `kʷ` | `ⴳⵯ`, `ⴽⵯ` | `گو`, `كو` |
| Emphatics | `ḍ`, `ṛ`, `ṣ`, `ṭ`, `ẓ` | `ⴹ`, `ⵕ`, `ⵚ`, `ⵟ`, `ⵥ` | `ض`, `ر`, `ص`, `ط`, `ز` |
| Pharyngeals | `ḥ`, `ɛ` / `ʕ` | `ⵃ`, `ⵄ` | `ح`, `ع` |
| Word-initial vowels (Arabic) | `aman`, `imazighen`, `ul` | `ⴰⵎⴰⵏ`, `ⵉⵎⴰⵣⵉⵖⵏ`, `ⵓⵍ` | `أمان`, `إيمازيغن`, `أول` |
| ASR glyph folding | `ġ`, `ḫ`, `ε`, `š`, `ž` | Folded automatically before conversion | Folded automatically |
| Tarifit `ⵞ` | `ⴰⵞ` | Read as `č`; not part of the IRCAM set, so `č` is written `ⵛ` | `ش` |

**`sh` is ambiguous.** In Latin input it can be the sound `ⵛ` or `ⵙ` followed by `ⵀ`. Tifinagh output keeps the two letters (`ashelhi` gives `ⴰⵙⵀⵍⵀⵉ`), while Arabic output reads it as `ش` (`أشلهي`). Write `ch`, `c` or `š` for the sound (`achelhi` gives `ⴰⵛⵍⵀⵉ`).

---

## Python usage (zero dependencies, Python 3.10+)

```bash
git clone https://github.com/AtlanticaAI/Tifinagh.git
cd Tifinagh
pip install -e .
```

```python
from atlantica_tifinagh import all_scripts, annotate_tifinagh, to_arabic, to_latin, to_tifinagh

to_tifinagh("azul fellawen, manik a tgit?")
# 'ⴰⵣⵓⵍ ⴼⵍⵍⴰⵡⵏ, ⵎⴰⵏⵉⴽ ⴰ ⵜⴳⵉⵜ?'

to_latin("ⵜⴰⵎⴰⵣⵉⵖⵜ")
# 'tamazight'

to_arabic("azul fellawen")
# 'أزول فلاون'

all_scripts("aghrum")
# {'latin': 'aghrum', 'tifinagh': 'ⴰⵖⵔⵓⵎ', 'arabic': 'أغروم'}

# Annotate inline Tifinagh spans before sending prompts to an LLM
annotate_tifinagh("What does ⴰⵖⵔⵓⵎ mean?")
# 'What does ⴰⵖⵔⵓⵎ [aghrum] mean?'
```

### CLI

```bash
python3 -m atlantica_tifinagh "azul fellawen"
# Detected: latin
# Tifinagh: ⴰⵣⵓⵍ ⴼⵍⵍⴰⵡⵏ
# Latin:    azul fellawen
# Arabic:   أزول فلاون

echo "ⵜⴰⵎⴰⵣⵉⵖⵜ" | python3 -m atlantica_tifinagh --to latin
# tamazight

python3 -m atlantica_tifinagh --to all --json "manik a tgit?"
```

---

## JavaScript / TypeScript usage (zero dependencies, Node / Workers / Browser)

The `js/` package (`@atlantica/tifinagh`) mirrors the Python engine 1:1 with built-in TypeScript declarations (`index.d.ts`) and zero runtime dependencies:

```bash
# JSR (Node, Deno, Bun, Cloudflare Workers)
npx jsr add @atlantica/tifinagh
# or: deno add jsr:@atlantica/tifinagh
```

```js
import { allScripts, annotateTifinagh, toArabic, toLatin, toTifinagh } from "@atlantica/tifinagh";

toTifinagh("azul fellawen"); // "ⴰⵣⵓⵍ ⴼⵍⵍⴰⵡⵏ"
toLatin("ⵜⴰⵎⴰⵣⵉⵖⵜ");        // "tamazight"
toArabic("imazighen");       // "إيمازيغن"
allScripts("aghrum");        // { latin: "aghrum", tifinagh: "ⴰⵖⵔⵓⵎ", arabic: "أغروم" }
annotateTifinagh("ⴰⵎⴰⵏ");    // "ⴰⵎⴰⵏ [aman]"
```

---

## Running tests

```bash
# Python test suite
python3 -m unittest discover -s tests -v

# Node.js test suite
cd js && npm test
```

---

## Related open-source tools by Atlantica

- [`AtlanticaAI/CLI`](https://github.com/AtlanticaAI/CLI): Official `@atlantica/cli` command-line tool for Atlantica Chat, Speech, Batches, and offline Tifinagh conversion.
- [`AtlanticaAI/AMB`](https://github.com/AtlanticaAI/AMB): Atlantica Moroccan Benchmark (AMB), a zero-dependency evaluation harness & Darija/Tamazight benchmark suite.
- [Atlantica Platform & API](https://atlantica.ma): Sovereign Moroccan chat & speech API (Darija, Tamazight, Arabic, French) with Zero Data Retention.

## License

Apache License 2.0. Copyright 2026 Atlantica.
