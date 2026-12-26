using System;
using System.IO;
using System.IO.Compression;
using Unity.Collections;
using Unity.Mathematics;
using UnityEngine;

namespace Voyage
{
    /// <summary>High-resolution ground of one port, laid over the base height map. Axis-aligned in map space.</summary>
    public sealed class MapPatch
    {
        public const int Size = 288;               // samples per side
        public const float Cell = 2.5f;            // metres per sample
        public const float Half = Size * Cell / 2; // 360 m
        public double CenterX, CenterZ;
        /// <summary>x = height (m, sea level 0), y = blend over the base map 0..1, z = paving 0..1, w = bare earth 0..1. Index = row * Size + column, row 0 = south.</summary>
        public Vector4[] Data = new Vector4[Size * Size];
        public double2 MapPosition(int column, int row) => new double2(CenterX - Half + (column + 0.5) * Cell, CenterZ - Half + (row + 0.5) * Cell);
    }

    /// <summary>Burst-safe reader of height, coast distance and wave shelter. The HLSL twin is Shaders/VoyageMap.hlsl.</summary>
    public struct MapSampler
    {
        [ReadOnly] public NativeArray<ushort> H;
        [ReadOnly] public NativeArray<byte> C;
        [ReadOnly] public NativeArray<float4> P;
        public double PatchX, PatchZ;
        public int HasPatch;

        static float4 W(float t)
        {
            float t2 = t * t, t3 = t2 * t, i = 1 - t;
            return new float4(i * i * i, 3 * t3 - 6 * t2 + 4, -3 * t3 + 3 * t2 + 3 * t + 1, t3) / 6f;
        }
        float Base(double x, double z)
        {
            double gx = (x + Geo.Half) / Geo.Cell - 0.5, gz = (z + Geo.Half) / Geo.Cell - 0.5;
            int cx = (int)math.floor(gx), cz = (int)math.floor(gz);
            float4 wx = W((float)(gx - cx)), wz = W((float)(gz - cz));
            float sum = 0;
            for (int j = 0; j < 4; j++)
            {
                int r = math.clamp(cz - 1 + j, 0, Geo.N - 1) * Geo.N; float row = 0;
                for (int i = 0; i < 4; i++) row += wx[i] * H[r + math.clamp(cx - 1 + i, 0, Geo.N - 1)];
                sum += wz[j] * row;
            }
            return Geo.HMin + sum * ((Geo.HMax - Geo.HMin) / 65535f);
        }
        float4 PatchAt(double x, double z)
        {
            float gx = (float)((x - PatchX + MapPatch.Half) / MapPatch.Cell) - 0.5f, gz = (float)((z - PatchZ + MapPatch.Half) / MapPatch.Cell) - 0.5f;
            if (HasPatch == 0 || gx < 0 || gz < 0 || gx >= MapPatch.Size - 1 || gz >= MapPatch.Size - 1) return 0;
            int cx = (int)gx, cz = (int)gz; float fx = gx - cx, fz = gz - cz; int k = cz * MapPatch.Size + cx;
            return math.lerp(math.lerp(P[k], P[k + 1], fx), math.lerp(P[k + MapPatch.Size], P[k + MapPatch.Size + 1], fx), fz);
        }
        /// <summary>Ground height in metres; below 0 is the sea bed.</summary>
        public float Height(double x, double z)
        {
            float4 p = PatchAt(x, z);
            return p.y >= 0.999f ? p.x : math.lerp(Base(x, z), p.x, p.y);
        }
        public float3 Normal(double x, double z, float e = 2f)
            => math.normalize(new float3(Height(x - e, z) - Height(x + e, z), 2 * e, Height(x, z - e) - Height(x, z + e)));
        /// <summary>Signed distance to the coast in metres: above 0 inland, below 0 at sea. Limited to about ±1000.</summary>
        public float Coast(double x, double z)
        {
            const int n = Geo.N / 2;
            float gx = (float)((x + Geo.Half) / (Geo.Cell * 2) - 0.5), gz = (float)((z + Geo.Half) / (Geo.Cell * 2) - 0.5);
            gx = math.clamp(gx, 0, n - 1.001f); gz = math.clamp(gz, 0, n - 1.001f);
            int cx = (int)gx, cz = (int)gz; float fx = gx - cx, fz = gz - cz; int k = cz * n + cx;
            float v = math.lerp(math.lerp(C[k], C[k + 1], fx), math.lerp(C[k + n], C[k + n + 1], fx), fz);
            return (v - 127f) * 8f;
        }
        /// <summary>Wave height factor: small near the coast and inside ports, 1 in open water.</summary>
        public float WaveDamp(double x, double z)
        {
            float d = math.lerp(0.10f, 1f, math.smoothstep(15f, 420f, -Coast(x, z)));
            if (HasPatch != 0)
            {
                float r = (float)math.length(new double2(x - PatchX, z - PatchZ));
                d *= math.lerp(0.45f, 1f, math.smoothstep(260f, 620f, r));
            }
            return d;
        }
    }

    /// <summary>Loads the map of Europe and publishes it to the CPU and to every shader.</summary>
    public sealed class MapData : IDisposable
    {
        public static MapData I { get; private set; }
        public MapSampler Sampler;
        public Texture2D HeightTex, CoastTex, BiomeTex, PatchTex;
        byte[] biome;
        NativeArray<float4> patch;

        public static MapData Load()
        {
            I?.Dispose();
            var m = new MapData(); m.Init(); I = m; return m;
        }
        static byte[] Inflate(string name, int size)
        {
            var asset = Resources.Load<TextAsset>("Voyage/Map/" + name);
            if (asset == null) throw new FileNotFoundException("지도 파일이 없습니다: " + name);
            var raw = asset.bytes; var dst = new byte[size]; int at = 0;
            using (var ms = new MemoryStream(raw, 2, raw.Length - 2)) // skip the zlib header
            using (var ds = new DeflateStream(ms, CompressionMode.Decompress))
                while (at < size) { int r = ds.Read(dst, at, size - at); if (r <= 0) break; at += r; }
            Resources.UnloadAsset(asset);
            if (at != size) throw new InvalidDataException($"지도 파일이 손상되었습니다: {name} ({at}/{size})");
            return dst;
        }
        unsafe void Init()
        {
            const int n = Geo.N, c = Geo.N / 2, b = 1024;
            var h = Inflate("height", n * n * 2);
            var H = new NativeArray<ushort>(n * n, Allocator.Persistent, NativeArrayOptions.UninitializedMemory);
            fixed (byte* p = h)
            {
                ushort* s = (ushort*)p;
                for (int r = 0; r < n; r++) { ushort v = 0; int o = r * n; for (int i = 0; i < n; i++) { v = (ushort)(v + s[o + i]); H[o + i] = v; } }
            }
            var k = Inflate("coast", c * c);
            var C = new NativeArray<byte>(c * c, Allocator.Persistent, NativeArrayOptions.UninitializedMemory);
            for (int r = 0; r < c; r++) { sbyte v = 0; int o = r * c; for (int i = 0; i < c; i++) { v = (sbyte)(v + (sbyte)k[o + i]); C[o + i] = (byte)(v + 127); } }
            biome = Inflate("biome", b * b * 4);
            for (int r = 0; r < b; r++) { byte v = 0; int o = r * b * 4; for (int i = 0; i < b * 4; i++) { v = (byte)(v + biome[o + i]); biome[o + i] = v; } }
            patch = new NativeArray<float4>(MapPatch.Size * MapPatch.Size, Allocator.Persistent);
            Sampler = new MapSampler { H = H, C = C, P = patch };

            HeightTex = Tex(n, TextureFormat.R16, "VoyHeight"); HeightTex.SetPixelData(H, 0); HeightTex.Apply(false, true);
            CoastTex = Tex(c, TextureFormat.R8, "VoyCoast"); CoastTex.SetPixelData(C, 0); CoastTex.Apply(false, true);
            BiomeTex = Tex(b, TextureFormat.RGBA32, "VoyBiome"); BiomeTex.SetPixelData(biome, 0); BiomeTex.Apply(false, true);
            PatchTex = Tex(MapPatch.Size, TextureFormat.RGBAFloat, "VoyPatch"); PatchTex.SetPixelData(patch, 0); PatchTex.Apply(false, false);
            Publish();
        }
        static Texture2D Tex(int n, TextureFormat f, string name) =>
            new Texture2D(n, n, f, false, true) { name = name, wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear, hideFlags = HideFlags.DontSave };
        public void Publish()
        {
            Shader.SetGlobalTexture("_VoyHeight", HeightTex); Shader.SetGlobalTexture("_VoyCoast", CoastTex);
            Shader.SetGlobalTexture("_VoyBiome", BiomeTex); Shader.SetGlobalTexture("_VoyPatch", PatchTex);
            Shader.SetGlobalVector("_VoyPatchInfo", new Vector4((float)Sampler.PatchX, (float)Sampler.PatchZ, MapPatch.Half, Sampler.HasPatch));
            WorldSpace.Push();
        }
        /// <summary>Lays a port's detailed ground over the map. Pass null to remove it. Main thread only, never while a job is reading the sampler.</summary>
        public void SetPatch(MapPatch p)
        {
            Sampler.HasPatch = p == null ? 0 : 1;
            if (p != null)
            {
                Sampler.PatchX = p.CenterX; Sampler.PatchZ = p.CenterZ;
                for (int i = 0; i < p.Data.Length; i++) patch[i] = p.Data[i];
                PatchTex.SetPixelData(patch, 0); PatchTex.Apply(false, false);
            }
            Publish();
        }
        public float Height(double x, double z) => Sampler.Height(x, z);
        public float HeightAt(Vector3 scene) => Sampler.Height(WorldSpace.OriginX + scene.x, WorldSpace.OriginZ + scene.z);
        public float Coast(double x, double z) => Sampler.Coast(x, z);
        /// <summary>x = dryness, y = forest, z = conifer share, w = snow. All 0..1.</summary>
        public Vector4 Biome(double x, double z)
        {
            int cx = math.clamp((int)((x + Geo.Half) / (Geo.Cell * 4)), 0, 1023), cz = math.clamp((int)((z + Geo.Half) / (Geo.Cell * 4)), 0, 1023);
            int i = (cz * 1024 + cx) * 4; return new Vector4(biome[i], biome[i + 1], biome[i + 2], biome[i + 3]) / 255f;
        }
        public static bool Inside(double x, double z, double margin = 300) => math.abs(x) < Geo.Half - margin && math.abs(z) < Geo.Half - margin;
        public void Dispose()
        {
            if (Sampler.H.IsCreated) Sampler.H.Dispose(); if (Sampler.C.IsCreated) Sampler.C.Dispose(); if (patch.IsCreated) patch.Dispose();
            foreach (var t in new[] { HeightTex, CoastTex, BiomeTex, PatchTex }) if (t) { if (Application.isPlaying) UnityEngine.Object.Destroy(t); else UnityEngine.Object.DestroyImmediate(t); }
            if (I == this) I = null;
        }
    }
}
