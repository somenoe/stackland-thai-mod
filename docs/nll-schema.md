# NewLanguageLoader (v2.0+) Schema & Verification Notes

This document tracks the `NBKRedSpy/Stacklands-NewLanguageLoader` (v2.0+) mod contract used by this repository, distinguishing between confirmed details and fields that must be verified against the live upstream repository/wiki before release.

Upstream references:
- Repository: `https://github.com/NBKRedSpy/Stacklands-NewLanguageLoader`
- Wiki guide: `https://github.com/NBKRedSpy/Stacklands-NewLanguageLoader/wiki/Create-a-New-Language`

## 1. `mod/manifest.json`

| Field | Value in this repo | Status |
| --- | --- | --- |
| `id` | `"stacklands_thai"` | Confirmed (Stacklands standard) |
| `name` | `"Thai Language (ภาษาไทย)"` | Confirmed (Stacklands standard) |
| `author` | `"somenoe"` | Confirmed (Stacklands standard) |
| `version` | `"0.1.0"` | Confirmed (Stacklands standard) |
| `description` | `"Open-source Thai language pack for Stacklands with bundled Kanit font."` | Confirmed (Stacklands standard) |
| `dependencies` | `["NBKRedSpy.NewLanguageLoader"]` | **Verify upstream** — `NBKRedSpy.NewLanguageLoader` is cited in Stacklands modding docs, but confirm the exact `"id"` in `NBKRedSpy/Stacklands-NewLanguageLoader`'s own `manifest.json`. |

## 2. Language & Font Config (`mod/language_info.json`)

> **Needs upstream verification:** Public search snippets did not expose the exact config filename or JSON property names from `NBKRedSpy/Stacklands-NewLanguageLoader` v2.0+.

Current placeholder schema in `mod/language_info.json`:

```json
{
  "LanguageName": "ภาษาไทย",
  "ColumnName": "Thai",
  "LocalizationFile": "localization.tsv",
  "FontAssetBundle": "kanit_thai.bundle",
  "FontAssetName": "Kanit-Regular SDF"
}
```

Items to verify against the upstream `Create-a-New-Language` wiki and NLL source code:
1. **Filename**: Confirm whether NLL expects `language_info.json`, `config.json`, `language.json`, or fields inside `manifest.json`.
2. **JSON keys**: Confirm the exact key names and casing for:
   - Display name (`LanguageName`)
   - TSV column header (`ColumnName`)
   - TSV file path (`LocalizationFile`)
   - Custom Unity AssetBundle filename/path (`FontAssetBundle`, e.g., `kanit_thai.bundle`)
   - TextMeshPro font asset name inside the bundle (`FontAssetName`, e.g., `Kanit-Regular SDF`; NLL v2.0+ notes that asset lookup is case-insensitive)

## 3. `mod/localization.tsv`

- **Encoding**: UTF-8 (no BOM recommended, LF line endings)
- **Delimiter**: Tab (`\t`)
- **Columns**: `Term`, `Notes`, `English`, `Thai` (matches Stacklands `SokLoc` native TSV layout)
- **Verify upstream**: Confirm whether NLL expects the language column header to match `LanguageName` (`ภาษาไทย`) or an ASCII/English column name (`Thai`).
