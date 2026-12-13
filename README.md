# Stacklands Thai Language Mod

An open-source Thai language pack for **Stacklands**, built for [Stacklands New Language Loader](https://steamcommunity.com/sharedfiles/filedetails/?id=3022323444) (Steam Workshop ID `3022323444`). It renders Thai text using the **Kanit** font loaded at runtime via a lightweight C# plugin (`StacklandsThaiFont.dll`) — no external `.exe` patching required.

## Directory Overview

- `mod/` — Mod metadata, localization files, compiled font plugin (`StacklandsThaiFont.dll`), and bundled font assets.
- `src/` — C# source code for `StacklandsThaiFont` (runtime Kanit font loader and Thai Ideas search fix).
- `source/` — Extracted source strings and translation working files (`source/thai.tsv`).
- `tools/` — Python scripts for importing, validating TSV localization tables, and building the mod package.
- `fonts/` — Source Kanit font files and SIL OFL 1.1 license (`OFL.txt`).
- `docs/` — Documentation, translation guidelines, and publishing/troubleshooting notes.
- `tests/` — Unit tests for validation and build tooling.
- `unity/Assets/Editor/` — Legacy Unity Editor scripts for generating a TextMeshPro font AssetBundle.

## Quick Start

Run the test suite:

```bash
python3 -m unittest discover -s tests -v
```

Validate the translation source TSV file:

```bash
python3 tools/validate_tsv.py source/thai.tsv
```

Build the mod package:

```bash
python3 tools/build_mod.py
```

## Documentation

- [docs/glossary.md](docs/glossary.md) — Thai translation glossary and terminology guidelines.
- [docs/font-bundle.md](docs/font-bundle.md) — Legacy guide for building a Kanit TextMeshPro font AssetBundle in Unity.
- [docs/nll-schema.md](docs/nll-schema.md) — New Language Loader mod structure and TSV schema.
- [docs/publishing.md](docs/publishing.md) — Local testing and Steam Workshop publishing checklist.
- [docs/thai-search-and-linux.md](docs/thai-search-and-linux.md) — Thai Ideas search fix and Linux/Proton typing setup.

## Contributing & Licensing

Contributions to translations, tooling, and documentation are welcome via pull requests and issues.

- Mod scripts, metadata, and translations are licensed under the **MIT License** (see [LICENSE](LICENSE)).
- Bundled fonts in `fonts/` are licensed separately under the **SIL Open Font License 1.1** (`fonts/OFL.txt`).
