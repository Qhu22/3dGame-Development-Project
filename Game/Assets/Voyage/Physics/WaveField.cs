using System;
using Unity.Collections;
using Unity.Mathematics;
using UnityEngine;

namespace Voyage.Physics
{
    /// <summary>One travelling wave. phase already contains time and the wave-field origin, so xz may be scene coordinates.</summary>
    public struct Wave { public float2 k; public float amp, phase, q, omega, len, pad; }

    /// <summary>Burst-safe wave evaluation. GPU twin: Shaders/VoyageWaves.hlsl. Change both together.</summary>
    public struct WaveSampler
    {
        [ReadOnly] public NativeArray<Wave> W;
        public int Count;

        /// <summary>Displacement of the water particle whose rest position is xz.</summary>
        public float3 Displace(float2 xz, float damp)
        {
            float3 d = 0;
            for (int i = 0; i < Count; i++)
            {
                var w = W[i]; math.sincos(math.dot(w.k, xz) + w.phase, out float s, out float c);
                d.y += w.amp * c; d.xz -= w.k * (w.q * w.amp / w.len * s);
            }
            return d * damp;
        }
        /// <summary>Water height above a fixed scene position.</summary>
        public float Height(float2 xz, float damp)
        {
            float2 p = xz; for (int i = 0; i < 2; i++) p = xz - Displace(p, damp).xz;
            return Displace(p, damp).y;
        }
        /// <summary>Height, surface normal and water velocity at a fixed scene position.</summary>
        public void Sample(float2 xz, float damp, out float height, out float3 normal, out float3 velocity)
        {
            float2 p = xz; for (int i = 0; i < 2; i++) p = xz - Displace(p, damp).xz;
            float h = 0; float2 slope = 0; float3 v = 0;
            for (int i = 0; i < Count; i++)
            {
                var w = W[i]; math.sincos(math.dot(w.k, p) + w.phase, out float s, out float c);
                h += w.amp * c; slope -= w.k * (w.amp * s);
                v.y += w.amp * w.omega * s; v.xz += w.k * (w.q * w.amp * w.omega / w.len * c);
            }
            height = h * damp; normal = math.normalize(new float3(-slope.x * damp, 1, -slope.y * damp)); velocity = v * damp;
        }
    }

    /// <summary>
    /// The sea surface: 72 waves with fixed directions and lengths (9 bands x 8 headings) whose heights follow the wind through a
    /// Pierson-Moskowitz spectrum. Fixed wave vectors keep the pattern still when the wind turns. Only the active waves (sorted first) are evaluated.
    /// </summary>
    public sealed class WaveField : IDisposable
    {
        public const int Max = 72; const int Bands = 9, Dirs = 8; const double G = 9.81;
        static readonly float[] Lambda = { 6.2f, 9.3f, 14f, 21f, 32f, 48f, 74f, 114f, 176f };
        readonly double[] kx = new double[Max], kz = new double[Max], om = new double[Max], ph = new double[Max]; readonly float[] len = new float[Max], dw = new float[Max], amp = new float[Max];
        readonly Vector4[] a = new Vector4[Max], b = new Vector4[Max];
        NativeArray<Wave> waves; int count;
        public WaveSampler Sampler => new WaveSampler { W = waves, Count = count };
        /// <summary>Significant height the current amplitudes add up to (open water), metres.</summary>
        public float Hs { get; private set; }
        static readonly int A = Shader.PropertyToID("_VoyWaveA"), B = Shader.PropertyToID("_VoyWaveB"), C = Shader.PropertyToID("_VoyWaveInfo");

        public WaveField()
        {
            waves = new NativeArray<Wave>(Max, Allocator.Persistent); var r = new Unity.Mathematics.Random(20260611);
            for (int i = 0; i < Max; i++)
            {
                int bi = i / Dirs, di = i % Dirs; double lam = Lambda[bi] * r.NextFloat(0.9f, 1.12f), k = 2 * Math.PI / lam;
                double th = (di + bi * 0.618 + r.NextFloat(-0.22f, 0.22f)) * 2 * Math.PI / Dirs;
                kx[i] = k * Math.Sin(th); kz[i] = k * Math.Cos(th); len[i] = (float)k; om[i] = Math.Sqrt(G * k); ph[i] = r.NextDouble() * 2 * Math.PI;
                double lo = Math.Sqrt(G * 2 * Math.PI / (Lambda[bi] * 1.24)), hi = Math.Sqrt(G * 2 * Math.PI / (Lambda[bi] / 1.24)); dw[i] = (float)(hi - lo);
            }
        }
        /// <summary>Fully developed sea height for a wind speed, softened at the top so storms stay playable.</summary>
        public static float HeightForWind(float u) { float h = 0.0225f * u * u; return h / (1 + h * 0.085f); }

        /// <param name="seaTime">Env.SeaTime</param>
        /// <param name="wind">direction of air movement, m/s</param>
        /// <param name="hs">wanted significant height in open water, metres</param>
        /// <param name="dt">smoothing step; pass 1000 to apply at once</param>
        public void Update(double seaTime, float2 wind, float hs, float dt)
        {
            float u = math.max(1.5f, math.length(wind)); float2 wd = math.normalizesafe(wind, new float2(0, -1)); double wp = 0.86 * G / u; double e = 0;
            var want = new float[Max]; // small, once per frame
            for (int i = 0; i < Max; i++)
            {
                double w = om[i], r = wp / w; double s = Math.Pow(w, -5) * Math.Exp(-1.25 * r * r * r * r);
                double cos = (kx[i] * wd.x + kz[i] * wd.y) / len[i]; double dir = cos > -0.2 ? Math.Pow(Math.Max(0, 0.5 + 0.5 * cos), 5.0) : 0;
                double en = s * dw[i] * dir; want[i] = (float)Math.Sqrt(2 * en); e += en;
            }
            float norm = e > 1e-12 ? hs / 4f / (float)Math.Sqrt(e) : 0, t = 1 - math.exp(-dt * 0.12f); float sumE = 0, steep = 0;
            for (int i = 0; i < Max; i++) { amp[i] += (want[i] * norm - amp[i]) * t; sumE += amp[i] * amp[i] * 0.5f; steep += amp[i] * len[i]; }
            Hs = 4 * math.sqrt(sumE); float q = math.min(0.85f, 1.05f / math.max(steep, 0.01f)); count = 0;
            for (int i = 0; i < Max; i++)
            {
                if (amp[i] < 0.0015f) continue;
                double p = kx[i] * WorldSpace.WaveX + kz[i] * WorldSpace.WaveZ - om[i] * seaTime + ph[i]; p -= Math.Floor(p / (2 * Math.PI)) * 2 * Math.PI;
                var w = new Wave { k = new float2((float)kx[i], (float)kz[i]), amp = amp[i], phase = (float)p, q = q, omega = (float)om[i], len = len[i] };
                waves[count] = w; a[count] = new Vector4(w.k.x, w.k.y, w.amp, w.phase); b[count] = new Vector4(w.q, w.omega, w.len, 0); count++;
            }
            Shader.SetGlobalVectorArray(A, a); Shader.SetGlobalVectorArray(B, b); Shader.SetGlobalVector(C, new Vector4(count, Hs, q, 0));
        }
        public void Dispose() { if (waves.IsCreated) waves.Dispose(); }
    }
}
