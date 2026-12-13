# NewLanguageLoader (v2.0+) Schema & Verification Notes

This document tracks the `NBKRedSpy/Stacklands-NewLanguageLoader` (v2.0+) mod contract used by this repository.

Upstream references:
- Repository: `https://github.com/NBKRedSpy/Stacklands-NewLanguageLoader`
- Wiki guide: `https://github.com/NBKRedSpy/Stacklands-NewLanguageLoader/wiki/Create-a-New-Language`

## 1. `mod/manifest.json`

| Field | Value in this repo | Status |
| --- | --- | --- |
| `id` | `"stacklands_thai"` | Confirmed (Stacklands standard) |
| `name` | `"Thai Language (ภาษาไทย)"` | Confirmed (Stacklands standard) |
| `assembly` | `"StacklandsThaiFont.dll"` | Confirmed (runtime font & search plugin) |
| `author` | `"somenoe"` | Confirmed (Stacklands standard) |
| `version` | `"0.1.0"` | Confirmed (Stacklands standard) |
| `description` | `"Open-source Thai language pack for Stacklands with bundled Kanit font."` | Confirmed (Stacklands standard) |
| `dependencies` | `["Stacklands_NewLanguageLoader"]` | Confirmed (`NBKRedSpy/Stacklands-NewLanguageLoader` mod ID) |

## 2. Language Config (`mod/add-language-info.json`)

Schema used in `mod/add-language-info.json`:

```json
{
  "ColumnLanguageName": "Thai",
  "UnityLanguage": "Thai",
  "NativeDisplayName": "ภาษาไทย"
}
```

- `ColumnLanguageName`: Column header in `mod/localization.tsv` (`Thai`).
- `UnityLanguage`: Unity `SystemLanguage` enum name (`Thai`).
- `NativeDisplayName`: Display name shown in the in-game language selector (`ภาษาไทย`).

*(Thai font loading is handled at runtime by `StacklandsThaiFont.dll` using `mod/Kanit-Regular.ttf`, rather than through NLL AssetBundle fields.)*

## 3. `mod/localization.tsv`

- **Encoding**: UTF-8 (no BOM recommended, LF line endings)
- **Delimiter**: Tab (`\t`)
- **Columns**: `Term`, `Notes`, `English`, `Thai` (matches Stacklands `SokLoc` native TSV layout; the `Thai` column matches `ColumnLanguageName` in `mod/add-language-info.json`)
