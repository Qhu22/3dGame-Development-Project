using System;
using System.Collections.Generic;
using Unity.Mathematics;
using UnityEngine;
using UnityEngine.Rendering;
using Voyage.Physics;

namespace Voyage.World
{
    /// <summary>What falls and flies around the camera (rain, snow, spray) and lightning.</summary>
    [WorldSystem(121), DefaultExecutionOrder(610)]
    public sealed class SkyWeather : MonoBehaviour
    {
        /// <summary>A strike: scene position of its foot and seconds until its thunder is heard at the camera. For sound: fired when the flash is seen.</summary>
        public static event Action<Vector3, float> OnLightning;
        /// <summary>Fired at the moment the thunder arrives: scene position and distance in metres.</summary>
        public static event Action<Vector3, float> OnThunder;
        struct Fx { public Material m; public float amt; public int count; public float3 box; public Vector3 off; }
        readonly Fx[] fx = new Fx[4]; Material bolt; Mesh boltMesh; Vector3 boltPos; float wait = 6, age = 9, flashScale; int beats; Vector3 lastCam; bool ok; struct Boom { public Vector3 pos; public float t, dist; public bool on; } readonly Boom[] booms = new Boom[6];
        readonly List<Vector3> bv = new List<Vector3>(512), bn = new List<Vector3>(512); readonly List<Vector2> bu = new List<Vector2>(512); readonly List<int> bi = new List<int>(1024);
        static readonly int POff = Shader.PropertyToID("_FxOff"), PVel = Shader.PropertyToID("_FxVel"), PBox = Shader.PropertyToID("_FxBox"), PMode = Shader.PropertyToID("_FxMode"), PAmt = Shader.PropertyToID("_FxAmt"), PPx = Shader.PropertyToID("_FxPx"), PTime = Shader.PropertyToID("_FxTime");
        void OnEnable()
        {
            var s = Resources.Load<Shader>("Voyage/Sky/RainFx"); var b = Resources.Load<Shader>("Voyage/Sky/SkyBolt"); ok = s && b; if (!ok) return;
            Set(0, s, 20000, new float3(32, 16, 32)); Set(1, s, 20000, new float3(30, 16, 30)); Set(2, s, 420, new float3(110, 7, 110)); Set(3, s, 5000, new float3(1, 1, 1)); bolt = new Material(b); boltMesh = new Mesh { name = "Bolt" }; boltMesh.MarkDynamic(); WorldSpace.Shifted += OnShift; WorldSpace.Teleported += Calm; age = 9; SkySystem.Flash = 0;
        }
        void Set(int i, Shader s, int n, float3 box) { fx[i] = new Fx { m = new Material(s), count = n, box = box }; fx[i].m.SetFloat(PMode, i); fx[i].m.SetVector(PBox, new Vector4(box.x, box.y, box.z)); }
        void OnDisable() { WorldSpace.Shifted -= OnShift; WorldSpace.Teleported -= Calm; for (int i = 0; i < 4; i++) if (fx[i].m) Destroy(fx[i].m); if (bolt) Destroy(bolt); if (boltMesh) Destroy(boltMesh); SkySystem.Flash = 0; }
        void OnShift(Vector3 d) { boltPos += d; lastCam += d; for (int i = 0; i < booms.Length; i++) booms[i].pos += d; }
        void Calm() { age = 9; for (int i = 0; i < booms.Length; i++) booms[i].on = false; }
        void LateUpdate()
        {
            if (!ok) return; var cam = View.Cam; if (!cam) return; float dt = Time.deltaTime, px = 2 * Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad) / Mathf.Max(1, cam.pixelHeight); var cp = cam.transform.position; var mv = cp - lastCam; lastCam = cp; if (mv.sqrMagnitude > 2500) mv = Vector3.zero;
            float w = Env.WindSpeed; var wind = new Vector3(Env.Wind.x, 0, Env.Wind.y); int q = Options.I.quality; float qk = q == 0 ? 0.45f : q == 1 ? 0.7f : 1;
            Draw(0, Mathf.Clamp01(Env.Rain * (0.65f + 0.45f * Env.Storm)) * qk, wind * 0.75f + Vector3.down * 9.5f, dt, mv, px, cp); Draw(1, Env.Snow * qk, wind * 0.55f + Vector3.down * 1.5f, dt, mv, px, cp);
            float sea = MapData.I != null ? Mathf.Clamp01((-MapData.I.Coast(WorldSpace.OriginX + cp.x, WorldSpace.OriginZ + cp.z) + 10) / 60) : 1; float spray = Mathf.Clamp01((w - 12) / 9) * sea * Mathf.Clamp01((40 - cp.y) / 20); Draw(2, spray, wind * 0.8f, dt, mv, px, cp, PhysicsWorld.WaterHeight(new Vector3(cp.x, 0, cp.z))); Draw(3, Env.Rain * qk, Vector3.zero, dt, mv, px, cp);
            Lightning(dt, cp, px);
        }
        void Draw(int i, float amt, Vector3 vel, float dt, Vector3 mv, float px, Vector3 cam, float water = 0)
        {
            ref var f = ref fx[i]; f.amt = amt; if (amt < 0.01f) return; var o = f.off + new Vector3((vel.x * dt - mv.x) / f.box.x, (vel.y * dt - mv.y) / f.box.y, (vel.z * dt - mv.z) / f.box.z); f.off = new Vector3(Mathf.Repeat(o.x, 1), Mathf.Repeat(o.y, 1), Mathf.Repeat(o.z, 1));
            var m = f.m; m.SetVector(POff, f.off); m.SetVector(PVel, new Vector4(vel.x, vel.y, vel.z, water)); m.SetFloat(PAmt, amt); m.SetFloat(PPx, px); m.SetFloat(PTime, Time.time % 1000); var rp = new RenderParams(m) { worldBounds = new Bounds(cam, Vector3.one * 200), shadowCastingMode = ShadowCastingMode.Off, receiveShadows = false }; Graphics.RenderPrimitives(rp, MeshTopology.Triangles, f.count * 6);
        }
        void Lightning(float dt, Vector3 cam, float px)
        {
            for (int i = 0; i < booms.Length; i++) if (booms[i].on && (booms[i].t -= dt) <= 0) { booms[i].on = false; OnThunder?.Invoke(booms[i].pos, booms[i].dist); }
            if (Env.Storm > 0.3f && !Clock.Paused && (wait -= dt) <= 0) { Strike(cam, UnityEngine.Random.Range(700f, 5200f)); wait = UnityEngine.Random.Range(5f, 17f) / Mathf.Max(0.35f, Env.Storm); }
            age += dt; if (age > 0.9f) { SkySystem.Flash = 0; return; }
            // two or three beats; one soft swell when motion is reduced
            float p; if (Options.I.reduceMotion) p = Mathf.Sin(Mathf.Clamp01(age / 0.9f) * Mathf.PI) * 0.35f; else { p = Mathf.Exp(-age * 16); if (beats > 0) p = Mathf.Max(p, age > 0.13f ? 0.75f * Mathf.Exp(-(age - 0.13f) * 13) : 0); if (beats > 1) p = Mathf.Max(p, age > 0.31f ? 0.55f * Mathf.Exp(-(age - 0.31f) * 8) : 0); }
            SkySystem.Flash = p * flashScale; if (p < 0.03f) return; bolt.SetFloat("_BoltPower", p * 1.5f); bolt.SetFloat("_BoltPx", px); var rp = new RenderParams(bolt) { worldBounds = new Bounds(boltPos, Vector3.one * 4000), shadowCastingMode = ShadowCastingMode.Off }; Graphics.RenderMesh(rp, boltMesh, 0, Matrix4x4.Translate(boltPos));
        }
        /// <summary>One lightning strike at about this distance from the camera, mostly in front of it.</summary>
        public void Strike(Vector3 cam, float dist)
        {
            float yaw = View.Cam ? View.Cam.transform.eulerAngles.y : 0; float a = (yaw + UnityEngine.Random.Range(-75f, 75f) * (UnityEngine.Random.value < 0.75f ? 0.6f : 2.4f)) * Mathf.Deg2Rad; boltPos = new Vector3(cam.x + Mathf.Sin(a) * dist, 0, cam.z + Mathf.Cos(a) * dist); age = 0; beats = UnityEngine.Random.Range(0, 3); flashScale = Mathf.Clamp(1500f / (dist + 500f), 0.3f, 1f); SkySystem.FlashDir = (new Vector3(Mathf.Sin(a), 0.9f, Mathf.Cos(a))).normalized; Build();
            float t = dist / 343f; for (int i = 0; i < booms.Length; i++) if (!booms[i].on) { booms[i] = new Boom { on = true, pos = boltPos, t = t, dist = dist }; break; } OnLightning?.Invoke(boltPos, t);
        }
        void Build()
        {
            bv.Clear(); bn.Clear(); bu.Clear(); bi.Clear(); var p = new Vector3(UnityEngine.Random.Range(-260f, 260f), 1050, UnityEngine.Random.Range(-260f, 260f)); Branch(p, new Vector3(0, -4, 0), 26, 1, 0); boltMesh.Clear(); boltMesh.SetVertices(bv); boltMesh.SetNormals(bn); boltMesh.SetUVs(0, bu); boltMesh.SetTriangles(bi, 0); boltMesh.bounds = new Bounds(Vector3.up * 500, Vector3.one * 3000);
        }
        void Branch(Vector3 a, Vector3 b, int n, float width, int depth)
        {
            var p = a; var side = Vector3.zero; int first = bv.Count; float seg = (b - a).magnitude / n;
            for (int i = 0; i <= n; i++)
            {
                float t = i / (float)n; side = side * 0.75f + UnityEngine.Random.insideUnitSphere * seg * 0.62f; var c = Vector3.Lerp(a, b, t) + side * Mathf.Sin(Mathf.Clamp01(t * 1.02f) * Mathf.PI) * 1.5f; var d = i == 0 ? (b - a).normalized : (c - p).normalized; float w = width * (depth == 0 ? 1 : 1 - t * 0.85f);
                bv.Add(c); bv.Add(c); bn.Add(d); bn.Add(d); bu.Add(new Vector2(-1, w)); bu.Add(new Vector2(1, w)); if (i > 0) { int k = first + i * 2; bi.Add(k - 2); bi.Add(k - 1); bi.Add(k); bi.Add(k); bi.Add(k - 1); bi.Add(k + 1); }
                p = c;
            }
            if (depth < 2) for (int j = 0, m = depth == 0 ? 6 : 2; j < m; j++) { int k = first + UnityEngine.Random.Range(2, n - 3) * 2; var s = bv[k]; var o = UnityEngine.Random.insideUnitSphere; o.y = -Mathf.Abs(o.y) - 0.35f; Branch(s, s + o * (depth == 0 ? 330 : 120), depth == 0 ? 9 : 5, width * 0.38f, depth + 1); }
        }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() { OnLightning = null; OnThunder = null; }
    }
}
