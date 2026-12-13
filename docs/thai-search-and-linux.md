# Thai Search Fix & Linux/Proton Input Setup

This document covers two issues that affect searching in Thai inside Stacklands and how they are resolved.

## 1. Ideas Search Filtering Fix (Mod Patch)

### Cause
Stacklands filters the Ideas list in `GameScreen.KnowledgeMatchesSearch`. Before matching, it checks `GameScreen.ShouldKeepAccents()`:
- Built-in non-Latin languages return `true` and skip accent stripping.
- Custom languages loaded via New Language Loader (including Thai) return `false`, so the game runs `RemoveAccents()` on both the idea name and the search query.
- `RemoveAccents()` strips Thai characters down to an empty string (`""`), causing `Contains("")` to return `true` for every idea (no filtering at all).

### Fix
`src/StacklandsThaiFont/ThaiFontMod.cs` applies a Harmony prefix patch to `GameScreen.KnowledgeMatchesSearch`:
- When the search term contains any Thai character (`\u0E00`–`\u0E7F`), it bypasses `RemoveAccents()` and performs a space-stripped, case-insensitive ordinal match (`StringComparison.OrdinalIgnoreCase`) against `knowledge.KnowledgeName`.
- Non-Thai searches fall through to the original game logic unchanged.

### Rebuilding `StacklandsThaiFont.dll`
If you modify `src/StacklandsThaiFont/ThaiFontMod.cs`, rebuild the DLL and copy it into `mod/`. See [`docs/publishing.md`](publishing.md#1-compile-the-c-font-loader-when-c-code-changes) for building directly with a local .NET SDK, or use Podman/Docker with the .NET 8 SDK:

```bash
podman run --rm \
  -v "$PWD":/repo \
  -v "$HOME/.local/share/Steam/steamapps/common/Stacklands/Stacklands_Data/Managed":/managed:ro \
  mcr.microsoft.com/dotnet/sdk:8.0 \
  dotnet build /repo/src/StacklandsThaiFont/StacklandsThaiFont.csproj -c Release -p:StacklandsManagedDir=/managed

cp src/StacklandsThaiFont/bin/Release/netstandard2.1/StacklandsThaiFont.dll mod/StacklandsThaiFont.dll
python3 tools/build_mod.py
```

---

## 2. Typing Thai on Linux / Steam Deck (Proton)

### Cause
When running Stacklands via **Proton** on Linux, typing Thai characters into the search box may produce `???` even though Thai text renders properly and copy-pasting Thai works. This happens because:
1. The host system does not have the `th_TH.UTF-8` locale generated.
2. Steam's Linux Runtime (`pressure-vessel`) ignores standard `LANG`/`LC_ALL` launch options unless passed via `HOST_LC_ALL`.

*(Windows players do not need this workaround.)*

### Fix
1. **Generate the `th_TH.UTF-8` locale** on your Linux system (Arch/EndeavourOS/Omarchy example):
   ```bash
   sudo sed -i 's/^#th_TH.UTF-8 UTF-8/th_TH.UTF-8 UTF-8/' /etc/locale.gen
   sudo locale-gen
   ```
   Verify it is available:
   ```bash
   locale -a | grep -i th_TH
   ```

2. **Set Steam Launch Options** for Stacklands (**Properties → General → Launch Options**):
   ```bash
   HOST_LC_ALL=th_TH.UTF-8 %command%
   ```

3. **Restart Stacklands** and type Thai directly in the Ideas search box.
