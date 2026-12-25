using System.Collections.Generic;
using Unity.Collections;
using Unity.Mathematics;
using UnityEngine;
using UnityEngine.Rendering;

namespace Voyage.World
{
    /// <summary>Draws the villages, farms, towers and mills of SitePlan, their lights at night and the smoke of their hearths.</summary>
    [WorldSystem(114), DefaultExecutionOrder(610)]
    public sealed class RuralSites : MonoBehaviour
    {
        public static RuralSites I { get; private set; } public static bool Off; public int Visible { get; private set; }
        const float Far = 7000, Lod = 380; const int Cap = 512, GlowCap = 1024;
        Mesh[] full, simple; Material mat, glow; NativeArray<Matrix4x4>[] a, b; int[] na, nb; readonly List<Site> near = new List<Site>(); double lastX, lastZ; float wait; readonly Plane[] planes = new Plane[6]; Mesh quad; GraphicsBuffer spots, args; NativeArray<float4> spot; MaterialPropertyBlock mpb; readonly GraphicsBuffer.IndirectDrawIndexedArgs[] ia = new GraphicsBuffer.IndirectDrawIndexedArgs[1];

        void OnEnable()
        {
            I = this; Land.Ensure(); mat = Resources.Load<Material>("Voyage/Kit/Surface"); glow = LandArt.Material("TerrainGlow", "Voyage/TerrainGlow"); int k = SitePlan.Meshes.Length; full = new Mesh[k]; simple = new Mesh[k]; a = new NativeArray<Matrix4x4>[k]; b = new NativeArray<Matrix4x4>[k]; na = new int[k]; nb = new int[k];
            var go = Resources.Load<GameObject>("Voyage/Land/sites"); if (go) foreach (var f in go.GetComponentsInChildren<MeshFilter>(true)) for (int i = 0; i < k; i++) { if (f.name == SitePlan.Meshes[i]) full[i] = f.sharedMesh; else if (f.name == SitePlan.Meshes[i] + "_lod1") simple[i] = f.sharedMesh; }
            for (int i = 0; i < k; i++) { if (!simple[i]) simple[i] = full[i]; a[i] = new NativeArray<Matrix4x4>(Cap, Allocator.Persistent); b[i] = new NativeArray<Matrix4x4>(Cap, Allocator.Persistent); }
            quad = new Mesh { hideFlags = HideFlags.DontSave }; quad.SetVertices(new[] { new Vector3(-1, -1), new Vector3(-1, 1), new Vector3(1, 1), new Vector3(1, -1) }); quad.SetTriangles(new[] { 0, 1, 2, 0, 2, 3 }, 0); spots = new GraphicsBuffer(GraphicsBuffer.Target.Structured, GlowCap, 16); spot = new NativeArray<float4>(GlowCap, Allocator.Persistent); args = new GraphicsBuffer(GraphicsBuffer.Target.IndirectArguments, 1, GraphicsBuffer.IndirectDrawIndexedArgs.size); mpb = new MaterialPropertyBlock(); wait = 0; WorldSpace.Teleported += Again;
        }
        void OnDisable() { if (I == this) I = null; WorldSpace.Teleported -= Again; if (a != null) for (int i = 0; i < a.Length; i++) { if (a[i].IsCreated) a[i].Dispose(); if (b[i].IsCreated) b[i].Dispose(); } if (spot.IsCreated) spot.Dispose(); spots?.Dispose(); args?.Dispose(); if (quad) Destroy(quad); }
        void Again() => wait = 0;
        void LateUpdate()
        {
            var c = View.Cam; if (!c || Off || !mat || full == null) return; Land.Ensure(); var p = c.transform.position; double mx = WorldSpace.OriginX + p.x, mz = WorldSpace.OriginZ + p.z;
            if ((wait -= Time.unscaledDeltaTime) <= 0 || math.abs(mx - lastX) + math.abs(mz - lastZ) > 150) { wait = 1; lastX = mx; lastZ = mz; near.Clear(); foreach (var s in Land.Sites.All) { double dx = s.x - mx, dz = s.z - mz; if (dx * dx + dz * dz < (Far + 300) * (Far + 300)) near.Add(s); } }
            GeometryUtility.CalculateFrustumPlanes(c, planes); System.Array.Clear(na, 0, na.Length); System.Array.Clear(nb, 0, nb.Length); Visible = 0; int ng = 0; float night = 1 - Mathf.SmoothStep(0, 1, Mathf.Clamp01((Env.Daylight - 0.12f) / 0.33f)), lod = Lod * View.Magnify; float t = (float)(Env.SeaTime % 100000), wind = Env.WindSpeed;
            for (int q = 0; q < near.Count; q++)
            {
                var s = near[q]; var o = WorldSpace.ToScene(s.x, s.z); float d = Vector2.Distance(new Vector2(o.x, o.z), new Vector2(p.x, p.z)); if (d > Far) continue; bool close = d < lod, inside = true; var mid = o; mid.y = s.top * 0.6f; for (int i = 0; i < 6 && inside; i++) inside = planes[i].GetDistanceToPoint(mid) > -(s.radius + 30 + s.top * 0.4f); if (!inside && !(close && d < 150)) continue; Visible++;
                for (int i = 0; i < s.pieces.Count; i++)
                {
                    var e = s.pieces[i]; var m = e.rot; if (e.mesh >= 23) { float hub = e.mesh == 23 ? 7.3f : 9.2f, z = e.mesh == 23 ? 3.3f : 3.0f; m = m * Matrix4x4.TRS(new Vector3(0, hub, z), Quaternion.Euler(0, 0, -t * Mathf.Clamp(wind * 9, 0, 80) + q * 37), Vector3.one); }
                    m.m03 += o.x + e.at.x; m.m13 += e.at.y; m.m23 += o.z + e.at.z; if (close) { if (na[e.mesh] < Cap) a[e.mesh][na[e.mesh]++] = m; } else if (nb[e.mesh] < Cap) b[e.mesh][nb[e.mesh]++] = m;
                }
                for (int i = 0; i < s.lights.Count; i++)
                {
                    var l = s.lights[i]; if (l.w > 3 && ng < GlowCap) spot[ng++] = new float4(o.x + l.x, l.y, o.z + l.z, Mathf.Max(night, 0.16f + Env.Fog * 0.5f) * l.w); else if (night > 0.02f && ng < GlowCap) spot[ng++] = new float4(o.x + l.x, l.y, o.z + l.z, night * l.w);
                    if (l.w < 0.7f && d < 3200 && (i + q) % 2 == 0) for (int u = 0; u < 5 && ng < GlowCap; u++) spot[ng++] = new float4(o.x + l.x + 1.5f, l.y + 4.6f, o.z + l.z, -(1 + u)); // smoke puffs
                    else if (l.w > 3 && night < 0.5f) for (int u = 0; u < 5 && ng < GlowCap; u++) spot[ng++] = new float4(o.x + l.x, l.y + 0.4f, o.z + l.z, -(11 + u));
                }
            }
            var rp = new RenderParams(mat) { worldBounds = new Bounds(p, Vector3.one * 20000), receiveShadows = true, layer = 11 };
            for (int i = 0; i < full.Length; i++) { if (full[i] && na[i] > 0) { rp.shadowCastingMode = ShadowCastingMode.On; Graphics.RenderMeshInstanced(rp, full[i], 0, a[i], na[i]); } if (simple[i] && nb[i] > 0) { rp.shadowCastingMode = ShadowCastingMode.Off; Graphics.RenderMeshInstanced(rp, simple[i], 0, b[i], nb[i]); } }
            if (ng > 0 && glow) { spots.SetData(spot, 0, 0, ng); ia[0].indexCountPerInstance = 6; ia[0].instanceCount = (uint)ng; args.SetData(ia); mpb.SetBuffer("_Spots", spots); var gp = new RenderParams(glow) { worldBounds = new Bounds(p, Vector3.one * 20000), matProps = mpb, layer = 11 }; Graphics.RenderMeshIndirect(gp, quad, args); }
        }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() { I = null; Off = false; }
    }
}
