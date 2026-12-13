# Stacklands Thai Language Mod

An open-source Thai language pack for **Stacklands**, built for [Stacklands New Language Loader](https://steamcommunity.com/sharedfiles/filedetails/?id=3022323444) (Steam Workshop ID `3022323444`). It renders Thai text using the **Kanit** font packaged as a Unity AssetBundle — no external `.exe` patching required.

## Directory Overview

- `mod/` — Mod metadata, localization files, and packaged mod assets.
- `source/` — Extracted source strings and translation working files.
- `tools/` — Python scripts for validating TSV localization tables and building the mod package.
- `fonts/` — Kanit font files and SIL OFL 1.1 license (`OFL.txt`).
- `docs/` — Documentation, translation guidelines, and font/AssetBundle build notes.
- `tests/` — Unit tests for validation and build tooling.
- `unity/Assets/Editor/` — Unity Editor scripts for generating the Thai font AssetBundle.

## Quick Start

Run the test suite:

```bash
python3 -m unittest discover -s tests -v
```

Validate localization TSV files:

```bash
python3 tools/validate_tsv.py
```

Build the mod package:

```bash
python3 tools/build_mod.py
```

## Documentation

- [docs/glossary.md](docs/glossary.md) — Thai translation glossary and terminology guidelines.
- [docs/font-bundle.md](docs/font-bundle.md) — Building the Kanit TextMeshPro font AssetBundle.
- [docs/nll-schema.md](docs/nll-schema.md) — New Language Loader mod structure and TSV schema.
- [docs/publishing.md](docs/publishing.md) — Local testing and Steam Workshop publishing checklist.
- [docs/thai-search-and-linux.md](docs/thai-search-and-linux.md) — Thai Ideas search fix and Linux/Proton typing setup.

## Contributing & Licensing

Contributions to translations, tooling, and documentation are welcome via pull requests and issues.

- Mod scripts, metadata, and translations are licensed under the **MIT License** (see [LICENSE](LICENSE)).
- Bundled fonts in `fonts/` are licensed separately under the **SIL Open Font License 1.1** (`fonts/OFL.txt`).
