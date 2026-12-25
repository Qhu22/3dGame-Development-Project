using System;
using System.Collections.Generic;
using Unity.Burst;
using Unity.Collections;
using Unity.Jobs;
using Unity.Mathematics;
using UnityEngine;

namespace Voyage.Ships
{
    /// <summary>Sea routes: A* over a 2048 grid of navigable water (43 m cells). Used by the autopilot, the map screen and ships of the AI.</summary>
    public static class Nav
    {
        public const int Size = Geo.N / 2; public const double CellSize = Geo.Cell * 2;
        static NativeArray<byte> cost; // 0 = land or too shallow, 1 = open .. 6 = close to the shore
        static readonly List<Pending> running = new List<Pending>();
        sealed class Pending { public JobHandle h; public Job job; public Action<List<double2>> done; public double2 a, b; }

        public static void Init()
        {
            if (cost.IsCreated) return; cost = new NativeArray<byte>(Size * Size, Allocator.Persistent);
            new Build { map = MapData.I.Sampler, cost = cost }.Schedule(Size, 16).Complete();
        }
        [BurstCompile] struct Build : IJobParallelFor
        {
            [ReadOnly] public MapSampler map; [NativeDisableParallelForRestriction] public NativeArray<byte> cost;
            public void Execute(int r)
            {
                for (int c = 0; c < Size; c++)
                {
                    int k = r * Size + c; float d = -(map.C[k] - 127f) * 8f; if (d < 26) { cost[k] = 0; continue; }
                    double x = (c + 0.5) * CellSize - Geo.Half, z = (r + 0.5) * CellSize - Geo.Half; bool ok = map.Height(x, z) < -4.6f;
                    cost[k] = (byte)(!ok ? 0 : d < 60 ? 6 : d < 120 ? 4 : d < 260 ? 2 : 1);
                }
            }
        }
        public static bool Navigable(double x, double z) { int c = (int)((x + Geo.Half) / CellSize), r = (int)((z + Geo.Half) / CellSize); return c >= 0 && r >= 0 && c < Size && r < Size && cost.IsCreated && cost[r * Size + c] != 0; }

        /// <summary>Finds a route off the main thread. done receives map points from a to b, or null when there is none.</summary>
        public static void Find(double2 a, double2 b, Action<List<double2>> done)
        {
            Init(); var j = new Job { cost = cost, start = Cell(a), goal = Cell(b), path = new NativeList<int>(256, Allocator.Persistent) };
            running.Add(new Pending { job = j, h = j.Schedule(), done = done, a = a, b = b }); JobHandle.ScheduleBatchedJobs();
        }
        static int2 Cell(double2 p) => new int2(math.clamp((int)((p.x + Geo.Half) / CellSize), 1, Size - 2), math.clamp((int)((p.y + Geo.Half) / CellSize), 1, Size - 2));
        /// <summary>Delivers finished routes. WorldRig calls it every frame.</summary>
        public static void Pump(bool wait = false)
        {
            for (int i = running.Count - 1; i >= 0; i--)
            {
                var p = running[i]; if (!wait && !p.h.IsCompleted) continue; p.h.Complete(); running.RemoveAt(i); List<double2> r = null;
                if (p.job.path.Length > 0) r = Simplify(p.job.path.AsArray(), p.a, p.b); p.job.path.Dispose(); p.done?.Invoke(r);
            }
        }
        static bool Clear(double2 a, double2 b)
        {
            double d = math.length(b - a); int n = (int)(d / (CellSize * 0.5)) + 1; byte worst = 1; int c0 = CostAt(a), c1 = CostAt(b); int lim = math.max(c0, c1);
            for (int i = 0; i <= n; i++) { int c = CostAt(math.lerp(a, b, i / (double)n)); if (c == 0 || c > lim) return false; worst = (byte)math.max(worst, c); }
            return true;
        }
        static int CostAt(double2 p) { var c = Cell(p); return cost[c.y * Size + c.x]; }
        static List<double2> Simplify(NativeArray<int> cells, double2 a, double2 b)
        {
            var q = new List<double2>(cells.Length); for (int i = cells.Length - 1; i >= 0; i--) q.Add(new double2((cells[i] % Size + 0.5) * CellSize - Geo.Half, (cells[i] / Size + 0.5) * CellSize - Geo.Half));
            var o = new List<double2> { a }; int at = 0;
            while (at < q.Count - 1) { int far = at + 1; for (int step = 64; step >= 1; step /= 2) while (far + step < q.Count && Clear(q[at], q[far + step])) far += step; at = far; o.Add(q[at]); }
            o[o.Count - 1] = b; return o;
        }
        [BurstCompile] struct Job : IJob
        {
            [ReadOnly] public NativeArray<byte> cost; public int2 start, goal; public NativeList<int> path;
            struct Node { public float f; public int k; }
            static void Push(ref NativeList<Node> h, Node n) { h.Add(n); int i = h.Length - 1; while (i > 0) { int p = (i - 1) >> 1; if (h[p].f <= n.f) break; h[i] = h[p]; i = p; } h[i] = n; }
            static Node Pop(ref NativeList<Node> h) { Node top = h[0], l = h[h.Length - 1]; h.RemoveAt(h.Length - 1); int n = h.Length; if (n == 0) return top; int i = 0; while (true) { int c = 2 * i + 1; if (c >= n) break; if (c + 1 < n && h[c + 1].f < h[c].f) c++; if (h[c].f >= l.f) break; h[i] = h[c]; i = c; } h[i] = l; return top; }
            int Near(int2 p) { for (int r = 0; r < 24; r++) for (int y = -r; y <= r; y++) for (int x = -r; x <= r; x++) { if (math.max(math.abs(x), math.abs(y)) != r) continue; var q = p + new int2(x, y); if (q.x < 1 || q.y < 1 || q.x >= Size - 1 || q.y >= Size - 1) continue; int k = q.y * Size + q.x; if (cost[k] != 0) return k; } return -1; }
            public void Execute()
            {
                int s = Near(start), g = Near(goal); if (s < 0 || g < 0) return; int gx = g % Size, gz = g / Size;
                var G = new NativeArray<float>(Size * Size, Allocator.Temp); var from = new NativeArray<int>(Size * Size, Allocator.Temp); for (int i = 0; i < G.Length; i++) G[i] = float.MaxValue;
                var open = new NativeList<Node>(4096, Allocator.Temp); G[s] = 0; from[s] = -1; Push(ref open, new Node { f = 0, k = s });
                while (open.Length > 0)
                {
                    var n = Pop(ref open); int k = n.k; if (k == g) break; int cx = k % Size, cz = k / Size; if (cx < 1 || cz < 1 || cx >= Size - 1 || cz >= Size - 1) continue;
                    float hk = H(cx, cz, gx, gz); if (n.f > G[k] + hk + 0.01f) continue;
                    for (int dz = -1; dz <= 1; dz++) for (int dx = -1; dx <= 1; dx++)
                    {
                        if (dx == 0 && dz == 0) continue; int q = k + dz * Size + dx; byte c = cost[q]; if (c == 0) continue;
                        if (dx != 0 && dz != 0 && (cost[k + dx] == 0 || cost[k + dz * Size] == 0)) continue;
                        float ng = G[k] + (dx != 0 && dz != 0 ? 1.41421f : 1f) * (1 + (c - 1) * 0.25f); if (ng >= G[q]) continue; G[q] = ng; from[q] = k; Push(ref open, new Node { f = ng + H(cx + dx, cz + dz, gx, gz), k = q });
                    }
                }
                if (G[g] == float.MaxValue) return; for (int k = g; k >= 0; k = from[k]) path.Add(k);
            }
            static float H(int x, int z, int gx, int gz) { float a = math.abs(x - gx), b = math.abs(z - gz); return math.max(a, b) + 0.41421f * math.min(a, b); }
        }
        public static float Length(List<double2> p) { double d = 0; if (p != null) for (int i = 1; i < p.Count; i++) d += math.length(p[i] - p[i - 1]); return (float)d; }
        public static void Dispose() { Pump(true); if (cost.IsCreated) cost.Dispose(); }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() { running.Clear(); if (cost.IsCreated) cost.Dispose(); cost = default; }
    }
}
