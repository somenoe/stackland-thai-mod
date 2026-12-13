using System;
using System.Collections.Generic;
using System.IO;
using HarmonyLib;
using TMPro;
using UnityEngine;

namespace StacklandsThaiFont
{
    public class ThaiFontMod : Mod
    {
        private TMP_FontAsset _thaiFontAsset;
        private Harmony _harmony;

        private void Awake()
        {
            try
            {
                _harmony = new Harmony("stacklands_thai");
                _harmony.PatchAll(typeof(ThaiFontMod).Assembly);
                foreach (TMP_Text text in Resources.FindObjectsOfTypeAll<TMP_Text>())
                {
                    ThaiMarkRendering.Attach(text);
                }
                Logger.Log("[StacklandsThai] Patched Thai search and stacked mark rendering.");
            }
            catch (Exception ex)
            {
                Logger.LogError($"[StacklandsThai] Failed to apply Harmony patches: {ex}");
            }

            try
            {
                string ttfPath = System.IO.Path.Combine(this.Path, "Kanit-Regular.ttf");
                if (!File.Exists(ttfPath))
                {
                    Logger.LogError($"[StacklandsThai] Font file not found: {ttfPath}");
                    return;
                }

                Font osFont = new Font(ttfPath);
                _thaiFontAsset = TMP_FontAsset.CreateFontAsset(osFont);
                if (_thaiFontAsset == null)
                {
                    Logger.LogError("[StacklandsThai] TMP_FontAsset.CreateFontAsset returned null.");
                    return;
                }

                _thaiFontAsset.name = "Kanit-Regular SDF (Runtime)";
                UnityEngine.Object.DontDestroyOnLoad(_thaiFontAsset);

                RegisterFallback(_thaiFontAsset);
                Logger.Log("[StacklandsThai] Loaded Kanit-Regular.ttf and registered as TMP fallback font.");
            }
            catch (Exception ex)
            {
                Logger.LogError($"[StacklandsThai] Failed to load Thai font: {ex}");
            }
        }

        public override void Ready()
        {
            base.Ready();
            if (_thaiFontAsset != null)
            {
                RegisterFallback(_thaiFontAsset);
            }
        }

        private static void RegisterFallback(TMP_FontAsset thaiFont)
        {
            if (TMP_Settings.fallbackFontAssets != null && !TMP_Settings.fallbackFontAssets.Contains(thaiFont))
            {
                TMP_Settings.fallbackFontAssets.Add(thaiFont);
            }

            foreach (TMP_FontAsset existing in Resources.FindObjectsOfTypeAll<TMP_FontAsset>())
            {
                if (existing == null || existing == thaiFont)
                {
                    continue;
                }
                if (existing.fallbackFontAssetTable == null)
                {
                    existing.fallbackFontAssetTable = new List<TMP_FontAsset>();
                }
                if (!existing.fallbackFontAssetTable.Contains(thaiFont))
                {
                    existing.fallbackFontAssetTable.Add(thaiFont);
                }
            }
        }

        [HarmonyPatch]
        private static class ThaiMarkRendering
        {
            private static IEnumerable<System.Reflection.MethodBase> TargetMethods()
            {
                yield return AccessTools.DeclaredMethod(typeof(TextMeshProUGUI), "OnEnable");
                yield return AccessTools.DeclaredMethod(typeof(TextMeshPro), "OnEnable");
            }

            private static void Postfix(TMP_Text __instance) => Attach(__instance);

            internal static void Attach(TMP_Text text)
            {
                text.OnPreRenderText -= StackAboveMarks;
                text.OnPreRenderText += StackAboveMarks;
            }

            private static bool IsAboveMark(char c) =>
                c == '\u0E31' || (c >= '\u0E34' && c <= '\u0E37') || (c >= '\u0E47' && c <= '\u0E4E');

            private static bool CanStack(in TMP_CharacterInfo mark, in TMP_CharacterInfo support) =>
                support.isVisible && mark.lineNumber == support.lineNumber && mark.fontAsset == support.fontAsset;

            private static float InkHeight(in TMP_CharacterInfo glyph) => glyph.textElement.glyph.metrics.height * glyph.scale;

            // The ink and padded SDF quad share a vertical midpoint.
            private static float CenterY(in TMP_CharacterInfo glyph) => (glyph.topLeft.y + glyph.bottomLeft.y) * 0.5f;

            private static void StackAboveMarks(TMP_TextInfo info)
            {
                const float gapRatio = 0.55f;
                float previousLift = 0f;
                for (int i = 1; i < info.characterCount; i++)
                {
                    float supportLift = previousLift;
                    previousLift = 0f;
                    ref TMP_CharacterInfo mark = ref info.characterInfo[i];
                    if (!IsAboveMark(mark.character) || !mark.isVisible)
                        continue;

                    float markHeight = InkHeight(mark);
                    float markBottom = CenterY(mark) - markHeight * 0.5f;
                    float lift = 0f;
                    ref TMP_CharacterInfo previous = ref info.characterInfo[i - 1];
                    if (IsAboveMark(previous.character) && CanStack(mark, previous))
                    {
                        float height = InkHeight(previous);
                        // Thin vowels like sara i still need clearance for a taller mark.
                        float gap = Math.Max(height, markHeight) * gapRatio;
                        lift = CenterY(previous) + supportLift + height * 0.5f + gap - markBottom;
                    }

                    // In น้ำ the nikhahit is part of the following sara am glyph.
                    // Its top supplies the clearance without splitting the glyph or changing text indices.
                    if (mark.character >= '\u0E48' && mark.character <= '\u0E4B' && i + 1 < info.characterCount)
                    {
                        ref TMP_CharacterInfo next = ref info.characterInfo[i + 1];
                        if (next.character == '\u0E33' && CanStack(mark, next))
                        {
                            float amTop = CenterY(next) + InkHeight(next) * 0.5f;
                            lift = Math.Max(lift, amTop + markHeight * gapRatio - markBottom);
                        }
                    }

                    if (lift <= 0f)
                        continue;

                    Vector3[] vertices = info.meshInfo[mark.materialReferenceIndex].vertices;
                    for (int vertex = mark.vertexIndex; vertex < mark.vertexIndex + 4; vertex++)
                        vertices[vertex].y += lift;
                    previousLift = lift;
                }
            }
        }

        [HarmonyPatch(typeof(GameScreen), "KnowledgeMatchesSearch")]
        private static class GameScreenKnowledgeMatchesSearchPatch
        {
            private static bool Prefix(IKnowledge knowledge, string searchTerm, ref bool __result)
            {
                if (string.IsNullOrEmpty(searchTerm) || !ContainsThai(searchTerm))
                {
                    return true;
                }

                string name = knowledge?.KnowledgeName;
                if (string.IsNullOrEmpty(name))
                {
                    __result = false;
                    return false;
                }

                string normalizedName = name.Replace(" ", "");
                string normalizedSearch = searchTerm.Replace(" ", "");
                __result = normalizedName.IndexOf(normalizedSearch, StringComparison.OrdinalIgnoreCase) >= 0;
                return false;
            }

            private static bool ContainsThai(string text)
            {
                for (int i = 0; i < text.Length; i++)
                {
                    char c = text[i];
                    if (c >= '\u0E00' && c <= '\u0E7F')
                    {
                        return true;
                    }
                }
                return false;
            }
        }
    }
}
