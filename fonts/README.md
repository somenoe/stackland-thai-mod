# Fonts

This directory holds the source **Kanit** font files and license (`Kanit-Regular.ttf` and `OFL.txt`) for the Stacklands Thai Language Mod. Copies are bundled in `mod/` and loaded at runtime by `StacklandsThaiFont.dll`.

## Font Choice & Licensing

- **Font**: [Kanit](https://fonts.google.com/specimen/Kanit) by Cadson Demak
- **License**: **SIL Open Font License 1.1 (OFL-1.1)** — permits free commercial and non-commercial use, modification, and redistribution as long as the license text (`OFL.txt`) is included and the font is not sold by itself.

## Included Files

Both files from <https://fonts.google.com/specimen/Kanit> are checked into this directory (and mirrored in `mod/`):

- `Kanit-Regular.ttf`
- `OFL.txt`

If you need to update the font, replace both `fonts/Kanit-Regular.ttf` and `mod/Kanit-Regular.ttf` (along with `OFL.txt` if changed), then rebuild the mod package with `python3 tools/build_mod.py`.

*(For the legacy Unity AssetBundle workflow, see [`docs/font-bundle.md`](../docs/font-bundle.md).)*
