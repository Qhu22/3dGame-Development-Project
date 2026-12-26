using System;
using Unity.Collections;
using Unity.Collections.LowLevel.Unsafe;
using Unity.Jobs;
using Unity.Mathematics;
using UnityEngine;

namespace Voyage.Physics
{
    public sealed unsafe partial class ShipBody
    {
        // speed ratio by true wind angle, 5 degree steps from 0 (into the wind) to 180
        static readonly float[] SquareRatio = { 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, .57f, .70f, .77f, .81f, .855f, .89f, .92f, .95f, .97f, .98f, .99f, 1, 1, 1, 1, .995f, .985f, .97f, .955f, .94f, .92f, .90f, .885f, .88f };
        static readonly float[] LateenRatio = { 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, .30f, .52f, .625f, .72f, .79f, .845f, .89f, .93f, .96f, .985f, 1, 1, 1, .995f, .985f, .97f, .955f, .94f, .92f, .90f, .885f, .87f, .855f, .84f, .83f, .82f };

        NativeArray<ShipBlock> block; NativeArray<ShipConst> konst; NativeArray<Cell> cells; NativeArray<SailC> sails; NativeArray<float4> disp; NativeArray<float3> keel; NativeArray<float2> rim; NativeArray<Mooring> lines;
        static NativeArray<Wave> noWaves; static NativeArray<Obstacle> noObstacles;
        ShipHidden hidden; ShipBlock good; float goodAge; int broken;
        /// <summary>How often the solver had to restore an older pose. Should stay 0.</summary>
        public int Restored => broken;
        /// <summary>Position of the centre of gravity in the ship frame.</summary>
        public float3 CentreOfGravity => hidden.cg;
        public float DisplacementRef => konst[0].mRef;

        public ShipBody(ShipSpec spec)
        {
            Spec = spec; Damage = new ShipDamage { hull = 1, rudder = 1, mastA = 1, sailA = 1 }; Load.crew = spec.crewMin; M.rot = quaternion.identity;
            block = new NativeArray<ShipBlock>(1, Allocator.Persistent); konst = new NativeArray<ShipConst>(1, Allocator.Persistent); disp = new NativeArray<float4>(HullCells.Max / 2, Allocator.Persistent); lines = new NativeArray<Mooring>(8, Allocator.Persistent);
            var hull = HullCells.Usable(spec.hull) ? spec.hull : HullCells.Plain(spec.length, spec.beam, spec.depth); cells = new NativeArray<Cell>(HullCells.Build(hull, spec.depth), Allocator.Persistent);
            Contacts(hull); Calibrate();
        }
        void Contacts(HullTable t)
        {
            float z0 = t.stations[0], z1 = t.stations[t.stations.Length - 1], L = z1 - z0; var k = new System.Collections.Generic.List<float3>();
            for (int i = 0; i < 9; i++) { float z = z0 + L * (0.03f + 0.94f * i / 8); k.Add(new float3(0, HullCells.Keel(t, z), z)); }
            for (int i = 1; i < 5; i++) { float z = z0 + L * i / 5f, y = HullCells.Keel(t, z) + Spec.depth * 0.22f, h = HullCells.Half(t, z, y); if (h > 0.3f) { k.Add(new float3(h, y, z)); k.Add(new float3(-h, y, z)); } }
            keel = new NativeArray<float3>(k.ToArray(), Allocator.Persistent); const int n = 8; rim = new NativeArray<float2>(n * 2, Allocator.Persistent);
            for (int i = 0; i < n; i++) { float f = i / (n - 1f); f = f * f * (3 - 2 * f); float z = z0 + L * math.lerp(0.002f, 0.998f, f), w = HullCells.Widest(t, z, Spec.depth); rim[i] = new float2(w, z); rim[n + i] = new float2(-w, z); }
        }
        static float Pick(float v, float def) => v > 0 ? v : def;

        /// <summary>Volume, waterplane and stability of the upright hull at a draft.</summary>
        void Hydro(float draft, out float vol, out float awp, out float kb, out float bm)
        {
            vol = awp = kb = bm = 0; for (int i = 0; i < cells.Length; i++) { var e = cells[i]; float s = math.clamp(draft - e.yb, 0, math.max(0, e.yt - e.yb)); if (s <= 0) continue; vol += s * e.area; kb += s * e.area * (e.yb + s / 2); if (draft < e.yt) { awp += e.area; bm += e.area * e.x * e.x; } }
            vol = math.max(vol, 0.01f); kb /= vol; bm *= 1.02f / vol;
        }
        float DraftFor(float tonnes) { float a = 0, b = Spec.depth * 1.4f; for (int i = 0; i < 26; i++) { float c = (a + b) / 2; Hydro(c, out float v, out _, out _, out _); if (v * 1.025f < tonnes) a = c; else b = c; } return (a + b) / 2; }

        void Calibrate()
        {
            var s = Spec; var k = new ShipConst { L = s.length, B = s.beam, D = s.depth, hullMass = s.hullMass, hullCg = s.hullCgY, ballast = s.ballastMass, ballastCg = s.ballastCgY, cargoCg = s.cargoCgY, gunCg = s.gunCgY, crewCg = s.crewCgY };
            // The hull floats a little above half its depth with a normal load; the weight of timber and ballast gives way to the real shape.
            float extra = s.crewMin * 0.09f + s.cargoMax * 0.35f; Hydro(s.depth * 0.54f, out float v0, out _, out _, out _); float own = s.hullMass + s.ballastMass, f = math.clamp((v0 * 1.025f - extra) / own, 0.6f, 1.5f); k.hullMass *= f; k.ballast *= f; own *= f;
            k.mRef = own + extra; k.draftRef = DraftFor(k.mRef); Hydro(k.draftRef, out _, out k.awp, out _, out _); Hydro(s.depth * 2, out k.volume, out _, out _, out _);
            // stiffness: light ship with crew between 9 and 15 percent of the beam
            float light = own + s.crewMin * 0.09f, kg = (k.hullMass * k.hullCg + k.ballast * k.ballastCg + s.crewMin * 0.09f * k.crewCg) / light; Hydro(DraftFor(light), out _, out _, out float kb, out float bm); float gm = kb + bm - kg, want = math.clamp(gm, 0.095f * s.beam, 0.15f * s.beam); k.hullCg += (gm - want) * light / k.hullMass;
            k.top = Pick(s.topSpeed, 7.5f); k.tau = Pick(s.accelTime, 11); k.r6 = Pick(s.turnRate, 6); k.lag = Pick(s.turnLag, 1.8f); k.rudderTime = Pick(s.rudderTime, 1.8f); k.oarTop = s.oars > 0 ? Pick(s.oarSpeed, 4.8f) : 0; k.oarCrew = s.crewMin; k.windFront = s.windageFront; k.windSide = s.windageSide;
            k.rTop = k.mRef * 1000 * k.top / k.tau; k.bowZ = s.length * 0.46f; k.iRoll = f2(0.38f * s.beam) * 1.25f; k.iPitch = f2(0.25f * s.length) * 1.7f; k.iYaw = f2(0.25f * s.length) * 1.5f;
            int n = math.min(s.sails.Count, 8); sails = new NativeArray<SailC>(math.max(1, n), Allocator.Persistent); float area = 0, sq = 0, zr = 0; for (int i = 0; i < n; i++) { var a = s.sails[i]; sails[i] = new SailC { pos = new float3(a.x, a.y, a.z), area = a.area, kind = (int)a.kind, mast = a.mast }; area += a.area; zr += a.area * a.z; if (a.kind == SailKind.Square) sq += a.area; }
            k.sails = n; k.sailArea = math.max(1, area); k.zRig = zr / k.sailArea; sq /= k.sailArea; if (n == 1) sq = s.sails[0].kind == SailKind.Square ? 1 : 0;
            float peak = 0; for (int i = 0; i < 37; i++) peak = math.max(peak, math.lerp(LateenRatio[i], SquareRatio[i], sq)); float made = -1;
            for (int i = 0; i < 37; i++) { k.ratio[i] = math.lerp(LateenRatio[i], SquareRatio[i], sq) / peak; if (k.ratio[i] == 1) BestAngle = i * 5; if (k.ratio[i] > 0 && k.noGo == 0) k.noGo = i * 5 - 2.5f; float m = k.ratio[i] * math.cos(math.radians(i * 5 + (i < 14 ? Pick(s.leewayDeg, 6) : 0))); if (m > made) { made = m; BeatAngle = i * 5; } }
            // drive correction: at every angle the calibrated force equals the resistance at the wanted speed in 9 m/s of wind
            float raw = RawForce(k, 110, k.top * Rig.Table(k.ratio, 110), out _, out _, out float fw); k.gRef = (k.rTop + 0) / math.max(1, raw + fw * 0.4f); float top = k.gRef * 3.5f;
            for (int i = 0; i < 37; i++) { if (k.ratio[i] <= 0) { k.gain[i] = 0; continue; } float V = k.top * k.ratio[i], u = V / k.top, r = k.rTop * (0.12f * u + 0.60f * u * u + 0.28f * math.pow(u, 8)); float d = RawForce(k, i * 5, V, out _, out _, out float w); r -= w * k.gRef * (w > 0 ? 0.55f : 0.4f); k.gain[i] = math.clamp(r / math.max(1, d), 0, top); }
            { float a = math.max(65, k.noGo + 5), V = k.top * Rig.Table(k.ratio, a); RawForce(k, a, V, out float side, out _, out _); float vs = V * math.sin(math.radians(Pick(s.leewayDeg, 6))); k.kLat = side * k.gRef / (vs * (V + 1.1f + 1.4f * vs)); k.kLat = math.max(k.kLat, k.mRef * 1000 * math.radians(k.r6)); }
            { RawForce(k, 90, k.top * Rig.Table(k.ratio, 90), out _, out float mom, out _); Hydro(k.draftRef, out _, out _, out float kb1, out float bm1); float m = k.mRef, kg1 = (k.hullMass * k.hullCg + k.ballast * k.ballastCg + s.crewMin * 0.09f * k.crewCg + s.cargoMax * 0.35f * k.cargoCg) / m; k.heelGain = m * 9810 * math.max(0.3f, kb1 + bm1 - kg1) * math.sin(math.radians(Pick(s.heelAt9, 8))) / math.max(1, mom); }
            NoGo = k.noGo; k.outline = rim.Length; konst[0] = k;
        }
        /// <summary>Uncorrected sail force in 9 m/s of true wind at a steady speed, sails trimmed. Returns the forward part.</summary>
        float RawForce(in ShipConst k, float twa, float V, out float side, out float heel, out float windage)
        {
            math.sincos(math.radians(twa), out float s, out float c); var aw = new float2(-9 * s, -9 * c - V); float beta = math.atan2(-aw.x, -aw.y), drive = 0; side = heel = 0; var p = (SailC*)sails.GetUnsafeReadOnlyPtr();
            for (int i = 0; i < k.sails; i++) { var a = p[i]; float y = Rig.ChordToYard(a.kind, Rig.AutoChord(a.kind, beta), 1); var f = Rig.Force(a.kind, y, aw) * (a.area * Rig.Shade(p, k.sails, i, math.cos(math.PI - beta))); drive += f.y; side -= f.x; heel -= f.x * (a.pos.y - k.draftRef * 0.5f); }
            float q = 0.5f * Rig.Air * math.lengthsq(aw); windage = -q * k.windFront * 0.75f * math.cos(beta); float ws = q * k.windSide * 0.95f * math.sin(beta); side += ws; heel += ws * k.D * 0.9f; return drive;
        }
        static float f2(float x) => x * x;

        float eqMass = -1, eqDraft;
        /// <summary>Draft on calm water for the current load, metres.</summary>
        public float Equilibrium() { var k = konst[0]; float m = k.hullMass + k.ballast + Load.cargo + Load.supplies + Load.guns + Load.crew * 0.09f + M.flood; if (math.abs(m - eqMass) > 0.01f) { eqMass = m; eqDraft = DraftFor(m); } return eqDraft; }
        /// <summary>Speed this ship would reach at a true wind angle under full sail, as a share of its best (0 in the no-go zone).</summary>
        public float PolarRatio(float twaDeg) { var k = konst[0]; return Rig.Table(k.ratio, math.abs(twaDeg)); }
        /// <summary>Rough steady speed in m/s for a wind angle, wind strength and sail setting; for forecasts and the map.</summary>
        public float ExpectedSpeed(float twaDeg, float wind, float sail = 1) { var k = konst[0]; float x = math.max(0, sail) * f2(wind / 9), r = Rig.Table(k.ratio, math.abs(twaDeg)), u = 0.7f; for (int i = 0; i < 6; i++) u -= (0.12f * u + 0.6f * u * u + 0.28f * math.pow(u, 8) - x) / (0.12f + 1.2f * u + 2.24f * math.pow(u, 7)); return k.top * r * math.clamp(u, 0, 1.5f); }
        void ResetSolver() { hidden = default; hidden.contactAge = hidden.groundAge = 10; good = default; goodAge = 0; }

        /// <summary>Advances the ship. Call with dt = 0.02.</summary>
        public void Step(in ShipEnv env, in ShipControls c, float dt)
        {
            if (dt <= 0 || !block.IsCreated) return; if (Damage.hull <= 0 && Damage.rudder <= 0 && math.all(Damage.mastA == 0)) Damage = new ShipDamage { hull = 1, rudder = 1, mastA = 1, sailA = 1 };
            var e = env; if (!e.waves.W.IsCreated) { if (!noWaves.IsCreated) noWaves = new NativeArray<Wave>(1, Allocator.Persistent); e.waves = new WaveSampler { W = noWaves, Count = 0 }; } if (!e.obstacles.IsCreated) { if (!noObstacles.IsCreated) noObstacles = new NativeArray<Obstacle>(1, Allocator.Persistent); e.obstacles = noObstacles; e.obstacleCount = 0; }
            int n = math.min(lines.Length, Moorings.Count); for (int i = 0; i < n; i++) lines[i] = Moorings[i];
            var b = (ShipBlock*)block.GetUnsafePtr(); *b = new ShipBlock { M = M, T = T, H = hidden, Load = Load, D = Damage, C = c };
            new ShipStep { B = b, K = (ShipConst*)konst.GetUnsafePtr(), cells = (Cell*)cells.GetUnsafePtr(), sails = (SailC*)sails.GetUnsafePtr(), disp = (float4*)disp.GetUnsafePtr(), keel = (float3*)keel.GetUnsafePtr(), keelCount = keel.Length, rim = (float2*)rim.GetUnsafePtr(), rimCount = rim.Length, lines = (Mooring*)lines.GetUnsafePtr(), lineCount = n, env = e, dt = dt }.Run();
            float sum = math.csum(b->M.pos) + math.csum(b->M.rot.value) + math.csum(b->M.vel) + math.csum(b->M.angVel) + b->M.flood;
            if (!math.isfinite(sum)) { if (broken++ == 0) Debug.LogWarning("ShipBody: restored an earlier pose of " + Spec.id); if (goodAge >= 0 && good.H.warm != 0) { M = good.M; } M.vel = M.angVel = 0; if (!math.all(math.isfinite(M.pos))) M.pos = new float3(0, -Equilibrium(), 0); if (!math.all(math.isfinite(M.rot.value))) M.rot = quaternion.identity; hidden = default; for (int i = 0; i < disp.Length; i++) disp[i] = 0; return; }
            M = b->M; T = b->T; hidden = b->H; goodAge += dt; if (goodAge > 1) { goodAge = 0; good = *b; }
        }
        public void Dispose()
        {
            if (!block.IsCreated) return; block.Dispose(); konst.Dispose(); cells.Dispose(); sails.Dispose(); disp.Dispose(); keel.Dispose(); rim.Dispose(); lines.Dispose();
        }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics() { if (noWaves.IsCreated) noWaves.Dispose(); if (noObstacles.IsCreated) noObstacles.Dispose(); noWaves = default; noObstacles = default; }
    }
}
