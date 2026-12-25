Shader "Voyage/TerrainGlow"
{
    // Far lights of villages and beacons (w > 0) and smoke puffs (w < 0: puff number, +10 for beacon smoke). Premultiplied.
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent+40" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" } Blend One OneMinusSrcAlpha ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "SkyCommon.hlsl"
            StructuredBuffer<float4> _Spots;
            struct V { float4 cs:SV_POSITION; float2 uv:TEXCOORD0; float3 ws:TEXCOORD1; half4 c:TEXCOORD2; };
            float H1(float x) { return frac(sin(x * 91.345) * 43758.5453); }
            V Vert(float3 p:POSITION, uint id:SV_InstanceID)
            {
                V o; float4 s = _Spots[id]; float3 w = s.xyz; float seed = H1(floor(s.y * 7.0) + id * 0.013); float size; float3 right = UNITY_MATRIX_V[0].xyz, up = UNITY_MATRIX_V[1].xyz; o.uv = p.xy;
                if (s.w > 0) { float d = distance(w, _WorldSpaceCameraPos), pix = d * 2 / (UNITY_MATRIX_P._m11 * -_ScreenParams.y); pix = abs(pix); float fl = 0.86 + 0.14 * sin(_VoyWind.w * 7 + seed * 40) * sin(_VoyWind.w * 11.3 + seed * 20); size = max(lerp(0.9, 3.2, saturate(s.w / 4)), pix * (1.6 + s.w * 0.9)); o.c = half4(half3(1.0, 0.50, 0.17) * s.w * fl * (s.w > 2 ? 2.2 : 1.1), 0); w += normalize(_WorldSpaceCameraPos - w) * 2.5; }
                else { bool big = s.w < -10; float k = -s.w - (big ? 11 : 1), life = frac(_VoyWind.w * (big ? 0.05 : 0.06) + k / 5 + H1(floor(s.y * 3.0))); w += float3(_VoyWind.x, 0, _VoyWind.y) * life * (big ? 5 : 3.2) + float3(0, life * (big ? 26 : 13) / (1 + _VoyWind.z * 0.10), 0); size = lerp(big ? 1.2 : 0.5, big ? 8 : 4.2, life); half al = smoothstep(0, 0.12, life) * pow(1 - life, 1.6) * (big ? 0.42 : 0.3); half3 l = _VoySunCol.rgb * 0.35 + _VoyHorizon.rgb * 0.55; o.c = half4(l * (big ? 0.5 : 0.85), al); float a = seed * 6 + life; float2 r = float2(p.x * cos(a) - p.y * sin(a), p.x * sin(a) + p.y * cos(a)); p.xy = r; }
                w += (right * p.x + up * p.y) * size; o.ws = w; o.cs = TransformWorldToHClip(w); return o;
            }
            half4 Frag(V i) : SV_Target
            {
                float r = length(i.uv); half t = exp(-distance(i.ws, _WorldSpaceCameraPos) * _VoyAir.w * 0.55);
                if (i.c.a == 0) { half g = saturate(1 - r); return half4(i.c.rgb * (pow(g, 4) * 1.6 + g * g * 0.22) * t, 0); }
                half a = saturate(1 - r); a = a * a * (3 - 2 * a) * i.c.a; half3 c = VoyAir(i.c.rgb, i.ws); return half4(c * a, a);
            }
            ENDHLSL
        }
    }
}
