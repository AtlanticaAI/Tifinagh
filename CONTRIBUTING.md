# Contributing to `atlantica-tifinagh`

We welcome contributions from Moroccan Amazigh linguists, Tachelhit / Tarifit / Central Atlas / Standard Amazigh speakers, and NLP engineers.

## Keeping Python and JavaScript in sync

`atlantica-tifinagh` ships identical deterministic conversion rules in both Python (`atlantica_tifinagh/`) and zero-dependency JavaScript/TypeScript (`js/src/index.mjs`). Any orthographic rule change should update both runtimes and their unit tests:

```bash
# Python tests (zero dependencies)
python3 -m unittest discover -s tests -v

# JavaScript / TypeScript tests (zero dependencies)
cd js && npm test
```

Both suites check `tests/parity.json`. Add a case there when you change a rule.

All contributions are licensed under the [Apache License 2.0](LICENSE). For institutional or linguistic collaborations, contact `contact@atlantica.ma`.
