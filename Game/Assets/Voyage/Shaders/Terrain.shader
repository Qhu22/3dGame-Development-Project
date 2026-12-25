Shader "Voyage/Terrain"
{
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry+20" }
        HLSLINCLUDE
        #pragma target 4.5
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        #include "SkyCommon.hlsl"
        #include "SurfaceCommon.hlsl"
        #include "TerrainCommon.hlsl"
        StructuredBuffer<float4> _Tiles; float4 _TileInfo;
        struct V { float4 cs:SV_POSITION; float3 ws:TEXCOORD0; };
        V Vert(float3 p:POSITION, uint id:SV_InstanceID)
        {
            V o; float4 t = _Tiles[id]; float2 q = t.xy + p.xz * t.z; float d = distance(q, _WorldSpaceCameraPos.xz), k = saturate((d / (t.w * _TileInfo.x) - 0.74) / 0.25); q -= frac(p.xz * 0.5) * 2 * t.z * k;
            float h = LandHeight(q), far = smoothstep(1500, 2600, d); if (far > 0 && h > 3) { float2 m = q + _VoyOrigin.xy; float f = LandForest(m, VoyageBiome(q).y); h += far * f * (5 + 5 * LHash((int2)(m / 31))); }
            o.ws = float3(q.x, h, q.y); o.cs = TransformWorldToHClip(o.ws); return o;
        }
        ENDHLSL
        Pass
        {
            Name "ForwardLit" Tags { "LightMode"="UniversalForward" } Cull Back
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            // Texture used as detail around a colour chosen here: ratio to its own mean colour, plus its normal.
            half3 Detail(float2 uv, int l, half strength, inout half3 nt, half w)
            {
                half3 a = SAMPLE_TEXTURE2D_ARRAY(_VoyAlbedo, sampler_VoyAlbedo, uv, l).rgb, mean = SAMPLE_TEXTURE2D_ARRAY_LOD(_VoyAlbedo, sampler_VoyAlbedo, float2(0.5, 0.5), l, 10).rgb;
                half3 n = UnpackNormal(SAMPLE_TEXTURE2D_ARRAY(_VoyNormal, sampler_VoyAlbedo, uv, l)); nt += half3(n.xy, 0) * w; return lerp(1, a / max(mean, 0.02), strength);
            }
            half4 Frag(V i) : SV_Target
            {
                float dist = distance(i.ws, _WorldSpaceCameraPos); float4 patch, k; float2 s = i.ws.xz, m = s + _VoyOrigin.xy, uv = s + _VoyTexOrigin.xy; float3 g = LandGrad(s, max(1.5, dist * 0.0025), patch, k); float h = g.x;
                float3 N = normalize(float3(-g.y, 1, -g.z)); float steep = length(g.yz); float4 b = LandBiome(s);
                float n0 = LNoise(m / 9.0), n1 = LNoise(m / 37.0), n2 = LNoise(m / 190.0), n3 = LNoise(m / 870.0), nn = n1 * 0.5 + n2 * 0.3 + n0 * 0.2; half3 alb, nt = half3(0, 0, 1); half rough = 0.93; float lat = m.y;
                float near = 1 - smoothstep(60, 260, dist), forest = LandForest(m, b.y) * smoothstep(2.4, 4, h) * (1 - smoothstep(0.75, 1.15, steep)) * (1 - patch.y);
                // --- living ground
                float dry = saturate(b.x * 1.25 + _VoySeason.x * 0.22 * b.x + (n2 - 0.5) * 0.5 * smoothstep(0.02, 0.3, b.x) - _VoySeason.w * 0.28 * b.x), irish = smoothstep(-13500, -16500, m.x) * smoothstep(-11000, -8500, lat), north = smoothstep(4500, 9500, lat), wint = _VoySeason.z * (1 - b.x);
                half3 green = lerp(half3(0.150, 0.190, 0.062), half3(0.085, 0.200, 0.048), irish); green = lerp(green, half3(0.165, 0.160, 0.085), north * (0.45 + 0.5 * n2)); green = lerp(green, half3(0.24, 0.23, 0.085), _VoySeason.x * 0.45 * n2 * (1 - irish)); green = lerp(green, half3(0.20, 0.165, 0.09), wint * 0.55 * (1 - irish)); green *= 0.78 + 0.5 * nn;
                half3 gold = lerp(half3(0.40, 0.305, 0.145), half3(0.33, 0.255, 0.155), n3); gold = lerp(gold, half3(0.23, 0.235, 0.09), saturate(_VoySeason.w * 0.75 + _VoySeason.z * 0.5)); gold *= 0.8 + 0.42 * nn; half3 grass = lerp(green, gold, dry); grass = lerp(grass, half3(0.105, 0.115, 0.055), smoothstep(0.55, 0.75, n1 * 0.6 + n0 * 0.4) * lerp(0.25, 0.62, dry)); // scrub
                // --- fields around villages and towns
                float farm = k.z * smoothstep(3.4, 5.5, h) * (1 - smoothstep(0.13, 0.27, steep)) * (1 - patch.y) * (1 - smoothstep(130, 190, h)) * saturate(1.25 - forest * 1.6);
                if (farm > 0.02)
                {
                    float2 q = m + (float2(LNoise(m / 210.0), LNoise(m / 210.0 + 17.0)) - 0.5) * 70; float a0 = floor(n3 * 5) * 0.63; float2 r = float2(q.x * cos(a0) - q.y * sin(a0), q.x * sin(a0) + q.y * cos(a0)) / float2(58, 37); r.x += LHash(int2(floor(r.y), 3)) * 0.7; float2 c = floor(r), f = r - c; float id = LHash((int2)c), id2 = LHash((int2)c + 77); float2 e2 = min(f, 1 - f) * float2(58, 37); float edge = 1 - smoothstep(0.8, 2.4, min(e2.x, e2.y));
                    half3 wheat = lerp(lerp(half3(0.16, 0.24, 0.05), half3(0.46, 0.35, 0.12), _VoySeason.x), half3(0.23, 0.17, 0.105), saturate(_VoySeason.y + _VoySeason.z)), plough = half3(0.20, 0.135, 0.085), fallow = lerp(green, gold, max(dry, 0.25)), vine = lerp(half3(0.27, 0.205, 0.135), half3(0.33, 0.255, 0.17), dry); bool vy = id > 0.56 && lat < -11500; half3 fc = id < 0.34 ? wheat : id < 0.52 ? plough * (0.9 + 0.3 * id2) : vy ? vine : id < 0.8 ? fallow : green * 1.15;
                    float ang = id2 * 3.1; float lin = dot(m, float2(cos(ang), sin(ang))); float wdt = fwidth(lin), rows = vy ? 2.6 : 1.1, st = smoothstep(vy ? 0.52 : 0.35, 0.72, abs(frac(lin / rows) - 0.5) * 2), fade = saturate(1.6 - wdt / rows * 2.4); st = lerp(vy ? 0.42 : 0.4, st, fade); fc = vy ? lerp(fc, half3(0.09, 0.155, 0.035) * lerp(1, 0.75, _VoySeason.z), st * 0.85) : fc * (0.86 + 0.28 * st); half3 hedge = lerp(half3(0.065, 0.095, 0.035), half3(0.34, 0.31, 0.25), smoothstep(0.2, 0.5, max(dry, irish))); fc = lerp(fc, hedge, edge * 0.85); grass = lerp(grass, fc, smoothstep(0.25, 0.5, farm + (n1 - 0.5) * 0.3)); forest *= 1 - farm;
                }
                // --- terraces on dry slopes near people
                float terr = k.z * smoothstep(0.18, 0.3, steep) * (1 - smoothstep(0.55, 0.8, steep)) * smoothstep(-11500, -14500, lat) * smoothstep(5, 9, h) * (1 - patch.y); if (terr > 0.02) { float y = frac(h / 2.6), wy = fwidth(h) / 2.6, wall = smoothstep(0.62, 0.72, y) * (1 - smoothstep(0.96, 1, y)); wall = lerp(wall, 0.3, saturate(wy * 1.5 - 0.2)); grass = lerp(grass, lerp(grass * half3(0.8, 0.95, 0.6), half3(0.36, 0.32, 0.25), wall), terr * 0.85); }
                half3 d1 = Detail(uv / 4.0, 17, 0.75, nt, near * 0.6 * (1 - dry)), d2 = Detail(uv / 3.0, 18, 0.8, nt, near * 0.6 * dry), d3 = Detail(float2(uv.y, -uv.x) / 24.0, 16, 0.6, nt, 0.7); alb = grass * lerp(d1, d2, dry) * d3;
                if (forest > 0.01)
                {
                    half3 floorC = lerp(half3(0.135, 0.105, 0.062), half3(0.10, 0.10, 0.055), n1) * Detail(uv / 3.0, 21, 0.8, nt, near * forest * 0.6); half3 leaf = lerp(half3(0.075, 0.115, 0.034), half3(0.030, 0.056, 0.026), b.z); leaf = lerp(leaf, half3(0.105, 0.115, 0.050), dry * 0.8); leaf = lerp(leaf, half3(0.27, 0.155, 0.045), _VoySeason.y * (1 - b.z) * (1 - dry) * (0.4 + 0.6 * n0)); leaf = lerp(leaf, half3(0.115, 0.095, 0.075), wint * (1 - b.z));
                    float far = smoothstep(900, 2300, dist); float2 cr = m / 8.5; float bl = LNoise(cr), bx = LNoise(cr + float2(0.35, 0)), bz = LNoise(cr + float2(0, 0.35)); leaf *= 0.45 + 1.0 * bl; nt.xy = lerp(nt.xy, float2(bl - bx, bl - bz) * 3.0 * saturate(1.6 - dist / 9000), far * forest); alb = lerp(alb, lerp(floorC, leaf, far), forest * lerp(0.85, 0.97, far));
                }
                // --- rock: colour by region
                float chalk = smoothstep(3200, 1500, distance(m, float2(-6200, -8600))) * step(3, h), granite = smoothstep(-3000, 3500, lat), lime = saturate(b.x * 1.4 + k.w - 0.5); half3 rockC = lerp(lerp(half3(0.30, 0.265, 0.215), half3(0.47, 0.42, 0.33), lime), half3(0.235, 0.235, 0.235), granite); rockC = lerp(rockC, half3(0.46, 0.28, 0.165), smoothstep(-13500, -15500, m.x) * smoothstep(-22000, -27000, lat) * 0.75); rockC = lerp(rockC, half3(0.74, 0.73, 0.68), chalk);
                float coastRock = smoothstep(0.16, 0.36, k.y) * k.x, rock = smoothstep(0.62, 0.98, steep + (nn - 0.5) * 0.45); rock = max(rock, smoothstep(0.30, 0.55, steep + (n1 - 0.5) * 0.3) * coastRock * (1 - smoothstep(6, 20, h))); rock = max(rock, coastRock * (1 - smoothstep(1.2, 3.2, h + (n1 - 0.5) * 2.5)) * smoothstep(0.35, 0.6, n2 + steep)); rock *= 1 - saturate(patch.z * 2);
                if (rock > 0.01)
                {
                    float3 w = pow(abs(N), 4); w /= w.x + w.y + w.z; half3 rn = half3(0, 0, 1); float2 ux = float2(uv.y, i.ws.y), uz = float2(uv.x, i.ws.y); half3 t = 0; t += w.y > 0.05 ? Detail(uv / 6.0, 19, 0.9, rn, w.y) * w.y : w.y; t += w.x > 0.05 ? Detail(ux / 6.0, 19, 0.9, rn, w.x) * Detail(ux / 24.0, 19, 0.7, rn, w.x) * w.x : w.x; t += w.z > 0.05 ? Detail(uz / 6.0, 19, 0.9, rn, w.z) * Detail(uz / 24.0, 19, 0.7, rn, w.z) * w.z : w.z;
                    float strata = LNoise(float2(i.ws.y * 0.55 + n1 * 3, n2 * 4)); rockC *= (0.72 + 0.5 * strata) * (0.8 + 0.4 * n0); alb = lerp(alb, rockC * t, rock); nt = lerp(nt, rn, rock); rough = lerp(rough, 0.86, rock);
                }
                // --- beach, wet edge and sea bed
                float beach = (1 - smoothstep(1.7, 3.3, h + (n1 - 0.5) * 1.6 + steep * 3)) * (1 - patch.z) * (1 - rock);
                if (beach > 0.01) { half3 sand = lerp(half3(0.52, 0.43, 0.295), half3(0.36, 0.33, 0.29), saturate(granite * 0.9 + coastRock * 0.6)); half3 sd = Detail(uv / 3.0, 15, 0.8, nt, near * 0.8); float peb = smoothstep(0.52, 0.7, n1 * 0.55 + n0 * 0.45) * saturate(coastRock + 0.35) * step(-6, h); sand *= lerp(1, Detail(uv / 2.0, 6, 0.9, nt, near * peb) * 0.72, peb); alb = lerp(alb, sand * sd * (0.9 + 0.2 * n2), beach); }
                if (h < 0) { float weed = smoothstep(0.5, 0.72, n1 * 0.6 + n2 * 0.4) * smoothstep(-1, -3, h); alb = lerp(alb, half3(0.055, 0.075, 0.035), weed * 0.8); }
                if (patch.y > 0.001) { half3 e = half3(0.255, 0.195, 0.135) * Detail(uv / 3.0, 16, 0.8, nt, near * patch.w) * (0.8 + 0.4 * n0); alb = lerp(alb, e, saturate(patch.w * 1.4 - 0.2 + (n0 - 0.5) * 0.4 * step(0.02, patch.w))); half3 c = half3(0.30, 0.275, 0.24) * Detail(uv / 2.4, 6, 1, nt, patch.z) * (0.82 + 0.3 * n1); alb = lerp(alb, c, smoothstep(0.35, 0.6, patch.z)); }
                float snow = LandSnow(m, h, steep, b, nn) * (1 - 0.6 * patch.z); alb = lerp(alb, half3(0.80, 0.83, 0.88) * (0.9 + 0.1 * n0) * lerp(1, 0.55, forest * smoothstep(900, 2300, dist)), snow); nt.xy *= 1 - 0.6 * snow; rough = lerp(rough, 0.75, snow);
                float wet = saturate(max(1 - smoothstep(0.35, 1.15, h + (n0 - 0.5) * 0.4), _VoySky.y * 0.7)); alb *= lerp(1, 0.52, wet); rough = lerp(rough, h > -0.1 ? 0.28 : 0.6, wet);
                half3 tn = normalize(half3(nt.xy, 1)); float3 T = normalize(float3(1, g.y, 0)), B = normalize(float3(0, g.z, 1)); N = normalize(T * tn.x * 0.9 + B * tn.y * 0.9 + N * tn.z);
                InputData d = (InputData)0; d.positionWS = i.ws; d.positionCS = i.cs; d.normalWS = N; d.viewDirectionWS = GetWorldSpaceNormalizeViewDir(i.ws); d.shadowCoord = TransformWorldToShadowCoord(i.ws); d.bakedGI = SampleSH(N); d.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.cs); d.shadowMask = 1;
                SurfaceData o = (SurfaceData)0; o.albedo = saturate(alb); o.smoothness = 1 - rough; o.occlusion = 1; o.alpha = 1; half4 c = UniversalFragmentPBR(d, o); c.rgb = VoyAir(c.rgb, i.ws); return half4(c.rgb, 1);
            }
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly" Tags { "LightMode"="DepthOnly" } ZWrite On ColorMask R
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment FD
            half4 FD(V i) : SV_Target { return i.cs.z; }
            ENDHLSL
        }
        Pass
        {
            Name "DepthNormals" Tags { "LightMode"="DepthNormals" } ZWrite On
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment FN
            half4 FN(V i) : SV_Target { float4 p, k; float3 g = LandGrad(i.ws.xz, 2, p, k); return half4(normalize(float3(-g.y, 1, -g.z)), 0); }
            ENDHLSL
        }
    }
}
