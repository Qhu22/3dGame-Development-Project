using System;
using Unity.Mathematics;
using UnityEngine;
using UnityEngine.Rendering;
using Voyage.Physics;

namespace Voyage.World
{
    /// <summary>
    /// Draws the sea. A quadtree of small grids (finer near the camera, fixed to the wave field so nothing swims, vertices melting into the next coarser grid so there are no cracks)
    /// is displaced by VoyageWaves.hlsl. Ripples, breaking crests, foam and wakes live in small textures made once per frame by OceanSim.shader.
    /// </summary>
    [WorldSystem(100), DefaultExecutionOrder(600)]
    public sealed class OceanSystem : MonoBehaviour
    {
        public static OceanSystem I { get; private set; }
        const int Patch = 16, Levels = 11; const float Far = 24600;
        float cell = 0.375f, range0 = 56; int mapSize = 1024; float mapCell = 0.5f; int quality = -1;
        Material sea, sim; Mesh grid; Texture2D tex; OceanSpray spray; RenderTexture ripA, ripB, cap, foamA, foamB; CommandBuffer cb;
        readonly Matrix4x4[] tiles = new Matrix4x4[1000]; int tileCount; readonly Plane[] planes = new Plane[6]; Vector3 eye; float pad; double latX, latZ;
        readonly float4[] ripInfo = new float4[128]; readonly Vector4[] ripK = new Vector4[64], ripK2 = new Vector4[64]; readonly float[] ripOmega = new float[128];
        readonly Vector4[] shipA = new Vector4[24], shipB = new Vector4[24], discA = new Vector4[32], discB = new Vector4[32];
        long cornerX, cornerZ; bool clear = true; double2 drift; Vector4 absorb, scatter; bool firstOptics = true; float gridTime;
        public int Triangles => tileCount * Patch * Patch * 2;

        static class Id
        {
            static int N(string s) => Shader.PropertyToID(s);
            public static readonly int Tex = N("_OceanTex"), RipA = N("_OceanRipA"), RipB = N("_OceanRipB"), Map = N("_OceanMap"), MapInfo = N("_OceanMapInfo"), Org = N("_OceanOrg"), Grid = N("_OceanGrid"), Rip = N("_OceanRip"), Cap = N("_OceanCap"), Abs = N("_OceanAbs"), Sca = N("_OceanSca"),
                RipK = N("_RipK"), RipSize = N("_RipSize"), CapSize = N("_CapSize"), Prev = N("_SimPrev"), SimCap = N("_SimCap"), Move = N("_SimMove"), ShipA = N("_ShipA"), ShipB = N("_ShipB"), DiscA = N("_DiscA"), DiscB = N("_DiscB"), ShipN = N("_ShipN"), DiscN = N("_DiscN"), Wind = N("_SimWind"), Probe = N("_Probe");
        }

        void OnEnable()
        {
            I = this; sea = Mat("Ocean", "Voyage/Ocean"); sim = Mat("OceanSim", "Voyage/OceanSim"); sea.enableInstancing = true; sea.renderQueue = 3000; cb = new CommandBuffer { name = "Ocean maps" }; tex = Raw("OceanTex", 1024, 8); BuildGrid(); BuildRipples(); spray = new OceanSpray(transform);
            WorldSpace.Teleported += OnTeleport; WorldSpace.Shifted += spray.Shift; RenderPipelineManager.beginCameraRendering += Draw; firstOptics = clear = true; Quality();
        }
        void OnDisable()
        {
            WorldSpace.Teleported -= OnTeleport; WorldSpace.Shifted -= spray.Shift; RenderPipelineManager.beginCameraRendering -= Draw; cb?.Release(); Free(ref ripA); Free(ref ripB); Free(ref cap); Free(ref foamA); Free(ref foamB); Destroy(tex); Destroy(grid); Destroy(sea); Destroy(sim); spray.Dispose(); quality = -1; if (I == this) I = null;
        }
        internal static Material Mat(string res, string shader) { var m = Resources.Load<Material>("Voyage/Ocean/" + res); return m ? new Material(m) : new Material(Shader.Find(shader)); }
        internal static Texture2D Raw(string name, int n, int aniso)
        {
            var a = Resources.Load<TextAsset>("Voyage/Ocean/" + name); var t = new Texture2D(n, n, TextureFormat.RGBA32, true, true) { name = name, wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Trilinear, anisoLevel = aniso };
            if (a) { t.SetPixelData(a.bytes, 0); Resources.UnloadAsset(a); } else Debug.LogError("바다 무늬 파일이 없습니다: " + name); t.Apply(true, true); return t;
        }
        static void Free(ref RenderTexture r) { if (r) { r.Release(); Destroy(r); } r = null; }
        static RenderTexture Rt(string name, int n, RenderTextureFormat f, bool mips) { var r = new RenderTexture(n, n, 0, f, RenderTextureReadWrite.Linear) { name = name, useMipMap = mips, autoGenerateMips = false, wrapMode = mips ? TextureWrapMode.Repeat : TextureWrapMode.Clamp, filterMode = mips ? FilterMode.Trilinear : FilterMode.Bilinear, anisoLevel = mips ? 6 : 0 }; r.Create(); return r; }
        void OnTeleport() { clear = true; firstOptics = true; spray.Clear(); }

        void Quality()
        {
            int q = Mathf.Clamp(Options.I.quality, 0, 2); if (q == quality) return; quality = q; cell = q == 0 ? 0.75f : 0.375f; range0 = q == 2 ? 56 : q == 1 ? 40 : 60; mapSize = q == 0 ? 512 : q == 1 ? 768 : 1024; mapCell = q == 0 ? 0.8f : 0.5f;
            Free(ref ripA); Free(ref ripB); Free(ref cap); Free(ref foamA); Free(ref foamB); int r = q == 0 ? 256 : 512; ripA = Rt("OceanRipA", r, RenderTextureFormat.ARGBHalf, true); ripB = Rt("OceanRipB", r, RenderTextureFormat.ARGBHalf, true); cap = Rt("OceanCap", q == 0 ? 256 : 512, RenderTextureFormat.RHalf, false); foamA = Rt("OceanFoamA", mapSize, RenderTextureFormat.ARGBHalf, false); foamB = Rt("OceanFoamB", mapSize, RenderTextureFormat.ARGBHalf, false); clear = true;
        }
        void BuildGrid()
        {
            int n = Patch + 1; var v = new Vector3[n * n]; var t = new int[Patch * Patch * 6]; int k = 0; for (int z = 0; z < n; z++) for (int x = 0; x < n; x++) v[z * n + x] = new Vector3(x, 0, z);
            for (int z = 0; z < Patch; z++) for (int x = 0; x < Patch; x++) { int a = z * n + x; t[k++] = a; t[k++] = a + n; t[k++] = a + 1; t[k++] = a + 1; t[k++] = a + n; t[k++] = a + n + 1; }
            grid = new Mesh { name = "OceanPatch", vertices = v, triangles = t, bounds = new Bounds(new Vector3(8, 0, 8), new Vector3(16, 40, 16)) }; grid.UploadMeshData(true);
        }
        /// <summary>Two tiles of 64 little waves each: 6 m to 0.3 m on 18.9 m, and 0.6 m to 5 cm on 3.1 m. Whole wave numbers, so they repeat without a seam.</summary>
        void BuildRipples()
        {
            var r = new Unity.Mathematics.Random(411);
            for (int i = 0; i < 128; i++)
            {
                bool b = i >= 64; double L = b ? 4096.0 / 1303 : 4096.0 / 217; float f = ((i & 63) + r.NextFloat()) / 64f, n = b ? 5.5f * math.pow(11.5f, f) : 3.2f * math.pow(19f, f), an = r.NextFloat(0, 2 * math.PI); var w = math.round(new float2(math.sin(an), math.cos(an)) * n); if (math.lengthsq(w) < 1) w.x = 1;
                double k = math.length(w) * 2 * Math.PI / L; ripOmega[i] = (float)Math.Sqrt(9.81 * k + 0.000074 * k * k * k); ripInfo[i] = new float4(w * 2 * math.PI, r.NextFloat(0, 2 * math.PI), 0);
            }
        }
        void Ripples(double t, float2 wd)
        {
            for (int s = 0; s < 2; s++)
            {
                var o = s == 0 ? ripK : ripK2; float e = 0;
                for (int i = 0; i < 64; i++)
                {
                    var w = ripInfo[s * 64 + i]; float len = math.length(w.xy), c = math.dot(w.xy, wd) / len, a = 0.10f + 0.90f * math.pow(0.5f + 0.5f * c, s == 0 ? 3f : 2f); e += a * a * 0.5f; double p = w.z - ripOmega[s * 64 + i] * t; p -= Math.Floor(p / (2 * Math.PI)) * 2 * Math.PI; o[i] = new Vector4(w.x, w.y, a / len, (float)p);
                }
                e = 1 / math.sqrt(e); for (int i = 0; i < 64; i++) o[i].z *= e; // slope variance of a tile = 1
            }
        }

        // absorption per metre (r,g,b), clearness of the shallows;  colour of deep water, linear
        static void Optics(string sea, out Vector4 a, out Vector4 s)
        {
            switch (sea)
            {
                case "westmed": a = new Vector4(0.30f, 0.050f, 0.026f, 1.15f); s = new Vector4(0.0035f, 0.027f, 0.066f); break;
                case "levant": a = new Vector4(0.28f, 0.045f, 0.023f, 1.25f); s = new Vector4(0.0030f, 0.027f, 0.074f); break;
                case "adriatic": a = new Vector4(0.30f, 0.050f, 0.036f, 1.2f); s = new Vector4(0.0045f, 0.038f, 0.066f); break;
                case "baltic": a = new Vector4(0.36f, 0.150f, 0.210f, 0.45f); s = new Vector4(0.0130f, 0.030f, 0.027f); break;
                case "norway": a = new Vector4(0.34f, 0.090f, 0.085f, 0.7f); s = new Vector4(0.0045f, 0.024f, 0.032f); break;
                case "lowcountries": a = new Vector4(0.40f, 0.190f, 0.230f, 0.35f); s = new Vector4(0.0210f, 0.041f, 0.037f); break;
                case "england": a = new Vector4(0.37f, 0.120f, 0.130f, 0.55f); s = new Vector4(0.0110f, 0.034f, 0.036f); break;
                case "biscay": a = new Vector4(0.34f, 0.085f, 0.070f, 0.8f); s = new Vector4(0.0050f, 0.028f, 0.040f); break;
                default: a = new Vector4(0.33f, 0.070f, 0.052f, 0.95f); s = new Vector4(0.0045f, 0.029f, 0.046f); break;
            }
        }

        void LateUpdate()
        {
            var waves = PhysicsWorld.Waves; if (waves == null || MapData.I == null || !sea) return; Quality(); float dt = Mathf.Min(Time.deltaTime, 0.05f); if (Clock.Paused) dt = 0; float2 wind = Env.Wind; float u = math.length(wind); var wd = math.normalizesafe(wind, new float2(0, -1));
            // colour of the sea by region
            Optics(Env.SeaId, out var a, out var s); float k = firstOptics ? 1 : 1 - Mathf.Exp(-dt * 0.15f); absorb = Vector4.Lerp(absorb, a, k); s.w = Mathf.Clamp(0.35f + Env.WaveHeight * 0.45f, 0.35f, 2.2f); scatter = Vector4.Lerp(scatter, s, k); firstOptics = false;
            // how much of the slope the big waves already carry, and how often their crests break
            var W = waves.Sampler; float big = 0, fold = 0; for (int i = 0; i < W.Count; i++) { var w = W.W[i]; float st = w.amp * w.len; big += st * st * 0.5f; fold += st * st * w.q * w.q * 0.5f; }
            fold = math.sqrt(fold); float mss = 0.004f + 0.0046f * u, rem = math.max(mss * 0.32f, mss - big * 0.6f), cover = math.clamp(8e-6f * math.pow(u, 3.1f), 1e-5f, 0.11f), tq = math.sqrt(-2 * math.log(cover)), z = tq - (2.30753f + 0.27061f * tq) / (1 + 0.99229f * tq + 0.04481f * tq * tq);
            sea.SetVector(Id.Rip, new Vector4(math.sqrt(rem * 0.46f), math.sqrt(rem * 0.32f), rem * 0.16f + 0.0012f, math.lerp(0.9f, 0.25f, math.saturate(u / 14)))); var capV = new Vector4(1 - fold * z, math.max(0.02f, fold * 0.26f), cover, 0); sea.SetVector(Id.Cap, capV); sim.SetVector(Id.Cap, capV);
            const double P = 4096; drift = math.fmod(drift + (double2)wind * dt * 0.7, P); var org = new Vector4((float)(WorldSpace.WaveX - Math.Floor(WorldSpace.WaveX / P) * P), (float)(WorldSpace.WaveZ - Math.Floor(WorldSpace.WaveZ / P) * P), (float)drift.x, (float)drift.y);
            sea.SetVector(Id.Org, org); sim.SetVector(Id.Org, org); sea.SetVector(Id.Grid, new Vector4(cell, range0, quality, (float)(Env.SeaTime % 4096))); sea.SetVector(Id.Abs, absorb); sea.SetVector(Id.Sca, scatter); sea.SetTexture(Id.Tex, tex); sim.SetTexture(Id.Tex, tex);
            // foam map: a square that follows the ship in whole texels of the wave field
            var f = View.Focus; var cam = View.Position; if ((f - cam).sqrMagnitude > 170 * 170) f = cam; long cx = (long)Math.Floor((WorldSpace.WaveX + f.x) / mapCell) - mapSize / 2, cz = (long)Math.Floor((WorldSpace.WaveZ + f.z) / mapCell) - mapSize / 2;
            long mx = cx - cornerX, mz = cz - cornerZ; if (clear || Math.Abs(mx) >= mapSize || Math.Abs(mz) >= mapSize) { mx = mz = mapSize * 4; clear = false; } cornerX = cx; cornerZ = cz;
            var info = new Vector4((float)(cx * (double)mapCell - WorldSpace.WaveX), (float)(cz * (double)mapCell - WorldSpace.WaveZ), 1f / (mapSize * mapCell), mapCell); sea.SetVector(Id.MapInfo, info); sim.SetVector(Id.MapInfo, info);
            Stamps(W, dt); sim.SetVector(Id.Move, new Vector4(mx, mz, dt, mapSize)); sim.SetVector(Id.Wind, new Vector4(wd.x, wd.y, 0.15f + u * 0.045f, 1.7f + u * 0.11f)); sim.SetFloat(Id.CapSize, cap.width); sim.SetFloat(Id.RipSize, ripA.width); sim.SetTexture(Id.Prev, foamA); sim.SetTexture(Id.SimCap, cap);
            Ripples(Env.SeaTime, wd); cb.Clear();
            cb.SetGlobalVectorArray(Id.RipK, ripK); cb.SetRenderTarget(ripA, 0); Full(0); cb.GenerateMips(ripA); cb.SetGlobalVectorArray(Id.RipK, ripK2); cb.SetRenderTarget(ripB, 0); Full(0); cb.GenerateMips(ripB); cb.SetRenderTarget(cap); Full(1); cb.SetRenderTarget(foamB); Full(2);
            Graphics.ExecuteCommandBuffer(cb); (foamA, foamB) = (foamB, foamA); sea.SetTexture(Id.RipA, ripA); sea.SetTexture(Id.RipB, ripB); sea.SetTexture(Id.Map, foamA); spray.Tick(dt, wind, quality);
        }
        void Full(int pass) => cb.DrawProcedural(Matrix4x4.identity, sim, pass, MeshTopology.Triangles, 3);

        /// <summary>Water particles ride the waves, so marks are kept at the particle's resting place.</summary>
        static Vector2 Rest(in WaveSampler w, Vector3 p) { float damp = MapData.I.Sampler.WaveDamp(WorldSpace.OriginX + p.x, WorldSpace.OriginZ + p.z); var q = new float2(p.x, p.z); for (int i = 0; i < 2; i++) q = new float2(p.x, p.z) - w.Displace(q, damp).xz; return q; }
        void Stamps(in WaveSampler w, float dt)
        {
            var list = PhysicsWorld.Wakes; int n = 0; var cam = View.Position;
            for (int i = 0; i < list.Count; i++)
            {
                var k = list[i]; if (k.speed < 0.25f && k.bowFoam < 0.05f || (k.pos - cam).sqrMagnitude > 420 * 420) continue; if (n < shipA.Length) { var r = Rest(w, k.pos); shipA[n] = new Vector4(r.x, r.y, k.dir.x, k.dir.z); shipB[n] = new Vector4(k.length * 0.5f, k.beam * 0.5f, k.speed, k.bowFoam); n++; }
                if (dt > 0) spray.Bow(k, dt);
            }
            list.Clear(); // every hull adds itself again next frame
            sim.SetInt(Id.ShipN, n); sim.SetVectorArray(Id.ShipA, shipA); sim.SetVectorArray(Id.ShipB, shipB); int d = 0;
            if (dt > 0) { for (; d < OceanFx.DiscCount; d++) { var o = OceanFx.Discs[d]; var r = Rest(w, o.pos); discA[d] = new Vector4(r.x, r.y, o.radius, o.foam); discB[d] = new Vector4(o.push, 0, 0, 0); } OceanFx.DiscCount = 0; }
            sim.SetInt(Id.DiscN, d); sim.SetVectorArray(Id.DiscA, discA); sim.SetVectorArray(Id.DiscB, discB);
        }

        void Draw(ScriptableRenderContext ctx, Camera cam)
        {
            if (cam.cameraType != CameraType.Game && cam.cameraType != CameraType.SceneView || !sea || PhysicsWorld.Waves == null || MapData.I == null || cornerX == 0 && cornerZ == 0) return;
            eye = cam.transform.position; GeometryUtility.CalculateFrustumPlanes(cam, planes); pad = Env.WaveHeight * 1.3f + 1.5f; tileCount = 0; double root = Patch * 2 * (double)cell * (1 << (Levels - 1));
            // lattice fixed to the wave field, rounded so that all corners are exact in float
            latX = -Math.Round((WorldSpace.WaveX - Math.Floor(WorldSpace.WaveX / root) * root) * 512) / 512; latZ = -Math.Round((WorldSpace.WaveZ - Math.Floor(WorldSpace.WaveZ / root) * root) * 512) / 512;
            int x0 = (int)Math.Floor((eye.x - latX - Far) / root), x1 = (int)Math.Floor((eye.x - latX + Far) / root), z0 = (int)Math.Floor((eye.z - latZ - Far) / root), z1 = (int)Math.Floor((eye.z - latZ + Far) / root);
            for (int z = z0; z <= z1; z++) for (int x = x0; x <= x1; x++) Select(latX + x * root, latZ + z * root, Levels - 1);
            if (tileCount == 0) return; var rp = new RenderParams(sea) { camera = cam, worldBounds = new Bounds(eye, new Vector3(60000, 2000, 60000)), shadowCastingMode = ShadowCastingMode.Off, receiveShadows = true, layer = 4 }; Graphics.RenderMeshInstanced(rp, grid, 0, tiles, tileCount);
        }
        float MinDist(double x, double z, float size) { float dx = Mathf.Max(0, Mathf.Max((float)x - eye.x, eye.x - (float)x - size)), dz = Mathf.Max(0, Mathf.Max((float)z - eye.z, eye.z - (float)z - size)); return Mathf.Sqrt(dx * dx + dz * dz + eye.y * eye.y); }
        void Select(double x, double z, int l)
        {
            float c = cell * (1 << l), size = c * Patch * 2, half = c * Patch; float d = MinDist(x, z, size); if (d > Far || !Seen(x, z, size)) return;
            if (l == 0 || d > range0 * (1 << (l - 1))) { for (int i = 0; i < 4; i++) Add(x + (i & 1) * half, z + (i >> 1) * half, c); return; }
            for (int i = 0; i < 4; i++) { double cx = x + (i & 1) * half, cz = z + (i >> 1) * half; if (MinDist(cx, cz, half) > range0 * (1 << (l - 1))) Add(cx, cz, c); else Select(cx, cz, l - 1); }
        }
        void Add(double x, double z, float c)
        {
            float size = c * Patch; if (tileCount >= tiles.Length || !Seen(x, z, size)) return;
            if (size < 900) { float r = size * 0.71f + 45; var o = WorldSpace.OriginX + x + size / 2; var p = WorldSpace.OriginZ + z + size / 2; if (MapData.I.Coast(o, p) > r) return; } // far inland
            var m = Matrix4x4.identity; m.m00 = m.m22 = c; m.m03 = (float)x; m.m23 = (float)z; tiles[tileCount++] = m;
        }
        bool Seen(double x, double z, float size) => GeometryUtility.TestPlanesAABB(planes, new Bounds(new Vector3((float)x + size / 2, 0, (float)z + size / 2), new Vector3(size + pad * 2, pad * 2, size + pad * 2)));

        /// <summary>Compares the surface the GPU draws with the one ships float on, at 64 points around the camera. Returns the largest difference in metres.</summary>
        public float MatchTest(float radius, out float maxHeight)
        {
            var pts = new Vector4[64]; var c = View.Position; var r = new Unity.Mathematics.Random(5); for (int i = 0; i < 64; i++) { var o = r.NextFloat2Direction() * r.NextFloat(0, radius); pts[i] = new Vector4(c.x + o.x, c.z + o.y, cell, 0); }
            sim.SetVectorArray(Id.Probe, pts); var rt = RenderTexture.GetTemporary(64, 1, 0, RenderTextureFormat.ARGBFloat, RenderTextureReadWrite.Linear); var b = new CommandBuffer(); b.SetRenderTarget(rt); b.DrawProcedural(Matrix4x4.identity, sim, 3, MeshTopology.Triangles, 3); Graphics.ExecuteCommandBuffer(b); b.Release();
            var old = RenderTexture.active; RenderTexture.active = rt; var t = new Texture2D(64, 1, TextureFormat.RGBAFloat, false, true); t.ReadPixels(new Rect(0, 0, 64, 1), 0, 0); RenderTexture.active = old; RenderTexture.ReleaseTemporary(rt); var px = t.GetPixelData<float4>(0); float worst = 0; maxHeight = 0; var w = PhysicsWorld.Waves.Sampler;
            for (int i = 0; i < 64; i++) { var p = new float2(pts[i].x, pts[i].y); var d = w.Displace(p, MapData.I.Sampler.WaveDamp(WorldSpace.OriginX + p.x, WorldSpace.OriginZ + p.y)); worst = math.max(worst, math.length(d - px[i].xyz)); maxHeight = math.max(maxHeight, math.abs(d.y)); }
            Destroy(t); return worst;
        }
        /// <summary>Forgets all foam and wakes, for a cut to another place or weather.</summary>
        public void ClearFoam() => clear = true;
        public string Info() => $"tiles {tileCount} tris {Triangles} waves {PhysicsWorld.Waves.Sampler.Count} Hs {PhysicsWorld.Waves.Hs:0.00} quality {quality}";
    }
}
