using Unity.Burst;
using Unity.Collections;
using Unity.Jobs;
using Unity.Mathematics;

namespace Voyage.World
{
    /// <summary>Scattering of sunlight in air, once per frame on a worker thread: table of sky colours (sun-relative azimuth, elevation), light colours, ambient probe and a small reflection cube.</summary>
    [BurstCompile(FloatMode = FloatMode.Fast)]
    public struct SkyTableJob : IJob
    {
        public const int NU = 48, NV = 32, NH = 32, NM = 64, Cube = 16, CubeMips = 5;
        const float R = 6360e3f, Top = 6420e3f, HR = 8000, HM = 1200;
        static readonly float3 BR = new float3(5.8f, 13.5f, 33.1f) * 1e-6f, BO = new float3(0.65f, 1.88f, 0.085f) * 1e-6f;
        const float BM = 6e-6f;
        /// <summary>Indices into Out.</summary>
        public const int Sh = 0, Avg = 9, Sun = 10, CloudSun = 11, HighSun = 12, Horizon = 13, Zenith = 14, Count = 16;

        [ReadOnly] public NativeArray<float3> Trans; public NativeArray<half4> Lut; public NativeArray<half4> Refl; public NativeArray<float3> Out;
        public float SunY; public float3 SunDir, MoonDir; public float Moon;      // Moon 0..1 light of the moon
        public float Grey, Storm, Rain, Fog, Snow, Floor, Haze; public bool DoCube;

        static void Dens(float h, out float r, out float m, out float o) { r = math.exp(-h / HR); m = math.exp(-h / HM); o = math.max(0, 1 - math.abs(h - 25000) / 15000); }
        /// <summary>Light that reaches height h from the angle with cosine mu.</summary>
        public static void FillTrans(NativeArray<float3> t)
        {
            for (int i = 0; i < NH; i++) for (int j = 0; j < NM; j++)
                {
                    float h = i / (NH - 1f); h = h * h * (Top - R); float mu = j / (NM - 1f) * 2 - 1; mu *= math.abs(mu); double r = R + h, b = r * mu, L = -b + math.sqrt(math.max(0, b * b - r * r + (double)Top * Top)); if (mu < 0 && b * b - r * r + (double)R * R > 0) { t[i * NM + j] = 0; continue; }
                    float3 od = 0; const int n = 40; for (int k = 0; k < n; k++) { double a = k / (double)n, c = (k + 1) / (double)n, q = (k + .5) / n; q = q * q * L; double dt = L * (c * c - a * a); float hh = (float)(math.sqrt(r * r + q * q + 2 * q * b) - R); Dens(math.max(hh, -500), out var dr, out var dm, out var dO); od += (dr * BR + dm * BM * 1.1f + dO * BO) * (float)dt; }
                    t[i * NM + j] = math.exp(-od);
                }
        }
        float3 Tr(float h, float mu)
        {
            float x = math.sqrt(math.saturate(h / (Top - R))) * (NH - 1), y = (math.sign(mu) * math.sqrt(math.abs(mu)) + 1) * 0.5f * (NM - 1); int i = math.min((int)x, NH - 2), j = math.clamp((int)y, 0, NM - 2); float fx = x - i, fy = y - j;
            return math.lerp(math.lerp(Trans[i * NM + j], Trans[(i + 1) * NM + j], fx), math.lerp(Trans[i * NM + j + 1], Trans[(i + 1) * NM + j + 1], fx), fy);
        }
        static float HG(float c, float g) => (1 - g * g) / (12.566f * math.pow(1 + g * g - 2 * g * c, 1.5f));
        static float Lum(float3 c) => math.dot(c, new float3(.2126f, .7152f, .0722f));
        static float Ramp(float x, float a, float b, float va, float vb) => math.lerp(va, vb, math.saturate((x - a) / (b - a)));
        static float3 Sat(float3 c, float s) { float g = Lum(c); return math.max(g + (c - g) * s, g * new float3(.3f, .3f, .34f)); }

        public void Execute()
        {
            float sy = SunY, sh = math.sqrt(1 - sy * sy); float3 avg = 0; float wsum = 0; const float r0 = R + 10; const int n = 18; var raw = new NativeArray<float3>(NU * NV, Allocator.Temp); var wt = new NativeArray<float>(NU * NV, Allocator.Temp);
            for (int v = 0; v < NV; v++)
            {
                float ev = v / (NV - 1f), E = ev * ev, ce = math.sqrt(1 - E * E); double b = (double)r0 * E; float L = (float)(-b + math.sqrt(b * b - (double)r0 * r0 + (double)Top * Top)); L = 1 / (1 / L + 1 / 130e3f); float wel = (v == 0 || v == NV - 1 ? 1 : 2) * ev / (NV - 1f) + (v == 0 ? 0.0005f : 0);
                for (int u = 0; u < NU; u++)
                {
                    float uu = u / (NU - 1f), ca = 1 - 2 * uu * uu, cs = E * sy + ce * sh * ca, pr = 0.0596831f * (1 + cs * cs), pm = HG(cs, .66f) * .50f + HG(cs, 0f) * .35f; float3 od = 0, I = 0;
                    for (int i = 0; i < n; i++)
                    {
                        float q = (i + .5f) / n, a0 = i / (float)n, a1 = (i + 1f) / n, t = q * q * L, dt = L * (a1 * a1 - a0 * a0); float r = (float)math.sqrt((double)r0 * r0 + (double)t * t + 2 * (double)t * b), h = r - R, mu = (r0 * sy + t * cs) / r; Dens(h, out var dr, out var dm, out var dO);
                        float3 e = (dr * BR + dm * BM * 1.1f + dO * BO) * dt, T = math.exp(-(od + e * .5f)); od += e; float3 sr = dr * BR; float sm = dm * BM * Haze; I += T * dt * (Tr(h, mu) * (sr * pr + sm * pm) + Tr(h, math.min(1, mu * .8f + .13f)) * (sr + sm) * .055f);
                    }
                    float du = u == 0 || u == NU - 1 ? 0.5f : 1, w = du * math.asin(math.min(1, uu + .5f / NU)) - du * math.asin(math.max(0, uu - .5f / NU)); w = math.max(w, 1e-5f) * wel; raw[v * NU + u] = I; wt[v * NU + u] = w; avg += I * w; wsum += w;
                }
            }
            avg /= wsum; float deg = math.degrees(math.asin(sy)), a = math.max(Lum(avg), 1e-7f);
            // the eye adapts: twilight is shown far brighter than it is, night stays dark
            float exp = 0.605f * math.pow(a, -0.8f); exp = math.min(exp, 2600) * Dim(deg);
            float sat = deg < 4 ? Ramp(deg, -8, 1, 1.2f, 1.42f) : Ramp(deg, 4, 30, 1.42f, 1.32f); float3 sun = Tr(10, sy) * (exp / math.PI); sun = Sat(sun, 1.05f) * math.smoothstep(-0.055f, 0.03f, sy);
            float3 cloudSun = Tr(3500, sy) * (exp / math.PI) * 1.05f, highSun = Tr(9000, sy) * (exp / math.PI); avg *= exp;
            float night = math.saturate((-3f - deg) / 9f); night = night * night * (3 - 2 * night); float3 nz = new float3(.0085f, .0145f, .034f) * (Floor * (0.75f + 0.45f * Moon)), nh = new float3(.022f, .032f, .058f) * (Floor * (0.75f + 0.45f * Moon)); float3 moon = new float3(.56f, .70f, 1f) * (0.36f * Moon * Floor);
            // grey weather: the same amount of light, spread evenly
            float3 total = avg + (sun + moon) * math.max(0.12f, math.lerp(MoonDir.y, sy, sy > -0.06f ? 1f : 0f)) + (nz + nh) * (0.5f * night); float tl = Lum(total); float3 tint = math.lerp(new float3(.93f, .985f, 1.07f), total / math.max(tl, 1e-5f), 0.4f); float3 grey = tl * tint * 0.31f * (1 - 0.60f * Storm) * (1 - 0.16f * Rain) * (1 + 0.18f * Snow); grey = math.lerp(grey, tl * math.lerp(new float3(.96f, 1, 1.05f), total / math.max(tl, 1e-5f), 0.35f) * 0.36f, Fog); if (Storm > 0) grey *= math.lerp(new float3(1), new float3(.93f, 1.0f, 1.03f), Storm);
            float warm = math.smoothstep(-9, -1, deg) * (1 - math.smoothstep(3, 13, deg)); avg = 0; float3 hor = 0, zen = 0; var s = new NativeArray<float3>(9, Allocator.Temp); float hw = 0;
            for (int v = 0; v < NV; v++) for (int u = 0; u < NU; u++)
                {
                    int k = v * NU + u; float ev = v / (NV - 1f), uu = u / (NU - 1f), g = 1 - ev; float3 c = Sat(raw[k] * exp, sat);
                    // away from the low sun: violet-blue shadow of the earth with a rose band above instead of a yellow ring
                    float anti = math.smoothstep(0.35f, 1, uu) * warm, l = Lum(c); float band = math.exp(-math.pow((ev - 0.40f) / 0.16f, 2)); float3 cool = math.lerp(new float3(.62f, .78f, 1.35f), new float3(1.35f, .84f, 1.02f), band) * l; c = math.lerp(c, cool, anti * 0.75f * math.smoothstep(1.0f, 0.55f, ev));
                    float side = (1 - math.smoothstep(0.25f, 1.0f, uu)) * warm; c *= math.lerp(new float3(1), new float3(1.22f, .84f, .90f), side); // richer orange on the sun side
                    c += math.lerp(nh, nz, math.sqrt(math.saturate(ev * 1.1f))) * night;
                    float3 gr = grey * math.lerp(0.80f + 0.22f * Fog, 1.05f, ev * ev) * (1 + (0.35f * (1 - Storm)) * math.pow(1 - uu, 2) * (0.5f + 0.5f * math.saturate(sy * 3))); { float lm = Lum(c); if (lm > 0.8f) c *= (0.8f + (lm - 0.8f) / (1 + (lm - 0.8f) * 0.9f)) / lm; } float dayH = math.smoothstep(6, 25, deg) * g * g; c *= math.lerp(new float3(1), new float3(.74f, .80f, 1.0f), dayH); c = math.lerp(c, c * 0.80f, warm * g * g); c = math.lerp(c, gr, Grey); Lut[k] = new half4(new float4(c, 1));
                    // hemisphere sums for the ambient probe
                    float w = wt[k] / wsum * 6.2832f, E = ev * ev, ce = math.sqrt(1 - E * E), ca = 1 - 2 * uu * uu, sa = math.sqrt(math.max(0, 1 - ca * ca)); float2 ax = math.normalizesafe(SunDir.xz, new float2(0, 1)); 
                    for (int m = 0; m < 2; m++) { float2 d2 = ax * ca + new float2(-ax.y, ax.x) * (m == 0 ? sa : -sa); Add(s, new float3(d2.x * ce, E, d2.y * ce), c * (w * 0.5f)); }
                    avg += c * wt[k] / wsum; if (v < 4) { hor += c; hw++; } if (v == NV - 1) zen += c / NU;
                }
            hor /= hw; float direct = 1 - 0.94f * Grey; sun *= direct; moon *= 1 - 0.85f * Grey; float3 key = sy > -0.06f ? sun : moon; float ky = sy > -0.06f ? math.max(0, sy) : MoonDir.y;
            float3 ground = (avg + key * ky) * new float3(.11f, .125f, .125f); for (int i = 0; i < 96; i++) { float y = -(i + .5f) / 96, f = i * 2.39996f, c = math.sqrt(1 - y * y); Add(s, new float3(math.cos(f) * c, y, math.sin(f) * c), ground * (6.2832f / 96)); }
            const float k0 = .0795775f, k1 = .238732f * 2 / 3, k2 = 1.193662f / 4, k6 = .0994718f / 4, k8 = .298416f / 4; s[0] *= k0; s[1] *= k1; s[2] *= k1; s[3] *= k1; s[4] *= k2; s[5] *= k2; s[6] *= k6; s[7] *= k2; s[8] *= k8;
            for (int i = 0; i < 9; i++) Out[Sh + i] = s[i]; float dayK = math.saturate(1 - night); float cg = math.lerp(1, 0.55f, Storm);
            Out[Avg] = avg; Out[Sun] = key; Out[CloudSun] = (cloudSun * math.smoothstep(-0.10f, 0.0f, sy) * (1 - 0.62f * Grey) + moon * 1.1f) * cg; Out[HighSun] = highSun * math.smoothstep(-0.13f, -0.02f, sy) + moon * 0.8f; Out[Horizon] = hor; Out[Zenith] = zen; Out[15] = new float3(dayK, exp, tl);
            if (DoCube)
            {
                int o = 0; for (int mip = 0; mip < CubeMips; mip++) { int N = Cube >> mip; float bl = mip / (CubeMips - 1f); for (int f = 0; f < 6; f++) for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) { float3 d = Face(f, (x + .5f) / N * 2 - 1, (y + .5f) / N * 2 - 1); float3 sharp = d.y > 0 ? Sample(d) : math.lerp(Sample(new float3(d.x, 0.001f, d.z)), ground * 0.9f, math.saturate(-d.y * 5)); Refl[o++] = new half4(new float4(math.lerp(sharp, Eval(s, d), bl * 0.85f), 1)); } }
            }
        }
        static float Dim(float deg)
        {
            if (deg > 3) return Ramp(deg, 3, 10, .93f, 1); if (deg > -1) return Ramp(deg, -1, 3, .76f, .93f); if (deg > -4) return Ramp(deg, -4, -1, .44f, .76f); if (deg > -7) return Ramp(deg, -7, -4, .18f, .44f); if (deg > -10) return Ramp(deg, -10, -7, .045f, .18f); return Ramp(deg, -14, -10, 0f, .045f);
        }
        static void Add(NativeArray<float3> s, float3 d, float3 c) { s[0] += c; s[1] += c * d.y; s[2] += c * d.z; s[3] += c * d.x; s[4] += c * (d.x * d.y); s[5] += c * (d.y * d.z); s[6] += c * (3 * d.z * d.z - 1); s[7] += c * (d.x * d.z); s[8] += c * (d.x * d.x - d.y * d.y); }
        static float3 Eval(NativeArray<float3> s, float3 d) => math.max(0, s[0] + s[1] * d.y + s[2] * d.z + s[3] * d.x + s[4] * (d.x * d.y) + s[5] * (d.y * d.z) + s[6] * (3 * d.z * d.z - 1) + s[7] * (d.x * d.z) + s[8] * (d.x * d.x - d.y * d.y));
        float3 Sample(float3 d)
        {
            float2 h = math.normalizesafe(d.xz, new float2(0, 1)), a = math.normalizesafe(SunDir.xz, new float2(0, 1)); float x = math.sqrt(math.saturate(.5f - .5f * math.dot(h, a))) * (NU - 1), y = math.sqrt(math.saturate(d.y / math.length(d))) * (NV - 1); int i = math.min((int)x, NU - 2), j = math.min((int)y, NV - 2); float fx = x - i, fy = y - j;
            return math.lerp(math.lerp(((float4)Lut[j * NU + i]).xyz, ((float4)Lut[j * NU + i + 1]).xyz, fx), math.lerp(((float4)Lut[(j + 1) * NU + i]).xyz, ((float4)Lut[(j + 1) * NU + i + 1]).xyz, fx), fy);
        }
        static float3 Face(int f, float u, float v) => math.normalize(f == 0 ? new float3(1, -v, -u) : f == 1 ? new float3(-1, -v, u) : f == 2 ? new float3(u, 1, v) : f == 3 ? new float3(u, -1, -v) : f == 4 ? new float3(u, -v, 1) : new float3(-u, -v, -1));
    }
    [BurstCompile] public struct SkyTransJob : IJob { public NativeArray<float3> T; public void Execute() => SkyTableJob.FillTrans(T); }
}
