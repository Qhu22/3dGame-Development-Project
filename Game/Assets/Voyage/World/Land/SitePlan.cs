using System.Collections.Generic;
using Unity.Mathematics;
using UnityEngine;

namespace Voyage.World
{
    public enum SiteKind { Hamlet, Farm, Chapel, Monastery, Watchtower, Castle, Windmill, Beacon, SaltPan, Vineyard }
    public struct SitePiece { public int mesh; public Vector3 at; public float yaw, scale; public Matrix4x4 rot; }
    public sealed class Site
    {
        public SiteKind kind; public string style; public double x, z; public float yaw, radius, top; public readonly List<SitePiece> pieces = new List<SitePiece>(); public readonly List<Vector4> lights = new List<Vector4>(); // xyz from the site centre (y = height above sea), w = strength
    }

    /// <summary>Where people live along the coasts outside the ports. Pure rules and a fixed seed: the same map always gives the same places.</summary>
    public sealed class SitePlan
    {
        public readonly List<Site> All = new List<Site>(); public readonly int[] Count = new int[10];
        public static readonly string[] Meshes = { "house_white", "house_stone", "house_thatch", "house_timber", "house_brick", "house_cube", "barn", "chapel_south", "chapel_north", "chapel_greek", "chapel_stave", "mosque", "watchtower", "castle", "mill_south", "mill_north", "beacon", "monastery", "boat", "racks", "saltpan", "hay", "wall", "sails_south", "sails_north" };
        static readonly Dictionary<string, int> id = new Dictionary<string, int>(); public static int Id(string n) { if (id.Count == 0) for (int i = 0; i < Meshes.Length; i++) id[Meshes[i]] = i; return id[n]; }
        const float Grid = 760; static float H(int a, int b, int k) => LandSampler.Hash(new int2(a * 13 + k * 1009, b * 7 - k * 2003));

        public static SitePlan Build()
        {
            var p = new SitePlan(); int n = (int)(Geo.Half / Grid); var used = new Dictionary<int2, List<Site>>();
            for (int j = -n; j < n; j++) for (int i = -n; i < n; i++)
            {
                double cx = (i + 0.5) * Grid, cz = (j + 0.5) * Grid; float c0 = Land.S.M.Coast(cx, cz); if (math.abs(c0) > 640) continue; Site best = null; float score = 0.3f;
                for (int t = 0; t < 14; t++)
                {
                    double x = cx + (H(i, j, t * 2) - 0.5) * Grid, z = cz + (H(i, j, t * 2 + 1) - 0.5) * Grid; float c = Land.S.M.Coast(x, z); if (c < 14 || c > 420) continue; if (!MapData.Inside(x, z, 900)) continue;
                    float h = Land.S.Height(x, z); if (h < 2.2f || h > 170) continue; float e = 14, s = math.max(math.abs(Land.S.Height(x + e, z) - Land.S.Height(x - e, z)), math.abs(Land.S.Height(x, z + e) - Land.S.Height(x, z - e))) / (2 * e); if (s > 0.42f) continue;
                    int land = 0; for (int q = 0; q < 12; q++) { math.sincos(q * math.PI / 6, out var sn, out var cs); if (Land.S.M.Coast(x + sn * 200, z + cs * 200) > 0) land++; }
                    int peak = 0; for (int q = 0; q < 8; q++) { math.sincos(q * math.PI / 4, out var sn, out var cs); if (Land.S.Height(x + sn * 90, z + cs * 90) < h - 3) peak++; }
                    float r = H(i, j, 100 + t); SiteKind k; float v; bool cape = land <= 5 && c < 90; var bio = MapData.I.Biome(x, z); bool south = z < -11500;
                    if (cape && s < 0.35f) { k = south && r < 0.45f ? SiteKind.Watchtower : r < 0.8f ? SiteKind.Beacon : SiteKind.Chapel; v = 0.95f + r * 0.1f; }
                    else if (peak >= 6 && h > 22) { k = r < 0.4f ? SiteKind.Castle : r < 0.62f && south ? SiteKind.Watchtower : r < 0.8f ? SiteKind.Monastery : SiteKind.Chapel; v = 0.8f + r * 0.2f; }
                    else if (h < 11 && c < 110 && s < 0.2f) { k = south && h < 4 && s < 0.05f && r < 0.4f ? SiteKind.SaltPan : SiteKind.Hamlet; v = 0.62f + r * 0.3f; }
                    else if (s < 0.24f) { k = r < 0.22f ? SiteKind.Windmill : r < 0.32f ? SiteKind.Chapel : r < 0.4f ? SiteKind.Monastery : south && r < 0.62f ? SiteKind.Vineyard : SiteKind.Farm; v = 0.4f + r * 0.35f; }
                    else continue;
                    v -= bio.w * 0.8f; if (z > 14000) v -= 0.25f; if (v < score) continue; PortDb.Nearest(x, z, out var dp); if (dp < 560) continue; score = v; best = new Site { kind = k, x = x, z = z };
                }
                if (best == null || H(i, j, 900) > 0.86f) continue; var key = new int2(i, j); bool close = false; for (int b = -1; b <= 1 && !close; b++) for (int a = -1; a <= 1 && !close; a++) if (used.TryGetValue(key + new int2(a, b), out var l)) foreach (var o in l) { double dx = o.x - best.x, dz = o.z - best.z; if (dx * dx + dz * dz < 460 * 460 || o.kind == best.kind && best.kind != SiteKind.Hamlet && dx * dx + dz * dz < 800 * 800) { close = true; break; } }
                if (close) continue; used[key] = new List<Site> { best }; best.style = PortDb.Nearest(best.x, best.z, out _)?.kit ?? "english"; p.Compose(best, i, j); if (best.pieces.Count == 0) continue; p.All.Add(best); p.Count[(int)best.kind]++;
            }
            return p;
        }

        void Compose(Site s, int a, int b)
        {
            int k = 0; float R() => H(a, b, 1000 + k++); float2 g = new float2(Land.S.M.Coast(s.x + 40, s.z) - Land.S.M.Coast(s.x - 40, s.z), Land.S.M.Coast(s.x, s.z + 40) - Land.S.M.Coast(s.x, s.z - 40)); s.yaw = math.lengthsq(g) < 1e-3f ? R() * 360 : Geo.Bearing(-g.x, -g.y); // front to the sea
            string st = s.style; bool dry = st == "iberian" || st == "italian" || st == "maghreb" || st == "aegean" || st == "ottoman"; string house = st == "iberian" || st == "maghreb" ? "house_white" : st == "aegean" ? "house_cube" : st == "english" ? "house_thatch" : st == "nordic" ? "house_timber" : st == "hanse" ? "house_brick" : "house_stone", alt = st == "english" ? "house_stone" : st == "hanse" ? "house_thatch" : st == "italian" ? "house_white" : st == "maghreb" ? "house_cube" : st == "ottoman" ? "house_white" : house;
            string church = st == "aegean" ? "chapel_greek" : st == "maghreb" || st == "ottoman" ? "mosque" : st == "nordic" ? "chapel_stave" : st == "english" || st == "hanse" || st == "french" ? "chapel_north" : "chapel_south", mill = st == "hanse" || st == "english" || st == "nordic" || st == "french" ? "north" : "south";
            // u to the right when looking at the sea, v towards the sea
            void Put(string mesh, float u, float v, float turn, float scale = 1, float light = 0, float up = 2, float sink = 0, float minH = 1.4f)
            {
                math.sincos(math.radians(s.yaw), out var sn, out var cs); float dx = u * cs + v * sn, dz = -u * sn + v * cs; double x = s.x + dx, z = s.z + dz; float h = Land.S.Height(x, z); if (h < minH) return; float e = 4; float c = math.max(h, (Land.S.Height(x + e, z) + Land.S.Height(x - e, z) + Land.S.Height(x, z + e) + Land.S.Height(x, z - e)) / 4) - sink;
                var pc = new SitePiece { mesh = Id(mesh), at = new Vector3(dx, c, dz), yaw = s.yaw + turn, scale = scale }; pc.rot = Matrix4x4.TRS(Vector3.zero, Quaternion.Euler(0, pc.yaw, 0), Vector3.one * scale); s.pieces.Add(pc); s.radius = math.max(s.radius, math.length(new float2(dx, dz)) + 9); s.top = math.max(s.top, c + 14); if (light > 0) s.lights.Add(new Vector4(dx, c + up, dz, light));
            }
            float J(float w) => (R() - 0.5f) * 2 * w;
            switch (s.kind)
            {
                case SiteKind.Hamlet:
                    int n = 4 + (int)(R() * 6); for (int i = 0; i < n; i++) { float u = (i - (n - 1) / 2f) * 13 + J(3), v = i % 2 == 0 ? J(4) : -15 + J(4); Put(R() < 0.7f ? house : alt, u, v, J(16), 0.92f + 0.16f * R(), R() < 0.75f ? 0.6f : 0); }
                    if (R() < 0.5f) Put(church, J(20), -36, J(10), 0.9f, 0.4f); for (int i = 0; i < 4; i++) { for (int t = 0; t < 12; t++) { float v = 14 + t * 7, u = -24 + i * 15 + J(3); float h = LocalH(s, u, v); if (h < 1.5f && h > 0.2f) { Put("boat", u, v, J(30), 1, 0, 0, 0.1f, 0.2f); break; } } } Put("racks", 22 + J(8), 12, J(30)); Put("racks", -26 + J(8), 11, J(30)); break;
                case SiteKind.Farm: case SiteKind.Vineyard:
                    Put(house, 0, 0, J(20), 1.05f, 0.6f); Put("barn", 15 + J(2), -4 + J(4), 90 + J(12)); if (R() < 0.5f) Put(alt, -15, -7 + J(3), J(25), 0.9f, R() < 0.5f ? 0.5f : 0); Put("hay", 13, 10 + J(3), 0); Put("hay", 18, 7, 40, 0.85f); if (R() < 0.4f) Put("hay", 9, 13, 70, 0.9f); for (int i = 0; i < 4; i++) Put("wall", -22 + i * 12, 17 + J(1), J(5)); Put("wall", -29, 11, 90); break;
                case SiteKind.Chapel: Put(church, 0, 0, J(25), 1, 0.4f); if (R() < 0.35f) Put(house, 16, -5, J(30), 0.9f, 0.4f); break;
                case SiteKind.Monastery: if (st == "maghreb" || st == "ottoman") { Put("mosque", 0, 0, J(20), 1.2f, 0.5f); Put(house, 17, -6, 20, 1, 0.5f); Put(house, -17, -6, -20, 1, 0.5f); } else Put("monastery", 0, 0, J(12), 1, 0.8f, 4); break;
                case SiteKind.Watchtower: Put("watchtower", 0, 0, J(40), 1, 1.1f, 14); if (R() < 0.4f) Put(house, 14, -8, J(40), 0.9f, 0.4f); break;
                case SiteKind.Castle: Put("castle", 0, 0, J(30), 1, 1f, 9); break;
                case SiteKind.Windmill: int w = dry && R() < 0.6f ? 3 : 1; for (int i = 0; i < w; i++) { float u = (i - (w - 1) / 2f) * 17, v = J(4); int before = s.pieces.Count; Put("mill_" + mill, u, v, 0, 1, i == 0 ? 0.4f : 0); if (s.pieces.Count > before) { var m = s.pieces[before]; m.mesh = Id("sails_" + mill); s.pieces.Add(m); } } Put(house, 20 + w * 6, -10, J(30), 0.95f, 0.5f); break;
                case SiteKind.Beacon: Put("beacon", 0, 0, 0, 1, 4f, 17.2f); Put(house, 13, -9, J(30), 0.85f, 0.5f); break;
                case SiteKind.SaltPan: for (int i = -1; i <= 1; i++) for (int q = 0; q < 2; q++) Put("saltpan", i * 25, -q * 21, 0, 1, 0, 0, -0.12f); Put(house, 0, -44, J(20), 0.9f, 0.4f); break;
            }
        }
        static float LocalH(Site s, float u, float v) { math.sincos(math.radians(s.yaw), out var sn, out var cs); return Land.S.Height(s.x + u * cs + v * sn, s.z - u * sn + v * cs); }
    }
}
