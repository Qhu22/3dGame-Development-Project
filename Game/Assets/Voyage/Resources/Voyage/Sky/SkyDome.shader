// Everything behind the clouds and the clouds themselves. Used as RenderSettings.skybox, so only pixels without land or ships pay for it.
Shader "Voyage/SkyDome"
{
    SubShader
    {
        Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Cull Off ZWrite Off
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex V
            #pragma fragment F
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "../../../Shaders/SkyCommon.hlsl"
            float4 _SunTrue, _SunDisc, _MoonDir, _MoonCol, _CirrusCol, _Cirrus, _Night; float4x4 _StarRot; // _Cirrus: xy drift, z amount, w rainbow;  _Night: stars, milky way, pixels per radian, seconds
            struct O { float4 p : SV_POSITION; float3 d : TEXCOORD0; };
            O V(float4 v : POSITION) { O o; o.p = TransformObjectToHClip(v.xyz); o.d = v.xyz; return o; }
            float3 H3(float3 p) { p = frac(p * float3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return frac((p.xxy + p.yxx) * p.zyx); }
            half3 Stars(float3 d, float n, float gain, float px)
            {
                float3 a = abs(d); float3 f = a.x > a.y && a.x > a.z ? float3(d.yz / a.x, d.x > 0 ? 1 : 2) : a.y > a.z ? float3(d.xz / a.y, d.y > 0 ? 3 : 4) : float3(d.xy / a.z, d.z > 0 ? 5 : 6);
                float2 g = f.xy * n, c = floor(g); float3 h = H3(float3(c, f.z * 17 + n)); float2 q = g - c - (0.2 + 0.6 * h.xy); float w = n / px, mag = pow(h.z, 26); float size = 0.40 * w * (1 + 0.8 * mag); float s = exp(-dot(q, q) / (size * size));
                float tw = 0.8 + 0.2 * sin(_Night.w * (3 + 5 * h.x) + h.y * 40); return lerp(half3(1, 0.84, 0.66), half3(0.74, 0.86, 1), h.x) * (s * (mag * 2.6 + 0.10 * h.z * h.z * h.z) * gain * tw);
            }
            half3 Bow(float3 d) { float c = dot(d, -_SunTrue.xyz), a = degrees(acos(clamp(c, -1, 1))); half3 b = saturate(1 - abs(a - float3(42.2, 41.4, 40.4)) / 0.75); half3 e = saturate(1 - abs(a - float3(50.4, 51.4, 52.6)) / 1.1) * 0.25; return b * b + e + 0.06 * smoothstep(42, 34, a); }
            half4 F(O i) : SV_Target
            {
                float3 d = normalize(i.d); float up = d.y; float px = _Night.z; half3 c = VoySkyTable(d); half low = smoothstep(-0.01, 0.16, up);
                [branch] if (_Night.x > 0.005 && up > 0)
                {
                    float3 s = mul((float3x3)_StarRot, d); half3 st = Stars(s, 24, 1.3, px) + Stars(s, 60, 0.6, px); float3 gp = normalize(float3(0.42, 0.52, 0.74)); float gd = dot(s, gp); float band = exp(-gd * gd * 16);
                    [branch] if (band > 0.02) { float3 e = normalize(cross(gp, float3(0, 1, 0))); float2 uv = float2(atan2(dot(s, cross(gp, e)), dot(s, e)) / 6.2832 * 3, gd * 0.55); half n = SAMPLE_TEXTURE2D_LOD(_VoySkyMap, sampler_LinearRepeat, uv, 1).r, m = SAMPLE_TEXTURE2D_LOD(_VoySkyMap, sampler_LinearRepeat, uv * 2.3 + 0.3, 1).g; half dust = smoothstep(0.35, 0.8, m) * exp(-gd * gd * 90); st += half3(0.62, 0.72, 1.0) * (band * (0.35 + n) * (1 - 0.8 * dust) * 0.05 * _Night.y); st += Stars(s, 150, 0.45 * band, px); }
                    c += st * (_Night.x * low);
                }
                // moon
                [branch] if (_MoonDir.w > 0.003)
                {
                    float m = dot(d, _MoonDir.xyz); const float R = 0.0125; float r = sqrt(max(0, 2 - 2 * m)); float aa = 1.2 / px; float disc = m > 0 ? smoothstep(R + aa, R - aa, r) : 0; float3 x = normalize(cross(float3(0, 1, 0.01), _MoonDir.xyz)), y = cross(_MoonDir.xyz, x); float2 q = float2(dot(d, x), dot(d, y)) / R;
                    half mare = SAMPLE_TEXTURE2D_LOD(_VoySkyMap, sampler_LinearRepeat, q * 0.045 + float2(0.21, 0.63), 2).g, fine = SAMPLE_TEXTURE2D_LOD(_VoySkyMap, sampler_LinearRepeat, q * 0.09 + 0.4, 1).a; half al = lerp(0.42, 1, smoothstep(0.25, 0.7, mare)) * lerp(0.85, 1.08, fine) * (1 - 0.25 * dot(q, q));
                    float halo = exp(-r * 26) * 0.05 + exp(-r * 6.5) * 0.02; c = lerp(c, _MoonCol.rgb * al * 1.6 + c * 0.5, disc * _MoonDir.w) + _MoonCol.rgb * (halo * _MoonDir.w);
                }
                // sun: small disc and tight glow, the wide glow is in the table
                [branch] if (_SunDisc.w > 0.001)
                {
                    float3 e = _SunTrue.xyz; float m = dot(d, e); float r = m > 0 ? sqrt(max(0, 2 - 2 * m)) : 9; const float R = lerp(0.0135, 0.0088, smoothstep(0.02, 0.3, e.y)); float aa = 1.2 / px; float disc = smoothstep(R + aa, R - aa, r) * smoothstep(-0.004, 0.003, up); float limb = sqrt(saturate(1 - r * r / (R * R) * 0.75));
                    c += _SunDisc.rgb * (disc * limb * lerp(2.4, 9, smoothstep(0.03, 0.25, e.y)) + (exp(-r * 95) * 0.7 + exp(-r * 20) * 0.10) * _SunDisc.w); c += half3(0.9, 0.42, 0.08) * (disc * limb * _SunDisc.w * smoothstep(0.16, 0.0, e.y));
                }
                c += VoyGlow(d); if (_Cirrus.w > 0.005) c += _VoySunCol.rgb * Bow(d) * (_Cirrus.w * 0.10 * smoothstep(0, 0.08, up));
                // thin high ice clouds
                [branch] if (_Cirrus.z > 0.01 && up > 0.01)
                {
                    float2 q = d.xz / (up + 0.13); half a = SAMPLE_TEXTURE2D(_VoySkyMap, sampler_LinearRepeat, q * 0.23 + _Cirrus.xy).b, b = SAMPLE_TEXTURE2D(_VoySkyMap, sampler_LinearRepeat, q.yx * 0.61 + _Cirrus.xy * 2.1).a, w = SAMPLE_TEXTURE2D(_VoySkyMap, sampler_LinearRepeat, q * 0.09 + _Cirrus.xy * 0.7).g;
                    half al = saturate(a * (0.55 + 0.6 * b) * smoothstep(0.25, 0.8, w) * 1.1) * _Cirrus.z * smoothstep(0.015, 0.22, up); float s = saturate(dot(d, _VoySun.xyz)); half3 l = _CirrusCol.rgb * (0.30 + 0.55 * pow(s, 6) + 1.1 * pow(s, 40)) + _VoyCloudAmb.rgb * 0.55; c = lerp(c, l, al * 0.75);
                }
                // main clouds, edges sharpened with fine noise so the map may be coarser than the screen
                half4 cl = VoyClouds(d, 0); c = c * (1 - cl.a) + cl.rgb;
                [branch] if (_VoySky.z > 0.01) { float tau = _VoyAir.w / _VoyAir2.x / max(up, 0.01) * _VoySky.z; c = lerp(VoySkyTable(d) + VoyGlow(d) * 2, c, exp(-min(tau, 30))); }
                return half4(max(c, 0), 1);
            }
            ENDHLSL
        }
    }
}
