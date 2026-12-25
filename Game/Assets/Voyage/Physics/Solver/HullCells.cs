using System;
using Unity.Mathematics;

namespace Voyage.Physics
{
    /// <summary>One vertical slice of the hull in the ship frame: from yb (planking) to yt (deck edge).</summary>
    public struct Cell { public float x, z, yb, yt, area, w; }

    /// <summary>Cuts a hull into buoyancy cells, contact points and an outline. Works from the artist's table or from a plain built-in shape.</summary>
    public static class HullCells
    {
        public const int NZ = 10, NX = 8, Max = NZ * NX;

        public static HullTable Plain(float L, float B, float D)
        {
            const int ns = 13, nh = 9; var t = new HullTable { stations = new float[ns], heights = new float[nh], halfBreadth = new float[ns][], keelY = new float[ns], sheerY = new float[ns] };
            for (int j = 0; j < nh; j++) t.heights[j] = D * 1.15f * j / (nh - 1);
            for (int i = 0; i < ns; i++)
            {
                float u = i / (ns - 1f) * 2 - 1, a = math.abs(u); t.stations[i] = u * L / 2;
                float plan = u > 0 ? 1 - math.pow(a, 2.6f) : 1 - 0.42f * math.pow(a, 2.4f), fine = 0.34f + (u > 0 ? 0.75f : 0.85f) * math.pow(a, 2.2f);
                t.keelY[i] = u > 0 ? 0.30f * D * math.pow(a, 5) : 0.08f * D * math.pow(a, 4); t.sheerY[i] = D * (1 + 0.12f * a * a); t.halfBreadth[i] = new float[nh];
                for (int j = 0; j < nh; j++) { float y = t.heights[j]; t.halfBreadth[i][j] = y <= t.keelY[i] ? 0 : B / 2 * plan * math.pow(math.saturate((y - t.keelY[i]) / (D - t.keelY[i])), fine); }
            }
            return t;
        }
        public static bool Usable(HullTable t)
        {
            if (t?.stations == null || t.heights == null || t.halfBreadth == null || t.stations.Length < 4 || t.heights.Length < 3 || t.halfBreadth.Length != t.stations.Length) return false;
            foreach (var r in t.halfBreadth) if (r == null || r.Length != t.heights.Length) return false;
            return true;
        }
        static int Span(float[] a, float v, out float f)
        {
            int i = 0; while (i < a.Length - 2 && v > a[i + 1]) i++; f = math.saturate((v - a[i]) / math.max(1e-4f, a[i + 1] - a[i])); return i;
        }
        public static float Half(HullTable t, float z, float y)
        {
            if (z < t.stations[0] || z > t.stations[t.stations.Length - 1] || y < t.heights[0] - 1e-3f) return 0;
            int i = Span(t.stations, z, out float f), j = Span(t.heights, y, out float g);
            return math.lerp(math.lerp(t.halfBreadth[i][j], t.halfBreadth[i][j + 1], g), math.lerp(t.halfBreadth[i + 1][j], t.halfBreadth[i + 1][j + 1], g), f);
        }
        static float Line(float[] a, HullTable t, float z, float def) { if (a == null || a.Length != t.stations.Length) return def; int i = Span(t.stations, z, out float f); return math.lerp(a[i], a[i + 1], f); }
        public static float Keel(HullTable t, float z) => math.max(0, Line(t.keelY, t, z, 0));
        public static float Sheer(HullTable t, float z, float depth) => math.max(depth * 0.8f, Line(t.sheerY, t, z, depth));
        /// <summary>Widest half-breadth at a station up to the deck edge.</summary>
        public static float Widest(HullTable t, float z, float depth) { float m = 0; for (int k = 1; k <= 8; k++) m = math.max(m, Half(t, z, Sheer(t, z, depth) * k / 8f)); return m; }

        public static Cell[] Build(HullTable t, float depth)
        {
            var c = new Cell[Max]; int n = 0; float z0 = t.stations[0], z1 = t.stations[t.stations.Length - 1], dz = (z1 - z0) / NZ;
            for (int i = 0; i < NZ; i++)
            {
                float zc = z0 + (i + 0.5f) * dz, hb = math.max(0.05f, math.max(Widest(t, zc, depth), 0.5f * (Widest(t, zc - dz * 0.4f, depth) + Widest(t, zc + dz * 0.4f, depth)))), dx = 2 * hb / NX;
                for (int j = 0; j < NX; j++)
                {
                    float xc = -hb + (j + 0.5f) * dx, yb = 0, yt = 0; int ok = 0;
                    for (int a = 0; a < 3; a++) for (int b = 0; b < 3; b++)
                    {
                        float z = zc + (a - 1) * dz / 3, x = math.abs(xc + (b - 1) * dx / 3), top = Sheer(t, z, depth), lo = Keel(t, z); const int m = 24; float found = -1;
                        for (int k = 0; k <= m; k++) { float y = math.lerp(lo, top, k / (float)m); if (Half(t, z, y) >= x) { found = y; break; } }
                        if (found >= 0) { yb += found; yt += top; ok++; }
                    }
                    if (ok > 0) c[n++] = new Cell { x = xc, z = zc, yb = yb / ok, yt = yt / ok, area = dx * dz * ok / 9f };
                }
            }
            while (n < Max) c[n++] = new Cell { yb = 1e3f, yt = 1e3f }; // empty
            return c;
        }
    }
}
