Shader "Voyage/Ocean"
{
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "IgnoreProjector"="True" }
        Pass
        {
            Name "Ocean" Tags { "LightMode"="UniversalForward" } ZWrite On ZTest LEqual Cull Off Blend Off
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareOpaqueTexture.hlsl"
            #include "SkyCommon.hlsl"
            #include "VoyageMap.hlsl"
            #include "VoyageWaves.hlsl"
            TEXTURE2D(_OceanTex); SAMPLER(sampler_OceanTex); TEXTURE2D(_OceanRipA); SAMPLER(sampler_OceanRipA); TEXTURE2D(_OceanRipB); SAMPLER(sampler_OceanRipB); TEXTURE2D(_OceanMap); SAMPLER(sampler_OceanMap);
            float4 _OceanMapInfo;  // scene xz of the foam map corner, 1/size, metres per texel
            float4 _OceanOrg;      // wave-field position of the scene origin, repeating every 4096 m; zw = drift of the gusts
            float4 _OceanGrid;     // finest cell, range of level 0, quality 0..2, sea time
            float4 _OceanRip;      // slope of tile A and tile B, slope variance too small for both, share of gust patches
            float4 _OceanCap;      // fold below which crests break, softness, cover of white caps, storm streaks
            float4 _OceanAbs, _OceanSca; // absorption per metre; colour of light coming back out of deep water. w = clearness, surf

            // tile sizes in metres; all repeat after 4096 m so nothing jumps when _OceanOrg wraps
#define LA (4096.0/217.0)
#define LB (4096.0/1303.0)
#define LA2 (819.2/27.0)
#define LF2 (819.2/23.0)
#define LF3 (4096.0/1360.0)
#define LG1 (4096.0/9.0)
#define LG2 (4096.0/3.0)
            struct A { float3 p : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float4 r : TEXCOORD1; /* rest xz, bed height, shelter */ float h : TEXCOORD2; };
            V Vert(A i)
            {
                V o; UNITY_SETUP_INSTANCE_ID(i); float4x4 M = UNITY_MATRIX_M; float cell = M._m00, level = cell / _OceanGrid.x, range = _OceanGrid.y * level; float2 org = float2(M._m03, M._m23), g = i.p.xz, xz = org + g * cell;
                float d = distance(float3(xz.x, 0, xz.y), _WorldSpaceCameraPos), k = saturate((d / range - 0.76) / 0.2); g -= frac(g * 0.5) * 2 * k; xz = org + g * cell; d = distance(float3(xz.x, 0, xz.y), _WorldSpaceCameraPos);
                float3 disp, n; float f; float damp = VoyageWaveDamp(xz); VoyageWaves(xz, damp, _OceanGrid.x * max(1, 2 * d / _OceanGrid.y), disp, n, f);
                o.r = float4(xz, VoyageHeight(xz), damp); o.h = disp.y; o.ws = float3(xz.x, 0, xz.y) + disp; o.cs = TransformWorldToHClip(o.ws); return o;
            }
            // the same waves again per pixel, each one faded by its own size on screen; what is lost comes back as roughness
            void PixelWaves(float2 xz, float damp, float2 dx, float2 dy, out float2 sl, out float fold, out float lost)
            {
                sl = 0; lost = 0; float3 j = float3(1, 1, 0); int n = (int)_VoyWaveInfo.x;
                [loop] for (int i = 0; i < n; i++)
                {
                    float4 a = _VoyWaveA[i], b = _VoyWaveB[i]; float keep = saturate(2 - (abs(dot(a.xy, dx)) + abs(dot(a.xy, dy))) * 0.6366), st = a.z * b.z; lost += st * st * 0.5 * (1 - keep * keep); if (keep <= 0) continue;
                    float s, c; sincos(dot(a.xy, xz) + a.w, s, c); float2 d = a.xy / b.z; sl -= a.xy * (a.z * keep * s); float g = b.x * st * keep * c * damp; j -= g * float3(d.x * d.x, d.y * d.y, d.x * d.y);
                }
                sl *= damp; lost *= damp * damp; fold = j.x * j.y - j.z * j.z;
            }
            float2 Rings(float2 p, float t)
            {
                float2 c = floor(p), f = p - c - 0.5, r = 0; float3 h = frac(sin(float3(dot(c, float2(127.1, 311.7)), dot(c, float2(269.5, 183.3)), dot(c, float2(419.2, 371.9)))) * 43758.5453); float a = frac(t + h.z); f -= (h.xy - 0.5) * 0.5;
                float d = length(f), w = (d - a * 0.42) * 34; return f / max(d, 1e-3) * (sin(w) * exp(-w * w * 0.09) * (1 - a) * (1 - a));
            }
            float2 ScreenUv(float4 c) { return float2(c.x, c.y * _ProjectionParams.x) / c.w * 0.5 + 0.5; }
            half4 Mirror(float3 ws, float3 R, float2 pix)
            {
                float jit = InterleavedGradientNoise(pix, 0), t = 0, st = 0.35; float4 c0 = mul(UNITY_MATRIX_VP, float4(ws, 1)), cr = mul(UNITY_MATRIX_VP, float4(R, 0)); float prev = 0;
                [loop] for (int i = 0; i < 18; i++)
                {
                    prev = t; t += st * (i == 0 ? jit + 0.2 : 1); st *= 1.36; float4 c = c0 + cr * t; float2 uv = ScreenUv(c); if (c.w < 0.1 || any(abs(uv - 0.5) > 0.5)) break;
                    float z = LinearEyeDepth(SampleSceneDepth(uv), _ZBufferParams); float dz = c.w - z;
                    if (dz > 0 && dz < max(st * 1.4, 1.0))
                    {
                        float lo = prev, hi = t; [unroll] for (int k = 0; k < 4; k++) { float m = (lo + hi) * 0.5; c = c0 + cr * m; uv = ScreenUv(c); if (c.w > LinearEyeDepth(SampleSceneDepth(uv), _ZBufferParams)) hi = m; else lo = m; }
                        if (ComputeWorldSpacePosition(uv, SampleSceneDepth(uv), UNITY_MATRIX_I_VP).y < ws.y - 0.25) continue; // the sea bed seen through the water is no mirror image
                        float2 e = smoothstep(0, 0.08, 0.5 - abs(uv - 0.5)); return half4(min(SAMPLE_TEXTURE2D_X_LOD(_CameraOpaqueTexture, sampler_CameraOpaqueTexture, uv, 0).rgb, 8), e.x * e.y);
                    }
                }
                return 0;
            }
            half3 Lamps(InputData inputData, float3 N, float3 V, float a2)
            {
                half3 sum = 0;
                #if defined(_ADDITIONAL_LIGHTS)
                uint lightCount = GetAdditionalLightsCount();
                LIGHT_LOOP_BEGIN(lightCount)
                    Light L = GetAdditionalLight(lightIndex, inputData.positionWS); float3 H = normalize(L.direction + V); float nh = saturate(dot(N, H)), q = nh * nh * (a2 - 1) + 1; sum += L.color * (min(a2 / (q * q), 60) * 0.02 + 0.03) * L.distanceAttenuation * saturate(L.direction.y + 0.2);
                LIGHT_LOOP_END
                #endif
                return sum;
            }
            half4 Frag(V i) : SV_Target
            {
                float3 toCam = _WorldSpaceCameraPos - i.ws; float dist = length(toCam); float3 V = toCam / dist; float2 xz = i.r.xy, dx = ddx(xz), dy = ddy(xz); float depth = max(0, -i.r.z), t = _OceanGrid.w; float2 wp = xz + _OceanOrg.xy;
                // ---- shape
                float2 sl; float fold, lost; PixelWaves(xz, i.r.w, dx, dy, sl, fold, lost);
                float gust = SAMPLE_TEXTURE2D_GRAD(_OceanTex, sampler_OceanTex, (wp - _OceanOrg.zw) / LG1, dx / LG1, dy / LG1).a * 0.6 + SAMPLE_TEXTURE2D_GRAD(_OceanTex, sampler_OceanTex, (wp.yx - _OceanOrg.wz * 1.3) / LG2, dx / LG2, dy / LG2).a * 0.4;
                float foot = sqrt(max(dot(dx, dx), dot(dy, dy))), seeA = smoothstep(1.4, 0.22, foot), seeB = smoothstep(0.35, 0.05, foot); // small tiles stop being drawn before their repeats could show
                float shelter = lerp(0.55, 1, i.r.w), rg = lerp(1, 0.35 + 1.3 * gust, _OceanRip.w) * shelter, kA = _OceanRip.x * rg, kB = _OceanRip.y * rg;
                float4 a1 = SAMPLE_TEXTURE2D_GRAD(_OceanRipA, sampler_OceanRipA, wp / LA, dx / LA, dy / LA), b1 = SAMPLE_TEXTURE2D_GRAD(_OceanRipB, sampler_OceanRipB, wp / LB, dx / LB, dy / LB);
                const float2x2 T = float2x2(0.6, -0.8, 0.8, 0.6); float2 rp = mul(T, wp), rx = mul(T, dx), ry = mul(T, dy); float4 a2 = SAMPLE_TEXTURE2D_GRAD(_OceanRipA, sampler_OceanRipA, rp / LA2, rx / LA2, ry / LA2);
                float2 det = (a1.xy * 0.8 + mul(a2.xy, T) * 0.6) * (kA * seeA) + b1.xy * (kB * seeB); float var = (max(0, a1.z - dot(a1.xy, a1.xy) * seeA * seeA) * 0.64 + max(0, a2.z - dot(a2.xy, a2.xy) * seeA * seeA) * 0.36) * kA * kA + max(0, b1.z - dot(b1.xy, b1.xy) * seeB * seeB) * kB * kB + _OceanRip.z * rg * rg + lost;
                float2 mu = (xz - _OceanMapInfo.xy) * _OceanMapInfo.z; float2 me = smoothstep(0.5, 0.44, abs(mu - 0.5)); float inMap = me.x * me.y; float4 map = 0;
                if (inMap > 0) { map = SAMPLE_TEXTURE2D_LOD(_OceanMap, sampler_OceanMap, mu, 0); float e = _OceanMapInfo.z * _OceanMapInfo.w; float hx = SAMPLE_TEXTURE2D_LOD(_OceanMap, sampler_OceanMap, mu + float2(e, 0), 0).b - SAMPLE_TEXTURE2D_LOD(_OceanMap, sampler_OceanMap, mu - float2(e, 0), 0).b, hz = SAMPLE_TEXTURE2D_LOD(_OceanMap, sampler_OceanMap, mu + float2(0, e), 0).b - SAMPLE_TEXTURE2D_LOD(_OceanMap, sampler_OceanMap, mu - float2(0, e), 0).b; sl += float2(hx, hz) / (2 * _OceanMapInfo.w) * inMap; }
                float rain = _VoySky.y; if (rain > 0.02 && dist < 70) { float2 rr = Rings(wp * 1.7, t * 1.3) + Rings(wp.yx * 2.3 + 0.37, t * 1.7 + 0.5) + Rings(wp * 1.1 + 4.7, t * 1.1); det += rr * 0.55 * rain * smoothstep(70, 15, dist); }
                var += rain * 0.012; float2 s = sl + det; float3 N = normalize(float3(-s.x, 1, -s.y)); float nv = dot(N, V); if (nv < 0.03) { N = normalize(N + V * (0.03 - nv)); nv = 0.03; }
                float3 Ng = normalize(float3(-sl.x, 1, -sl.y)), nx = ddx(N), ny = ddy(N); var += min(0.06, 0.18 * (dot(nx, nx) + dot(ny, ny))); float a2r = clamp(var, 0.0016, 0.36), rough = sqrt(a2r);
                // ---- what lies below
                float2 uv = i.cs.xy / _ScaledScreenParams.xy; float raw = SampleSceneDepth(uv), eye = i.cs.w; float3 bed = ComputeWorldSpacePosition(uv, raw, UNITY_MATRIX_I_VP); float below = i.ws.y - bed.y, path = max(0, dot(i.ws - bed, V)), path0 = path;
                float2 off = mul((float3x3)UNITY_MATRIX_V, float3(s.x, 0, s.y)).xy * float2(1, _ProjectionParams.x) * (-0.22 * saturate(path * 0.5) / max(1, dist * 0.16)); float2 uv2 = saturate(uv + off); float raw2 = SampleSceneDepth(uv2);
                if (LinearEyeDepth(raw2, _ZBufferParams) > eye + 0.05) { bed = ComputeWorldSpacePosition(uv2, raw2, UNITY_MATRIX_I_VP); path = max(0, dot(i.ws - bed, V)); below = i.ws.y - bed.y; } else uv2 = uv;
                Light sun = GetMainLight(TransformWorldToShadowCoord(i.ws)); float sh = dist < 330 ? sun.shadowAttenuation : 1; float3 L = _VoySun.xyz; half3 sc = _VoySunCol.rgb; float up = saturate(L.y); half3 amb = _VoyHorizon.rgb * 0.45 + _VoyZenith.rgb * 0.75 + half3(0.0012, 0.002, 0.0032); half3 light = sc * (up * 0.85 + 0.15) * lerp(0.35, 1, sh) + amb;
                half3 ground = SampleSceneColor(uv2); float bedDepth = depth + i.h; half3 sand = half3(0.42, 0.36, 0.25) * light * 0.8; float missing = saturate((below - bedDepth) * 0.25 - 0.5); ground = lerp(ground, sand, missing); float slant = lerp(path, bedDepth / max(V.y * 0.7 + 0.3, 0.3), missing); below = lerp(below, bedDepth, missing);
                if (below < 9 && dist < 260 && _OceanGrid.z > 0.5) { float2 cp = bed.xz + _OceanOrg.xy + L.xz * below; float cw = min(SAMPLE_TEXTURE2D(_OceanTex, sampler_OceanTex, cp / 8 + det * 0.06 + t * float2(0.017, 0.011)).b, SAMPLE_TEXTURE2D(_OceanTex, sampler_OceanTex, cp.yx / 10.24 + det * 0.05 - t * float2(0.013, 0.019)).b); ground *= 1 + (cw * 7 - 0.35) * smoothstep(9.0, 1.0, below) * smoothstep(0, 0.5, below) * saturate(sc.r) * up * sh * smoothstep(260, 120, dist) * _OceanAbs.w; }
                half3 tr = exp(-_OceanAbs.rgb * (slant + below * 0.6)); float shallow = exp(-depth * 0.16); half3 sca = _OceanSca.rgb * (1 + shallow * half3(1.4, 1.5, 0.75) * _OceanAbs.w);
                // light through the crests, strongest when looking towards a low sun
                float crest = saturate(i.h / max(_VoyWaveInfo.y, 0.4) * 1.3 + 0.32), back = pow(saturate(dot(-V, normalize(L + float3(0, -0.25, 0)))), 3), thin = saturate(1 - N.y) * 1.6 + 0.12;
                half3 glow = (sca * half3(1.0, 1.9, 1.25) + half3(0, 0.006, 0.003)) * sc * sh * crest * (back * 4.2 * thin + 0.55 * saturate(1 - nv) * thin); float open = lerp(0.62, 1.12, saturate(i.h / max(_VoyWaveInfo.y, 0.6) * 0.85 + 0.5)); half3 body = sca * light * open * (0.72 + 0.4 * saturate(dot(Ng, L)) + 0.5 * saturate(dot(Ng.xz, V.xz))) + glow;
                half3 col = lerp(body, ground, tr);
                // ---- mirror
                float F = 0.02 + 0.98 * pow(1 - nv, 5 * exp(-2.69 * rough)) / (1 + 22.7 * pow(rough, 1.5)); float3 R = reflect(-V, N); R.y += rough * 0.55 * (1 - nv); float down = saturate(-R.y * 3); R.y = abs(R.y) + 0.01; R = normalize(R); half3 refl = lerp(VoySkyColor(R) * min(1, lerp(1, open, 0.8)), body * 1.5, down * 0.7);
                if (_OceanGrid.z > 1.5 && dist < 900 && down < 0.5) { float3 Rs = reflect(-V, normalize(float3(-s.x * 0.55, 1, -s.y * 0.55))); if (Rs.y > 0.005) { half4 m = Mirror(i.ws, Rs, i.cs.xy); refl = lerp(refl, m.rgb, m.a * smoothstep(900, 500, dist) * saturate(1.25 - rough * 1.6)); } }
                float3 H = normalize(L + V); float nh = saturate(dot(N, H)), lh = saturate(dot(L, H)), q = nh * nh * (a2r - 1) + 1, nl = saturate(dot(N, L) + 0.02); float D = a2r / (q * q), vis = 0.5 / (nl * sqrt(nv * nv * (1 - a2r) + a2r) + nv * sqrt(nl * nl * (1 - a2r) + a2r) + 1e-4); half3 spec = sc * min(D * vis * nl, 90) * (0.02 + 0.98 * pow(1 - lh, 5)) * sh * saturate(L.y * 12);
                col = lerp(col, refl, F) + spec;
                if (_VoySun.w < 0.6 && dist < 260) { InputData id = (InputData)0; id.positionWS = i.ws; id.normalizedScreenSpaceUV = uv; id.normalWS = N; col += Lamps(id, N, V, max(a2r, 0.004)) * (1 - _VoySun.w); }
                // ---- foam
                float now = smoothstep(_OceanCap.x + _OceanCap.y, _OceanCap.x - _OceanCap.y, fold), farFoam = _OceanCap.z * smoothstep(80, 900, dist) * smoothstep(0.35, 0.9, gust) * i.r.w * 0.55; float old = map.g * inMap, cap = max(now * 0.9, old * sqrt(old) * 0.62) * i.r.w;
                float2 fp = wp + s * 0.35; float lace = SAMPLE_TEXTURE2D_GRAD(_OceanTex, sampler_OceanTex, fp / 8, dx / 8, dy / 8).r, lace2 = SAMPLE_TEXTURE2D_GRAD(_OceanTex, sampler_OceanTex, rp / LF2 + 0.31, rx / LF2, ry / LF2).r, fine = SAMPLE_TEXTURE2D_GRAD(_OceanTex, sampler_OceanTex, fp / LF3, dx / LF3, dy / LF3).g; float pat = saturate(lace * 0.62 + lace2 * 0.38);
                float contact = smoothstep(1.3, 0.0, path0) * (0.35 + 0.35 * i.r.w) * step(0.4, depth) * smoothstep(400, 150, dist);
                float surf = 0;
                if (depth < 7 && dist < 2600)
                {
                    float ph = sqrt(depth) * 2.1 + lace2 * 0.22 + gust * 5 + t / 6.5, b = frac(ph), bk = frac(ph * 0.5) > 0.5 ? 1 : 0.72, amp = _OceanSca.w * lerp(0.75, 1.1, gust);
                    float roller = (smoothstep(0.0, 0.12, b) * exp(-b * 3.2)) * smoothstep(3.2 * amp + 0.6, 0.7, depth) * smoothstep(0.02, 0.2, depth) * bk; float wash = smoothstep(0.55 + 0.35 * sin(t * 0.95 + gust * 9), 0.0, depth) * 0.75; surf = max(roller * 1.35 * amp, max(wash, 0.30 * smoothstep(2.6, 0.1, depth)) * saturate(amp + 0.25)); surf *= smoothstep(2600, 1500, dist);
                }
                float cover = saturate(max(max(map.r * inMap, cap), max(surf, contact))); float flat = saturate(dist / 700); float sharp = smoothstep(1 - cover, 1 - cover + 0.42, pat) * (0.72 + 0.28 * fine) * smoothstep(0, 0.08, cover); float foam = saturate(lerp(sharp, cover * cover * 0.9, flat * 0.7) + farFoam * smoothstep(0.62, 0.95, lace2));
                float veil = cover * cover * 0.35; half3 bubble = (_OceanSca.rgb * 2.2 + half3(0.015, 0.05, 0.05)) * light; col = lerp(col, bubble, veil * (1 - foam) * (1 - F));
                half3 fl = (sc * (0.25 + 0.75 * saturate(dot(normalize(float3(-s.x, 1.3, -s.y)), L))) * lerp(0.3, 1, sh) + amb) * (0.74 + 0.16 * fine); col = lerp(col, fl * half3(0.86, 0.89, 0.90), foam);
                // ---- edge and air
                float wet = smoothstep(0.0, 0.10 + 0.10 * V.y, below * 0.6 + path0 * 0.4); col = lerp(SampleSceneColor(uv), col, max(wet, foam * 0.6)); return half4(VoyAir(col, i.ws), 1);
            }
            ENDHLSL
        }
    }
}
