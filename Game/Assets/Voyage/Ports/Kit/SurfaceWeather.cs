using UnityEngine;

namespace Voyage.Ports
{
    /// <summary>Tells the Surface shader about lying snow, slow drying after rain and how late in the night it is (_VoyWear).</summary>
    [WorldSystem(110)]
    public sealed class SurfaceWeather : MonoBehaviour
    {
        static readonly int Id = Shader.PropertyToID("_VoyWear"); float wet, snow = -1;
        void OnDisable() => Shader.SetGlobalVector(Id, Vector4.zero);
        void LateUpdate()
        {
            float dt = Time.deltaTime, p = Clock.SeasonPhase, winter = Mathf.Clamp01(1 - Mathf.Abs(Mathf.DeltaAngle(p * 90, 45)) / 62f) * 1.6f, target = Mathf.Clamp01(Mathf.Max(Mathf.Min(winter, 1) * 0.8f, Env.Snow));
            if (snow < 0) snow = target; snow = Mathf.MoveTowards(snow, target, dt * (target > snow ? 0.03f : 0.008f)); wet = Mathf.MoveTowards(wet, Mathf.Clamp01(Env.Rain * 1.3f), dt * (Env.Rain * 1.3f > wet ? 0.12f : 0.012f));
            float h = Clock.Hour, late = h > 12 ? Mathf.InverseLerp(20.5f, 24, h) * 0.7f : h < 6.5f ? Mathf.Lerp(0.7f, 1, h / 3) : 0; Shader.SetGlobalVector(Id, new Vector4(snow, late, wet, 1));
        }
    }
}
