// Glow of lamps and harbour fires, never smaller than a few pixels, and its broken path on the water. 12 vertices per lamp: 6 glow, 6 path.
Shader "Voyage/SkyLamps"
{
    SubShader
    {
        Tags { "Queue"="Transparent+120" "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Blend One One ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex V
            #pragma fragment F
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "../../../Shaders/SkyCommon.hlsl"
            #include "../../../Shaders/VoyageMap.hlsl"
            struct G { float4 pos, col; }; StructuredBuffer<G> _Lamps; float4 _Px;
            struct O { float4 p : SV_POSITION; float2 uv : TEXCOORD0; nointerpolation half3 c : TEXCOORD1; float3 ws : TEXCOORD2; nointerpolation float2 k : TEXCOORD3; };
            O V(uint id : SV_VertexID, uint inst : SV_InstanceID)
            {
                static const float2 Q[6] = { float2(-1,-1), float2(-1,1), float2(1,1), float2(-1,-1), float2(1,1), float2(1,-1) }; G g = _Lamps[inst]; float kind = floor(g.col.a), seed = frac(g.col.a); O o; float2 q = Q[id % 6]; bool path = id >= 6; o.uv = q; o.k = float2(path, seed);
                float3 v = g.pos.xyz - _WorldSpaceCameraPos; float d = length(v), pxm = _Px.x * d; bool beacon = kind == 2; float t = _Px.y;
                float fl = kind == 0 ? 1 + 0.04 * sin(t * 7 + seed * 60) : 0.9 + 0.16 * sin(t * 9.1 + seed * 40) * sin(t * 5.3 + seed * 90) + 0.08 * sin(t * 23 + seed * 10);
                float air = _VoyAir.w * d; float clear = beacon ? exp(-min(air, 30) * 0.32) : exp(-min(air, 30) * 0.8); // fires reach about 2.5 times the visibility
                float R = g.pos.w * (beacon ? 0.16 : 0.13), r = max(R, pxm * (beacon ? 9 : 5)); float shrink = R / r; o.c = g.col.rgb * (fl * clear * (beacon ? 2.4 : 1.5) * lerp(pow(shrink, 0.7), 1, beacon ? 0.45 : 0.10));
                if (!path)
                {
                    float3 f = v / d, s = normalize(cross(float3(0, 1, 0), f)), u = cross(f, s); float3 c = g.pos.xyz - f * min(r * 0.8 + 0.4, d * 0.4); o.ws = c + (s * q.x + u * q.y) * r;
                }
                else
                {
                    float2 h = normalize(v.xz + 1e-3); float dh = length(v.xz), hc = max(_WorldSpaceCameraPos.y, 0.5), hl = max(g.pos.y, 0.5), at = dh * hl / (hl + hc); float len = clamp(at * 0.95, 1, 2500); float w = max(pxm * 2.5, 0.5 + 0.012 * dh); float along = lerp(max(at - len, 0), min(at + len * 1.4, dh * 0.93), q.y * 0.5 + 0.5);
                    o.ws = float3(g.pos.x, 0.15, g.pos.z); o.ws.xz += -h * along + float2(h.y, -h.x) * q.x * w; o.c *= hl > 0.8 && dh > 8 ? 0.13 * saturate(1.3 - hc / 90) : 0;
                }
                o.p = TransformWorldToHClip(o.ws); if (path) o.p.z += 0.0006 * o.p.w * saturate(40 / d) + 0.00002 * o.p.w; if (dot(o.c, 1) < 0.0008) o.p = float4(2, 2, 2, 1); return o;
            }
            half4 F(O i) : SV_Target
            {
                if (i.k.x < 0.5) { float r = dot(i.uv, i.uv); float a = saturate(1 - r); float g = exp(-r * 38) * 3.2 + exp(-r * 7) * 0.45 + 0.05 * a; return half4(i.c * (g * a), 1); }
                float land = VoyageCoast(i.ws.xz); clip(-land - 2); float y = i.uv.y, t = _Px.y; float d = distance(i.ws, _WorldSpaceCameraPos); float rip = SAMPLE_TEXTURE2D_LOD(_VoySkyMap, sampler_LinearRepeat, float2(i.ws.x + t * 0.6, i.ws.z - t * 0.8) * float2(0.011, 0.011) + i.k.y, 0).a * SAMPLE_TEXTURE2D_LOD(_VoySkyMap, sampler_LinearRepeat, float2(i.ws.z - t * 0.9, i.ws.x) * 0.004, 0).r;
                float env = (1 - i.uv.x * i.uv.x); env *= env * smoothstep(-1, -0.45, y) * smoothstep(1, 0.1, y); return half4(i.c * (env * (0.06 + 9 * rip * rip * rip)), 1);
            }
            ENDHLSL
        }
    }
}
