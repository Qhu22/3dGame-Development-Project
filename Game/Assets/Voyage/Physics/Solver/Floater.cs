using Unity.Burst;
using Unity.Collections;
using Unity.Jobs;
using Unity.Mathematics;

namespace Voyage.Physics
{
    /// <summary>A small thing that floats: barrel, crate, plank, boat, buoy, swimmer. Scene coordinates; pos is the middle of the object.</summary>
    public struct Floater
    {
        public float3 pos, vel, spin; public quaternion rot; public float3 half; // half size
        public float draft;      // share of the height under water at rest, 0.1 plank .. 0.95 swimmer; above 1 it sinks
        public float windage;    // share of the wind it follows, 0.01 .. 0.05
        public float2 tether; public float rope; // buoy: anchor point and rope length, 0 = free

        static Floater New(float3 p, float yaw, float3 half, float draft, float windage) => new Floater { pos = p, rot = quaternion.RotateY(yaw), half = half, draft = draft, windage = windage };
        public static Floater Barrel(float3 p, float yaw = 0) => New(p, yaw, new float3(0.30f, 0.30f, 0.45f), 0.62f, 0.025f);
        public static Floater Crate(float3 p, float yaw = 0) => New(p, yaw, new float3(0.45f, 0.40f, 0.45f), 0.58f, 0.025f);
        public static Floater Plank(float3 p, float yaw = 0) => New(p, yaw, new float3(0.16f, 0.05f, 1.4f), 0.60f, 0.010f);
        public static Floater Boat(float3 p, float yaw = 0) => New(p, yaw, new float3(0.80f, 0.45f, 2.4f), 0.36f, 0.035f);
        public static Floater Buoy(float3 p, float rope = 6) { var f = New(p, 0, new float3(0.45f, 0.55f, 0.45f), 0.45f, 0.02f); f.tether = p.xz; f.rope = rope; return f; }
        public static Floater Swimmer(float3 p, float yaw = 0) => New(p, yaw, new float3(0.25f, 0.85f, 0.20f), 0.84f, 0.012f);

        /// <summary>One step. damp = MapSampler.WaveDamp at the place. Stable for dt up to 0.05 s.</summary>
        public void Step(in WaveSampler w, float damp, float2 wind, float2 current, float dt)
        {
            w.Sample(pos.xz, damp, out float h, out float3 n, out float3 wv); wv.xz += current + wind * windage; float hgt = half.y * 2, under = math.clamp(h - (pos.y - half.y), 0, hgt) / hgt; // share under water
            float d = math.max(0.05f, draft), lift = 9.81f * (under / d - 1), rate = math.sqrt(9.81f / (d * hgt)), wet = math.saturate(under * 3); vel.y += lift * dt; vel.y = math.lerp(vel.y, draft > 1 ? -0.7f : wv.y, 1 - math.exp(-dt * wet * rate * 0.9f)); float2 pull = 0;
            if (rope > 0) { float2 to = tether - pos.xz; float l = math.length(to); if (l > rope) pull = to / l * (l - rope) * 4; }
            vel.xz = math.lerp(vel.xz, wv.xz + pull, 1 - math.exp(-dt * wet * 1.4f)); vel = math.clamp(vel, -12, 12); pos += vel * dt; if (draft <= 1) pos.y = math.clamp(pos.y, h - hgt, h + 30);
            // lies on the wave slope, turns slowly
            float3 up = math.mul(rot, new float3(0, 1, 0)), want = math.normalize(math.lerp(new float3(0, 1, 0), n, half.y > math.max(half.x, half.z) ? 0.35f : 0.9f)); spin += (math.cross(up, want) * 14 - spin * 3.2f) * (dt * wet); float a = math.length(spin); if (a > 1e-5f) rot = math.normalize(math.mul(quaternion.AxisAngle(spin / a, a * dt), rot));
        }
    }
    /// <summary>Moves many floaters at once. Schedule or Run it; complete it before the wave field updates.</summary>
    [BurstCompile(FloatMode = FloatMode.Fast)]
    public struct FloaterJob : IJobParallelFor
    {
        public NativeArray<Floater> items; public WaveSampler waves; public MapSampler map; public double originX, originZ; public float2 wind, current; public float dt;
        public void Execute(int i) { var f = items[i]; f.Step(waves, map.WaveDamp(originX + f.pos.x, originZ + f.pos.z), wind, current, dt); items[i] = f; }
        public static FloaterJob For(NativeArray<Floater> items, in ShipEnv e, float dt) => new FloaterJob { items = items, waves = e.waves, map = e.map, originX = e.originX, originZ = e.originZ, wind = e.wind, current = e.current, dt = dt };
    }
}
