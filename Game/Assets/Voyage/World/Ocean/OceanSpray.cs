using Unity.Mathematics;
using UnityEngine;
using Voyage.Physics;

namespace Voyage.World
{
    /// <summary>Drops and mist above the water: bow spray, splashes, and spindrift off storm crests. One particle system for the whole sea.</summary>
    sealed class OceanSpray
    {
        readonly GameObject go; readonly ParticleSystem ps; readonly Material mat; readonly Texture2D tex; Unity.Mathematics.Random rnd = new Unity.Mathematics.Random(99); ParticleSystem.EmitParams e; float quality = 1, storm;

        public OceanSpray(Transform parent)
        {
            go = new GameObject("Spray"); go.transform.SetParent(parent, false); go.SetActive(false); ps = go.AddComponent<ParticleSystem>(); tex = OceanSystem.Raw("Spray", 512, 1); mat = OceanSystem.Mat("OceanSpray", "Voyage/OceanSpray"); mat.mainTexture = tex;
            var m = ps.main; m.simulationSpace = ParticleSystemSimulationSpace.Local; m.playOnAwake = false; m.loop = true; m.maxParticles = 3500; m.gravityModifier = 0.9f; m.startSpeed = 0; m.startLifetime = 1; m.scalingMode = ParticleSystemScalingMode.Hierarchy; var em = ps.emission; em.enabled = false; var sh = ps.shape; sh.enabled = false;
            var t = ps.textureSheetAnimation; t.enabled = true; t.numTilesX = 2; t.numTilesY = 2; t.frameOverTime = new ParticleSystem.MinMaxCurve(0); t.startFrame = new ParticleSystem.MinMaxCurve(0, 0.999f);
            var s = ps.sizeOverLifetime; s.enabled = true; s.size = new ParticleSystem.MinMaxCurve(1, new AnimationCurve(new Keyframe(0, 0.45f), new Keyframe(0.35f, 1), new Keyframe(1, 1.7f)));
            var c = ps.colorOverLifetime; c.enabled = true; var g = new Gradient(); g.SetKeys(new[] { new GradientColorKey(Color.white, 0), new GradientColorKey(Color.white, 1) }, new[] { new GradientAlphaKey(0.2f, 0), new GradientAlphaKey(1, 0.08f), new GradientAlphaKey(0.75f, 0.45f), new GradientAlphaKey(0, 1) }); c.color = g;
            var l = ps.limitVelocityOverLifetime; l.enabled = true; l.drag = 0.9f; l.limit = 60; var r = go.GetComponent<ParticleSystemRenderer>(); r.sharedMaterial = mat; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.receiveShadows = false; r.maxParticleSize = 1.5f; r.sortMode = ParticleSystemSortMode.Distance; go.SetActive(true); ps.Play();
        }
        public void Shift(Vector3 d) { if (go) go.transform.position += d; }
        public void Clear() { if (ps) { ps.Clear(); go.transform.position = Vector3.zero; } }
        public void Dispose() { Object.Destroy(mat); Object.Destroy(tex); if (go) Object.Destroy(go); }

        void One(Vector3 p, Vector3 v, float size, float life, float alpha)
        {
            e.position = p - go.transform.position; e.velocity = v; e.startSize = size; e.startLifetime = life; e.rotation = rnd.NextFloat(0, 360); e.angularVelocity = rnd.NextFloat(-60, 60); e.startColor = new Color(1, 1, 1, alpha); ps.Emit(e, 1);
        }
        /// <summary>Water thrown aside by a moving bow; much more when it slams into a wave (Wake.bowFoam).</summary>
        public void Bow(in Wake k, float dt)
        {
            float v = Mathf.Clamp01((k.speed - 2.2f) / 6f), hit = Mathf.Clamp01(k.bowFoam); float rate = (v * v * 34 + hit * hit * 170) * quality * Mathf.Clamp(k.beam / 6, 0.6f, 1.8f); int n = (int)(rate * dt + rnd.NextFloat()); if (n <= 0) return; var side = new Vector3(k.dir.z, 0, -k.dir.x);
            for (int i = 0; i < n; i++)
            {
                float s = rnd.NextBool() ? 1 : -1, along = rnd.NextFloat(0.34f, 0.49f); var p = k.pos + k.dir * (k.length * along) + side * (s * k.beam * Mathf.Lerp(0.42f, 0.1f, (along - 0.34f) / 0.15f)); p.y = PhysicsWorld.WaterHeight(p) + 0.15f;
                float up = rnd.NextFloat(0.8f, 1.6f) + v * 1.6f + hit * rnd.NextFloat(1.5f, 6f); One(p, side * (s * (rnd.NextFloat(0.8f, 2.2f) + v * 1.5f + hit * 2.4f)) + k.dir * (k.speed * rnd.NextFloat(0.35f, 0.75f)) + Vector3.up * up, rnd.NextFloat(0.5f, 1.1f) * (0.75f + hit * 1.3f), rnd.NextFloat(0.55f, 1.0f) + hit * 0.6f, rnd.NextFloat(0.25f, 0.5f) + hit * 0.25f);
            }
        }
        public void Tick(float dt, float2 wind, int q)
        {
            quality = q == 0 ? 0.45f : q == 1 ? 0.75f : 1; var f = ps.forceOverLifetime; f.enabled = true; f.x = wind.x * 0.35f; f.z = wind.y * 0.35f; if (dt <= 0) return;
            for (int i = 0; i < OceanFx.PuffCount; i++)
            {
                var p = OceanFx.Puffs[i]; float s = p.size;
                if (p.kind == 0) { int n = (int)(Mathf.Clamp(14 + s * 34, 10, 150) * quality); for (int j = 0; j < n; j++) { var o = rnd.NextFloat2Direction() * rnd.NextFloat(); float h = rnd.NextFloat(); One(p.pos + new Vector3(o.x, 0.1f, o.y) * (s * 0.5f), new Vector3(o.x, 0, o.y) * (1.2f + s * 1.5f) * (1.2f - h) + Vector3.up * (Mathf.Sqrt(Mathf.Max(0.2f, s)) * Mathf.Lerp(2.5f, 13f, h)), (0.35f + s * 0.75f) * rnd.NextFloat(0.6f, 1.3f), rnd.NextFloat(0.9f, 1.6f) + s * 0.25f, rnd.NextFloat(0.45f, 0.9f)); } }
                else { int n = (int)((4 + s * 40) * quality); for (int j = 0; j < n; j++) { var o = rnd.NextFloat3(-1, 1); One(p.pos + (Vector3)o * 0.6f, p.dir * (2 + s * 7) * rnd.NextFloat(0.4f, 1.2f) + (Vector3)o * (1 + s * 2) + Vector3.up * (s * 2), rnd.NextFloat(0.4f, 1.1f) * (0.7f + s), rnd.NextFloat(0.6f, 1.3f), rnd.NextFloat(0.3f, 0.7f)); } }
            }
            OceanFx.PuffCount = 0; float u = math.length(wind); if (u < 14 || View.Cam == null) return;
            // spindrift: wind tears the tops of breaking crests around the camera
            storm += dt * Mathf.Clamp01((u - 14) / 10) * 60 * quality; var c = View.Position;
            while (storm >= 1) { storm -= 1; var o = rnd.NextFloat2Direction() * rnd.NextFloat(12, 110); var p = c + new Vector3(o.x, 0, o.y); p.y = PhysicsWorld.WaterHeight(p); if (p.y < Env.WaveHeight * 0.34f) continue; for (int j = 0; j < 3; j++) One(p + new Vector3(rnd.NextFloat(-1.5f, 1.5f), 0.1f, rnd.NextFloat(-1.5f, 1.5f)), new Vector3(wind.x, 0, wind.y) * rnd.NextFloat(0.35f, 0.7f) + Vector3.up * rnd.NextFloat(0.3f, 1.8f), rnd.NextFloat(1.2f, 3.2f), rnd.NextFloat(0.8f, 1.8f), rnd.NextFloat(0.10f, 0.26f)); }
        }
    }
}
