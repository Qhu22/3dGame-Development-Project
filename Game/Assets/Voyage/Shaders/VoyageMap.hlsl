#ifndef VOYAGE_MAP_INCLUDED
#define VOYAGE_MAP_INCLUDED
// GPU twin of Core/MapData.cs. Include after a URP Core.hlsl. Positions are scene xz in metres.
TEXTURE2D(_VoyHeight); TEXTURE2D(_VoyCoast); TEXTURE2D(_VoyBiome); TEXTURE2D(_VoyPatch);
SAMPLER(sampler_VoyCoast); SAMPLER(sampler_VoyBiome); SAMPLER(sampler_VoyPatch);
float4 _VoyOrigin;     // map xz of the scene origin
float4 _VoyPatchInfo;  // map xz of the patch centre, half size, 1 = active
#define VOY_N 4096.0
#define VOY_CELL 21.4375
#define VOY_HALF 43904.0
#define VOY_HMIN -70.0
#define VOY_HMAX 360.0

float4 VoyW(float t) { float t2 = t * t, t3 = t2 * t, i = 1 - t; return float4(i * i * i, 3 * t3 - 6 * t2 + 4, -3 * t3 + 3 * t2 + 3 * t + 1, t3) / 6.0; }
float VoyageBase(float2 m)
{
    float2 g = (m + VOY_HALF) / VOY_CELL - 0.5, c = floor(g), f = g - c; float4 wx = VoyW(f.x), wz = VoyW(f.y); float s = 0;
    [unroll] for (int j = 0; j < 4; j++) { float r = 0; [unroll] for (int i = 0; i < 4; i++) r += wx[i] * LOAD_TEXTURE2D_LOD(_VoyHeight, uint2(clamp(c + float2(i - 1, j - 1), 0, VOY_N - 1)), 0).r; s += wz[j] * r; }
    return VOY_HMIN + s * (VOY_HMAX - VOY_HMIN);
}
// height, blend, paving, earth
float4 VoyagePatch(float2 m)
{
    float2 d = (m - _VoyPatchInfo.xy) / (2 * _VoyPatchInfo.z) + 0.5; float inside = _VoyPatchInfo.w * step(0.002, d.x) * step(0.002, d.y) * step(d.x, 0.998) * step(d.y, 0.998);
    return inside > 0 ? SAMPLE_TEXTURE2D_LOD(_VoyPatch, sampler_VoyPatch, d, 0) : 0;
}
float VoyageHeight(float2 sceneXZ) { float2 m = sceneXZ + _VoyOrigin.xy; float4 p = VoyagePatch(m); return p.y >= 0.999 ? p.x : lerp(VoyageBase(m), p.x, p.y); }
float VoyageCoast(float2 sceneXZ) { return (SAMPLE_TEXTURE2D_LOD(_VoyCoast, sampler_VoyCoast, (sceneXZ + _VoyOrigin.xy + VOY_HALF) / (2 * VOY_HALF), 0).r * 255.0 - 127.0) * 8.0; }
float4 VoyageBiome(float2 sceneXZ) { return SAMPLE_TEXTURE2D_LOD(_VoyBiome, sampler_VoyBiome, (sceneXZ + _VoyOrigin.xy + VOY_HALF) / (2 * VOY_HALF), 0); }
float VoyageWaveDamp(float2 sceneXZ)
{
    float d = lerp(0.10, 1.0, smoothstep(15, 420, -VoyageCoast(sceneXZ)));
    float r = length(sceneXZ + _VoyOrigin.xy - _VoyPatchInfo.xy); return d * lerp(1.0, lerp(0.45, 1.0, smoothstep(260, 620, r)), _VoyPatchInfo.w);
}
#endif
