using Unity.Mathematics;

namespace Voyage.Physics
{
    public struct Shot { public float3 pos, vel; public float age; }

    /// <summary>Flight of a round shot with air drag and wind. Scene coordinates, metres, seconds.</summary>
    public static class Ballistics
    {
        public const float G = 9.81f;
        /// <summary>Drag per metre for an iron ball of a given diameter in metres (0.08 = four pounder, 0.12 = twelve pounder).</summary>
        public static float DragOf(float diameter) => 0.75f * 0.47f * 1.225f / (7200f * math.max(0.02f, diameter));
        static float3 Acc(float3 v, float2 wind, float drag) { float3 r = v - new float3(wind.x, 0, wind.y); return new float3(0, -G, 0) - r * (math.length(r) * drag); }
        /// <summary>Moves the shot by dt (any size up to about 0.05 s).</summary>
        public static void Step(ref Shot s, float2 wind, float drag, float dt) { float3 a = Acc(s.vel, wind, drag), m = s.vel + a * (dt * 0.5f), b = Acc(m, wind, drag); s.pos += m * dt; s.vel += b * dt; s.age += dt; }
        /// <summary>Drop below the muzzle line: position after flying until the horizontal distance is reached. False when the ball falls short by far.</summary>
        static bool Fly(float3 from, float3 dir, float speed, float range, float2 wind, float drag, out float3 end, out float time)
        {
            var s = new Shot { pos = from, vel = dir * speed }; const float dt = 0.04f; float3 p = from;
            for (int i = 0; i < 500; i++) { p = s.pos; float d0 = math.length((p - from).xz); Step(ref s, wind, drag, dt); float d1 = math.length((s.pos - from).xz); if (d1 >= range) { float f = math.saturate((range - d0) / math.max(1e-4f, d1 - d0)); end = math.lerp(p, s.pos, f); time = (i + f) * dt; return true; } if (s.pos.y < from.y - 400) break; }
            end = s.pos; time = s.age; return false;
        }
        /// <summary>
        /// Low-arc solution against a moving target. from: muzzle; gunVel: velocity of the gun; target and targetVel: scene. Gives the firing direction,
        /// its elevation in degrees and the flight time. False when out of range.
        /// </summary>
        public static bool Solve(float3 from, float3 gunVel, float3 target, float3 targetVel, float speed, float2 wind, float drag, out float3 dir, out float elevation, out float time)
        {
            float2 w = wind - gunVel.xz; float3 rel = targetVel - gunVel; time = math.length(target - from) / speed; dir = math.normalizesafe(target - from, new float3(0, 0, 1)); elevation = 0; float el = 0, side = 0; bool ok = false;
            for (int i = 0; i < 9; i++)
            {
                float3 aim = target + rel * time; float2 flat = aim.xz - from.xz; float range = math.length(flat); if (range < 1) { dir = new float3(0, 0, 1); return false; } float2 f = flat / range, r = new float2(f.y, -f.x); if (i == 0) el = math.atan2(aim.y - from.y, range) + 0.5f * math.asin(math.saturate(G * range / (speed * speed)));
                math.sincos(el, out float se, out float ce); math.sincos(side, out float ss, out float cs); dir = new float3((f.x * cs + r.x * ss) * ce, se, (f.y * cs + r.y * ss) * ce); if (!Fly(from, dir, speed, range, w, drag, out float3 end, out float t)) { el += 0.12f; ok = false; if (el > 0.75f) { elevation = math.degrees(el); return false; } continue; }
                time = t; float2 miss = end.xz - aim.xz; float my = end.y - aim.y; ok = math.abs(my) < 0.5f && math.abs(math.dot(miss, r)) < 0.8f; if (ok && i > 1) break; el -= math.atan(my / range); side -= math.atan(math.dot(miss, r) / range); if (el > 0.8f) { elevation = math.degrees(el); return false; }
            }
            elevation = math.degrees(el); return ok;
        }
        /// <summary>Longest range in metres at a barrel elevation, over water height drop below the muzzle.</summary>
        public static float Range(float speed, float elevationDeg, float drag, float drop = 3) { math.sincos(math.radians(elevationDeg), out float s, out float c); var b = new Shot { vel = new float3(0, s, c) * speed }; for (int i = 0; i < 1500 && b.pos.y > -drop; i++) Step(ref b, 0, drag, 0.03f); return b.pos.z; }
    }
}
