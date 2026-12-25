using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Voyage.World
{
    /// <summary>The final image: tone curve, bloom for glitter and lamps, gentle grading by hour and weather. Built in code, no assets.</summary>
    public sealed class SkyPost
    {
        readonly GameObject go; readonly VolumeProfile p; readonly Tonemapping tone; readonly Bloom bloom; readonly ColorAdjustments col; readonly WhiteBalance wb; readonly Vignette vig; readonly SplitToning split; readonly LiftGammaGain lgg;
        /// <summary>Extra darkening for story moments, -1..1 stops. Reset to 0 after use.</summary>
        public static float Exposure;
        public SkyPost(Transform parent)
        {
            go = new GameObject("Post"); go.transform.SetParent(parent, false); var v = go.AddComponent<Volume>(); v.isGlobal = true; v.priority = 100; p = ScriptableObject.CreateInstance<VolumeProfile>(); p.hideFlags = HideFlags.DontSave; v.sharedProfile = p;
            tone = p.Add<Tonemapping>(true); tone.mode.value = TonemappingMode.Neutral; bloom = p.Add<Bloom>(true); bloom.highQualityFiltering.value = false; bloom.dirtIntensity.value = 0; bloom.maxIterations.value = 6; bloom.clamp.value = 24; col = p.Add<ColorAdjustments>(true); wb = p.Add<WhiteBalance>(true); vig = p.Add<Vignette>(true); vig.smoothness.value = 0.45f; vig.color.value = new Color(0.02f, 0.02f, 0.04f); vig.rounded.value = false; split = p.Add<SplitToning>(true); lgg = p.Add<LiftGammaGain>(true);
            var mb = p.Add<MotionBlur>(true); mb.intensity.value = 0; var ca = p.Add<ChromaticAberration>(true); ca.intensity.value = 0; var fg = p.Add<FilmGrain>(true); fg.intensity.value = 0; var dof = p.Add<DepthOfField>(true); dof.mode.value = DepthOfFieldMode.Off; var ld = p.Add<LensDistortion>(true); ld.intensity.value = 0; var fl = p.Add<ScreenSpaceLensFlare>(true); fl.intensity.value = 0;
        }
        public void Tick(float night, float clear)
        {
            var o = Options.I; bool hc = o.highContrast; float s = Env.Storm, grey = 1 - clear, low = Mathf.Clamp01(1 - Mathf.Abs(SkySystem.SunHeight - 0.02f) / 0.22f) * clear;
            bloom.threshold.value = Mathf.Lerp(1.15f, 0.75f, night); bloom.intensity.value = (hc ? 0.12f : Mathf.Lerp(0.22f, 0.5f, night)) + 0.10f * low; bloom.scatter.value = Mathf.Lerp(0.62f, 0.72f, Mathf.Max(night, Env.Fog)); bloom.tint.value = Color.Lerp(Color.white, new Color(1, 0.93f, 0.84f), night);
            col.postExposure.value = Exposure + 0.16f; col.contrast.value = (hc ? 18 : 9) - 5 * Env.Fog - 4 * night; col.saturation.value = Mathf.Lerp(6, -8, grey) - 14 * s + 4 * low; col.colorFilter.value = Color.white;
            wb.temperature.value = 5 * low - 4 * night - 4 * Env.Snow - 3 * s; wb.tint.value = 2 * low - 2 * s; vig.intensity.value = hc ? 0 : 0.17f + 0.08f * s;
            split.shadows.value = Color.Lerp(new Color(0.46f, 0.5f, 0.56f), new Color(0.42f, 0.48f, 0.60f), Mathf.Max(night, s)); split.highlights.value = Color.Lerp(new Color(0.52f, 0.5f, 0.47f), new Color(0.56f, 0.5f, 0.43f), low); split.balance.value = 0; float g = hc ? 0.06f * night : 0; lgg.gamma.value = new Vector4(1, 1, 1, g);
        }
        public void Dispose() { if (go) Object.Destroy(go); if (p) { foreach (var c in p.components) Object.Destroy(c); Object.Destroy(p); } }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() => Exposure = 0;
    }
}
