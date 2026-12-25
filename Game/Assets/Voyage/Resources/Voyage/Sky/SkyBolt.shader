Shader "Voyage/SkyBolt"
{
    SubShader
    {
        Tags { "Queue"="Transparent-50" "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Blend One One ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma vertex V
            #pragma fragment F
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            float _BoltPower, _BoltPx; // vertices: position on the channel, normal = direction of the channel, uv = side, width
            struct A { float3 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; }; struct O { float4 p : SV_POSITION; float x : TEXCOORD0; half k : TEXCOORD1; };
            O V(A i) { O o; float3 w = TransformObjectToWorld(i.p); float3 v = w - _WorldSpaceCameraPos; float d = length(v); float s = max(i.uv.y * 6, _BoltPx * d * 4.5 * sqrt(i.uv.y)); w += normalize(cross(i.n, v)) * (i.uv.x * s); o.p = TransformWorldToHClip(w); o.x = i.uv.x; o.k = i.uv.y; return o; }
            half4 F(O i) : SV_Target { float a = 1 - abs(i.x); return half4(half3(0.72, 0.8, 1.0) * ((smoothstep(0.7, 0.95, a) * 9 + a * a * a * 0.8) * i.k * _BoltPower), 1); }
            ENDHLSL
        }
    }
}
