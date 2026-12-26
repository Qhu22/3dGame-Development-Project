using Unity.Collections;
using Unity.Mathematics;
using UnityEngine;
using UnityEngine.Rendering;

namespace Voyage.World
{
    /// <summary>Draws the ground of Europe: map-aligned tiles of 32 x 32 cells whose size doubles with distance, morphing into each other in the vertex shader (Shaders/Terrain.shader), all in one instanced call.</summary>
    [WorldSystem(110), DefaultExecutionOrder(600)]
    public sealed class TerrainSystem : MonoBehaviour
    {
        public static TerrainSystem I { get; private set; }
        const int Cells = 32, Levels = 7, Max = 4096; const float Size0 = 64, Reach = 21000;
        public static bool Off; public int Tiles { get; private set; }
        Mesh mesh; Material mat; GraphicsBuffer tiles, args; NativeArray<float4> list; readonly GraphicsBuffer.IndirectDrawIndexedArgs[] a = new GraphicsBuffer.IndirectDrawIndexedArgs[1]; MaterialPropertyBlock mpb; readonly Plane[] planes = new Plane[6]; readonly float4[] pl = new float4[6]; int n; float2 cam; float range, unit; bool patch; double px, pz;

        void OnEnable()
        {
            I = this; Land.Ensure(); mat = LandArt.Material("Terrain", "Voyage/Terrain"); mpb = new MaterialPropertyBlock(); list = new NativeArray<float4>(Max, Allocator.Persistent);
            tiles = new GraphicsBuffer(GraphicsBuffer.Target.Structured, Max, 16); args = new GraphicsBuffer(GraphicsBuffer.Target.IndirectArguments, 1, GraphicsBuffer.IndirectDrawIndexedArgs.size); mesh = Grid();
        }
        void OnDisable() { if (I == this) I = null; if (list.IsCreated) list.Dispose(); tiles?.Dispose(); args?.Dispose(); if (mesh) Destroy(mesh); }
        void OnDestroy() => Land.Free();
        static Mesh Grid()
        {
            int k = Cells + 1; var v = new Vector3[k * k]; var t = new int[Cells * Cells * 6]; int q = 0; for (int z = 0; z < k; z++) for (int x = 0; x < k; x++) v[z * k + x] = new Vector3(x, 0, z);
            for (int z = 0; z < Cells; z++) for (int x = 0; x < Cells; x++) { int i = z * k + x; t[q++] = i; t[q++] = i + k; t[q++] = i + k + 1; t[q++] = i; t[q++] = i + k + 1; t[q++] = i + 1; }
            var m = new Mesh { name = "LandTile", hideFlags = HideFlags.DontSave }; m.SetVertices(v); m.SetTriangles(t, 0); m.bounds = new Bounds(Vector3.zero, Vector3.one * 1e5f); m.UploadMeshData(true); return m;
        }
        void LateUpdate()
        {
            Land.Tick(); var c = View.Cam; if (!c || Off || !mat) return; var s = MapData.I.Sampler; patch = s.HasPatch != 0; px = s.PatchX; pz = s.PatchZ;
            GeometryUtility.CalculateFrustumPlanes(c, planes); for (int i = 0; i < 6; i++) pl[i] = new float4(planes[i].normal, planes[i].distance);
            var p = c.transform.position; cam = new float2(p.x, p.z); unit = Size0; range = unit * 8 * Mathf.Clamp(Mathf.Sqrt(View.Magnify), 1, 2.4f) * (Options.I.quality == 0 ? 0.9f : 1); n = 0;
            double root = Size0 * (1 << (Levels - 1)); double mx = WorldSpace.OriginX + p.x, mz = WorldSpace.OriginZ + p.z; int x0 = (int)math.floor((mx - Reach) / root), x1 = (int)math.floor((mx + Reach) / root), z0 = (int)math.floor((mz - Reach) / root), z1 = (int)math.floor((mz + Reach) / root);
            for (int z = z0; z <= z1; z++) for (int x = x0; x <= x1; x++) Visit(x * root, z * root, Levels - 1);
            Tiles = n; if (n == 0) return; tiles.SetData(list, 0, 0, n); a[0].indexCountPerInstance = mesh.GetIndexCount(0); a[0].instanceCount = (uint)n; args.SetData(a); mpb.SetBuffer("_Tiles", tiles); mpb.SetVector("_TileInfo", new Vector4(range / Size0, 0, 0, 0));
            var rp = new RenderParams(mat) { worldBounds = new Bounds(p, Vector3.one * 60000), matProps = mpb, receiveShadows = true, shadowCastingMode = ShadowCastingMode.Off, layer = 11 }; Graphics.RenderMeshIndirect(rp, mesh, args);
        }
        void Visit(double x, double z, int level)
        {
            float size = Size0 * (1 << level); float2 lo = new float2((float)(x - WorldSpace.OriginX), (float)(z - WorldSpace.OriginZ)), hi = lo + size; float d = math.length(math.max(0, math.max(lo - cam, cam - hi))); if (d > Reach) return;
            if (x > Geo.Half + 3000 || z > Geo.Half + 3000 || x + size < -Geo.Half - 3000 || z + size < -Geo.Half - 3000) return;
            var h = Land.Range(x, z, size); if (patch && math.abs(x + size / 2 - px) < size / 2 + MapPatch.Half && math.abs(z + size / 2 - pz) < size / 2 + MapPatch.Half) h = new float2(math.min(h.x, -30), math.max(h.y, 60)); if (h.y < -34) return; h.y += h.y > 1 ? 30 : 1;
            for (int i = 0; i < 6; i++) { var q = pl[i]; if (q.x * (q.x > 0 ? hi.x : lo.x) + q.y * (q.y > 0 ? h.y : h.x) + q.z * (q.z > 0 ? hi.y : lo.y) + q.w < 0) return; }
            if (level > 0 && d < range * (1 << (level - 1))) { double s = size / 2; Visit(x, z, level - 1); Visit(x + s, z, level - 1); Visit(x, z + s, level - 1); Visit(x + s, z + s, level - 1); return; }
            if (n < Max) list[n++] = new float4(lo, size / Cells, size);
        }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() { I = null; Off = false; }
    }

    /// <summary>Materials and models of the land.</summary>
    public static class LandArt
    {
        public static Material Material(string file, string shader)
        {
            var m = Resources.Load<Material>("Voyage/Land/" + file); if (m) return m; var s = Shader.Find(shader); if (!s) { Debug.LogError("셰이더가 없습니다: " + shader); return null; } return new Material(s) { hideFlags = HideFlags.DontSave };
        }
    }
}
