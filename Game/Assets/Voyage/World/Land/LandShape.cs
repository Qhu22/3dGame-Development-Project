using Unity.Burst;
using Unity.Collections;
using Unity.Jobs;
using Unity.Mathematics;
using UnityEngine;

namespace Voyage.World
{
    /// <summary>Burst-safe ground of the land: map height plus the small relief that the terrain shader adds. HLSL twin: Shaders/TerrainCommon.hlsl. Relief is never negative and is 0 near ports and at sea level.</summary>
    public struct LandSampler
    {
        public MapSampler M;
        /// <summary>1024 x 1024 x RGBA: relief allowed (0 near ports), height of the surroundings, farming, geology.</summary>
        [ReadOnly] public NativeArray<byte> Mask;
        public const int Mn = 1024; public const double Mc = Geo.Cell * 4;

        public static float Hash(int2 p) { uint h = (uint)p.x * 374761393u + (uint)p.y * 668265263u; h = (h ^ (h >> 13)) * 1274126177u; h ^= h >> 16; return (h & 0xffffffu) / 16777216f; }
        public static float Noise(float2 p)
        {
            float2 f = math.floor(p); int2 i = (int2)f; f = p - f; f = f * f * (3 - 2 * f);
            return math.lerp(math.lerp(Hash(i), Hash(i + new int2(1, 0)), f.x), math.lerp(Hash(i + new int2(0, 1)), Hash(i + 1), f.x), f.y);
        }
        public float4 MaskAt(double x, double z)
        {
            float gx = math.clamp((float)((x + Geo.Half) / Mc - 0.5), 0, Mn - 1.001f), gz = math.clamp((float)((z + Geo.Half) / Mc - 0.5), 0, Mn - 1.001f); int cx = (int)gx, cz = (int)gz; float fx = gx - cx, fz = gz - cz; int k = (cz * Mn + cx) * 4;
            return math.lerp(math.lerp(P(k), P(k + 4), fx), math.lerp(P(k + Mn * 4), P(k + Mn * 4 + 4), fx), fz);
        }
        float4 P(int k) => new float4(Mask[k], Mask[k + 1], Mask[k + 2], Mask[k + 3]) / 255f;
        public static float Relief(float2 m, float h, float4 k)
        {
            if (k.x <= 0.003f || h <= 1.2f) return 0;
            float a = 1 - math.abs(2 * Noise(m / 71f) - 1), b = 1 - math.abs(2 * Noise(m / 27f + 7.3f) - 1), r = k.y;
            float d = math.smoothstep(3f, 16f, h) * r * (a * a * 10f + b * b * 3.6f);
            d += math.smoothstep(0.40f, 0.62f, Noise(m / 390f + 31.7f)) * math.smoothstep(0.14f, 0.42f, r) * math.smoothstep(1.4f, 3.6f, h) * (3f + 15f * r);
            d += (1 - math.smoothstep(0.05f, 0.16f, r)) * math.smoothstep(1.4f, 3f, h) * (1 - math.smoothstep(6f, 11f, h)) * b * 1.8f;
            return d * k.x;
        }
        public float Height(double x, double z) { float h = M.Height(x, z); return h <= 1.2f ? h : h + Relief(new float2((float)x, (float)z), h, MaskAt(x, z)); }
        public float3 Normal(double x, double z, float e = 2f) => math.normalize(new float3(Height(x - e, z) - Height(x + e, z), 2 * e, Height(x, z - e) - Height(x, z + e)));
        /// <summary>Share of trees 0..1 at a point; the same clumps as the ground colour.</summary>
        public static float Forest(float2 m, float forest) { float n = Noise(m / 170f + 3.1f) * 0.62f + Noise(m / 58f + 9.7f) * 0.38f; return math.smoothstep(-0.07f, 0.07f, forest * 0.86f - n); }
    }

    /// <summary>Data shared by everything in World/Land, built once per map load (about 0.1 s).</summary>
    public static class Land
    {
        public static LandSampler S; public static Texture2D MaskTex; static MapData forMap;
        public static NativeArray<float2>[] MinMax; // pyramid of lowest and highest ground, level 0 = 85.75 m blocks
        public static SitePlan Sites;
        static readonly int SeasonId = Shader.PropertyToID("_VoySeason"), TexId = Shader.PropertyToID("_VoyTexOrigin"), MaskId = Shader.PropertyToID("_VoyLandMask");

        public static void Ensure()
        {
            if (forMap == MapData.I && forMap != null) return; Free(); forMap = MapData.I; const int n = LandSampler.Mn;
            MinMax = new NativeArray<float2>[8]; MinMax[0] = new NativeArray<float2>(n * n, Allocator.Persistent, NativeArrayOptions.UninitializedMemory);
            new BlockJob { H = forMap.Sampler.H, Out = MinMax[0] }.Schedule(n, 16).Complete();
            for (int l = 1; l < MinMax.Length; l++) { int q = n >> l; MinMax[l] = new NativeArray<float2>(q * q, Allocator.Persistent, NativeArrayOptions.UninitializedMemory); new UpJob { In = MinMax[l - 1], Out = MinMax[l], N = q }.Schedule(q, 32).Complete(); }
            var ports = new NativeArray<float4>(PortDb.All.Length, Allocator.TempJob); for (int i = 0; i < ports.Length; i++) { var p = PortDb.All[i]; ports[i] = new float4((float)p.x, (float)p.z, p.size, 0); }
            var mask = new NativeArray<byte>(n * n * 4, Allocator.Persistent, NativeArrayOptions.UninitializedMemory); new MaskJob { MM = MinMax[0], Ports = ports, Out = mask }.Schedule(n, 8).Complete(); ports.Dispose();
            S = new LandSampler { M = forMap.Sampler, Mask = mask }; Sites = SitePlan.Build();
            foreach (var s in Sites.All) Farm(mask, s.x, s.z);
            MaskTex = new Texture2D(n, n, TextureFormat.RGBA32, false, true) { name = "VoyLandMask", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear, hideFlags = HideFlags.DontSave }; MaskTex.SetPixelData(mask, 0); MaskTex.Apply(false, true);
            Shader.SetGlobalTexture(MaskId, MaskTex);
        }
        static void Farm(NativeArray<byte> mask, double x, double z)
        {
            int cx = (int)((x + Geo.Half) / LandSampler.Mc), cz = (int)((z + Geo.Half) / LandSampler.Mc);
            for (int j = -4; j <= 4; j++) for (int i = -4; i <= 4; i++) { int a = cx + i, b = cz + j; if (a < 0 || b < 0 || a >= 1024 || b >= 1024) continue; int k = (b * 1024 + a) * 4 + 2; mask[k] = (byte)math.max(mask[k], 235 * math.saturate(1.25f - math.length(new float2(i, j)) / 3.6f)); }
        }
        /// <summary>Once per frame: port patch, season and texture origin.</summary>
        public static void Tick()
        {
            Ensure(); S.M = MapData.I.Sampler; float p = Clock.SeasonPhase; // 0.5 = middle of winter, 1.5 spring, 2.5 summer, 3.5 autumn
            float Near(float at, float w) { float d = Mathf.Abs(Mathf.Repeat(p - at + 2, 4) - 2); return Mathf.SmoothStep(1, 0, Mathf.Clamp01((d - w * 0.4f) / (w * 0.6f))); }
            Shader.SetGlobalVector(SeasonId, new Vector4(Near(2.7f, 1.25f), Near(3.45f, 0.62f), Near(0.5f, 0.85f), Near(1.6f, 0.8f)));
            Shader.SetGlobalVector(TexId, new Vector4((float)(WorldSpace.OriginX - System.Math.Floor(WorldSpace.OriginX / 1152) * 1152), (float)(WorldSpace.OriginZ - System.Math.Floor(WorldSpace.OriginZ / 1152) * 1152), 0, 0));
        }
        public static Vector4 Season => Shader.GetGlobalVector(SeasonId);
        /// <summary>Lowest and highest ground (without port patches) in a map square.</summary>
        public static float2 Range(double x, double z, float size)
        {
            int l = 0; double c = LandSampler.Mc; while (c < size + 60 && l < MinMax.Length - 1) { c *= 2; l++; } int n = LandSampler.Mn >> l;
            int x0 = math.clamp((int)math.floor((x - 30 + Geo.Half) / c), 0, n - 1), x1 = math.clamp((int)math.floor((x + size + 30 + Geo.Half) / c), 0, n - 1), z0 = math.clamp((int)math.floor((z - 30 + Geo.Half) / c), 0, n - 1), z1 = math.clamp((int)math.floor((z + size + 30 + Geo.Half) / c), 0, n - 1);
            var r = new float2(1e6f, -1e6f); for (int j = z0; j <= z1; j++) for (int i = x0; i <= x1; i++) { var v = MinMax[l][j * n + i]; r = new float2(math.min(r.x, v.x), math.max(r.y, v.y)); } return r;
        }
        public static void Free()
        {
            if (S.Mask.IsCreated) S.Mask.Dispose(); if (MinMax != null) foreach (var a in MinMax) if (a.IsCreated) a.Dispose(); MinMax = null; if (MaskTex) Object.Destroy(MaskTex); MaskTex = null; forMap = null; Sites = null; S = default;
        }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() { try { Free(); } catch { } forMap = null; MinMax = null; Sites = null; S = default; }

        [BurstCompile] struct BlockJob : IJobParallelFor
        {
            [ReadOnly] public NativeArray<ushort> H; [NativeDisableParallelForRestriction] public NativeArray<float2> Out;
            public void Execute(int r) { for (int c = 0; c < 1024; c++) { int lo = 65535, hi = 0; for (int j = 0; j < 4; j++) for (int i = 0; i < 4; i++) { int v = H[(r * 4 + j) * 4096 + c * 4 + i]; lo = math.min(lo, v); hi = math.max(hi, v); } Out[r * 1024 + c] = Geo.HMin + new float2(lo, hi) * ((Geo.HMax - Geo.HMin) / 65535f); } }
        }
        [BurstCompile] struct UpJob : IJobParallelFor
        {
            [ReadOnly] public NativeArray<float2> In; [NativeDisableParallelForRestriction] public NativeArray<float2> Out; public int N;
            public void Execute(int r) { for (int c = 0; c < N; c++) { int k = r * 2 * N * 2 + c * 2; float2 a = In[k], b = In[k + 1], d = In[k + N * 2], e = In[k + N * 2 + 1]; Out[r * N + c] = new float2(math.min(math.min(a.x, b.x), math.min(d.x, e.x)), math.max(math.max(a.y, b.y), math.max(d.y, e.y))); } }
        }
        [BurstCompile] struct MaskJob : IJobParallelFor
        {
            [ReadOnly] public NativeArray<float2> MM; [ReadOnly] public NativeArray<float4> Ports; [NativeDisableParallelForRestriction] public NativeArray<byte> Out;
            public void Execute(int r)
            {
                for (int c = 0; c < 1024; c++)
                {
                    var p = new float2((float)((c + 0.5) * LandSampler.Mc - Geo.Half), (float)((r + 0.5) * LandSampler.Mc - Geo.Half)); float allow = 1, farm = 0;
                    for (int i = 0; i < Ports.Length; i++) { float d = math.distance(p, Ports[i].xy); if (d > 3600) continue; allow = math.min(allow, math.smoothstep(620f, 980f, d)); farm = math.max(farm, 1 - math.smoothstep(900f, 1700f + 600f * Ports[i].z, d)); }
                    float sum = 0, w = 0; for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) { int a = c + i, b = r + j; if (a < 0 || b < 0 || a > 1023 || b > 1023) continue; float q = 1f / (1 + i * i + j * j); var v = MM[b * 1024 + a]; sum += q * math.max(0, v.y - math.max(v.x, 0) * 0.55f); w += q; }
                    float relief = math.saturate(sum / w / 95f), low = LandSampler.Noise(p / 1500f + 5.5f); farm = math.max(farm, math.smoothstep(0.62f, 0.8f, low) * 0.8f) * (1 - math.smoothstep(0.45f, 0.8f, relief));
                    int k = (r * 1024 + c) * 4; Out[k] = (byte)(allow * 255); Out[k + 1] = (byte)(relief * 255); Out[k + 2] = (byte)(farm * 255); Out[k + 3] = (byte)(LandSampler.Noise(p / 2600f + 50.5f) * 255);
                }
            }
        }
    }
}
