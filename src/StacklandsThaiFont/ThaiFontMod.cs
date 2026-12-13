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
                Logger.Log("[StacklandsThai] Patched GameScreen.KnowledgeMatchesSearch for Thai search.");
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
