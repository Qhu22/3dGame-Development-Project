Shader "Voyage/OceanSim"
{
    // Small textures the sea needs, drawn once per frame: 0 ripple tile, 1 breaking crests, 2 foam and wake map, 3 probe for the CPU match test.
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" } ZTest Always ZWrite Off Cull Off
        HLSLINCLUDE
        #pragma target 4.5
        #pragma vertex Vert
        #pragma fragment Frag
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        #include "VoyageMap.hlsl"
        #include "VoyageWaves.hlsl"
        float4 Vert(uint id : SV_VertexID) : SV_POSITION { return GetFullScreenTriangleVertexPosition(id); }
        float4 _OceanMapInfo;  // scene xz of the map corner, 1/size, metres per texel
        ENDHLSL
        Pass
        {
            HLSLPROGRAM
            float4 _RipK[64]; float _RipSize; // 2 pi * whole wave numbers, slope height, phase
            float4 Frag(float4 p : SV_POSITION) : SV_Target
            {
                float2 uv = p.xy / _RipSize, s = 0; float h = 0;
                [loop] for (int i = 0; i < 64; i++) { float4 k = _RipK[i]; float a, b; sincos(dot(k.xy, uv) + k.w, a, b); s -= k.xy * (k.z * a); h += b * k.z; }
                return float4(s, dot(s, s), h);
            }
            ENDHLSL
        }
        Pass
        {
            HLSLPROGRAM
            float4 _OceanCap; float _CapSize;
            float4 Frag(float4 p : SV_POSITION) : SV_Target
            {
                float2 xz = _OceanMapInfo.xy + p.xy / _CapSize / _OceanMapInfo.z; float3 d, n; float f; VoyageWaves(xz, VoyageWaveDamp(xz), 0.5, d, n, f);
                return smoothstep(_OceanCap.x + _OceanCap.y, _OceanCap.x - _OceanCap.y, f);
            }
            ENDHLSL
        }
        Pass
        {
            HLSLPROGRAM
            TEXTURE2D(_SimPrev); TEXTURE2D(_SimCap); SAMPLER(sampler_LinearClamp_SimCap); TEXTURE2D(_OceanTex); SAMPLER(sampler_OceanTex);
            float4 _SimMove;               // texel offset xy, dt, texels per side
            float4 _ShipA[24], _ShipB[24]; // rest xz, direction;  half length, half beam, speed, bow foam
            float4 _DiscA[32], _DiscB[32]; // rest xz, radius, foam;  push
            int _ShipN, _DiscN; float4 _SimWind, _OceanOrg;
            float4 P(int2 i) { return any(i < 0) || any(i >= (int)_SimMove.w) ? 0 : LOAD_TEXTURE2D(_SimPrev, i); }
            float4 Frag(float4 p : SV_POSITION) : SV_Target
            {
                int2 i = int2(p.xy) + int2(_SimMove.xy); float dt = _SimMove.z, dx = _OceanMapInfo.w; float2 uv = p.xy / _SimMove.w, xz = _OceanMapInfo.xy + p.xy * dx;
                float4 c = P(i), l = P(i - int2(1, 0)), r = P(i + int2(1, 0)), d = P(i - int2(0, 1)), u = P(i + int2(0, 1)), m = (l + r + d + u) * 0.25;
                // short waves pushed up by hulls travel at 2.3 m/s, slower than a sailing ship, so they pile up into a V
                float vel = c.a + (m.b - c.b) * 4 * (2.3 * 2.3) / (dx * dx) * dt; vel = lerp(vel, m.a, saturate(dt * 1.5)) * exp(-dt * 0.32); float h = c.b;
                float foam = lerp(c.r, m.r, saturate(dt * 0.35)) * exp(-dt / 12.0), cap = c.g; float2 w = _SimWind.xy;
                float up = lerp(w.x > 0 ? l.g : r.g, w.y > 0 ? d.g : u.g, abs(w.y) / max(abs(w.x) + abs(w.y), 1e-3)); cap = lerp(cap, max(cap, up), saturate(dt / dx * _SimWind.z)) * exp(-dt / _SimWind.w);
                float2 cs = SAMPLE_TEXTURE2D_LOD(_SimCap, sampler_LinearClamp_SimCap, uv, 0).rg; cap = max(cap, cs.r);
                float rough = SAMPLE_TEXTURE2D_LOD(_OceanTex, sampler_OceanTex, (xz + _OceanOrg.xy) / 16.0, 1).r;
                [loop] for (int s = 0; s < _ShipN; s++)
                {
                    float4 A = _ShipA[s], B = _ShipB[s]; float2 q = xz - A.xy; if (dot(q, q) > (B.x + 12) * (B.x + 12)) continue; float al = dot(q, A.zw), ac = abs(dot(q, float2(A.w, -A.z))), a = al / B.x, sp = saturate(B.z / 7.5);
                    float wid = B.y * (a > 0.25 ? pow(saturate((1.02 - a) / 0.77), 0.6) : lerp(0.78, 1, saturate((a + 1) * 1.6))), e = abs(ac - wid);
                    float bow = smoothstep(0.35, 0.95, a) * step(a, 1.06) * smoothstep(1.7, 0.3, e) * saturate(sp * sp * 1.25 + B.w), side = step(-1, a) * step(a, 0.95) * smoothstep(1.2, 0.2, e) * sp * 0.6;
                    float stern = smoothstep(-1.45, -1.05, a) * smoothstep(-0.8, -0.95, a) * smoothstep(1.05, 0.6, ac / B.y) * saturate(sp * 1.15);
                    foam = max(foam, saturate(max(max(bow, side), stern) * (0.62 + 0.55 * rough)));
                    float push = exp(-(pow((a - 0.88) * B.x, 2) + ac * ac * 0.8) / (B.y * B.y * 0.5)) - 0.75 * exp(-(pow((a + 0.95) * B.x, 2) + ac * ac * 0.8) / (B.y * B.y * 0.6)); vel += push * B.z * B.z * (0.075 + 0.05 * B.w) * dt;
                }
                [loop] for (int k = 0; k < _DiscN; k++)
                {
                    float2 q = xz - _DiscA[k].xy; float e = length(q) / _DiscA[k].z; if (e > 2) continue; foam = max(foam, _DiscA[k].w * smoothstep(1.1, 0.35, e + (rough - 0.5) * 0.7)); vel += _DiscB[k].x * (exp(-e * e * 5) - 0.45 * exp(-(e - 0.8) * (e - 0.8) * 12));
                }
                h = clamp(h + vel * dt, -1, 1) * exp(-dt * 0.12); float edge = saturate(min(min(uv.x, uv.y), min(1 - uv.x, 1 - uv.y)) * 30); return float4(foam, cap, h * edge, vel * edge);
            }
            ENDHLSL
        }
        Pass
        {
            HLSLPROGRAM
            float4 _Probe[64];
            float4 Frag(float4 p : SV_POSITION) : SV_Target { float2 xz = _Probe[(int)p.x].xy; float3 d, n; float f; VoyageWaves(xz, VoyageWaveDamp(xz), _Probe[(int)p.x].z, d, n, f); return float4(d, f); }
            ENDHLSL
        }
    }
}
