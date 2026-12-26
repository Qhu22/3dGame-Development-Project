Shader "Voyage/OceanSpray"
{
    Properties { _MainTex ("Puffs", 2D) = "white" {} }
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent+60" "IgnoreProjector"="True" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" } ZWrite Off Cull Off Blend One OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #include "SkyCommon.hlsl"
            TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
            struct A { float3 p : POSITION; half4 c : COLOR; float2 uv : TEXCOORD0; };
            struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float2 uv : TEXCOORD1; half4 c : COLOR; };
            V Vert(A i) { V o; o.ws = TransformObjectToWorld(i.p); o.cs = TransformWorldToHClip(o.ws); o.uv = i.uv; o.c = i.c; return o; }
            half4 Frag(V i) : SV_Target
            {
                half4 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv); float z = LinearEyeDepth(SampleSceneDepth(i.cs.xy / _ScaledScreenParams.xy), _ZBufferParams); half a = t.a * i.c.a * saturate((z - i.cs.w) * 1.2) * saturate(i.cs.w - 0.4); float3 v = normalize(i.ws - _WorldSpaceCameraPos);
                half3 light = _VoySunCol.rgb * (0.42 + 0.9 * pow(saturate(dot(v, _VoySun.xyz)), 6)) + _VoyHorizon.rgb * 0.5 + _VoyZenith.rgb * 0.6 + 0.002; return half4(VoyAir(t.rgb * light * 0.95, i.ws) * a, a);
            }
            ENDHLSL
        }
    }
}
