using System.IO;
using UnityEditor;
using UnityEngine;

namespace Voyage.EditorTools
{
    /// <summary>Import rules for everything under Assets/Voyage, so nobody sets them by hand.</summary>
    public sealed class Importers : AssetPostprocessor
    {
        bool Ours => assetPath.StartsWith("Assets/Voyage/");
        void OnPreprocessModel()
        {
            if (!Ours) return; var m = (ModelImporter)assetImporter; m.materialImportMode = ModelImporterMaterialImportMode.None; m.animationType = ModelImporterAnimationType.None; m.importAnimation = false; m.importCameras = false; m.importLights = false; m.isReadable = true; m.meshCompression = ModelImporterMeshCompression.Off;
            m.importNormals = ModelImporterNormals.Import; m.importTangents = ModelImporterTangents.CalculateMikk; m.indexFormat = ModelImporterIndexFormat.Auto; m.useFileScale = true; m.weldVertices = true; m.preserveHierarchy = true; m.generateSecondaryUV = false;
        }
        void OnPreprocessTexture()
        {
            if (!Ours) return; var t = (TextureImporter)assetImporter; string f = Path.GetFileNameWithoutExtension(assetPath).ToLowerInvariant(); if (f.EndsWith("_nor")) t.textureType = TextureImporterType.NormalMap; else if (f.EndsWith("_arm") || f.EndsWith("_mask") || f.EndsWith("_data")) t.sRGBTexture = false; t.maxTextureSize = Mathf.Min(t.maxTextureSize, 2048); t.mipmapEnabled = !assetPath.Contains("/UI/"); if (assetPath.Contains("/UI/")) { t.alphaIsTransparency = true; t.npotScale = TextureImporterNPOTScale.None; }
        }
        void OnPreprocessAudio() { if (!Ours) return; var a = (AudioImporter)assetImporter; bool music = assetPath.Contains("/Music/") || assetPath.Contains("/Loop"); var s = a.defaultSampleSettings; s.loadType = music ? AudioClipLoadType.Streaming : AudioClipLoadType.DecompressOnLoad; s.compressionFormat = music ? AudioCompressionFormat.Vorbis : AudioCompressionFormat.ADPCM; s.quality = 0.6f; a.defaultSampleSettings = s; }
    }

    /// <summary>Builds the texture arrays of the shared Surface material from Art/Textures/Surface/NN_name_{diff,nor,arm}.jpg (order = layer).</summary>
    public static class SurfaceArrays
    {
        const string Src = "Assets/Voyage/Art/Textures/Surface", Dst = "Assets/Voyage/Resources/Voyage/Kit"; const int N = 1024, Layers = 32;
        [MenuItem("Voyage/3. 재질 묶음 다시 만들기")]
        public static string Build()
        {
            Directory.CreateDirectory(Dst); string log = ""; var mat = AssetDatabase.LoadAssetAtPath<Material>(Dst + "/Surface.mat"); if (!mat) { mat = new Material(Shader.Find("Voyage/Surface")) { enableInstancing = true }; AssetDatabase.CreateAsset(mat, Dst + "/Surface.mat"); }
            foreach (var kind in new[] { "diff", "nor", "arm" })
            {
                bool srgb = kind == "diff"; var arr = new Texture2DArray(N, N, Layers, srgb ? TextureFormat.DXT1 : kind == "nor" ? TextureFormat.DXT5 : TextureFormat.DXT1, true, !srgb) { name = "Surface_" + kind, wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Trilinear, anisoLevel = 8 };
                for (int l = 0; l < Layers; l++)
                {
                    var files = Directory.Exists(Src) ? Directory.GetFiles(Src, l.ToString("00") + "_*_" + kind + ".jpg") : new string[0]; var t = new Texture2D(N, N, TextureFormat.RGBA32, true, !srgb); if (files.Length > 0) { var raw = new Texture2D(2, 2, TextureFormat.RGBA32, false, !srgb); raw.LoadImage(File.ReadAllBytes(files[0])); if (raw.width != N || raw.height != N) { var rt = RenderTexture.GetTemporary(N, N, 0, RenderTextureFormat.ARGB32, srgb ? RenderTextureReadWrite.sRGB : RenderTextureReadWrite.Linear); Graphics.Blit(raw, rt); RenderTexture.active = rt; t.ReadPixels(new Rect(0, 0, N, N), 0, 0); RenderTexture.active = null; RenderTexture.ReleaseTemporary(rt); } else t.SetPixels32(raw.GetPixels32()); Object.DestroyImmediate(raw); }
                    else { Color a = Flat(l, kind); var px = new Color[N * N]; for (int i = 0; i < px.Length; i++) { px[i] = a; if (l == 28 && kind == "diff") px[i] *= 0.8f + 0.2f * Mathf.Sin((i % N + i / N) * 0.19f); } t.SetPixels(px); }
                    if (kind == "nor") { var p = t.GetPixels32(); for (int i = 0; i < p.Length; i++) { byte x = p[i].r; p[i] = new Color32(255, p[i].g, 255, x); } t.SetPixels32(p); } // DXT5nm layout read by UnpackNormal
                    t.Apply(true); EditorUtility.CompressTexture(t, arr.format, TextureCompressionQuality.Normal); for (int m = 0; m < arr.mipmapCount; m++) Graphics.CopyTexture(t, 0, m, arr, l, m); var src = t; for (int m = 0; m < arr.mipmapCount; m++) arr.SetPixelData(src.GetPixelData<byte>(m), m, l); Object.DestroyImmediate(t);
                }
                arr.Apply(false, false); string path = $"{Dst}/Surface_{kind}.asset"; var old = AssetDatabase.LoadAssetAtPath<Texture2DArray>(path); if (old) { EditorUtility.CopySerialized(arr, old); arr = old; } else AssetDatabase.CreateAsset(arr, path); log += path + " ";
            }
            AssetDatabase.SaveAssets(); return log;
        }
        static Color Flat(int l, string kind)
        {
            if (kind == "nor") return new Color(0.5f, 0.5f, 1); switch (l) { case 24: return kind == "diff" ? new Color(0.10f, 0.13f, 0.16f) : new Color(1, 0.12f, 0); case 26: return kind == "diff" ? new Color(0.20f, 0.20f, 0.21f) : new Color(1, 0.55f, 0.8f); case 27: return kind == "diff" ? new Color(0.72f, 0.52f, 0.22f) : new Color(1, 0.35f, 1); case 28: return kind == "diff" ? new Color(0.55f, 0.45f, 0.30f) : new Color(1, 0.9f, 0); case 29: return kind == "diff" ? new Color(0.36f, 0.22f, 0.13f) : new Color(1, 0.6f, 0); case 30: return kind == "diff" ? new Color(0.78f, 0.56f, 0.43f) : new Color(1, 0.6f, 0); default: return kind == "diff" ? new Color(0.5f, 0.5f, 0.5f) : new Color(1, 0.75f, 0); }
        }
        /// <summary>The arrays are not in git (180 MB). They are made once from the photos when the project is opened.</summary>
        [InitializeOnLoadMethod] static void OnLoad() => EditorApplication.delayCall += () => { if (!EditorApplication.isPlayingOrWillChangePlaymode && !File.Exists(Dst + "/Surface_nor.asset") && Shader.Find("Voyage/Surface")) Debug.Log("재질 묶음을 만들었습니다: " + Build()); };
    }
}
