using System;
using System.Diagnostics;
using System.Text;
using Unity.Collections;
using Unity.Mathematics;
using Voyage.Physics;
using Voyage.Ships;

namespace Voyage.Tests
{
    /// <summary>A private sea for tests: deep water, or a patch of ground around the origin, own waves, own obstacles.</summary>
    public sealed class Tank : IDisposable
    {
        public NativeArray<ushort> H; public NativeArray<byte> C; public NativeArray<float4> P; public NativeArray<Wave> W; public NativeArray<Obstacle> O; public MapSampler Map; public int Waves, Obstacles; public double Time;
        public float2 Wind, Current; WaveField field; float hs;
        public Tank()
        {
            H = new NativeArray<ushort>(Geo.N * Geo.N, Allocator.Persistent); C = new NativeArray<byte>(Geo.N * Geo.N / 4, Allocator.Persistent); P = new NativeArray<float4>(MapPatch.Size * MapPatch.Size, Allocator.Persistent);
            W = new NativeArray<Wave>(8, Allocator.Persistent); O = new NativeArray<Obstacle>(8, Allocator.Persistent); Map = new MapSampler { H = H, C = C, P = P };
        }
        /// <summary>Ground height as a function of scene x and z within 360 m.</summary>
        public void Ground(Func<float, float, float> f) { for (int r = 0; r < MapPatch.Size; r++) for (int c = 0; c < MapPatch.Size; c++) P[r * MapPatch.Size + c] = new float4(f(-MapPatch.Half + (c + 0.5f) * MapPatch.Cell, -MapPatch.Half + (r + 0.5f) * MapPatch.Cell), 1, 0, 0); Map.HasPatch = 1; }
        public void Clear() { Map.HasPatch = 0; Waves = Obstacles = 0; Wind = Current = 0; Time = 0; field?.Dispose(); field = null; }
        /// <summary>One regular wave running towards a bearing.</summary>
        public void Regular(float height, float period, float bearing) { float om = 2 * math.PI / period, k = om * om / 9.81f; var d = Geo.Dir(bearing); W[0] = new Wave { k = d * k, amp = height / 2, omega = om, len = k, q = 0.6f }; Waves = 1; }
        public void Sea(float height) { field?.Dispose(); field = new WaveField(); hs = height; field.Update(0, Wind, height, 1000); }
        public void Run(ShipBody b, ShipControls c, float seconds, Action<ShipBody, float> each = null, Func<ShipBody, float, ShipControls, ShipControls> helm = null)
        {
            const float dt = 0.02f; int n = (int)math.round(seconds / dt);
            for (int i = 0; i < n; i++)
            {
                Time += dt; WaveSampler s;
                if (field != null) { if (i % 2 == 0) field.Update(Time, Wind, hs, 0.04f); s = field.Sampler; } else { if (Waves > 0) { var w = W[0]; w.phase = (float)math.fmod(-w.omega * Time, 2 * Math.PI); W[0] = w; } s = new WaveSampler { W = W, Count = Waves }; }
                if (helm != null) c = helm(b, i * dt, c); b.Step(new ShipEnv { wind = Wind, current = Current, waves = s, map = Map, obstacles = O, obstacleCount = Obstacles, gravity = 9.81f }, c, dt); each?.Invoke(b, (i + 1) * dt);
            }
        }
        public void Dispose() { field?.Dispose(); H.Dispose(); C.Dispose(); P.Dispose(); W.Dispose(); O.Dispose(); }
    }

    /// <summary>Measures every ship and returns text tables. Used for tuning and by the tests.</summary>
    public static class PhysicsReport
    {
        public static readonly string[] Ids = { "barca", "caravel", "redonda", "cog", "nao", "galley", "galleon" };
        public static float Head(ShipBody b) { var f = math.mul(b.M.rot, new float3(0, 0, 1)); return Geo.Bearing(f.x, f.z); }
        public static float Hold(ShipBody b, float want) => math.clamp(Geo.DeltaDeg(Head(b), want) / 12f - b.T.turnRate * 0.12f, -1, 1);
        static readonly ShipControls Full = new ShipControls { sail = 1, autoTrim = true };
        public static ShipBody Make(string id, float bearing, float speed = 0, float cargo = 0) { var b = new ShipBody(ShipSpecs.Get(id)); b.Load.cargo = cargo * b.Spec.cargoMax; b.Reset(0, bearing); b.M.vel = math.mul(b.M.rot, new float3(0, 0, speed)); if (speed > 0) b.M.sailSet = 1; return b; }

        /// <summary>Steady speed (x) and leeway in degrees (y), heel (z) at a true wind angle with full sail.</summary>
        public static float3 Steady(Tank t, string id, float twa, float wind = 9, float cargo = 0, float seconds = 100, float sail = 1, float oars = 0)
        {
            t.Clear(); t.Wind = new float2(0, -wind); var c = Full; c.sail = sail; c.oars = oars; using (var b = Make(id, twa, 3, cargo)) { float v = 0, l = 0, h = 0; int n = 0; t.Run(b, c, seconds, (s, time) => { if (time > seconds - 5) { v += s.T.forward; l += math.degrees(math.atan2(math.abs(s.T.leeway), math.max(0.1f, s.T.forward))); h += math.abs(s.T.heel); n++; } }, (s, time, q) => { q.rudder = Hold(s, twa); if (twa < s.NoGo) { s.M.rot = quaternion.RotateY(math.radians(twa)); s.M.angVel = 0; } return q; }); return new float3(v, l, h) / n; }
        }
        /// <summary>1 = came through the wind without losing way; 0 = got stuck in the wind. y = seconds until the sails draw again, z = lowest speed.</summary>
        public static float3 Tack(Tank t, string id, float ratio)
        {
            t.Clear(); t.Wind = new float2(0, -9); using (var b = Make(id, 68, ratio * ShipSpecs.Get(id).topSpeed)) { bool stall = false; float done = -1, low = 99; t.Run(b, Full, 60, (s, time) => { if (done >= 0) return; if (Stalled(s)) stall = true; low = math.min(low, s.T.forward); float d = Geo.DeltaDeg(0, Head(s)); if (d < -(s.NoGo + 3)) done = time; }, (s, time, q) => { q.rudder = done >= 0 ? 0 : -1; return q; }); return new float3(stall ? 0 : 1, done, low); }
        }
        public static bool Stalled(ShipBody b) => b.InIrons;
        /// <summary>x = turn rate at 6 m/s, y = s until the bow has moved 3 degrees, z = turning circle in metres.</summary>
        public static float3 Turn(Tank t, string id)
        {
            t.Clear(); t.Wind = new float2(0, -9); float want = 200; using (var b = Make(id, 100, 6)) { b.M.sailSet = 0; float first = -1, max = 0, h0 = 100; float2 lo = 1e9f, hi = -1e9f; float turned = 0, last = 100; var c = Full; c.sail = 0; c.rudder = 1;
                t.Run(b, c, 90, (s, time) => { float h = Head(s); turned += Geo.DeltaDeg(last, h); last = h; if (first < 0 && turned > 3) first = time; if (turned < 360) { lo = math.min(lo, s.M.pos.xz); hi = math.max(hi, s.M.pos.xz); } max = math.max(max, s.T.turnRate / math.max(0.3f, s.T.forward / 6)); if (time < 8) { var f = math.mul(s.M.rot, new float3(0, 0, 1)); } }, (s, time, q) => { if (time < 12) { float v = math.dot(s.M.vel, math.mul(s.M.rot, new float3(0, 0, 1))); s.M.vel += math.mul(s.M.rot, new float3(0, 0, (6 - v) * 0.2f)); } return q; });
                return new float3(max, first, math.cmax(hi - lo)) + 0 * (want + h0); }
        }
        public static float2 Stop(Tank t, string id) { t.Clear(); using (var b = Make(id, 0, ShipSpecs.Get(id).topSpeed)) { b.M.sailSet = 1; float d1 = -1, t1 = -1; t.Wind = 0; var c = Full; c.sail = 0; t.Run(b, c, 180, (s, time) => { if (t1 < 0 && s.T.forward < 1) { t1 = time; d1 = math.length(s.M.pos.xz); } }); return new float2(d1, t1); } }
        /// <summary>Seconds from rest to 90 percent of the steady speed at 110 degrees.</summary>
        public static float Accelerate(Tank t, string id, float cargo = 0) { float v = Steady(t, id, 110, 9, cargo).x; t.Clear(); t.Wind = new float2(0, -9); using (var b = Make(id, 110, 0, cargo)) { float r = -1; t.Run(b, Full, 120, (s, time) => { if (r < 0 && s.T.forward > 0.9f * v) r = time; }, (s, time, q) => { q.rudder = Hold(s, 110); return q; }); return r; } }
        /// <summary>Largest heel and largest vertical acceleration in g, drifting beam-on in regular waves.</summary>
        public static float2 Beam(Tank t, string id, float height, float period, float cargo, float seconds = 120)
        {
            t.Clear(); t.Regular(height, period, 90); using (var b = Make(id, 0, 0, cargo)) { float heel = 0, acc = 0, vy = 0; t.Run(b, new ShipControls { autoTrim = true }, seconds, (s, time) => { if (time > 6) { heel = math.max(heel, math.abs(s.T.heel)); acc = math.max(acc, math.abs(s.M.vel.y - vy) / 0.02f / 9.81f); } vy = s.M.vel.y; }); return new float2(heel, acc); }
        }
        public struct Hit { public float impact, topY, endSpeed, jitter, dist, seconds; public bool aground; }
        /// <summary>Runs ashore on a 1:12 beach that starts 60 m ahead.</summary>
        public static Hit Beach(Tank t, string id, float speed)
        {
            t.Clear(); t.Ground((x, z) => math.min(3, -9 + math.max(0, z - 20) / 12f)); var h = new Hit(); using (var b = Make(id, 0, speed)) { b.M.sailSet = 0; b.M.pos.z = -10; float y0 = b.M.pos.y; float touched = -1; t.Run(b, new ShipControls { autoTrim = true }, 90, (s, time) => { h.impact = math.max(h.impact, s.T.impact); h.topY = math.max(h.topY, s.M.pos.y - y0); if (s.T.aground && touched < 0) touched = time; if (touched >= 0 && h.seconds == 0 && s.T.speed < 0.15f) h.seconds = time - touched; if (time > 75) h.jitter = math.max(h.jitter, math.length(s.M.vel)); }, (s, time, q) => { if (touched < 0) { float v = s.T.forward; s.M.vel += math.mul(s.M.rot, new float3(0, 0, (speed - v) * 0.2f)); } return q; }); h.endSpeed = b.T.speed; h.aground = b.T.aground; h.dist = b.M.pos.z; return h; }
        }
        /// <summary>Hits a quay head-on (angle 90) or at a glancing angle.</summary>
        public static Hit Quay(Tank t, string id, float speed, float angle)
        {
            t.Clear(); t.O[0] = new Obstacle { center = new float2(0, 60), dir = new float2(1, 0), half = new float2(300, 20), top = 2.4f }; t.Obstacles = 1; var h = new Hit(); var dir = Geo.Dir(90 - angle);
            using (var b = Make(id, 90 - angle, speed)) { b.M.sailSet = 0; float start = 40 - math.dot(new float2(0.5f * b.Spec.length), new float2(0, 1)) - 8; b.M.pos.xz = new float2(0, start) - dir * 6; float y0 = b.M.pos.y, deep = 0; bool touched = false; t.Run(b, new ShipControls { autoTrim = true }, 30, (s, time) => { if (s.T.impact > 0) touched = true; h.impact = math.max(h.impact, s.T.impact); h.topY = math.max(h.topY, math.abs(s.M.pos.y - y0)); var bow = s.M.pos + math.mul(s.M.rot, new float3(0, 0, s.Spec.length / 2)); deep = math.max(deep, bow.z - 40); if (time > 22) h.jitter = math.max(h.jitter, math.abs(s.M.vel.z)); }, (s, time, q) => { if (!touched) s.M.vel += math.mul(s.M.rot, new float3(0, 0, (speed - s.T.forward) * 0.2f)); return q; }); h.endSpeed = b.T.speed; h.dist = deep; return h; }
        }
        /// <summary>x = largest heel, y = largest flood in t, z = restores, w = lowest freeboard part.</summary>
        public static float4 Storm(Tank t, string id, float minutes, float sail = 0.3f)
        {
            t.Clear(); t.Wind = new float2(6, -18); t.Sea(WaveField.HeightForWind(19)); using (var b = Make(id, 60, 3, 0.7f)) { b.Damage.pump = 0.004f * b.Spec.crewMin; float heel = 0, flood = 0; var c = Full; c.sail = sail; t.Run(b, c, minutes * 60, (s, time) => { heel = math.max(heel, math.abs(s.T.heel)); flood = math.max(flood, s.M.flood); if (math.length(s.M.pos.xz) > 3000) s.Shift(new float3(-s.M.pos.x, 0, -s.M.pos.z)); }, (s, time, q) => { q.rudder = Hold(s, 60 + 80 * math.sin(time * 0.02f)); return q; }); return new float4(heel, flood, b.Restored, b.T.draft); }
        }
        /// <summary>Microseconds per step of one ship in an open sea with 2.5 m waves.</summary>
        public static float Cost(Tank t, string id, bool patch = false)
        {
            t.Clear(); if (patch) t.Ground((x, z) => -9); t.Wind = new float2(0, -11); t.Sea(2.5f); using (var b = Make(id, 100, 5)) { t.Run(b, Full, 2); var w = new WaveField(); w.Update(0, t.Wind, 2.5f, 1000); var e = new ShipEnv { wind = t.Wind, waves = w.Sampler, map = t.Map, obstacles = t.O, obstacleCount = 0, gravity = 9.81f }; var sw = Stopwatch.StartNew(); const int n = 4000; for (int i = 0; i < n; i++) b.Step(e, Full, 0.02f); sw.Stop(); w.Dispose(); return (float)(sw.Elapsed.TotalMilliseconds * 1000 / n); }
        }

        public static string Run() => Speeds() + Handling() + Safety() + States();
        static readonly float[] Angles = { 45, 55, 60, 67, 75, 90, 100, 110, 120, 135, 150, 180 };
        public static string Speeds()
        {
            var s = new StringBuilder(); using (var t = new Tank())
            {
                s.Append("SPEED m/s / leeway deg, full sail, wind 9 m/s\n        "); foreach (var a in Angles) s.Append($"{a,9:0}"); s.Append("  | 67/best  180/best\n");
                foreach (var id in Ids) { s.Append($"{id,-8}"); float best = 0, at67 = 0, run = 0; foreach (var a in Angles) { var v = Steady(t, id, a); s.Append($"{v.x,5:0.0}/{v.y,3:0}"); best = math.max(best, v.x); if (a == 67) at67 = v.x; if (a == 180) run = v.x; } s.Append($"  | {at67 / best:0.00}  {run / best:0.00}\n"); }
                s.Append("WIND 3/6/9/12/15/18 at 110 deg | loaded 9 m/s | half sail | heel at 90 | s to 90% | loaded | under oars 0/90/180\n");
                foreach (var id in Ids) { s.Append($"{id,-8}"); foreach (var w in new[] { 3f, 6, 9, 12, 15, 18 }) s.Append($"{Steady(t, id, 110, w).x,5:0.0}"); s.Append($" |{Steady(t, id, 110, 9, 1).x,5:0.0} |{Steady(t, id, 110, 9, 0, 100, 0.5f).x,5:0.0} |{Steady(t, id, 90).z,5:0.0} |{Accelerate(t, id),5:0.0} |{Accelerate(t, id, 1),5:0.0} |"); if (ShipSpecs.Get(id).oars > 0) foreach (var a in new[] { 0f, 90, 180 }) s.Append($"{Steady(t, id, a, 7, 0, 90, 0, 1).x,5:0.0}"); s.Append('\n'); }
            }
            return s.ToString();
        }
        public static string Handling()
        {
            var s = new StringBuilder(); using (var t = new Tank())
            {
                s.Append("TACK start 0.50 | 0.65 (ok, s, lowest m/s) | TURN deg/s at 6, s to 3 deg, circle m | STOP to 1 m/s: m, s\n");
                foreach (var id in Ids) { var a = Tack(t, id, 0.5f); var b = Tack(t, id, 0.65f); var c = Turn(t, id); var d = Stop(t, id); s.Append($"{id,-8} {a.x:0} {a.y,5:0.0} {a.z,5:0.0} | {b.x:0} {b.y,5:0.0} {b.z,5:0.0} | {c.x,5:0.0} {c.y,5:0.0} {c.z,5:0} | {d.x,5:0} {d.y,5:0}\n"); }
                s.Append("GROUNDING at 2/4/8 m/s: impact, rise m, s to rest, late motion | QUAY head-on 2/4/8: impact, rise, depth m, late motion | glancing 25 deg 4 m/s: impact, speed after\n");
                foreach (var id in Ids) { s.Append($"{id,-8}"); foreach (var v in new[] { 2f, 4, 8 }) { var h = Beach(t, id, v); s.Append($" {h.impact:0.0} {h.topY:0.00} {h.seconds:0.0} {h.jitter:0.000};"); } s.Append(" |"); foreach (var v in new[] { 2f, 4, 8 }) { var h = Quay(t, id, v, 90); s.Append($" {h.impact:0.0} {h.topY:0.00} {h.dist:0.00} {h.jitter:0.000};"); } var g = Quay(t, id, 4, 25); s.Append($" | {g.impact:0.0} {g.endSpeed:0.0}\n"); }
            }
            return s.ToString();
        }
        public static string Safety(float minutes = 10)
        {
            var s = new StringBuilder(); using (var t = new Tank())
            {
                s.Append("BEAM SEA heel deg (vertical g) 1m/4s 2m/6s 3m/7s 4m/8s empty | loaded | draft and GM empty, loaded | STORM 19 m/s: heel, flood t, restores | COST us\n");
                foreach (var id in Ids)
                {
                    s.Append($"{id,-8}"); foreach (var cargo in new[] { 0f, 1 }) { foreach (var h in new[] { new float2(1, 4), new float2(2, 6), new float2(3, 7), new float2(4, 8) }) { var r = Beam(t, id, h.x, h.y, cargo); s.Append($"{r.x,5:0.0}({r.y:0.00})"); } s.Append(" |"); }
                    foreach (var cargo in new[] { 0f, 1 }) { t.Clear(); using (var b = Make(id, 0, 0, cargo)) { t.Run(b, new ShipControls { autoTrim = true }, 5); s.Append($" {b.T.draft:0.00} {b.T.metacentre:0.00}"); } }
                    var q = Storm(t, id, minutes); s.Append($" | {q.x:0.0} {q.y:0.0} {q.z:0} | {Cost(t, id):0.0} {Cost(t, id, true):0.0}\n");
                }
            }
            return s.ToString();
        }
    
        /// <summary>Seconds a ship lying dead head to wind needs until its sails draw again.</summary>
        public static float Irons(Tank t, string id, float rudder) { t.Clear(); t.Wind = new float2(0, -9); using (var b = Make(id, 3, 0)) { var c = Full; c.rudder = rudder; float r = -1; b.M.sailSet = 1; t.Run(b, c, 40, (s, time) => { if (r < 0 && !s.T.stalled) r = time; }); return r; } }
        /// <summary>At rest in calm water: largest speed (m/s) and largest turning (deg/s) after 20 s. state 0 free, 1 moored, 2 anchored.</summary>
        public static float2 Rest(Tank t, string id, int state, float wind, float wave)
        {
            t.Clear(); t.Wind = new float2(wind, 0); if (wave > 0) t.Regular(wave, 5, 60); t.Ground((x, z) => -7); using (var b = Make(id, 0)) { var c = new ShipControls { autoTrim = true, anchor = state == 2 }; float w = b.Spec.beam * 0.45f, L = b.Spec.length * 0.44f; if (state == 1) foreach (var z in new[] { -L, -L * 0.35f, L * 0.35f, L }) { var on = new float3(-w, b.Spec.depth, z); var at = b.M.pos + on; b.Moorings.Add(new Mooring { ship = on, shore = at + new float3(-3, 0, 0), length = 3.1f }); }
                float v = 0, a = 0; float3 p0 = b.M.pos; t.Run(b, c, state == 2 ? 240 : 60, (s, time) => { if (time > (state == 2 ? 200 : 20)) { v = math.max(v, math.length(s.M.vel)); a = math.max(a, math.degrees(math.length(s.M.angVel))); } }); return new float2(v, a); }
        }
        /// <summary>Distance drifted from the anchor drop in 5 minutes and the largest rope load, x = m, y = load.</summary>
        public static float2 AnchorHold(Tank t, string id, float wind, float depth) { t.Clear(); t.Wind = new float2(0, -wind); t.Ground((x, z) => -depth); using (var b = Make(id, 0)) { float load = 0; t.Run(b, new ShipControls { autoTrim = true, anchor = true }, 300, (s, time) => load = math.max(load, s.T.ropeLoad)); return new float2(math.length(b.M.pos.xz), load); } }
        /// <summary>Pushes a stranded ship off the beach: metres moved in 60 s and the largest speed.</summary>
        public static float2 PushOff(Tank t, string id) { t.Clear(); t.Wind = new float2(0, 7); t.Ground((x, z) => math.min(3, -9 + math.max(0, z - 20) / 12f)); using (var b = Make(id, 0, 3)) { t.Run(b, new ShipControls { autoTrim = true, sail = 1 }, 60); float z0 = b.M.pos.z, v = 0; t.Run(b, new ShipControls { autoTrim = true, push = 1, pushDir = new float2(0, -1) }, 60, (s, time) => v = math.max(v, math.length(s.M.vel.xz))); return new float2(z0 - b.M.pos.z, v); } }
        /// <summary>Seconds until a ship with a destroyed hull is under water, and the fastest sinking speed.</summary>
        public static float2 Sink(Tank t, string id) { t.Clear(); using (var b = Make(id, 0, 2)) { b.Damage.hull = 0; float s0 = -1, v = 0; t.Run(b, new ShipControls { autoTrim = true }, 400, (s, time) => { if (s0 < 0 && s.M.pos.y < -s.Spec.depth * 1.3f) s0 = time; if (s0 < 0 || time < s0 + 20) v = math.max(v, -s.M.vel.y); }); return new float2(s0, v); } }
        public static string States()
        {
            var s = new StringBuilder(); using (var t = new Tank())
            {
                s.Append("IRONS s until sails draw, rudder 0 / 1 / -1 | REST calm: free, moored, anchored (m/s, deg/s) | moored in 0.2 m waves and 12 m/s off the quay | ANCHOR 7 m deep wind 10, 20; 30 m deep wind 20 (m, load) | PUSH m, m/s | SINK s, m/s\n");
                foreach (var id in Ids) { s.Append($"{id,-8} {Irons(t, id, 0):0.0} {Irons(t, id, 1):0.0} {Irons(t, id, -1):0.0} |"); for (int k = 0; k < 3; k++) { var r = Rest(t, id, k, 0, 0); s.Append($" {r.x:0.0000} {r.y:0.000};"); } var m = Rest(t, id, 1, 12, 0.2f); s.Append($" | {m.x:0.000} {m.y:0.00} |"); foreach (var q in new[] { new float2(10, 7), new float2(20, 7), new float2(20, 30) }) { var a = AnchorHold(t, id, q.x, q.y); s.Append($" {a.x:0} {a.y:0.00};"); } var p = PushOff(t, id); var k2 = Sink(t, id); s.Append($" | {p.x:0} {p.y:0.00} | {k2.x:0} {k2.y:0.0}\n"); }
            }
            return s.ToString();
        }
        /// <summary>Checks of the climate tables against what comes out, and samples of famous places.</summary>
        public static string Weather()
        {
            var s = new StringBuilder(); float worstDir = 0, worstMean = 0; string wd = "", wm = "";
            foreach (var g in Climate.Data.regions) for (int q = 0; q < 4; q++)
            {
                var n = new float[8]; float sum = 0; int c = 0; for (int y = 0; y < 110; y++) for (int d = 0; d < 90; d++) { int day = y * 365 + (new[] { 334, 60, 151, 243 }[q] + d); Climate.Day(g, day, out float from, out float v, out _); n[(int)math.round(from / 45) % 8]++; sum += v; c++; }
                for (int k = 0; k < 8; k++) { float e = math.abs(n[k] / c - g.seasons[q].dir[k]) * 100; if (e > worstDir) { worstDir = e; wd = g.id + q + " dir" + k; } } float em = math.abs(sum / c - g.seasons[q].mean); if (em > worstMean) { worstMean = em; wm = g.id + q; }
            }
            s.Append($"direction share error {worstDir:0.0} points ({wd}), mean speed error {worstMean:0.00} m/s ({wm})\n");
            foreach (var p in new[] { (-9.6, 38.5), (-3, 45.5), (-2, 50), (3, 55), (6, 66), (19, 57), (4.5, 42.5), (12, 40), (13.4, 44.6), (18, 38), (25, 37.2), (32, 34), (34, 43), (-5.6, 35.95), (29.04, 41.05), (-15, 29) })
            {
                var m = Geo.FromLonLat(p.Item1, p.Item2); s.Append($"{Climate.Sea(m.x, m.y).name,-10} "); foreach (int d0 in new[] { 0, 181 }) { int[] kinds = new int[7]; float v = 0, h = 0, st = 0; for (int i = 0; i < 2400; i++) { var w = Climate.Sample(m.x, m.y, d0 + (i % 48) * 0.93 + 365 * (i / 48)); kinds[(int)w.kind]++; v += math.length(w.wind); h += w.waveHeight; if (w.storm > 0.3f) st++; } s.Append($"{(d0 == 0 ? "Jan" : "Jul")} wind {v / 2400:0.0} hs {h / 2400:0.0} clear/cloudy/over/rain/storm/fog/snow {string.Join("/", Array.ConvertAll(kinds, k => (k / 24).ToString()))}  "); } var cu = Climate.Current(m.x, m.y, 10); s.Append($"current {math.length(cu):0.00} to {Geo.Bearing(cu.x, cu.y):0}\n");
            }
            var sw = Stopwatch.StartNew(); for (int i = 0; i < 2000; i++) Climate.Sample(i * 10, -20000, 100 + i * 0.001); s.Append($"sample cost {sw.Elapsed.TotalMilliseconds / 2:0.0} us\n"); return s.ToString();
        }
    }
}
