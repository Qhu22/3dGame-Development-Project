#ifndef VOYAGE_TERRAIN_COMMON
#define VOYAGE_TERRAIN_COMMON
// Ground shape and ground kinds. CPU twin of the shape: World/Land/LandShape.cs. Include after URP Core.hlsl.
#include "VoyageMap.hlsl"
TEXTURE2D(_VoyLandMask); SAMPLER(sampler_VoyLandMask);
float4 _VoySeason;    // summer drought, autumn, winter, spring (0..1)
float4 _VoyTexOrigin; // scene origin modulo 1152 m, for texture coordinates

float LHash(int2 p) { uint h = (uint)p.x * 374761393u + (uint)p.y * 668265263u; h = (h ^ (h >> 13)) * 1274126177u; h ^= h >> 16; return (h & 0xffffffu) / 16777216.0; }
float LNoise(float2 p) { float2 f = floor(p); int2 i = (int2)f; f = p - f; f = f * f * (3 - 2 * f); return lerp(lerp(LHash(i), LHash(i + int2(1, 0)), f.x), lerp(LHash(i + int2(0, 1)), LHash(i + 1), f.x), f.y); }
float4 LandMask(float2 m) { return SAMPLE_TEXTURE2D_LOD(_VoyLandMask, sampler_VoyLandMask, (m + VOY_HALF) / (2 * VOY_HALF), 0); }
float LandRelief(float2 m, float h, float4 k)
{
    if (k.x <= 0.003 || h <= 1.2) return 0;
    float a = 1 - abs(2 * LNoise(m / 71.0) - 1), b = 1 - abs(2 * LNoise(m / 27.0 + 7.3) - 1), r = k.y;
    float d = smoothstep(3, 16, h) * r * (a * a * 10 + b * b * 3.6);
    d += smoothstep(0.40, 0.62, LNoise(m / 390.0 + 31.7)) * smoothstep(0.14, 0.42, r) * smoothstep(1.4, 3.6, h) * (3 + 15 * r);
    d += (1 - smoothstep(0.05, 0.16, r)) * smoothstep(1.4, 3, h) * (1 - smoothstep(6, 11, h)) * b * 1.8;
    return d * k.x;
}
float LandHeight(float2 scene) { float h = VoyageHeight(scene); if (h <= 1.2) return h; float2 m = scene + _VoyOrigin.xy; return h + LandRelief(m, h, LandMask(m)); }
// base height and its slope in one read
float3 LandBaseGrad(float2 m)
{
    float2 g = (m + VOY_HALF) / VOY_CELL - 0.5, c = floor(g), f = g - c; float4 wx = VoyW(f.x), wz = VoyW(f.y); float2 i = 1 - f;
    float4 dx = float4(-i.x * i.x, 3 * f.x * f.x - 4 * f.x, -3 * f.x * f.x + 2 * f.x + 1, f.x * f.x) * 0.5, dz = float4(-i.y * i.y, 3 * f.y * f.y - 4 * f.y, -3 * f.y * f.y + 2 * f.y + 1, f.y * f.y) * 0.5; float3 s = 0;
    [unroll] for (int j = 0; j < 4; j++) { float2 r = 0; [unroll] for (int k = 0; k < 4; k++) { float h = LOAD_TEXTURE2D_LOD(_VoyHeight, uint2(clamp(c + float2(k - 1, j - 1), 0, VOY_N - 1)), 0).r; r += float2(wx[k], dx[k]) * h; } s += float3(wz[j] * r.x, wz[j] * r.y, dz[j] * r.x); }
    return float3(VOY_HMIN + s.x * (VOY_HMAX - VOY_HMIN), s.yz * (VOY_HMAX - VOY_HMIN) / VOY_CELL);
}
// height (x), slope (yz); patch = height, blend, paving, earth; mask = LandMask
float3 LandGrad(float2 scene, float e, out float4 patch, out float4 mask)
{
    float2 m = scene + _VoyOrigin.xy; float3 b = LandBaseGrad(m); patch = VoyagePatch(m); mask = LandMask(m);
    if (patch.y > 0.001) { float q = 1.6; float4 px = VoyagePatch(m + float2(q, 0)), pz = VoyagePatch(m + float2(0, q)); float h = lerp(b.x, patch.x, patch.y); b = float3(h, lerp(b.x + b.y * q, px.x, px.y) - h, lerp(b.x + b.z * q, pz.x, pz.y) - h) / float3(1, q, q); }
    if (b.x > 1.0 && mask.x > 0.003) { float r = LandRelief(m, b.x, mask); b += float3(r, (LandRelief(m + float2(e, 0), b.x + b.y * e, mask) - r) / e, (LandRelief(m + float2(0, e), b.x + b.z * e, mask) - r) / e); }
    return b;
}
float LandForest(float2 m, float forest) { float n = LNoise(m / 170.0 + 3.1) * 0.62 + LNoise(m / 58.0 + 9.7) * 0.38; return smoothstep(-0.07, 0.07, forest * 0.86 - n); }
// Biome with softened cell edges, plus regions the coarse map does not know. x dryness, y forest, z conifer, w snow
float4 LandBiome(float2 scene)
{
    float2 m = scene + _VoyOrigin.xy; float2 w = float2(LNoise(m / 130.0), LNoise(m / 130.0 + 40.2)) - 0.5; float4 b = VoyageBiome(scene + w * 90);
    float2 c = (m - float2(-12200, -25200)) / float2(3900, 3000); b.x = max(b.x, 0.78 * smoothstep(1.15, 0.6, length(c))); b.y *= lerp(1, 0.45, smoothstep(1.1, 0.7, length(c))); return b;
}
float LandSnow(float2 m, float h, float steep, float4 b, float n)
{
    float north = smoothstep(-9500, 500, m.y) * smoothstep(-9000, -2500, m.x + max(0, m.y) * 0.9), cold = saturate(_VoySeason.z * (north * 1.25 + smoothstep(70, 150, h) * 0.9));
    return saturate((cold + b.w * (1.55 - _VoySeason.x * 0.7) + smoothstep(190, 270, h) * (1 - _VoySeason.x * 0.4) - 0.45 - steep * 0.55 + (n - 0.5) * 0.5) * 3.2) * smoothstep(0.7, 1.6, h);
}
// how much of the ground here is living grass, for tufts and flowers
float LandGrass(float2 m, float h, float steep, float4 patch, float4 b)
{
    return smoothstep(2.2, 3.6, h) * (1 - smoothstep(0.5, 0.75, steep)) * saturate(1 - 4 * max(patch.z, patch.w)) * (1 - 0.75 * b.x);
}
#endif
