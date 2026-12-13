using System;
using System.Collections.Generic;
using System.IO;
using TMPro;
using UnityEngine;

namespace StacklandsThaiFont
{
    public class ThaiFontMod : Mod
    {
        private TMP_FontAsset _thaiFontAsset;

        private void Awake()
        {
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
    }
}
