using System;
using Unity.Mathematics;
using UnityEngine;

namespace Voyage.Physics
{
    public struct WeatherSample { public float2 wind, current; public float cloud, rain, fog, storm, snow, visibility, waveHeight; public WeatherKind kind; public string seaId, seaName; }
    /// <summary>One moving storm. Map coordinates.</summary>
    public struct StormInfo { public double2 center; public float2 velocity; /* metres per day */ public float radius, strength; public bool exists; }

    [Serializable] public sealed class WindSeason { public float[] dir; public float mean, gale; }
    [Serializable] public sealed class WindRegion { public string id, ko; public double[][] points; public float fetch, swell; public float[] wet, fog; public WindSeason[] seasons; [NonSerialized] public double2[] P; [NonSerialized] public int index; }
    [Serializable] public sealed class CurrentDef { public string id; public float speed, width, tide; public double[][] points; [NonSerialized] public double2[] P; }
    [Serializable] public sealed class SeaDef { public string name, id; public double[][] points; [NonSerialized] public double2[] P; }
    [Serializable] public sealed class ClimateData { public WindRegion[] regions; public CurrentDef[] currents; public SeaDef[] seas; }

    /// <summary>
    /// Wind, currents, moving storms, fog banks and sea names of Europe by place and date. Pure: the same place and day always give the same answer, so
    /// forecasts and the map can ask too. Numbers: Data/wind.json (daily reanalysis winds 2014-2023, 16 seas x 4 seasons).
    /// </summary>
    public static class Climate
    {
        static ClimateData data;
        public static ClimateData Data { get { if (data == null) Load(); return data; } }
        static void Load()
        {
            data = DataFile.Load<ClimateData>("wind") ?? new ClimateData { regions = new WindRegion[0], currents = new CurrentDef[0], seas = new SeaDef[0] };
            double2[] Conv(double[][] a) { var r = new double2[a.Length]; for (int i = 0; i < r.Length; i++) r[i] = Geo.FromLonLat(a[i][0], a[i][1]); return r; }
            for (int i = 0; i < data.regions.Length; i++) { var g = data.regions[i]; g.index = i; g.P = Conv(g.points); foreach (var s in g.seasons) { float t = 0; foreach (var v in s.dir) t += v; for (int k = 0; k < 8; k++) s.dir[k] /= t; } }
            foreach (var c in data.currents) c.P = Conv(c.points); foreach (var s in data.seas) s.P = Conv(s.points);
        }
        // --- repeatable chance ---------------------------------------------------------------------------------------------------
        static float Rnd(int a, int b, int c) { uint h = math.hash(new int3(a, b, c)); h ^= h >> 15; h *= 2654435761u; h ^= h >> 13; return (h >> 8) / 16777216f; }
        static float Noise(double x, double y, double t, int seed)
        {
            int ix = (int)Math.Floor(x), iy = (int)Math.Floor(y), it = (int)Math.Floor(t); float fx = (float)(x - ix), fy = (float)(y - iy), ft = (float)(t - it); fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy); ft = ft * ft * (3 - 2 * ft); float r = 0;
            for (int k = 0; k < 8; k++) { int a = k & 1, b = (k >> 1) & 1, c = k >> 2; r += (a == 1 ? fx : 1 - fx) * (b == 1 ? fy : 1 - fy) * (c == 1 ? ft : 1 - ft) * Rnd(ix + a, (iy + b) * 7919 + seed, it + c); } return r;
        }
        static int SeasonOf(double day) { int d = (int)(((Math.Floor(day) % 365) + 365) % 365); return d < 59 || d >= 334 ? 0 : d < 151 ? 1 : d < 243 ? 2 : 3; }

        // --- wind of one sea on one day ----------------------------------------------------------------------------------------------
        static int Draw(WindRegion g, int day) { var t = g.seasons[SeasonOf(day)].dir; float r = Rnd(g.index, day, 11); for (int k = 0; k < 8; k++) { r -= t[k]; if (r < 0) return k; } return 7; }
        /// <summary>Wind of a sea on a whole day: bearing it comes from (degrees) and strength (m/s). gale = a storm-force day.</summary>
        public static void Day(WindRegion g, int day, out float from, out float speed, out bool gale)
        {
            int d = day; for (int i = 0; i < 12 && Rnd(g.index, d, 5) < 0.6f; i++) d--; // keeps yesterday's direction on 60 percent of the days
            int k = Draw(g, d); if (SeasonOf(d) != SeasonOf(day) && g.seasons[SeasonOf(day)].dir[k] < 0.05f) k = Draw(g, day); from = k * 45 + (Rnd(g.index, day, 17) - 0.5f) * 40; if (from < 0) from += 360;
            var s = g.seasons[SeasonOf(day)]; gale = Rnd(g.index, day, 23) < s.gale; float calm = math.max(2, (s.mean - s.gale * 14) / (1 - s.gale)); speed = gale ? 11 + 6 * Rnd(g.index, day, 29) : calm * (0.5f + Rnd(g.index, day, 31));
            if (gale && g.id == "adriatic" && (k == 0 || k == 1) && SeasonOf(day) != 2) speed *= 1.2f; speed = math.clamp(speed, 1, 20);
        }
        static void Now(WindRegion g, double day, out float2 dir, out float speed, out float gale)
        {
            int d = (int)Math.Floor(day); float f = (float)(day - d); Day(g, d, out float a, out float v, out bool ga); gale = ga ? 1 : 0; float t = math.smoothstep(0.72f, 1f, f);
            if (t > 0) { Day(g, d + 1, out float b, out float w, out bool gb); a += Geo.DeltaDeg(a, b) * t; v = math.lerp(v, w, t); gale = math.lerp(gale, gb ? 1 : 0, t); }
            if (g.id == "aegean" && SeasonOf(day) == 2 && (a > 300 || a < 60)) v *= 1 + 0.2f * math.sin((f - 0.38f) * 2 * math.PI); dir = -Geo.Dir(a); speed = v;
        }
        /// <summary>Mistral, bora or meltemi if one blows here today, otherwise null.</summary>
        public static string NamedWind(double x, double z, double day)
        {
            WindRegion b = null; double bd = 1e18; foreach (var g in Data.regions) { double q = Dist2(g.P, x, z); if (q < bd) { bd = q; b = g; } } if (b == null) return null; Day(b, (int)Math.Floor(day), out float from, out float v, out bool gale); bool north = from > 290 || from < 70;
            if (b.id == "lion" && gale && (from > 290 || from < 25)) return "미스트랄"; if (b.id == "adriatic" && gale && north) return "보라"; if (b.id == "aegean" && SeasonOf(day) == 2 && north && v > 6) return "멜테미"; return null;
        }
        static double Dist2(double2[] p, double x, double z) { double m = 1e18; for (int i = 0; i < p.Length; i++) { double dx = p[i].x - x, dz = p[i].y - z, d = dx * dx + dz * dz; if (d < m) m = d; } return m; }

        // --- storms and fog: one chance per 9 km square and 2.5 days ---------------------------------------------------------------------
        const double Sq = 9000, Slot = 2.5;
        static float RegionValue(double x, double z, int season, bool fog) { float s = 0, w = 0; foreach (var g in Data.regions) { float q = (float)(1e12 / (1e10 + Dist2(g.P, x, z) * Dist2(g.P, x, z) / 1e4)); s += q * (fog ? g.fog[season] : g.seasons[season].gale); w += q; } return w > 0 ? s / w : 0; }
        static StormInfo Patch(int cx, int cz, int slot, double day, bool fog)
        {
            var r = new StormInfo(); int seed = fog ? 900 : 300, key = cz * 4099 + cx; double x = (cx + 0.5 + (Rnd(key, slot, seed) - 0.5) * 0.9) * Sq, z = (cz + 0.5 + (Rnd(key, slot, seed + 1) - 0.5) * 0.9) * Sq; double birth = (slot + 0.4 * Rnd(key, slot, seed + 2)) * Slot, life = 1.3 + 1.0 * Rnd(key, slot, seed + 3), age = day - birth;
            if (age < 0 || age > life) return r; float c = RegionValue(x, z, SeasonOf(birth), fog), chance = fog ? c * 1.15f : math.min(0.6f, 0.05f + 1.25f * c); if (Rnd(key, slot, seed + 4) > chance) return r;
            float move = fog ? 120 : 380 + 200 * Rnd(key, slot, seed + 6), to = 75 + (Rnd(key, slot, seed + 5) - 0.5f) * 110; r.velocity = Geo.Dir(to) * move; r.center = new double2(x + r.velocity.x * age, z + r.velocity.y * age); r.radius = fog ? 1500 + 1800 * Rnd(key, slot, seed + 7) : 1300 + 900 * Rnd(key, slot, seed + 7);
            r.strength = math.smoothstep(0, 0.2f, (float)(age / life)) * math.smoothstep(1f, 0.8f, (float)(age / life)); r.exists = r.strength > 0.02f; return r;
        }
        /// <summary>Nearest storm within about 9 km of a map position on a day (past, now or future). dir points towards its centre, dist is metres to the centre.</summary>
        public static bool StormNear(double x, double z, double day, out float2 dir, out float dist, out StormInfo info)
        {
            int cx = (int)Math.Floor(x / Sq), cz = (int)Math.Floor(z / Sq), sl = (int)Math.Floor(day / Slot); info = default; double best = 1e18;
            for (int s = sl - 1; s <= sl; s++) for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) { var p = Patch(cx + i, cz + j, s, day, false); if (!p.exists) continue; double dx = p.center.x - x, dz = p.center.y - z, d = dx * dx + dz * dz; if (d < best) { best = d; info = p; } }
            if (!info.exists) { dir = 0; dist = float.MaxValue; return false; } dist = (float)Math.Sqrt(best); dir = (float2)math.normalizesafe(info.center - new double2(x, z)); return true;
        }
        public static bool StormNear(double x, double z, double day, out float2 dir, out float dist) => StormNear(x, z, day, out dir, out dist, out _);
        static float Fog(double x, double z, double day)
        {
            int cx = (int)Math.Floor(x / Sq), cz = (int)Math.Floor(z / Sq), sl = (int)Math.Floor(day / Slot); float f = 0; for (int s = sl - 1; s <= sl; s++) for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) { var p = Patch(cx + i, cz + j, s, day, true); if (p.exists) f = math.max(f, p.strength * math.smoothstep(p.radius, p.radius * 0.45f, (float)math.length(p.center - new double2(x, z)))); } return f;
        }
        /// <summary>Air temperature at sea level in degrees Celsius.</summary>
        public static float Temperature(double x, double z, double day)
        {
            var g = Geo.ToLonLat(x, z); float lat = (float)g.y, east = math.saturate(((float)g.x - 10) / 20) * math.saturate((lat - 42) / 12), cold = 0.5f + 0.5f * math.cos((float)((day - 28) / 365) * 2 * math.PI); float w = 15 - 0.62f * (lat - 36) - 5 * east, s = 26 - 0.48f * (lat - 36) + 2 * east; return math.lerp(s, w, cold) + (Noise(x / 20000, z / 20000, day * 0.4, 77) - 0.5f) * 7;
        }
        /// <summary>Surface current in m/s.</summary>
        public static float2 Current(double x, double z, double day)
        {
            float2 sum = 0; foreach (var c in Data.currents)
            {
                double best = 1e18; float2 d = 0; for (int i = 0; i < c.P.Length - 1; i++) { var a = c.P[i]; var ab = c.P[i + 1] - a; double l2 = math.lengthsq(ab), t = math.saturate(((x - a.x) * ab.x + (z - a.y) * ab.y) / l2); double dx = a.x + ab.x * t - x, dz = a.y + ab.y * t - z, q = dx * dx + dz * dz; if (q < best) { best = q; var n = i < c.P.Length - 2 ? c.P[i + 2] - c.P[i + 1] : ab; var p = i > 0 ? a - c.P[i - 1] : ab; var m = (float2)math.normalize(ab); d = math.normalizesafe(m + (float)math.max(0, t - 0.5) * (float2)math.normalize(n) + (float)math.max(0, 0.5 - t) * (float2)math.normalize(p), m); } }
                float w = math.exp(-(float)(best / ((double)c.width * c.width))); if (w > 0.01f) sum += d * (w * (c.speed + c.tide * math.sin((float)((day * 1.9323) % 1.0) * 2 * math.PI)));
            }
            float len = math.length(sum); return len > 0.8f ? sum * (0.8f / len) : sum;
        }
        /// <summary>Name and trade region of the sea at a map position.</summary>
        public static SeaDef Sea(double x, double z) { SeaDef b = null; double bd = 1e18; foreach (var s in Data.seas) { double d = Dist2(s.P, x, z); if (d < bd) { bd = d; b = s; } } return b; }

        /// <summary>Weather at a map position. day = Clock.Day (days since 1 January 1530, with fraction).</summary>
        public static WeatherSample Sample(double x, double z, double day)
        {
            var o = new WeatherSample(); var rs = Data.regions; if (rs.Length == 0) return new WeatherSample { wind = new float2(6, 0), cloud = 0.3f, visibility = 14000, waveHeight = 0.8f, seaId = "iberia", seaName = "대서양" };
            // blend the nearest seas with weights that fall to nothing at the fourth nearest: no jumps anywhere
            double d1 = 1e18, d2 = 1e18, d3 = 1e18, d4 = 1e18; for (int i = 0; i < rs.Length; i++) { double d = Dist2(rs[i].P, x, z); if (d < d1) { d4 = d3; d3 = d2; d2 = d1; d1 = d; } else if (d < d2) { d4 = d3; d3 = d2; d2 = d; } else if (d < d3) { d4 = d3; d3 = d; } else if (d < d4) d4 = d; }
            double R = Math.Sqrt(d4); float2 dir = 0, lead = 0; float speed = 0, gale = 0, sumW = 0, top = 0, fetch = 0, swell = 0, wet = 0, before = 0; float sp = (float)((((day % 365) + 365) % 365 + 31) / 365 * 4) - 0.5f; if (sp < 0) sp += 4; int s0 = (int)sp % 4, s1 = (s0 + 1) % 4; float sf = math.smoothstep(0.2f, 0.8f, sp - math.floor(sp));
            for (int i = 0; i < rs.Length; i++)
            {
                double d = Math.Sqrt(Dist2(rs[i].P, x, z)); if (d >= R) continue; float w = (float)((R - d) / (R * math.max(d, 150.0)) * 1000); w = w * w * w; Now(rs[i], day, out float2 u, out float v, out float ga); Now(rs[i], day - 0.35, out _, out float vb, out _);
                if (w > top) { top = w; lead = u; } dir += u * w; speed += v * w; before += vb * w; gale += ga * w; fetch += rs[i].fetch * w; swell += rs[i].swell * w; wet += math.lerp(rs[i].wet[s0], rs[i].wet[s1], sf) * w; sumW += w;
            }
            dir = math.normalizesafe(dir + lead * top * 0.15f, lead); speed /= sumW; before /= sumW; gale /= sumW; fetch /= sumW; swell /= sumW; wet /= sumW; speed = math.max(speed, 3);
            // slow wandering, then gusts that run across the water
            float turn = (Noise(x / 7000, z / 7000, day * 3, 41) - 0.5f) * 34; speed *= 0.86f + 0.28f * Noise(x / 5000, z / 5000, day * 4, 43); float steady = speed;
            double sec = day * Clock.SecondsPerDay; float gust = Noise(x / 260 - sec * 0.02, z / 260, sec / 9, 47) - 0.5f + 0.5f * (Noise(x / 90, z / 90, sec / 3.5, 53) - 0.5f);

            if (StormNear(x, z, day, out float2 to, out float dist, out var st)) o.storm = st.strength * math.smoothstep(st.radius, st.radius * 0.55f, dist);
            if (o.storm > 0) { double pd = 1e9; PortDb.Nearest(x, z, out pd); o.storm *= math.lerp(0.25f, 1, math.smoothstep(500, 1900, (float)pd)); float2 r = -to, spin = new float2(-r.y, r.x) * 0.8f + to * 0.4f; dir = math.normalizesafe(math.lerp(dir, spin, 0.65f * o.storm), dir); speed = math.lerp(speed, 18.5f, o.storm); steady = math.lerp(steady, 18.5f, o.storm); }
            math.sincos(math.radians(-(turn + gust * 14)), out float sn, out float cs); dir = new float2(dir.x * cs - dir.y * sn, dir.x * sn + dir.y * cs); o.wind = dir * math.clamp(speed * (1 + gust * math.lerp(0.32f, 0.5f, math.max(gale, o.storm))), 2.5f, 25);

            float n = Noise(x / 9000 + day * 0.35, z / 9000, day * 1.1, 61), fine = Noise(x / 2600 + day * 1.2, z / 2600, day * 2.5, 67); o.cloud = math.saturate(0.10f + wet * 0.95f + (n - 0.5f) * 1.25f + (fine - 0.5f) * 0.3f + gale * 0.10f); o.cloud = math.lerp(o.cloud, 1, math.saturate(o.storm * 1.4f));
            float fall = math.smoothstep(0.86f, 1f, o.cloud) * math.smoothstep(0.35f, 0.75f, 0.6f * fine + 0.4f * n + 0.12f * gale) * 0.85f; fall = math.max(fall, o.storm); float cold = math.smoothstep(2.2f, -0.2f, Temperature(x, z, day)); o.snow = fall * cold; o.rain = fall * (1 - cold);
            o.fog = Fog(x, z, day) * math.smoothstep(10.5f, 6f, steady) * (1 - o.storm); o.visibility = math.lerp(15500, 9000, o.cloud * 0.6f) * (1 - 0.55f * math.max(o.rain, o.snow)) * (1 - 0.35f * o.storm); o.visibility = math.max(260, math.lerp(o.visibility, 380, math.sqrt(math.saturate(o.fog))));
            float sea = math.lerp(steady, math.max(before, 3), 0.4f * (1 - o.storm)); float wind = WaveField.HeightForWind(sea) * math.lerp(fetch, 1, 0.35f * o.storm); o.waveHeight = math.sqrt(wind * wind + swell * swell * 0.5f); // short fetch in small seas, ocean swell in the open Atlantic
            o.current = Current(x, z, day); var name = Sea(x, z); o.seaId = name?.id ?? "iberia"; o.seaName = name?.name ?? "대서양";
            o.kind = o.storm > 0.45f ? WeatherKind.Storm : o.fog > 0.5f ? WeatherKind.Fog : o.snow > 0.25f ? WeatherKind.Snow : o.rain > 0.25f ? WeatherKind.Rain : o.cloud > 0.8f ? WeatherKind.Overcast : o.cloud > 0.45f ? WeatherKind.Cloudy : WeatherKind.Clear; return o;
        }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() => data = null;
    }
}
