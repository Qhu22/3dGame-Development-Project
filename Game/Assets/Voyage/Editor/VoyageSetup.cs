using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using Voyage.Game;

namespace Voyage.EditorTools
{
    /// <summary>Menu Voyage: one click prepares the project (scene, layers, build list, render settings).</summary>
    public static class VoyageSetup
    {
        public const string ScenePath = "Assets/Voyage/Scenes/Voyage.unity";
        static readonly string[] Layers = { "Ship", "Walker", "Trigger", "Terrain", "Town", "Projectile" };

        [MenuItem("Voyage/1. 프로젝트 준비")]
        public static string Run()
        {
            var log = new List<string>(); var tm = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/TagManager.asset")[0]); var l = tm.FindProperty("layers");
            foreach (var n in Layers) { bool has = false; for (int i = 0; i < l.arraySize; i++) has |= l.GetArrayElementAtIndex(i).stringValue == n; if (has) continue; for (int i = 8; i < l.arraySize; i++) if (string.IsNullOrEmpty(l.GetArrayElementAtIndex(i).stringValue)) { l.GetArrayElementAtIndex(i).stringValue = n; log.Add("layer " + n); break; } }
            tm.ApplyModifiedPropertiesWithoutUndo(); int walker = LayerMask.NameToLayer("Walker"), ship = LayerMask.NameToLayer("Ship"), proj = LayerMask.NameToLayer("Projectile"); if (walker > 0 && proj > 0) UnityEngine.Physics.IgnoreLayerCollision(walker, proj, true); if (ship > 0) UnityEngine.Physics.IgnoreLayerCollision(ship, ship, true);
            PlayerSettings.runInBackground = true; PlayerSettings.productName = "대항해시대 유럽"; PlayerSettings.colorSpace = ColorSpace.Linear; PlayerSettings.SetApiCompatibilityLevel(UnityEditor.Build.NamedBuildTarget.Standalone, ApiCompatibilityLevel.NET_Standard); PlayerSettings.gcIncremental = true;
            EditorSettings.enterPlayModeOptionsEnabled = false;
            if (!File.Exists(ScenePath))
            {
                Directory.CreateDirectory(Path.GetDirectoryName(ScenePath)); var s = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); new GameObject("Bootstrap").AddComponent<Bootstrap>(); EditorSceneManager.SaveScene(s, ScenePath); log.Add("scene");
            }
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(ScenePath, true) }; Pipeline(log); AssetDatabase.SaveAssets(); return string.Join(", ", log);
        }
        /// <summary>One render pipeline asset for the PC game: HDR, 4 shadow cascades, depth and colour copies for the water.</summary>
        static void Pipeline(List<string> log)
        {
            var a = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Settings/PC_RPAsset.asset"); if (!a) return; var o = new SerializedObject(a);
            void I(string n, int v) { var p = o.FindProperty(n); if (p != null) p.intValue = v; } void B(string n, bool v) { var p = o.FindProperty(n); if (p != null) p.boolValue = v; } void F(string n, float v) { var p = o.FindProperty(n); if (p != null) p.floatValue = v; }
            B("m_RequireDepthTexture", true); B("m_RequireOpaqueTexture", true); I("m_OpaqueDownsampling", 1); B("m_SupportsHDR", true); I("m_MSAA", 1); F("m_ShadowDistance", 340); I("m_ShadowCascadeCount", 4); I("m_MainLightShadowmapResolution", 4096); B("m_SoftShadowsSupported", true); I("m_AdditionalLightsRenderingMode", 1); B("m_AdditionalLightShadowsSupported", false); B("m_UseSRPBatcher", true);
            o.ApplyModifiedPropertiesWithoutUndo(); GraphicsSettings.defaultRenderPipeline = a; for (int i = 0; i < QualitySettings.count; i++) { var q = QualitySettings.GetQualityLevel(); QualitySettings.SetQualityLevel(i, false); QualitySettings.renderPipeline = a; QualitySettings.SetQualityLevel(q, false); } log.Add("pipeline");
        }
        [MenuItem("Voyage/2. 게임 장면 열기")] public static void Open() => EditorSceneManager.OpenScene(ScenePath);
    }

    /// <summary>Pictures and measurements from a running game, used by the automated checks.</summary>
    public static class Shot
    {
        /// <summary>Renders the game camera (and the screens on top) to a PNG. Works without a window.</summary>
        public static string Take(string path, int w = 1280, int h = 720, bool ui = true)
        {
            var cam = View.Cam; if (!cam) return "no camera"; var rt = RenderTexture.GetTemporary(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB); var old = cam.targetTexture; cam.targetTexture = rt; cam.Render(); cam.targetTexture = old;
            var a = RenderTexture.active; RenderTexture.active = rt; var t = new Texture2D(w, h, TextureFormat.RGB24, false); t.ReadPixels(new Rect(0, 0, w, h), 0, 0); t.Apply(); RenderTexture.active = a; RenderTexture.ReleaseTemporary(rt);
            if (ui) Overlay(t, w, h); Directory.CreateDirectory(Path.GetDirectoryName(path)); File.WriteAllBytes(path, t.EncodeToPNG()); Object.DestroyImmediate(t); return path;
        }
        /// <summary>UI Toolkit panels draw into this texture while a test asks for it.</summary>
        public static RenderTexture UiTarget;
        public static void CaptureUi(int w = 1280, int h = 720)
        {
            if (UiTarget == null || UiTarget.width != w || UiTarget.height != h) { UiTarget = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { name = "UiShot" }; UiTarget.Create(); }
            foreach (var d in Object.FindObjectsByType<UnityEngine.UIElements.UIDocument>()) if (d.panelSettings) { d.panelSettings.targetTexture = UiTarget; d.panelSettings.clearColor = true; d.panelSettings.colorClearValue = Color.clear; }
        }
        static void Overlay(Texture2D t, int w, int h)
        {
            if (UiTarget == null || UiTarget.width != w || UiTarget.height != h) return; var a = RenderTexture.active; RenderTexture.active = UiTarget; var u = new Texture2D(w, h, TextureFormat.RGBA32, false); u.ReadPixels(new Rect(0, 0, w, h), 0, 0); u.Apply(); RenderTexture.active = a;
            var x = t.GetPixels32(); var y = u.GetPixels32(); for (int i = 0; i < x.Length; i++) { int al = y[i].a; if (al == 0) continue; x[i].r = (byte)Mathf.Min(255, y[i].r + x[i].r * (255 - al) / 255); x[i].g = (byte)Mathf.Min(255, y[i].g + x[i].g * (255 - al) / 255); x[i].b = (byte)Mathf.Min(255, y[i].b + x[i].b * (255 - al) / 255); } t.SetPixels32(x); t.Apply(); Object.DestroyImmediate(u);
        }
    }
}
