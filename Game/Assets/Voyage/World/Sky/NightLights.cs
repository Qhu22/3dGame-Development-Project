using System.Collections.Generic;
using Unity.Collections;
using Unity.Collections.LowLevel.Unsafe;
using Unity.Mathematics;
using UnityEngine;
using UnityEngine.Rendering;

namespace Voyage.World
{
    /// <summary>Lamp: street, house, deck lantern. Torch: flickers. Beacon: harbour fire or lighthouse, seen from kilometres and through fog. Always: also burns by day (forge, ship on fire).</summary>
    public enum LightKind { Lamp, Torch, Beacon, Always }

    /// <summary>
    /// Every light that must be seen from far away. Add once, keep the id, Remove when gone. Lights stand on the map and follow Shift, Scroll and Teleport by themselves;
    /// a light on a moving thing is added with a transform. Glow and its path on the water are one draw call; the nearest few become real point lights.
    /// </summary>
    public static class NightLights
    {
        internal struct L { public double x, z; public float y; public float3 col; public float range; public LightKind kind; public Transform t; public Vector3 off; public bool used, follows; public float seed; }
        internal static readonly List<L> All = new List<L>(512); static readonly Stack<int> free = new Stack<int>(); internal static int Version;
        /// <param name="pos">scene position now</param><param name="range">metres lit around the lamp: about 6 lantern, 12 torch, 40 beacon</param>
        public static int Add(Vector3 pos, Color colour, float range, LightKind kind = LightKind.Lamp) { var m = WorldSpace.ToMap(pos); return Put(new L { x = m.x, z = m.y, y = pos.y, col = Rgb(colour), range = range, kind = kind, used = true }); }
        /// <summary>A light carried by something that moves, for example the stern lantern of a ship. It goes out by itself when the transform is destroyed or inactive.</summary>
        public static int Add(Transform carrier, Vector3 localPos, Color colour, float range, LightKind kind = LightKind.Lamp) => Put(new L { t = carrier, off = localPos, follows = true, col = Rgb(colour), range = range, kind = kind, used = true });
        public static void Remove(int id) { if (id < 0 || id >= All.Count || !All[id].used) return; All[id] = default; free.Push(id); Version++; }
        static float3 Rgb(Color c) { c = c.linear; return new float3(c.r, c.g, c.b); }
        static int Put(L l) { l.seed = UnityEngine.Random.value; Version++; if (free.Count > 0) { int i = free.Pop(); All[i] = l; return i; } All.Add(l); return All.Count - 1; }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() { All.Clear(); free.Clear(); Version = 0; }
    }

    [WorldSystem(120), DefaultExecutionOrder(600)]
    public sealed class NightLightsView : MonoBehaviour
    {
        const int Max = 1024, Real = 8; struct G { public float4 pos, col; } // pos.w = range, col.a = kind + seed
        Material mat; GraphicsBuffer buf; NativeArray<G> data; readonly Light[] real = new Light[Real]; readonly int[] slot = new int[Real]; readonly float[] fade = new float[Real]; float next; readonly int[] best = new int[Real]; readonly float[] bestD = new float[Real]; RenderParams rp;
        void OnEnable()
        {
            var s = Resources.Load<Shader>("Voyage/Sky/SkyLamps"); if (!s) { enabled = false; return; } mat = new Material(s); buf = new GraphicsBuffer(GraphicsBuffer.Target.Structured, Max, UnsafeUtility.SizeOf<G>()); data = new NativeArray<G>(Max, Allocator.Persistent); mat.SetBuffer("_Lamps", buf);
            for (int i = 0; i < Real; i++) { var g = new GameObject("Lamp" + i); g.transform.SetParent(transform, false); var l = g.AddComponent<Light>(); l.type = LightType.Point; l.shadows = LightShadows.None; l.enabled = false; real[i] = l; slot[i] = -1; }
            rp = new RenderParams(mat) { worldBounds = new Bounds(Vector3.zero, Vector3.one * 60000), shadowCastingMode = ShadowCastingMode.Off, receiveShadows = false };
        }
        void OnDisable() { buf?.Release(); buf = null; if (data.IsCreated) data.Dispose(); if (mat) Destroy(mat); }
        static Vector3 At(in NightLights.L l) => l.follows ? l.t.TransformPoint(l.off) : WorldSpace.ToScene(l.x, l.z, l.y);
        void LateUpdate()
        {
            var all = NightLights.All; if (buf == null) return; float on = SkySystem.Lamps; var cam = View.Position; int n = 0; if (next <= 0 || next > 1) { for (int i = 0; i < Real; i++) { best[i] = -1; bestD[i] = 130 * 130; } }
            bool pick = (next -= Time.deltaTime) <= 0; if (pick) next = 0.3f;
            for (int i = 0; i < all.Count && n < Max; i++)
            {
                var l = all[i]; if (!l.used) continue; if (l.follows && (!l.t || !l.t.gameObject.activeInHierarchy)) continue; float k = l.kind == LightKind.Always ? 1 : on; if (k < 0.01f) continue; var p = At(l); float d2 = (p - cam).sqrMagnitude; if (d2 > 14000f * 14000f) continue;
                data[n++] = new G { pos = new float4(p, l.range), col = new float4(l.col * k, (int)l.kind + math.min(l.seed, 0.99f)) };
                if (pick) for (int j = 0; j < Real; j++) if (d2 < bestD[j]) { for (int q = Real - 1; q > j; q--) { bestD[q] = bestD[q - 1]; best[q] = best[q - 1]; } bestD[j] = d2; best[j] = i; break; }
            }
            if (pick)
            {
                for (int s = 0; s < Real; s++) { bool keep = false; for (int j = 0; j < Real; j++) if (best[j] == slot[s] && slot[s] >= 0) { best[j] = -1; keep = true; break; } if (!keep && fade[s] <= 0) slot[s] = -1; else if (!keep) fade[s] = -math.abs(fade[s]); else fade[s] = math.max(math.abs(fade[s]), 0.01f); }
                for (int j = 0; j < Real; j++) if (best[j] >= 0) for (int s = 0; s < Real; s++) if (slot[s] < 0) { slot[s] = best[j]; fade[s] = 0.01f; break; }
                for (int i = 0; i < Real; i++) { best[i] = -1; bestD[i] = 130 * 130; }
            }
            for (int s = 0; s < Real; s++)
            {
                var r = real[s]; int id = slot[s]; bool ok = id >= 0 && id < all.Count && all[id].used && (!all[id].follows || all[id].t); if (!ok) { if (r.enabled) r.enabled = false; slot[s] = -1; fade[s] = 0; continue; }
                var l = all[id]; if (fade[s] > 0) fade[s] = math.min(1, fade[s] + Time.deltaTime * 2); else { fade[s] = math.min(0, fade[s] + Time.deltaTime * 2); if (fade[s] == 0) { slot[s] = -1; r.enabled = false; continue; } }
                float k = (l.kind == LightKind.Always ? 1 : on) * math.abs(fade[s]); r.enabled = k > 0.01f; if (!r.enabled) continue; r.transform.position = At(l); float m = math.cmax(l.col) + 1e-4f, fl = l.kind == LightKind.Lamp || Options.I.reduceMotion ? 1 : 0.86f + 0.28f * Mathf.PerlinNoise(Time.time * 5 + l.seed * 90, l.seed * 50); r.color = new Color(l.col.x / m, l.col.y / m, l.col.z / m).gamma; r.range = l.range * 1.6f; r.intensity = m * k * fl * l.range * l.range * 0.10f;
            }
            if (n == 0) return; buf.SetData(data, 0, 0, n); var c = View.Cam; if (c) mat.SetVector("_Px", new Vector4(2 * Mathf.Tan(c.fieldOfView * 0.5f * Mathf.Deg2Rad) / Mathf.Max(c.pixelHeight, 1), Options.I.reduceMotion ? 0 : Time.time % 600, 0, 0));
            rp.worldBounds = new Bounds(cam, Vector3.one * 30000); Graphics.RenderPrimitives(rp, MeshTopology.Triangles, 12, n);
        }
    }
}
