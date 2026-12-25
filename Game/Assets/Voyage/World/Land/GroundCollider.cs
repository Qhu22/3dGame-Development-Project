using Unity.Burst;
using Unity.Collections;
using Unity.Jobs;
using Unity.Mathematics;
using UnityEngine;

namespace Voyage.World
{
    /// <summary>Solid ground (layer Terrain) under the walking captain, 1.5 m cells, and coarser under the ship when it is close to land. The mesh is made and baked by jobs, then swapped.</summary>
    [WorldSystem(116)]
    public sealed class GroundCollider : MonoBehaviour
    {
        const int N = 64; sealed class Patch { public Mesh[] mesh = new Mesh[2]; public MeshCollider col; public int cur; public JobHandle job; public bool busy, valid; public double cx, cz, nx, nz; public NativeArray<float3> v; public float cell; public int state; }
        Patch walk, sea; int[] tris; public static GroundCollider I { get; private set; } double patchKey;
        void OnEnable()
        {
            I = this; Land.Ensure(); tris = new int[N * N * 6]; int q = 0, k = N + 1; for (int z = 0; z < N; z++) for (int x = 0; x < N; x++) { int i = z * k + x; tris[q++] = i; tris[q++] = i + k; tris[q++] = i + k + 1; tris[q++] = i; tris[q++] = i + k + 1; tris[q++] = i + 1; }
            walk = Make("Ground near captain", 1.5f); sea = Make("Ground near ship", 4f); WorldSpace.Shifted += Moved; WorldSpace.Scrolled += Moved; WorldSpace.Teleported += Lost;
        }
        void OnDisable() { WorldSpace.Shifted -= Moved; WorldSpace.Scrolled -= Moved; WorldSpace.Teleported -= Lost; Drop(walk); Drop(sea); if (I == this) I = null; }
        Patch Make(string name, float cell)
        {
            var go = new GameObject(name) { layer = Mathf.Max(0, LayerMask.NameToLayer("Terrain")) }; go.transform.SetParent(transform, false); var p = new Patch { col = go.AddComponent<MeshCollider>(), cell = cell, v = new NativeArray<float3>((N + 1) * (N + 1), Allocator.Persistent) }; p.col.enabled = false;
            for (int i = 0; i < 2; i++) { p.mesh[i] = new Mesh { name = name, hideFlags = HideFlags.DontSave }; p.mesh[i].MarkDynamic(); p.mesh[i].SetVertices(p.v); p.mesh[i].SetTriangles(tris, 0, false); } return p;
        }
        void Drop(Patch p) { if (p == null) return; p.job.Complete(); if (p.v.IsCreated) p.v.Dispose(); foreach (var m in p.mesh) if (m) Destroy(m); }
        void Moved(Vector3 d) { Place(walk); Place(sea); }
        void Lost() { foreach (var p in new[] { walk, sea }) { p.valid = false; p.col.enabled = false; } }
        void Place(Patch p) { if (p.valid) p.col.transform.position = WorldSpace.ToScene(p.cx, p.cz); }
        void Update()
        {
            var f = WorldSpace.ToMap(View.Focus); bool ashore = Bus.Mode == GameMode.Ashore; Land.Ensure(); var s = MapData.I.Sampler; double key = s.HasPatch == 0 ? 0 : s.PatchX * 3.7 + s.PatchZ; if (key != patchKey) { patchKey = key; walk.valid = sea.valid = false; }
            Run(walk, ashore, f, 20); Run(sea, !ashore && Bus.Mode != GameMode.Title && s.Coast(f.x, f.y) > -170, f, 55);
        }
        void Run(Patch p, bool on, double2 f, float step)
        {
            if (p.state == 1) { p.job.Complete(); var m = p.mesh[1 - p.cur]; m.SetVertices(p.v); m.RecalculateBounds(); p.job = new Bake { id = m.GetEntityId() }.Schedule(); p.state = 2; JobHandle.ScheduleBatchedJobs(); return; }
            if (p.state == 2) { if (!p.job.IsCompleted) return; p.job.Complete(); p.cur = 1 - p.cur; p.cx = p.nx; p.cz = p.nz; p.valid = on; Place(p); p.col.sharedMesh = null; p.col.sharedMesh = p.mesh[p.cur]; p.col.enabled = on; p.state = 0; return; }
            if (!on) { if (p.col.enabled) { p.col.enabled = false; p.valid = false; } return; }
            if (p.valid && math.abs(f.x - p.cx) < step && math.abs(f.y - p.cz) < step) return; double g = p.cell * 4; p.nx = math.round(f.x / g) * g; p.nz = math.round(f.y / g) * g;
            Land.S.M = MapData.I.Sampler; new Fill { S = Land.S, X = p.nx, Z = p.nz, Cell = p.cell, V = p.v }.Schedule(N + 1, 8).Complete(); p.state = 1;
        }
        [BurstCompile] struct Fill : IJobParallelFor
        {
            [ReadOnly] public LandSampler S; public double X, Z; public float Cell; [NativeDisableParallelForRestriction] public NativeArray<float3> V;
            public void Execute(int r) { for (int c = 0; c <= N; c++) { float x = (c - N / 2) * Cell, z = (r - N / 2) * Cell; V[r * (N + 1) + c] = new float3(x, S.Height(X + x, Z + z), z); } }
        }
        struct Bake : IJob { public EntityId id; public void Execute() => UnityEngine.Physics.BakeMesh(id, false); }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() => I = null;
    }
}
