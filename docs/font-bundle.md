# Building the Thai Font AssetBundle (`kanit_thai.bundle`) *(Legacy)*

> **Note (Legacy):** The mod no longer uses a Unity AssetBundle (`mod/kanit_thai.bundle`). It now loads `mod/Kanit-Regular.ttf` directly at runtime via the C# plugin `StacklandsThaiFont.dll` (`src/StacklandsThaiFont/`). See [`docs/publishing.md`](publishing.md#1-compile-the-c-font-loader-when-c-code-changes) for the current build workflow. This document is kept for historical reference.

Stacklands renders UI and card text with **TextMeshPro (TMP)**. Because the base game's bundled fonts do not include Thai glyphs, the original approach loaded a custom TextMeshPro SDF font AssetBundle (`mod/kanit_thai.bundle`) at runtime.

Follow the steps below to generate `mod/kanit_thai.bundle` using **Kanit** (SIL OFL 1.1).

---

## 1. Download the Kanit Font

1. Download **Kanit** from Google Fonts: <https://fonts.google.com/specimen/Kanit>
2. Extract the archive and copy the following files into the repository's `fonts/` directory (see `fonts/README.md`):
   - `fonts/Kanit-Regular.ttf`
   - `fonts/OFL.txt`

---

## 2. Open the Unity Project

1. Install and open **Unity 2021.3 LTS** (matching Stacklands' Unity engine version) via Unity Hub.
2. Open the `unity/` folder in this repository as a Unity project.
3. Ensure the **TextMeshPro** package (`com.unity.textmeshpro`) is installed via **Window > Package Manager** (if prompted, import TMP Essential Resources).
4. Copy `fonts/Kanit-Regular.ttf` into `unity/Assets/Fonts/Kanit-Regular.ttf` (create `unity/Assets/Fonts/` if it does not exist).

---

## 3. Generate the TextMeshPro SDF Font Asset

1. In Unity, open **Window > TextMeshPro > Font Asset Creator**.
2. Configure the generator with the following settings:
   - **Source Font File**: `Kanit-Regular` (`Assets/Fonts/Kanit-Regular.ttf`)
   - **Sampling Point Size**: `Custom Size` — `44` to `64` (start with `48` or `56`)
   - **Padding**: `5` to `9` (higher padding prevents clipping of Thai upper/lower vowels and tone marks such as `ิ ี ึ ื ุ ู ่ ้ ๊ ๋ ์`)
   - **Packing Method**: `Optimum`
   - **Atlas Resolution**: `1024 x 1024` (use `2048 x 2048` if any glyphs are reported missing or look cramped)
   - **Character Set**: `Unicode Range (Hex)`
   - **Character Sequence (Hex)**:
     ```
     0020-007E,0E00-0E7F,2000-206F,20AC,2190-21FF
     ```
     This covers Basic Latin (`0020-007E`), Thai (`0E00-0E7F`), General Punctuation (`2000-206F`), Euro sign (`20AC`), and Arrows (`2190-21FF`).
   - **Render Mode**: `SDFAA` (or `SDFAA_HINTED`)
3. Click **Generate Font Atlas** and verify in the preview that:
   - Zero Thai characters are listed under **Missing Characters**.
   - Upper vowels and tone marks are not clipped.
4. Click **Save** and save the asset as `unity/Assets/Fonts/Kanit-Regular SDF.asset`.

---

## 4. Assign the AssetBundle Label

1. Select `Assets/Fonts/Kanit-Regular SDF.asset` in the Unity **Project** window.
2. At the bottom of the **Inspector** (Asset Labels preview bar), click the **AssetBundle** dropdown.
3. Create and assign a new AssetBundle named exactly:
   ```
   kanit_thai.bundle
   ```
   *(Leave the variant dropdown set to `None`.)*

---

## 5. Build the AssetBundle

1. In Unity's top menu bar, run:
   **Tools > Build Stacklands Thai Font Bundle**
   *(Implemented in `unity/Assets/Editor/BuildFontBundle.cs`.)*
2. Check the Unity Console for:
   ```
   [BuildFontBundle] Success! Font AssetBundle written to: <repo>/mod/kanit_thai.bundle
   ```
3. Verify that `mod/kanit_thai.bundle` exists.
4. Unity also generates sidecar manifest files (`mod/kanit_thai.bundle.manifest`, `mod/mod`, `mod/mod.manifest`). These are not needed by the game at runtime and can be deleted or left ignored by `.gitignore`.
