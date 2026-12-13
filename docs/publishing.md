# Local Testing & Steam Workshop Publishing

This guide covers testing the Stacklands Thai Language Mod locally and preparing a release for Steam Workshop.

## Local Testing

### 1. Build the Distributable Mod Folder

```bash
python3 tools/build_mod.py --out dist/stacklands_thai
```

This validates `source/thai.tsv` and writes a clean, ready-to-load mod folder to `dist/stacklands_thai/`.

### 2. Copy to Stacklands' Local `Mods/` Folder

Copy the built `dist/stacklands_thai/` directory into your Stacklands local `Mods/` directory:

- **Windows:**
  ```
  %AppData%\..\LocalLow\sokpop\Stacklands\Mods\stacklands_thai\
  ```
  (Typically `C:\Users\<username>\AppData\LocalLow\sokpop\Stacklands\Mods\stacklands_thai\`.)
- **Linux / Steam Deck (Proton):**
  ```
  ~/.local/share/Steam/steamapps/compatdata/1948280/pfx/drive_c/users/steamuser/AppData/LocalLow/sokpop/Stacklands/Mods/stacklands_thai/
  ```
  (Adjust `~/.local/share/Steam` if your Steam library is mounted elsewhere; `1948280` is Stacklands' Steam App ID.)

### 3. Subscribe to New Language Loader

Subscribe to **[Stacklands New Language Loader](https://steamcommunity.com/sharedfiles/filedetails/?id=3022323444)** (Steam Workshop ID `3022323444`) on Steam Workshop.

### 4. Enable Mods and Switch Language In-Game

1. Launch Stacklands and open the **Mods** menu.
2. Enable both **New Language Loader** and **Thai Language (ภาษาไทย)**.
3. Open **Options → Language** and select **ภาษาไทย**.
4. Allow the game to restart so New Language Loader can load the custom Thai font AssetBundle (`kanit_thai.bundle`).

### 5. In-Game Verification Checklist

- [ ] No missing glyph boxes (`□`) appear on menus, cards, quests, or tooltips.
- [ ] Thai vowels and tone marks (`่ ้ ๊ ๋ ั ิ ี ึ ื ุ ู`) are not clipped above or below lines.
- [ ] Card titles, descriptions, and button labels fit cleanly without awkward overflow.
- [ ] Placeholders and rich-text tags (`[count]`, `<one>/<other>`, `<color=...>`, etc.) render properly with no raw markup leaked to the UI.
- [ ] Check `Player.log` for mod loading, TSV parsing, or AssetBundle errors:
  - **Windows:** `%AppData%\..\LocalLow\sokpop\Stacklands\Player.log`
  - **Linux / Proton:** `~/.local/share/Steam/steamapps/compatdata/1948280/pfx/drive_c/users/steamuser/AppData/LocalLow/sokpop/Stacklands/Player.log`

---

## Steam Workshop Publishing Checklist

Before uploading or updating the mod on Steam Workshop:

- [ ] Run the full unit test suite:
  ```bash
  python3 -m unittest discover -s tests -v
  ```
- [ ] Run strict TSV validation on the translation table:
  ```bash
  python3 tools/validate_tsv.py source/thai.tsv --strict
  ```
- [ ] Confirm `mod/kanit_thai.bundle` is present and up to date (see [`docs/font-bundle.md`](font-bundle.md)).
- [ ] Confirm `fonts/OFL.txt` (SIL Open Font License 1.1 attribution for Kanit) is included in the built package.
- [ ] Bump `version` in `mod/manifest.json` following semantic versioning.
- [ ] Build a clean package (`python3 tools/build_mod.py --out dist/stacklands_thai`) and verify it in-game using the checklist above.
- [ ] On the Steam Workshop item page, set **Stacklands New Language Loader** (`3022323444`) as a **Required Item**.
