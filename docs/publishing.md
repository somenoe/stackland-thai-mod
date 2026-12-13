# Local Testing & Steam Workshop Publishing

This guide covers testing the Stacklands Thai Language Mod locally and preparing a release for Steam Workshop.

## Local Testing

### 1. Compile the C# Font Loader (when C# code changes)

The mod loads `Kanit-Regular.ttf` at runtime via a C# plugin (`src/StacklandsThaiFont/StacklandsThaiFont.csproj`). If you modified anything under `src/StacklandsThaiFont/` (or are building from a clean checkout without `mod/StacklandsThaiFont.dll`), compile it with the .NET SDK:

```bash
dotnet build src/StacklandsThaiFont/StacklandsThaiFont.csproj -c Release
cp src/StacklandsThaiFont/bin/Release/netstandard2.1/StacklandsThaiFont.dll mod/
```

By default, `StacklandsThaiFont.csproj` references Stacklands' managed assemblies from:
```
~/.local/share/Steam/steamapps/common/Stacklands/Stacklands_Data/Managed
```
If Stacklands is installed elsewhere, override the path with `-p:StacklandsManagedDir=/path/to/Stacklands_Data/Managed`. If you do not have the .NET SDK installed locally, see [`docs/thai-search-and-linux.md`](thai-search-and-linux.md#rebuilding-stacklandsthaifontdll) for a Podman/Docker container build command.

### 2. Build the Distributable Mod Folder

```bash
python3 tools/build_mod.py --out dist/stacklands_thai
```

This validates `source/thai.tsv`, compiles it to `mod/localization.tsv` (falling back to English for any untranslated rows), and writes a clean, ready-to-load mod folder to `dist/stacklands_thai/`.

### 3. Copy to Stacklands' Local `Mods/` Folder

Copy the built `dist/stacklands_thai/` directory into your Stacklands local `Mods/` directory:

- **Windows:**
  ```
  %AppData%\..\LocalLow\sokpop\Stacklands\Mods\stacklands_thai\
  ```
  (Typically `C:\Users\<username>\AppData\LocalLow\sokpop\Stacklands\Mods\stacklands_thai\`.)
- **Linux / Steam Deck (Proton):**
  ```bash
  rm -rf ~/.local/share/Steam/steamapps/compatdata/1948280/pfx/drive_c/users/steamuser/AppData/LocalLow/sokpop/Stacklands/Mods/stacklands_thai
  cp -r dist/stacklands_thai ~/.local/share/Steam/steamapps/compatdata/1948280/pfx/drive_c/users/steamuser/AppData/LocalLow/sokpop/Stacklands/Mods/stacklands_thai
  ```
  (Adjust `~/.local/share/Steam` if your Steam library is mounted elsewhere; `1948280` is Stacklands' Steam App ID.)

### 4. Subscribe to New Language Loader

Subscribe to **[Stacklands New Language Loader](https://steamcommunity.com/sharedfiles/filedetails/?id=3022323444)** (Steam Workshop ID `3022323444`) on Steam Workshop.

### 5. Enable Mods and Switch Language In-Game

1. Launch Stacklands and open the **Mods** menu.
2. Enable both **New Language Loader** and **Thai Language (ภาษาไทย)**.
3. Open **Options → Language** and select **ภาษาไทย**.
4. Allow the game to restart so the Thai font plugin (`StacklandsThaiFont.dll`) and localization table are loaded cleanly.

### 6. In-Game Verification Checklist

- [ ] No missing glyph boxes (`□`) appear on menus, cards, quests, or tooltips.
- [ ] Thai vowels and tone marks (`่ ้ ๊ ๋ ั ิ ี ึ ื ุ ู`) are not clipped above or below lines.
- [ ] Stacked Thai marks are distinct: `พื้นฐาน` and `เนื้อย่าง` (`้` above `ื`), `สิทธิ์` (`์` above `ิ`), `ปลิ้น` (`้` above `ิ`), `กี่` (`่` above `ี`), and `น้ำ` (`้` above the dot in `ำ`).
- [ ] Card titles, descriptions, and button labels fit cleanly without awkward overflow.
- [ ] Placeholders and rich-text tags (`[count]`, `<one>/<other>`, `<color=...>`, etc.) render properly with no raw markup leaked to the UI.
- [ ] Check `Player.log` for mod loading, TSV parsing, or font plugin (`StacklandsThaiFont`) errors:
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
- [ ] Confirm `mod/StacklandsThaiFont.dll` and `mod/Kanit-Regular.ttf` are present and up to date.
- [ ] Confirm `mod/OFL.txt` (SIL Open Font License 1.1 attribution for Kanit, mirrored from `fonts/OFL.txt`) is included in the built package.
- [ ] Bump `version` in `mod/manifest.json` following semantic versioning.
- [ ] Build a clean package (`python3 tools/build_mod.py --out dist/stacklands_thai`) and verify it in-game using the checklist above.
- [ ] On the Steam Workshop item page, set **Stacklands New Language Loader** (`3022323444`) as a **Required Item**.
