#ifndef VOYAGE_WAVES_INCLUDED
#define VOYAGE_WAVES_INCLUDED
// GPU twin of Physics/WaveField.cs (WaveSampler). xz = scene position of the resting water particle.
float4 _VoyWaveA[72]; // kx, kz, amplitude, phase
float4 _VoyWaveB[72]; // q, omega, |k|, 0
float4 _VoyWaveInfo;  // active count, significant height, q
// detail 0..1 fades short waves out with distance: pass the size in metres of one grid cell / pixel as 'cell'
void VoyageWaves(float2 xz, float damp, float cell, out float3 disp, out float3 normal, out float fold)
{
    disp = 0; float2 sl = 0; float3 j = float3(1, 1, 0); int n = (int)_VoyWaveInfo.x;
    [loop] for (int i = 0; i < n; i++)
    {
        float4 a = _VoyWaveA[i], b = _VoyWaveB[i]; float keep = saturate(6.2832 / b.z / max(cell, 0.001) * 0.5 - 1.0); if (keep <= 0) continue;
        float s, c; sincos(dot(a.xy, xz) + a.w, s, c); float am = a.z * keep; float2 d = a.xy / b.z;
        disp.y += am * c; disp.xz -= d * (b.x * am * s); sl -= a.xy * (am * s);
        float g = b.x * am * b.z * c * damp; j -= g * float3(d.x * d.x, d.y * d.y, d.x * d.y);
    }
    disp *= damp; normal = normalize(float3(-sl.x * damp, 1, -sl.y * damp)); fold = j.x * j.y - j.z * j.z; // below about 0.4 the crest is breaking
}
#endif
