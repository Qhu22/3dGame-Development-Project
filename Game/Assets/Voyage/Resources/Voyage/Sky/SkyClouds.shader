// Cumulus and storm clouds marched into a map of the upper half of the sky (stereographic: finest at the horizon). SkySystem renders one band per frame.
// r = sqrt(sunlight / 4), g = light from the sky, b = cover x clear air in front, a = cover
Shader "Hidden/Voyage/SkyClouds"
{
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            ZTest Always ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex V
            #pragma fragment F
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "../../../Shaders/SkyCommon.hlsl"
            TEXTURE3D(_VoyCloud3D); float4 _CW, _CL, _CP; // xy metres to the cover map, z cover, w storm;  light direction, w evolution;  x base height, y thickness, z density
            struct O { float4 p : SV_POSITION; float2 uv : TEXCOORD0; };
            O V(uint i : SV_VertexID) { O o; o.uv = float2((i << 1) & 2, i & 2); o.p = float4(o.uv * 2 - 1, 0.5, 1); 
                #if UNITY_UV_STARTS_AT_TOP
                o.uv.y = 1 - o.uv.y;
                #endif
                return o; }
            #define ER 7.0e5
            float Hit(float y, float h) { float b = ER * y; return (2 * ER * h + h * h) / (b + sqrt(b * b + 2 * ER * h + h * h)); }
            float Dens(float3 p, bool fine)
            {
                float hf = (p.y - _CP.x) / _CP.y; if (hf < 0 || hf > 1) return 0; float2 m = p.xz + _CW.xy; float cov = VoyCover(SAMPLE_TEXTURE2D_LOD(_VoySkyMap, sampler_LinearRepeat, m / VOY_COVER_TILE, 0).r, _CW.z); if (cov <= 0.01) return 0;
                float3 q = float3(m.x, p.y, m.y); float b = SAMPLE_TEXTURE3D_LOD(_VoyCloud3D, sampler_LinearRepeat, q / 6000 + float3(0, _CL.w, 0), 0).r * 0.62 + SAMPLE_TEXTURE3D_LOD(_VoyCloud3D, sampler_LinearRepeat, q / 2400 + float3(0.37, _CL.w * 2, 0.11), 0).r * 0.38;
                float top = lerp(0.3, 1.0, saturate(cov * 1.1)), prof = saturate(hf * 9) * saturate((top - hf) / (top * 0.6)); prof = sqrt(prof);
                float d = saturate((b * 1.25 - (1 - cov * prof)) * 2.2); if (d <= 0 || !fine) return d;
                float e = SAMPLE_TEXTURE3D_LOD(_VoyCloud3D, sampler_LinearRepeat, q / 1000 + float3(0, _CL.w * 5, 0), 0).g * 0.65 + SAMPLE_TEXTURE3D_LOD(_VoyCloud3D, sampler_LinearRepeat, q / 375, 0).g * 0.35;
                e = lerp(1 - e, e, saturate(hf * 4)); return saturate(d - (1 - e) * 0.62 * (1 - d));
            }
            float HG(float c, float g) { return (1 - g * g) / pow(1 + g * g - 2 * g * c, 1.5); }
            half4 F(O i) : SV_Target
            {
                float2 s = (i.uv - 0.5) / 0.488; float r2 = dot(s, s); if (r2 > 1.03) return 0; float3 dir = float3(2 * s.x, 1 - r2, 2 * s.y) / (1 + r2); dir.y = max(dir.y, 0.0015);
                float t0 = Hit(dir.y, _CP.x), t1 = Hit(dir.y, _CP.x + _CP.y); float seg = min(t1 - t0, _CP.y * lerp(5.0, 3.4, _CW.w)); const int N = 64; float dt = seg / N, t = t0 + dt * frac(sin(dot(i.p.xy, float2(12.9898, 78.233))) * 43758.5453);
                float c = dot(dir, _CL.xyz); float ph = min(HG(c, 0.8) * 0.16 + HG(c, 0.35) * 0.42 + HG(c, -0.25) * 0.42, 2.3), phs = lerp(1, ph, 0.25);
                float T = 1, S = 0, A = 0, D = 0, W = 0;
                [loop] for (int k = 0; k < N; k++, t += dt)
                {
                    float3 p = dir * t; p.y += t * t * (1 - dir.y * dir.y) / (2 * ER); float d = Dens(p, true); if (d <= 0.004) continue;
                    float od = 0, l = 55; float3 q = p; [unroll] for (int j = 0; j < 5; j++) { q += _CL.xyz * l; od += Dens(q, false) * l; l *= 1.75; } od *= _CP.z;
                    float a = 1 - exp(-d * _CP.z * dt), hf = saturate((p.y - _CP.x) / _CP.y); S += T * a * (exp(-od) * ph + 0.30 * exp(-od * 0.2) * phs) * 0.62; A += T * a * lerp(lerp(0.62, 0.3, _CW.w), 1, sqrt(hf)) * lerp(1, 0.75, d); D += T * a * t; W += T * a; T *= 1 - a; if (T < 0.015) { T = 0; break; }
                }
                { float2 g = (dir.xz * t0 + _CW.xy); A *= lerp(1, 0.62 + 0.62 * SAMPLE_TEXTURE2D_LOD(_VoySkyMap, sampler_LinearRepeat, g / 8000, 1).g, smoothstep(0.6, 0.95, _CW.z) * smoothstep(20000, 5000, t0)); } float cov = 1 - T; if (W < 1e-3) return 0; float clear = exp(-D / W / 21000) * smoothstep(0.0, 0.035, dir.y); float n = (InterleavedGradientNoise(i.p.xy, 7) - 0.5) / 255; float soft = smoothstep(0.0, 0.02, dir.y); return half4(sqrt(saturate(S / 4)) + n, A + n, cov * clear, cov) * lerp(0.6, 1, soft);
            }
            ENDHLSL
        }
    }
}
