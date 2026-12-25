using System;
using Unity.Mathematics;

namespace Voyage
{
    /// <summary>Mercator projection shared with ArtSource/map/mapcommon.py. About 1:70 at 45 degrees north.</summary>
    public static class Geo
    {
        public const int N = 4096;                 // height samples per side, row 0 = south
        public const double Cell = 21.4375;        // metres per height sample
        public const double Half = N * Cell / 2;   // the map spans -Half..+Half
        public const double Lon0 = 7.0, Merc0 = 66.8, MetresPerDegree = 1125.0;
        public const float HMin = -70f, HMax = 360f;

        static double Merc(double lat) => math.degrees(Math.Log(Math.Tan(Math.PI / 4 + math.radians(lat) / 2)));
        public static double2 FromLonLat(double lon, double lat) => new double2((lon - Lon0) * MetresPerDegree, (Merc(lat) - Merc0) * MetresPerDegree);
        /// <returns>x = longitude, y = latitude</returns>
        public static double2 ToLonLat(double x, double z) =>
            new double2(x / MetresPerDegree + Lon0, math.degrees(2 * Math.Atan(Math.Exp(math.radians(z / MetresPerDegree + Merc0))) - Math.PI / 2));

        /// <summary>Compass bearing 0..360 (0 = north, 90 = east) of a scene or map direction.</summary>
        public static float Bearing(float dx, float dz) { float a = math.degrees(math.atan2(dx, dz)); return a < 0 ? a + 360f : a; }
        public static float Bearing(double2 from, double2 to) => Bearing((float)(to.x - from.x), (float)(to.y - from.y));
        public static float2 Dir(float bearing) { math.sincos(math.radians(bearing), out var s, out var c); return new float2(s, c); }
        /// <summary>Signed smallest difference b-a in degrees, -180..180.</summary>
        public static float DeltaDeg(float a, float b) { float d = math.fmod(b - a, 360f); if (d > 180) d -= 360; if (d < -180) d += 360; return d; }

        static readonly string[] Names16 = { "북", "북북동", "북동", "동북동", "동", "동남동", "남동", "남남동", "남", "남남서", "남서", "서남서", "서", "서북서", "북서", "북북서" };
        public static string BearingName(float deg) => Names16[(int)math.floor(math.fmod(deg + 11.25f + 360f, 360f) / 22.5f)];
        public static string LatLonText(double x, double z)
        {
            var g = ToLonLat(x, z);
            string F(double v) { v = Math.Abs(v); int d = (int)v; return $"{d}°{(int)((v - d) * 60):00}′"; }
            return $"{(g.y >= 0 ? "북위" : "남위")} {F(g.y)}  {(g.x >= 0 ? "동경" : "서경")} {F(g.x)}";
        }
    }
}
