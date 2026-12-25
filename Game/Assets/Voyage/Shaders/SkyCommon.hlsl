#ifndef VOYAGE_SKY_COMMON
#define VOYAGE_SKY_COMMON
// Sky colour and air perspective shared by EVERY shader of the game (ocean reflection, land, towns, ships). Include after a URP Core.hlsl. World/Sky/SkySystem.cs fills the globals.
// _VoySun = xyz direction to sun or moon, w daylight 0..1;  _VoySky = cloud, rain, fog, storm (0..1);  _VoyWind = xz direction of air movement in xy, speed, seconds
// _VoyAir = rgb mean haze colour, w extinction per metre;  _VoyZenith, _VoyHorizon = sky colours;  _VoySunCol = colour of the direct light (dimmed by cloud)
float4 _VoySun, _VoySky, _VoyWind, _VoyAir, _VoyZenith, _VoyHorizon, _VoySunCol;
float4 _VoySkyP;     // xy = horizontal direction of the real sun, z = blend of the two cloud maps, w = 1 when the tables are ready
float4 _VoyAir2;     // 1 / scale height of the haze, strength of fog banks, strength of cloud shadows, cloud cover
float4 _VoyDrift;    // xy = scene -> cloud cover map (metres), zw = scene -> fog banks (metres)
float4 _VoyCloudSun, _VoyCloudAmb;
TEXTURE2D(_VoySkyLut); TEXTURE2D(_VoyCloudA); TEXTURE2D(_VoyCloudB); TEXTURE2D(_VoySkyMap);
#define VOY_COVER_TILE 24000.0

// Clear air (or grey weather) without sun disc and clouds. dir must be normalized; below the horizon it returns the horizon.
half3 VoySkyTable(float3 dir)
{
    float2 h = dir.xz / max(length(dir.xz), 1e-4); float2 t = float2(sqrt(saturate(0.5 - 0.5 * dot(h, _VoySkyP.xy))), sqrt(saturate(dir.y)));
    return SAMPLE_TEXTURE2D_LOD(_VoySkyLut, sampler_LinearClamp, t * float2(47.0 / 48, 31.0 / 32) + float2(0.5 / 48, 0.5 / 32), 0).rgb;
}
half3 VoyGlow(float3 dir) { float s = saturate(dot(dir, _VoySun.xyz)); s *= s; s *= s; half s8 = s * s; half s32 = s8 * s8; s32 *= s32; return _VoySunCol.rgb * (s8 * 0.02 + s32 * 0.05); }
// Clouds in a direction: rgb premultiplied, a = cover. lod 0 sharp .. 5 soft.
half4 VoyClouds(float3 dir, float lod)
{
    float2 uv = (dir.y < 0 ? normalize(dir.xz) : dir.xz / (1 + dir.y)) * 0.488 + 0.5; half4 m = lerp(SAMPLE_TEXTURE2D_LOD(_VoyCloudA, sampler_LinearClamp, uv, lod), SAMPLE_TEXTURE2D_LOD(_VoyCloudB, sampler_LinearClamp, uv, lod), _VoySkyP.z);
    half3 c = _VoyCloudSun.rgb * (m.r * m.r * 4) + _VoyCloudAmb.rgb * m.g; half clear = m.b / max(m.a, 0.004); return half4(lerp(VoySkyTable(float3(dir.x, 0.012, dir.z)) * m.a, c, saturate(clear)), m.a);
}
// Sky radiance in a direction, without the sharp sun disc. Linear HDR. Contains soft clouds, so water mirrors them.
half3 VoySkyColor(float3 dir) { dir.y = max(dir.y, 0.002); half4 c = VoyClouds(dir, 2.5); return (VoySkyTable(dir) + VoyGlow(dir)) * (1 - c.a) + c.rgb; }
// Local cloud cover 0..1 from the cover map. raw = map value, c = global cover.
float VoyCover(float raw, float c) { return saturate((raw - (1 - c * 1.12)) / 0.42); }
// Adds cloud shadows, haze and fog by distance. Call last, on the lit colour.
half3 VoyAir(half3 col, float3 positionWS)
{
    float3 v = positionWS - _WorldSpaceCameraPos; float d = max(length(v), 1e-3); float3 dir = v / d; float k = _VoyAir.w;
    // haze thins out with height: exact mean density along the ray
    float a = max(_WorldSpaceCameraPos.y, 0) * _VoyAir2.x, x = v.y * _VoyAir2.x; k *= exp(-min(a, 20)) * (abs(x) < 0.01 ? 1 - x * 0.5 : (1 - exp(-clamp(x, -20, 20))) / x);
    [branch] if (_VoyAir2.y > 0.01) { half b = SAMPLE_TEXTURE2D_LOD(_VoySkyMap, sampler_LinearRepeat, (positionWS.xz + _VoyDrift.zw) / 2400.0, 1).g; k *= lerp(1, 0.35 + 1.3 * b, _VoyAir2.y); }
    [branch] if (_VoyAir2.z > 0.01) { half b = SAMPLE_TEXTURE2D_LOD(_VoySkyMap, sampler_LinearRepeat, (positionWS.xz + _VoyDrift.xy) / VOY_COVER_TILE, 1.5).r; col *= 1 - _VoyAir2.z * smoothstep(0.1, 0.75, VoyCover(b, _VoyAir2.w)); }
    half3 t = exp(-min(d * k, 30) * half3(0.86, 1.0, 1.16)); dir.y = 0.004; return col * t + (VoySkyTable(dir) + VoyGlow(dir)) * (1 - t);
}
#endif
