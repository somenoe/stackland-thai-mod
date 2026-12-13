using System.IO;
using UnityEditor;
using UnityEngine;

/// <summary>
/// Unity Editor utility to build the Thai TextMeshPro SDF font AssetBundle
/// for the Stacklands Thai Language Mod.
/// </summary>
public static class BuildFontBundle
{
    private const string BundleName = "kanit_thai.bundle";

    [MenuItem("Tools/Build Stacklands Thai Font Bundle")]
    public static void Build()
    {
        // Verify that at least one asset (e.g. Kanit-Regular SDF.asset) is assigned
        // to the expected AssetBundle name before running the build pipeline.
        string[] assignedAssets = AssetDatabase.GetAssetPathsFromAssetBundle(BundleName);
        if (assignedAssets == null || assignedAssets.Length == 0)
        {
            Debug.LogWarning(
                $"[BuildFontBundle] No assets are assigned to AssetBundle '{BundleName}'. " +
                "Select your generated 'Kanit-Regular SDF.asset' in the Project window, " +
                $"set its AssetBundle label at the bottom of the Inspector to '{BundleName}', " +
                "and run this menu item again."
            );
            return;
        }

        // Application.dataPath points to <repo>/unity/Assets.
        // Output directly into <repo>/mod so the mod folder is ready to package/test.
        string outputDir = Path.GetFullPath(Path.Combine(Application.dataPath, "..", "..", "mod"));
        if (!Directory.Exists(outputDir))
        {
            Directory.CreateDirectory(outputDir);
        }

        Debug.Log($"[BuildFontBundle] Building AssetBundle '{BundleName}' ({assignedAssets.Length} asset(s)) to: {outputDir}");

        AssetBundleManifest manifest = BuildPipeline.BuildAssetBundles(
            outputDir,
            BuildAssetBundleOptions.None,
            BuildTarget.StandaloneWindows64
        );

        string bundlePath = Path.Combine(outputDir, BundleName);
        if (manifest != null && File.Exists(bundlePath))
        {
            Debug.Log($"[BuildFontBundle] Success! Font AssetBundle written to: {bundlePath}");
        }
        else
        {
            Debug.LogError(
                $"[BuildFontBundle] Build finished, but '{bundlePath}' was not found. " +
                "Check the Console for Unity build errors."
            );
        }
    }
}
