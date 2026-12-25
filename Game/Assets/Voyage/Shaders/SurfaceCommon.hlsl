#ifndef VOYAGE_SURFACE_COMMON
#define VOYAGE_SURFACE_COMMON
// One texture array for everything built by hand. Layers: 0 roof tiles, 1 slate, 2 thatch, 3 rough white plaster, 4 plastered stone, 5 painted plaster, 6 cobble, 7 medieval blocks, 8 castle stone, 9 white sandstone,
// 10 brick, 11 weathered brown planks, 12 brown planks, 13 old planks, 14 grey planks, 15 sand, 16 grass rock, 17 grass, 18 dry grass, 19 rock, 20 snow, 21 forest floor, 22 linen, 23 bark,
// 24 window glass (glows at night), 25 plain paint, 26 iron, 27 brass, 28 rope, 29 leather, 30 skin, 31 wooden shingles.
TEXTURE2D_ARRAY(_VoyAlbedo); TEXTURE2D_ARRAY(_VoyNormal); TEXTURE2D_ARRAY(_VoyArm); SAMPLER(sampler_VoyAlbedo);
struct VoySurface { half3 albedo; half3 normalTS; half ao, rough, metal; half3 emission; };
// Season and weather on surfaces, written by Ports/Kit/SurfaceWeather.cs: x = snow lying 0..1, y = lateness of the night 0..1 (few lamps left), z = wetness that dries slowly, w = 1 when written.
float4 _VoyWear;
// Every window pane has its own tint; this turns it into a random number. Tint 0.5 = plain window, tint.r > 0.9 = lamp that always burns.
half VoyPane(half3 tint) { return frac(tint.r * 97.31); }
// uv in metres; layer 0..31; tint 0.5 = unchanged; mask = vertex alpha (1 = open, 0 = dirty / hidden from the sky)
VoySurface VoySample(float2 uvMetres, float layer, half3 tint, half mask)
{
    VoySurface s; int l = (int)(layer + 0.5); static const float size[32] = { 2.2,2.4,3,2.5,3,2.5,2.4,3,3,3,2,2,2,2,2.4,3,6,3,3,6,4,3,1.2,1.6,1,1,1,1,0.4,1,1,2 }; float2 uv = uvMetres / size[l];
    half4 a = SAMPLE_TEXTURE2D_ARRAY(_VoyAlbedo, sampler_VoyAlbedo, uv, l); half3 n = UnpackNormal(SAMPLE_TEXTURE2D_ARRAY(_VoyNormal, sampler_VoyAlbedo, uv, l)); half3 arm = SAMPLE_TEXTURE2D_ARRAY(_VoyArm, sampler_VoyAlbedo, uv, l).rgb;
    s.albedo = saturate(a.rgb * tint * 2) * lerp(0.62, 1, mask); s.normalTS = n; s.ao = arm.r * lerp(0.5, 1, mask); s.rough = arm.g; s.metal = arm.b; s.emission = 0;
    if (l == 24)
    {
        float night = 1 - smoothstep(0.12, 0.45, _VoySun.w); half r = VoyPane(tint), lamp = step(0.9, tint.r), lit = max(lamp, max(step(r, lerp(0.72, 0.3, _VoyWear.y)), step(abs(tint.r - 0.5), 0.004))); float t = _VoyWind.w;
        half fl = 0.9 + 0.1 * sin(t * (5 + r * 6) + r * 60) * sin(t * (2.3 + r) + r * 20); s.emission = lerp(half3(1.0, 0.47, 0.14), half3(1.0, 0.66, 0.32), frac(r * 7.7)) * night * lit * fl * lerp(1.1 + 1.2 * frac(r * 3.3), 5, lamp); s.albedo = lerp(half3(0.035, 0.045, 0.05), half3(0.12, 0.1, 0.075), frac(r * 5.1)) + lamp * half3(0.25, 0.2, 0.1); s.normalTS = normalize(half3((frac(r * 13.7) - 0.5) * 0.10, (frac(r * 23.1) - 0.5) * 0.10, 1)); s.rough = 0.08; s.metal = 0;
    }
    return s;
}
#endif
