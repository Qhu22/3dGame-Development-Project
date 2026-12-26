Shader "Voyage/Surface"
{
    Properties { _Wet ("Wetness", Range(0,1)) = 0  [Toggle] _Cull2 ("Two sided", Float) = 0 }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        #include "VoyageMap.hlsl"
        #include "SkyCommon.hlsl"
        #include "SurfaceCommon.hlsl"
        CBUFFER_START(UnityPerMaterial) float _Wet, _Cull2; CBUFFER_END
        struct A { float3 p:POSITION; float3 n:NORMAL; float4 t:TANGENT; float2 uv:TEXCOORD0; float2 uv1:TEXCOORD1; half4 c:COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 cs:SV_POSITION; float3 ws:TEXCOORD0; float3 uv:TEXCOORD1; half3 n:TEXCOORD2; half4 t:TEXCOORD3; half snow:TEXCOORD4; half4 c:COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        V Vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_TRANSFER_INSTANCE_ID(i,o); o.ws = TransformObjectToWorld(i.p); o.cs = TransformWorldToHClip(o.ws); o.n = TransformObjectToWorldNormal(i.n); o.t = half4(TransformObjectToWorldDir(i.t.xyz), i.t.w); o.uv = float3(i.uv, i.uv1.x); o.c = i.c; o.snow = 0;
            if (_VoyWear.x > 0.001) { float2 m = o.ws.xz + _VoyOrigin.xy; o.snow = _VoyWear.x * saturate(smoothstep(-9500, 500, m.y) * smoothstep(-9000, -2500, m.x + max(0, m.y) * 0.9) * 1.1 + VoyageBiome(o.ws.xz).w * 1.4); }
            return o; }
        // Smooth noise 0..1 on map positions, so nothing swims when the scene is re-centred.
        float VoyH(float3 p) { p = frac(p * 0.1031); p += dot(p, p.zyx + 31.32); return frac((p.x + p.y) * p.z); }
        float VoyN(float3 p) { float3 c = floor(p), f = p - c; f = f * f * (3 - 2 * f); return lerp(lerp(lerp(VoyH(c), VoyH(c + float3(1,0,0)), f.x), lerp(VoyH(c + float3(0,1,0)), VoyH(c + float3(1,1,0)), f.x), f.y), lerp(lerp(VoyH(c + float3(0,0,1)), VoyH(c + float3(1,0,1)), f.x), lerp(VoyH(c + float3(0,1,1)), VoyH(c + float3(1,1,1)), f.x), f.y), f.z); }
        // Age, dirt, sea and weather. n = smooth surface normal, k = openness from the vertex colour.
        void VoyAge(inout VoySurface s, float3 ws, half3 n, int l, half3 tint, half k, half snow, inout half glassy)
        {
            if (l == 24) { glassy = 1; return; } if (l >= 27) if (l != 31) return;
            float3 p = float3(ws.x + _VoyOrigin.x, ws.y, ws.z + _VoyOrigin.y); p.xz = fmod(p.xz, 512); half big = VoyN(p * 0.31), mid = VoyN(p * 1.7 + 7); half w = big * 0.62 + mid * 0.38; half wallish = saturate(1 - abs(n.y) * 1.6), dirt = saturate(1 - k);
            if (l == 3 || l == 5) { half worn = smoothstep(0.50, 0.74, w + dirt * 0.32); half3 clean = saturate((l == 3 ? half3(0.50, 0.49, 0.455) : half3(0.407, 0.365, 0.35)) * tint * 2) * lerp(0.62, 1, k) * (0.94 + 0.12 * mid); s.albedo = lerp(lerp(clean, s.albedo, 0.16), s.albedo, l == 3 ? worn : worn * 0.6); if (l == 5) s.albedo = lerp(s.albedo, s.albedo * 0.7 + 0.14, worn * 0.5); s.normalTS.xy *= 0.35 + 0.65 * worn; }
            s.albedo *= 0.84 + 0.32 * big;
            if (l <= 2 || l == 31) { half moss = smoothstep(0.52, 0.8, w + (1 - k) * 0.25); half g = dot(s.albedo, half3(0.3, 0.6, 0.1)); s.albedo = lerp(s.albedo, lerp(half3(0.13, 0.125, 0.09), half3(0.30, 0.29, 0.22), mid) * (0.5 + g * 2.5), moss * 0.55); }
            half streak = VoyN(float3((p.x + p.z) * 3.3, p.y * 0.35, (p.x - p.z) * 3.3)); half foul = saturate(dirt * 1.15 + (w - 0.55) * 0.5) * wallish; s.albedo *= lerp(1, half3(0.56, 0.50, 0.40), saturate(foul * 0.75 + wallish * smoothstep(0.62, 0.95, streak) * 0.28));
            if (l != 22 && l != 17) if (ws.y < 4.5) { half stone = step(3, l) * step(l, 10) + step(18.5, l) * step(l, 19.5); float h = ws.y + (w - 0.5) * 1.5; half salt = smoothstep(1.2, 2.1, h) * smoothstep(4.0, 2.4, h) * stone, slime = smoothstep(1.5, 0.3, h) * stone, tide = smoothstep(0.75, 0.15, h); s.albedo = lerp(s.albedo, s.albedo * 0.75 + 0.13, salt * smoothstep(0.45, 0.7, mid) * 0.7); s.albedo = lerp(s.albedo, half3(0.045, 0.06, 0.022) * (0.6 + mid), slime * 0.8); s.albedo *= 1 - 0.45 * tide; s.rough = lerp(s.rough, 0.28, tide * 0.8); }
            half up = saturate(n.y), wet = saturate(max(_Wet, max(_VoySky.y * 0.85, _VoyWear.z)) * saturate(up + 0.3 + (w - 0.5) * 0.5) * (0.4 + 0.6 * k)); s.rough = lerp(s.rough, lerp(0.38, 0.1, saturate(up * 1.4 - 0.5) * smoothstep(0.4, 0.6, w)), wet * 0.85); s.albedo *= lerp(1, 0.58, wet * (1 - s.metal));
            half sn = saturate(snow * 1.25 * saturate(n.y * 2.2 - 0.25) + (w - 0.6) * snow) * smoothstep(0.25, 0.7, k); sn = smoothstep(0.25, 0.6, sn); s.albedo = lerp(s.albedo, half3(0.78, 0.81, 0.87) * (0.92 + 0.1 * mid), sn); s.normalTS.xy *= 1 - 0.7 * sn; s.rough = lerp(s.rough, 0.72, sn); s.metal *= 1 - sn; s.ao = lerp(s.ao, 1, sn * 0.6);
        }
        ENDHLSL
        Pass
        {
            Name "ForwardLit" Tags { "LightMode"="UniversalForward" } Cull Back
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            half4 Frag(V i) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i); VoySurface s = VoySample(i.uv.xy, i.uv.z, i.c.rgb, i.c.a); half3 n = normalize(i.n), t = normalize(i.t.xyz + 1e-4), b = cross(n, t) * i.t.w; half glassy = 0; VoyAge(s, i.ws, n, (int)(i.uv.z + 0.5), i.c.rgb, i.c.a, i.snow, glassy); half3 N = normalize(s.normalTS.x * t + s.normalTS.y * b + s.normalTS.z * n);
                InputData d = (InputData)0; d.positionWS = i.ws; d.positionCS = i.cs; d.normalWS = N; d.viewDirectionWS = GetWorldSpaceNormalizeViewDir(i.ws); d.shadowCoord = TransformWorldToShadowCoord(i.ws); d.bakedGI = SampleSH(N); d.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.cs); d.shadowMask = 1;
                SurfaceData o = (SurfaceData)0; o.albedo = s.albedo; o.metallic = s.metal; o.smoothness = 1 - s.rough; o.occlusion = s.ao; o.emission = s.emission; o.alpha = 1;
                if (glassy > 0) { half3 R = reflect(-d.viewDirectionWS, N); half f = 0.10 + 0.9 * pow(1 - saturate(dot(N, d.viewDirectionWS)), 4); half3 sky = R.y > 0 ? VoySkyColor(R) : lerp(VoySkyColor(float3(R.x, 0.02, R.z)), half3(0.10, 0.09, 0.07) * _VoySun.w, saturate(-R.y * 5)); o.emission += sky * f * lerp(0.35, 0.9, i.c.a); }
                half4 c = UniversalFragmentPBR(d, o); c.rgb = VoyAir(c.rgb, i.ws); return half4(c.rgb, 1);
            }
            ENDHLSL
        }
        Pass
        {
            Name "ShadowCaster" Tags { "LightMode"="ShadowCaster" } ZWrite On ColorMask 0 Cull Off
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex VS
            #pragma fragment FS
            #pragma multi_compile_instancing
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
            float3 _LightDirection;
            float4 VS(A i) : SV_POSITION { UNITY_SETUP_INSTANCE_ID(i); float3 w = TransformObjectToWorld(i.p); float4 c = TransformWorldToHClip(ApplyShadowBias(w, TransformObjectToWorldNormal(i.n), _LightDirection)); return ApplyShadowClamping(c); }
            half4 FS() : SV_Target { return 0; }
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly" Tags { "LightMode"="DepthOnly" } ZWrite On ColorMask R
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex Vert
            #pragma fragment FD
            #pragma multi_compile_instancing
            half4 FD(V i) : SV_Target { return i.cs.z; }
            ENDHLSL
        }
        Pass
        {
            Name "DepthNormals" Tags { "LightMode"="DepthNormals" } ZWrite On
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex Vert
            #pragma fragment FN
            #pragma multi_compile_instancing
            half4 FN(V i) : SV_Target { return half4(NormalizeNormalPerPixel(i.n), 0); }
            ENDHLSL
        }
    }
}
