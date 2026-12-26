// Rain, snow and wind-driven spray in a box around the camera, made from vertex numbers only. _FxMode: 0 rain streak, 1 snow flake, 2 spray and mist, 3 splash on whatever the camera sees.
Shader "Voyage/RainFx"
{
    SubShader
    {
        Tags { "Queue"="Transparent+200" "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Blend One OneMinusSrcAlpha ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex V
            #pragma fragment F
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #include "../../../Shaders/SkyCommon.hlsl"
            float4 _FxOff, _FxVel, _FxBox; float _FxMode, _FxAmt, _FxPx, _FxTime, _FxCount;
            struct O { float4 p : SV_POSITION; float2 uv : TEXCOORD0; nointerpolation half4 c : TEXCOORD1; };
            float3 H(uint n) { uint3 v = uint3(n, n * 1664525u + 1013904223u, n * 22695477u + 1u); v = v * 1664525u + 1013904223u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; v ^= v >> 16u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; return (v & 0xffffffu) / 16777216.0; }
            O V(uint id : SV_VertexID)
            {
                static const float2 Q[6] = { float2(-1,0), float2(-1,1), float2(1,1), float2(-1,0), float2(1,1), float2(1,0) }; uint n = id / 6; float2 q = Q[id % 6]; float3 h = H(n), cam = _WorldSpaceCameraPos, box = _FxBox.xyz; O o; o.uv = q; int mode = (int)(_FxMode + 0.5);
                half3 sky = VoySkyTable(float3(0.5, 0.35, 0.79)); half3 lit = sky * 0.9 + _VoySunCol.rgb * 0.10 + 0.004; o.p = float4(2, 2, 2, 1); o.c = 0;
                if (mode == 3)
                {
                    // one splash lives 0.22 s on a random pixel of the depth picture
                    float t = _FxTime / 0.22 + h.x; float life = frac(t); float3 r = H(n * 7919u + (uint)floor(t) * 104729u + 17u); float2 uv = r.xy * float2(1, 0.85); 
                    float raw = LOAD_TEXTURE2D_LOD(_CameraDepthTexture, uint2(uv * _ScaledScreenParams.xy), 0).r;
                    #if !UNITY_REVERSED_Z
                    raw = lerp(UNITY_NEAR_CLIP_VALUE, 1, raw);
                    #endif
                    float3 ws = ComputeWorldSpacePosition(uv, raw, UNITY_MATRIX_I_VP); float d = distance(ws, cam); if (d > 34 || d < 0.6 || r.z > _FxAmt) return o;
                    float s = 0.035 + 0.05 * frac(r.z * 37), grow = 0.5 + life; float3 f = normalize(ws - cam), sd = normalize(cross(float3(0, 1, 0), f)); float w = max(s * grow, _FxPx * d * 0.9); ws += sd * (q.x * w) + float3(0, 1, 0) * (q.y * w * 1.5); o.p = TransformWorldToHClip(ws); o.p.z += 0.00012 * o.p.w; o.c = half4(lit * 1.25, 1) * (0.55 * (1 - life) * saturate((34 - d) / 14)); return o;
                }
                float3 rel = frac(h + _FxOff.xyz) * box - box * 0.5; float3 ws = cam + rel; float d = max(length(rel), 0.3); float edge = saturate((0.5 - max(abs(rel.x) / box.x, abs(rel.z) / box.z)) * 6) * saturate((0.5 - abs(rel.y) / box.y) * 5); if (frac(h.x * 57.3 + h.y * 31.7) > _FxAmt || dot(rel, -UNITY_MATRIX_V[2].xyz) < -1) return o;
                float3 f = rel / d;
                if (mode == 0)
                {
                    float3 v = _FxVel.xyz * lerp(0.85, 1.15, h.z); float sp = length(v); float3 ax = v / sp; float len = sp * 0.028, thin = 0.0016 + 0.0010 * h.z, w = max(thin, _FxPx * d * 0.62); float3 sd = normalize(cross(ax, f)); ws += ax * ((q.y - 0.5) * len) + sd * (q.x * w); o.p = TransformWorldToHClip(ws);
                    o.c = half4(lit * 1.35, 0.8) * (min(1, thin / w * 2.6) * edge * saturate(d - 0.8) * 0.75);
                }
                else if (mode == 1)
                {
                    ws += float3(sin(_FxTime * 1.7 + h.x * 40), sin(_FxTime * 1.1 + h.z * 30) * 0.4, cos(_FxTime * 1.4 + h.y * 50)) * 0.22; float s = 0.009 + 0.014 * h.z * h.z, w = max(s, _FxPx * d * 1.05); float3 r = normalize(cross(float3(0, 1, 0), f)), u = cross(f, r); ws += r * (q.x * w) + u * ((q.y * 2 - 1) * w); o.p = TransformWorldToHClip(ws);
                    o.c = half4(sky * 1.05 + _VoySunCol.rgb * 0.25 + 0.01, 1) * (min(1, s * s / (w * w) * 1.8) * edge * saturate(d - 0.4) * 0.92);
                }
                else
                {
                    float s = lerp(1.6, 5.0, h.z); ws.y = max(-1, _FxVel.w) + (h.y * h.y) * box.y; float3 r = normalize(cross(float3(0, 1, 0), f)), u = cross(f, r); ws += r * (q.x * s * 2.2) + u * ((q.y * 2 - 1) * s * 0.55); o.p = TransformWorldToHClip(ws); float life = frac(h.x * 7 + _FxTime * 0.25);
                    o.c = half4(lit * 1.05, 1) * (0.085 * edge * saturate((d - 3) / 8) * sin(life * 3.14159) * (1 - h.y * 0.6));
                }
                return o;
            }
            half4 F(O i) : SV_Target
            {
                int mode = (int)(_FxMode + 0.5); float x = i.uv.x, y = i.uv.y; float a;
                if (mode == 0) a = (1 - x * x) * smoothstep(0, 0.25, y) * smoothstep(1, 0.5, y); else if (mode == 3) { float r = length(float2(x, y * 1.3)); a = saturate(1 - abs(r - 0.75) * 3.2) * (1 - y) + saturate(1 - length(float2(x, y - 0.5)) * 4) * 0.5; } else { float2 q = float2(x, y * 2 - 1); float r = saturate(1 - dot(q, q)); a = mode == 1 ? smoothstep(0, 0.7, r) : r * r; }
                return i.c * a;
            }
            ENDHLSL
        }
    }
}
