using Unity.Burst;
using Unity.Collections;
using Unity.Collections.LowLevel.Unsafe;
using Unity.Jobs;
using Unity.Mathematics;

namespace Voyage.Physics
{
    public struct SailC { public float3 pos; public float area; public int kind, mast; }

    /// <summary>Everything about a ship that does not change while sailing. Made once by ShipBody.</summary>
    public struct ShipConst
    {
        public float L, B, D, hullMass, hullCg, ballast, ballastCg, cargoCg, gunCg, crewCg;       // t, m
        public float mRef, draftRef, awp, volume;                                                 // t, m, m2, m3
        public float top, tau, rTop, gRef, kLat, heelGain, r6, lag, rudderTime, oarTop, oarCrew, windSide, windFront, sailArea, noGo, zRig, depthKeel, bowZ;
        public int sails, outline;
        /// <summary>Drive correction by true wind angle in 5 degree steps, and the wanted speed ratio.</summary>
        public unsafe fixed float gain[37]; public unsafe fixed float ratio[37];
        public float iRoll, iPitch, iYaw;                                                         // per kg
    }
    /// <summary>Solver memory that nobody outside needs.</summary>
    public struct ShipHidden
    {
        public float draft, gm, stallTime, stallSide, contactAge, groundAge, deck, lastDt, moorAge; public int stalled, groundHold, warm; public float3 cg; public float bestDrive;
    }
    public struct ShipBlock { public ShipMotion M; public ShipTelemetry T; public ShipHidden H; public ShipLoad Load; public ShipDamage D; public ShipControls C; }

    /// <summary>Sail aerodynamics, shared by the calibration and the solver.</summary>
    public static class Rig
    {
        public const float Air = 1.225f, Water = 1025f;
        public static void Coef(int kind, float alpha, out float cl, out float cd)
        {
            float fill = math.smoothstep(0.05f, 0.30f, alpha), top = kind == 0 ? 1.25f : 1.35f;
            cl = top * fill * math.cos(math.PI / 2 * math.saturate((alpha - 0.42f) / 1.15f)); float s = math.sin(alpha); cd = 0.09f + 1.15f * s * s * fill + 0.06f * cl * cl;
        }
        public static float ChordMin(int kind) => kind == 0 ? 0.50f : kind == 1 ? 0.21f : 0.33f;
        /// <summary>Angle of the sail's chord from the centre line for the wind angle beta (0 = ahead), both in radians and positive.</summary>
        public static float AutoChord(int kind, float beta) => math.clamp(beta * 0.5f, ChordMin(kind), kind == 0 ? math.PI / 2 : 1.48f);
        public static float ChordToYard(int kind, float chord, float side) => kind == 0 ? -side * (math.PI / 2 - chord) : side * chord;
        /// <param name="air">apparent wind in the ship frame, x and z, direction of movement</param>
        /// <returns>x = to starboard, y = forward, N, for one square metre-area sail</returns>
        public static float2 Force(int kind, float yard, float2 air)
        {
            float v2 = math.lengthsq(air); if (v2 < 0.01f) return 0; float2 a = air / math.sqrt(v2);
            float2 c = kind == 0 ? new float2(math.cos(yard), -math.sin(yard)) : new float2(-math.sin(yard), -math.cos(yard)); // chord
            float2 n = new float2(-c.y, c.x); if (math.dot(n, a) < 0) n = -n; float al = math.asin(math.saturate(math.dot(n, a)));
            float2 l = n - a * math.dot(n, a); l = math.normalizesafe(l); Coef(kind, al, out float cl, out float cd); return 0.5f * Air * v2 * (l * cl + a * cd);
        }
        /// <summary>Share of the wind left for a sail that stands behind others on a dead run.</summary>
        public static unsafe float Shade(SailC* s, int n, int i, float cosAstern)
        {
            float k = math.smoothstep(0.80f, 0.99f, cosAstern); if (k <= 0) return 1; float aft = 0;
            for (int j = 0; j < n; j++) if (s[j].pos.z < s[i].pos.z - 1.5f) aft += s[j].area; return 1 - 0.55f * k * math.saturate(aft / math.max(1, s[i].area));
        }
        public static unsafe float Table(float* t, float deg) { float f = math.clamp(deg, 0, 180) / 5; int i = math.min(35, (int)f); return math.lerp(t[i], t[i + 1], f - i); }
    }

    [BurstCompile(CompileSynchronously = true, FloatMode = FloatMode.Fast, DisableSafetyChecks = true)]
    public unsafe struct ShipStep : IJob
    {
        const float G = 9.81f, Rho = 1.025f; // t/m3
        [NativeDisableUnsafePtrRestriction] public ShipBlock* B; [NativeDisableUnsafePtrRestriction] public ShipConst* K;
        [NativeDisableUnsafePtrRestriction] public Cell* cells; [NativeDisableUnsafePtrRestriction] public SailC* sails;
        [NativeDisableUnsafePtrRestriction] public float4* disp; // Gerstner displacement of every cell from the last step: x block, z block
        [NativeDisableUnsafePtrRestriction] public float3* keel; public int keelCount; // possible ground contacts, ship frame
        [NativeDisableUnsafePtrRestriction] public float2* rim; public int rimCount;    // hull outline at the water, ship frame x,z
        [NativeDisableUnsafePtrRestriction] public Mooring* lines; public int lineCount;
        public ShipEnv env; public float dt;

        struct Contact { public float3 r, n, t1, t2; public float bias, mu, kn, k1, k2, jn, j1, j2; }

        public void Execute()
        {
            ref ShipConst k = ref *K; ref ShipMotion M = ref B->M; ref ShipTelemetry T = ref B->T; ref ShipHidden H = ref B->H; ref ShipLoad Ld = ref B->Load; ref ShipDamage Dm = ref B->D; ShipControls c = B->C;
            int blocks = HullCells.Max / 4; float g = env.gravity > 0 ? env.gravity : G;

            // --- mass and stability on calm water -------------------------------------------------------------------------------
            float crew = Ld.crew * 0.09f, dry = k.hullMass + k.ballast + Ld.cargo + Ld.supplies + Ld.guns + crew, m = dry + M.flood; // t
            float ky = k.hullMass * k.hullCg + k.ballast * k.ballastCg + Ld.cargo * k.cargoCg + Ld.supplies * k.cargoCg * 0.9f + Ld.guns * k.gunCg + crew * k.crewCg;
            float ff = math.saturate(M.flood / (0.35f * k.volume)); ky += M.flood * (0.12f + 0.38f * ff) * k.D;
            float3 cg = new float3((Ld.cargo * Ld.cargoShiftX + M.flood * 0.10f * k.B * ff) / m, ky / m, -M.flood * 0.07f * k.L * ff / m); H.cg = cg;
            if (H.warm == 0) H.draft = k.draftRef; int its = H.warm == 0 ? 25 : 1; float vol = 0, ix = 0, awp = 0, kb = 0;
            for (int q = 0; q < its; q++)
            {
                vol = ix = awp = kb = 0;
                for (int i = 0; i < HullCells.Max; i++)
                {
                    ref Cell e = ref cells[i]; float s = math.clamp(H.draft - e.yb, 0, math.max(0, e.yt - e.yb)); if (s <= 0) continue; float v = s * e.area; vol += v; kb += v * (e.yb + s * 0.5f);
                    if (H.draft < e.yt) { awp += e.area; ix += e.area * e.x * e.x; }
                }
                H.draft = math.clamp(H.draft + math.clamp((m / Rho - vol) / math.max(awp, 0.3f * k.awp), -0.4f, 0.4f) * (its > 1 ? 1 : 0.5f), 0.05f, k.D * 1.4f);
            }
            float free = k.D - H.draft; ix *= 1.02f;
            float fs = M.flood > 0.3f ? math.min(Rho * 0.5f * k.L * math.pow(0.6f * k.B, 3) / 12 / m, 0.6f * math.max(0.1f, ix / math.max(vol, 0.1f))) * math.saturate(M.flood / (0.05f * k.volume)) : 0;
            float gm0 = kb / math.max(vol, 0.1f) + ix / math.max(vol, 0.1f) - cg.y; H.gm = gm0 - fs; float gm = math.max(0.3f, H.gm), mk = m * 1000;

            // --- axes ------------------------------------------------------------------------------------------------------------
            float3x3 R = new float3x3(M.rot); float3 sx = R.c0, uy = R.c1, fz = R.c2, pc = M.pos + math.mul(R, cg);
            float3 fwd = new float3(fz.x, 0, fz.z); fwd = math.normalizesafe(fwd, new float3(0, 0, 1)); float3 stb = new float3(fwd.z, 0, -fwd.x);
            double ox = env.originX, oz = env.originZ; float damp = env.map.WaveDamp(ox + M.pos.x, oz + M.pos.z), ground0 = env.map.Height(ox + M.pos.x, oz + M.pos.z);
            float3 F = new float3(0, -mk * g, 0), Q = 0; // N, N m about the centre of gravity

            // --- waves at every cell ----------------------------------------------------------------------------------------------
            float4* h = stackalloc float4[blocks], wy = stackalloc float4[blocks], slx = stackalloc float4[blocks], slz = stackalloc float4[blocks], px = stackalloc float4[blocks], pz = stackalloc float4[blocks], nx = stackalloc float4[blocks], nz = stackalloc float4[blocks];
            float3* bp = stackalloc float3[HullCells.Max]; float cc = math.max(0.3f, uy.y); float2 flow = 0; float amp2 = 0;
            for (int i = 0; i < HullCells.Max; i++) { bp[i] = math.mul(R, new float3(cells[i].x, math.min(cells[i].yb, 50), cells[i].z)); int b = i >> 2, l = i & 3; float up = H.draft - math.min(cells[i].yb, H.draft); px[b][l] = M.pos.x + bp[i].x + uy.x * up; pz[b][l] = M.pos.z + bp[i].z + uy.z * up; }
            Wave* W = (Wave*)env.waves.W.GetUnsafeReadOnlyPtr(); int passes = H.warm == 0 ? 4 : 1;
            for (int q = 0; q < passes; q++)
            {
                for (int b = 0; b < blocks; b++) { h[b] = 0; wy[b] = 0; slx[b] = 0; slz[b] = 0; nx[b] = 0; nz[b] = 0; } flow = 0; amp2 = 0;
                for (int i = 0; i < env.waves.Count; i++)
                {
                    Wave w = W[i]; amp2 += w.amp * w.amp; float a = w.amp * damp * math.exp(-w.len * H.draft * 0.45f), av = a * w.omega, hx = -w.k.x * w.q * a / w.len, hz = -w.k.y * w.q * a / w.len; if (a < 0.0008f) continue; float cs = 0;
                    for (int b = 0; b < blocks; b++)
                    {
                        float4 ph = w.k.x * (px[b] - disp[b]) + w.k.y * (pz[b] - disp[b + blocks]) + w.phase; math.sincos(ph, out float4 s, out float4 co);
                        h[b] += a * co; wy[b] += av * s; slx[b] -= w.k.x * a * s; slz[b] -= w.k.y * a * s; nx[b] += hx * s; nz[b] += hz * s; cs += math.csum(co);
                    }
                    flow += w.k * (w.q * av / w.len * cs / HullCells.Max);
                }
                for (int b = 0; b < blocks; b++) { disp[b] = nx[b]; disp[b + blocks] = nz[b]; }
            }
            float hs = 4 * math.sqrt(amp2 * 0.5f) * damp;

            // --- buoyancy, slamming, vertical damping -------------------------------------------------------------------------------
            float cDamp = 2 * 0.27f * math.sqrt(Rho * 1000 * g * k.awp * k.mRef * 1800) / k.awp, sub = 0, over = 0, slam = 0, wet = 0; float2 fk = 0;
            for (int i = 0; i < HullCells.Max; i++)
            {
                Cell e = cells[i]; if (e.area <= 0) continue; int b = i >> 2, l = i & 3; float len = e.yt - e.yb; float3 r0 = bp[i]; float s = (h[b][l] - (M.pos.y + r0.y)) / cc; wet += e.area;
                if (s <= 0) continue; if (s > len + 0.02f) over += e.area; s = math.min(s, len); float3 r = r0 + uy * (s * 0.5f) + M.pos - pc; float bu = Rho * 1000 * g * e.area * s; sub += e.area * s;
                float3 v = M.vel + math.cross(M.angVel, r); float vr = v.y - wy[b][l]; float f = bu - math.clamp(cDamp * e.area * vr, -3 * bu - 2000 * e.area, 1.5f * bu + 2000 * e.area);
                if (e.z > 0.22f * k.L && vr < -1.2f && s < 1.1f && s > 0.02f) { float hit = -vr - 1.2f; f += 900 * e.area * hit * hit * (1 - s / 1.1f); slam = math.max(slam, hit / 4f); }
                F.y += f; Q += math.cross(r, new float3(0, f, 0)); fk -= new float2(slx[b][l], slz[b][l]) * bu;
            }
            wet = math.max(wet, 1); over /= wet; float afloat = math.saturate(sub / math.max(0.1f, 0.7f * m / Rho)); if (afloat > 0) F.xz += fk * 0.55f;
            if (over > 0.9f) F.y -= 500 * k.awp * M.vel.y * math.abs(M.vel.y) + 900 * k.awp * M.vel.y; // under water: sinks slowly

            // --- speeds through the water, wind --------------------------------------------------------------------------------------
            float2 water = env.current + flow * 0.5f; float2 vw = M.vel.xz - water; float vf = math.dot(vw, fwd.xz), vs = math.dot(vw, stb.xz), yaw = M.angVel.y;
            float2 rel = env.wind - env.current; float ws = math.length(rel); float2 tw = new float2(math.dot(rel, stb.xz), math.dot(rel, fwd.xz)); float beta = math.atan2(-tw.x, -tw.y), twa = math.degrees(math.abs(beta)); // + = wind from starboard
            float2 va = env.wind - M.vel.xz; float2 aw = new float2(math.dot(va, stb.xz), math.dot(va, fwd.xz)); float awa = math.atan2(-aw.x, -aw.y), aws = math.length(aw); float tackS = awa >= 0 ? 1 : -1;

            // --- crew actions -----------------------------------------------------------------------------------------------------
            bool push = c.push > 0.01f && math.lengthsq(c.pushDir) > 0.01f; bool moored = lineCount > 0 && !push; bool held = moored || M.anchorOut > 0.05f;
            float set = push ? 0 : math.saturate(c.sail); M.sailSet += math.clamp(set - M.sailSet, -dt * 0.35f, dt * 0.24f); M.rudderNow += math.clamp(math.clamp(c.rudder, -1, 1) - M.rudderNow, -dt / k.rudderTime, dt / k.rudderTime);

            // --- sails: every one by itself ---------------------------------------------------------------------------------------------
            float gain = Rig.Table(K->gain, twa), want = Rig.Table(K->ratio, twa), side = beta >= 0 ? 1 : -1; bool noGo = twa < k.noGo;
            float drive = 0, sideF = 0, heelM = 0, yawM = 0, best = 0, carrying = 0; float yRef = H.draft * 0.5f, cosA = math.max(0, uy.y);
            for (int i = 0; i < k.sails; i++)
            {
                SailC s = sails[i]; int ms = math.clamp(s.mast, 0, 3); float target = c.autoTrim ? Rig.ChordToYard(s.kind, Rig.AutoChord(s.kind, math.abs(awa)), Gybe(s.kind, M.yard[ms], awa, tackS)) : math.clamp(c.brace, -1, 1) * (s.kind == 0 ? 1.07f : 1.48f);
                bool first = true; for (int j = 0; j < i; j++) if (sails[j].mast == s.mast) first = false; if (first) M.yard[ms] += math.clamp(target - M.yard[ms], -0.55f * dt, 0.55f * dt);
                float whole = math.saturate(Dm.mastA[ms] > 0.05f ? Dm.sailA[ms] * math.lerp(0.4f, 1, Dm.mastA[ms]) : 0); float3 arm = math.mul(R, s.pos - cg); float3 vl = math.cross(M.angVel, arm); float2 a = aw - new float2(math.dot(vl, stb), math.dot(vl, fwd));
                float cosAst = math.cos(math.PI - math.abs(awa)), area = s.area * M.sailSet * Rig.Shade(sails, k.sails, i, cosAst); float2 f = Rig.Force(s.kind, M.yard[ms], a) * (area * cosA);
                float2 ideal = Rig.Force(s.kind, Rig.ChordToYard(s.kind, Rig.AutoChord(s.kind, math.abs(awa)), Gybe(s.kind, M.yard[ms], awa, tackS)), aw) * (s.area * Rig.Shade(sails, k.sails, i, cosAst)); best += math.max(0, ideal.y); carrying += s.area * whole;
                f *= whole; if (noGo) { f.y = math.min(f.y, 0); f.x *= 0.3f; } // luffing
                drive += f.y; sideF += f.x; heelM += f.x * (s.pos.y - yRef); yawM += f.x * (s.pos.z - k.zRig);
            }
            float up2 = f2(aws) * 0.5f * Rig.Air, wf = -up2 * k.windFront * 0.75f * math.cos(awa), wsd = -up2 * k.windSide * 0.95f * math.sin(awa); // windage of hull and rigging
            float hullLoss = 1 + 0.75f * math.saturate((0.6f - Dm.hull) / 0.4f), load = math.pow(m / k.mRef, 0.7f); float trimRatio = best > 1 ? math.saturate(drive / best) : 0; T.sailEfficiency = math.saturate(want * trimRatio);
            float fx = (drive > 0 ? drive * gain : drive * k.gRef * 0.35f) + wf * k.gRef * (wf > 0 ? 0.55f : 0.4f), fs2 = (sideF + wsd) * k.gRef; H.bestDrive = best;
            if (push) { fx = 0; fs2 = 0; }

            // --- hull in the water --------------------------------------------------------------------------------------------------------
            float u = vf / k.top, au = math.abs(u), u2 = au * au; float res = k.rTop * load * hullLoss * (0.12f * au + 0.60f * u2 + 0.28f * u2 * u2 * u2 * u2); if (vf < 0) res = k.rTop * load * (0.5f * au + 3f * u2); res *= 1 + 0.35f * math.abs(M.rudderNow) * math.saturate(math.abs(yaw) * 14);
            float cap = mk * 0.6f * math.abs(vf) / dt; fx -= math.sign(vf) * math.min(res, cap) * afloat; float lat = k.kLat * math.max(0.4f, H.draft / k.draftRef) * vs * (math.abs(vf) + 1.1f + 1.4f * math.abs(vs)); fs2 -= math.clamp(lat, -mk * 0.5f * math.abs(vs) / dt, mk * 0.5f * math.abs(vs) / dt) * afloat;

            // --- oars ------------------------------------------------------------------------------------------------------------------------
            if (k.oarTop > 0 && math.abs(c.oars) > 0.01f && !push)
            {
                float o = k.oarTop, x = o / k.top, x2 = x * x, full = k.rTop * (0.12f * x + 0.60f * x2 + 0.28f * x2 * x2 * x2 * x2), sp = vf / o * math.sign(c.oars), rough = 1 - 0.5f * math.saturate((hs - 1f) / 1.5f), men = math.saturate(Ld.crew / math.max(1f, k.oarCrew));
                fx += math.sign(c.oars) * full * math.abs(c.oars) * (c.oars < 0 ? 0.6f : 1) * math.clamp(2.6f - 1.6f * sp, 0, 1.9f) * rough * math.lerp(0.35f, 1, men) - wf * k.gRef * 0.3f;
            }

            // --- no-go zone: lost way, drift astern, fall off to one side within 25 s ------------------------------------------------------------
            bool sailing = M.sailSet > 0.12f && c.sail > 0.05f && !held && !push && carrying > 0; T.stalled = sailing && noGo && ws > 0.8f;
            if (H.stalled == 0) { if (T.stalled && vf < 0.10f * k.top * math.min(1, ws / 9) && math.abs(c.oars) < 0.1f && !T.aground) { H.stalled = 1; H.stallTime = 0; H.stallSide = math.abs(M.rudderNow) > 0.35f ? math.sign(M.rudderNow) : -side; } }
            else { H.stallTime += dt; if (!sailing || twa > k.noGo + 9 || H.stallTime > 25 || T.aground) H.stalled = 0; else if (vf > -0.26f) fx -= mk * 0.05f * math.saturate(vf + 0.26f); }

            // --- turning ------------------------------------------------------------------------------------------------------------------------
            float3 I = new float3(k.iPitch, k.iYaw, k.iRoll) * mk; float kd = k.iYaw * k.mRef * 1000 / (k.lag * 6), kr = math.radians(k.r6) * kd * 6.6f / 36.6f; float ve = vf * math.abs(vf) + 0.7f;
            float qy = kr * ve * M.rudderNow * math.lerp(0.12f, 1, math.saturate(Dm.rudder)) * afloat - kd * (math.abs(vf) + 0.6f) * yaw * (held ? 3 : 1) + yawM * k.gRef * 0.10f;
            if (H.stalled != 0) qy += I.y * 0.9f * (H.stallSide * math.radians(5.6f) - yaw); if (push) qy += I.y * 1.2f * (math.clamp(c.rudder, -1, 1) * math.radians(5) - yaw);
            // heel: wind on the sails (spilled when pressed too hard) and the outward lean of a turn
            float hm = (heelM + wsd * (k.D * 0.9f)) * k.heelGain, hc = mk * g * math.max(0.35f, gm) * 0.42f; hm = push ? 0 : hc * math.tanh(hm / hc); hm += mk * math.clamp(vf * yaw, -1.2f, 1.2f) * 0.45f * cg.y * 0.5f * -1;
            float heel = -math.asin(math.clamp(sx.y, -1, 1)), rollRate = -math.dot(M.angVel, fwd); // + = starboard down
            float qr = -hm; { float kRoll = mk * g * gm, w = 2 * 0.15f * math.sqrt(kRoll * I.z) * math.max(0.25f, afloat); qr += w * rollRate; if (fs > 0) qr += -mk * g * fs * math.sin(heel) * 0.8f; float ex = math.abs(heel) - 0.50f; if (ex > 0 && Dm.hull > 0.001f && ff < 0.7f) qr += math.sign(heel) * mk * g * 1.6f * ex; }
            Q += fwd * qr; Q += stb * (2 * 0.10f * math.sqrt(mk * g * k.L * k.L / 14 * I.x) * -math.dot(M.angVel, stb)); Q.y += qy;
            float3 acc = 0;

            // --- crew pushes the ship off -----------------------------------------------------------------------------------------------------------
            if (push) { float2 pd = math.normalize(c.pushDir), dv = pd * 0.8f * math.saturate(c.push) - (M.vel.xz - env.current); acc.xz += math.clamp(dv * 1.2f, -0.16f, 0.16f) + pd * (T.groundForce > 0 ? 0.05f : 0); }

            // --- anchor -----------------------------------------------------------------------------------------------------------------------------------
            T.ropeLoad = 0; float3 bowP = M.pos + math.mul(R, new float3(0, k.D, k.bowZ)); float bowDepth = math.max(0.5f, h[blocks - 1].x - env.map.Height(ox + bowP.x, oz + bowP.z));
            if (c.anchor && !push && bowDepth < 48) { if (M.anchorOut <= 0) M.anchorPos = new float3(bowP.x, -bowDepth, bowP.z); M.anchorOut = math.min(1, M.anchorOut + dt / (3 + bowDepth * 0.12f)); } else M.anchorOut = math.max(0, M.anchorOut - dt / (push ? 1.5f : 6));
            if (M.anchorOut > 0.2f)
            {
                float D = math.max(1, h[blocks - 1].x - M.anchorPos.y), rope = math.min(D * 5 + 14, 130) * M.anchorOut, slack = math.sqrt(math.max(1, rope * rope - D * D)) * 0.72f; float2 to = M.anchorPos.xz - bowP.xz; float d = math.length(to); to /= math.max(d, 0.01f);
                float2 vb = (M.vel + math.cross(M.angVel, bowP - pc)).xz; float e = d - slack, scope = rope / D, holdF = mk * 0.42f * math.saturate((scope - 0.9f) / 3.2f), ten = mk * 0.0015f * math.min(d, slack) / slack;
                if (e > 0) ten += mk * (0.06f * e + 0.28f * math.max(0, -math.dot(vb, to))); if (ten > holdF) { M.anchorPos.xz -= to * math.min((ten - holdF) / (mk * 0.06f), 3 * dt); M.anchorPos.y = math.min(M.anchorPos.y, env.map.Height(ox + M.anchorPos.x, oz + M.anchorPos.z)); ten = holdF; }
                acc.xz += to * (ten / mk); Q.y += (to.x * fwd.z - to.y * fwd.x) * ten * k.bowZ * 0.8f; T.ropeLoad = math.max(T.ropeLoad, ten / math.max(1, holdF)); acc.xz -= (M.vel.xz - env.current) * 0.03f;
            }
            // --- mooring lines ----------------------------------------------------------------------------------------------------------------------------
            if (moored)
            {
                for (int i = 0; i < lineCount; i++)
                {
                    float3 r = math.mul(R, lines[i].ship), p = M.pos + r; float2 to = lines[i].shore.xz - p.xz; float d = math.max(0.05f, math.length(to)), e = d - math.max(0.3f, lines[i].length) * 0.98f; if (e < 0) continue; to /= d; float2 v = (M.vel + math.cross(M.angVel, p - pc)).xz;
                    float ten = math.clamp(mk * (0.8f * e + 1.0f * math.max(0, -math.dot(v, to))), 0, mk * 1.2f); acc.xz += to * (ten / mk); Q.y += (r.z * to.x - r.x * to.y) * ten; T.ropeLoad = math.max(T.ropeLoad, ten / (mk * 0.7f));
                }
                acc.xz -= M.vel.xz * 0.55f; Q.y -= I.y * 0.8f * yaw; fx *= 0.35f; fs2 *= 0.35f;
            }

            // --- integrate ----------------------------------------------------------------------------------------------------------------------------------------
            F += fwd * fx + stb * fs2; float3 im = new float3(1 / (mk * 1.05f), 1 / (mk * 1.8f), 1 / (mk * 1.25f)); // surge, heave, sway added mass
            float af = math.dot(F, fwd) * im.x, asw = math.dot(F, stb) * im.z; acc += fwd * af + stb * asw + new float3(0, F.y * im.y, 0); acc.y = math.clamp(acc.y, -g, 1.2f * g);
            float3x3 Rt = math.transpose(R); float3 ii = 1 / I; float3 v1 = M.vel + acc * dt, w1 = M.angVel + math.mul(R, math.mul(Rt, Q) * ii) * dt; float kk = 1 / (mk * 1.3f);

            // --- contacts: sea bed and quays, solved as velocities so nothing bounces ---------------------------------------------------------------------------------------
            Contact* ct = stackalloc Contact[40]; int nc = 0; float under = 1e3f, hit0 = 0, gnd = 0; float3 hp = 0; bool ground = false, wall = false; H.contactAge += dt; H.groundAge += dt;
            for (int i = 0; i < keelCount; i++)
            {
                if (ground0 < M.pos.y - 40) { under = M.pos.y - ground0; break; }
                float3 r = math.mul(R, keel[i]) + M.pos - pc, p = pc + r; float gh = env.map.Height(ox + p.x, oz + p.z), d = gh - p.y; under = math.min(under, -d); if (d <= 0 || nc >= 24) continue;
                float3 n = env.map.Normal(ox + p.x, oz + p.z); if (n.y < 0.5f) n = math.normalize(new float3(n.x, math.max(0.45f, n.y), n.z)); float3 v = v1 + math.cross(w1, r); float vn = math.dot(v, n);
                float hard = math.max(-vn, 0.42f * math.length(v.xz)); if (hard > hit0) { hit0 = hard; hp = p; } ground = true;
                ct[nc++] = Make(r, n, math.min(0.30f, math.max(0, d * n.y - 0.03f) * 2.2f), push ? 0.02f : 0.42f, kk, R, ii);
            }
            float reach = k.L * 0.5f + 1, hy = h[blocks / 2].x;
            Obstacle* ob = (Obstacle*)env.obstacles.GetUnsafeReadOnlyPtr();
            for (int i = 0; i < env.obstacleCount; i++)
            {
                Obstacle o = ob[i]; float2 dc = M.pos.xz - o.center; float2 od = o.dir, on = new float2(-od.y, od.x); float lx = math.dot(dc, od), ln = math.dot(dc, on);
                if (math.abs(lx) > o.half.x + reach || math.abs(ln) > o.half.y + reach || o.top < M.pos.y + 0.2f) continue; if (math.lengthsq(dc) < f2(0.35f * k.B) && math.abs(math.max(o.half.x, o.half.y) * 2 - k.L) < 0.4f * k.L) continue; // that is this ship itself
                for (int j = 0; j < rimCount && nc < 40; j++)
                {
                    float2 r2 = stb.xz * rim[j].x + fwd.xz * rim[j].y, p = M.pos.xz + r2 - o.center; float a = math.dot(p, od), b = math.dot(p, on), da = o.half.x - math.abs(a), db = o.half.y - math.abs(b); if (da <= 0 || db <= 0) continue;
                    float2 n = da < db ? od * (a < 0 ? -1 : 1) : on * (b < 0 ? -1 : 1); float d = math.min(da, db); Wall(ct, ref nc, r2, n, d, v1, w1, kk, R, ii, push, pc, hy, ref hit0, ref hp, ref wall);
                }
                for (int j = 0; j < 4 && nc < 40; j++)
                {   // corners of the obstacle inside the hull
                    float2 q = o.center + od * (o.half.x * ((j & 1) == 0 ? -1 : 1)) + on * (o.half.y * (j < 2 ? -1 : 1)) - M.pos.xz; float x = math.dot(q, stb.xz), z = math.dot(q, fwd.xz); if (math.abs(z) > k.L * 0.5f || math.abs(x) > k.B * 0.5f) continue; float hb = RimHalf(z), d = hb - math.abs(x); if (d <= 0) continue;
                    float2 n = stb.xz * (x >= 0 ? -1 : 1); float e = k.L * 0.5f - math.abs(z); if (e < d) { n = fwd.xz * (z >= 0 ? -1 : 1); d = e; } Wall(ct, ref nc, q, n, d, v1, w1, kk, R, ii, push, pc, hy, ref hit0, ref hp, ref wall);
                }
            }
            for (int q = 0; q < 8 && nc > 0; q++)
                for (int i = 0; i < nc; i++)
                {
                    ref Contact x = ref ct[i]; float3 v = v1 + math.cross(w1, x.r); float j = (x.bias - math.dot(v, x.n)) * x.kn * 0.9f, o = x.jn; x.jn = math.max(0, o + j); Hit(x.n * (x.jn - o), x.r, ref v1, ref w1, kk, R, ii);
                    float lim = x.mu * x.jn; v = v1 + math.cross(w1, x.r); j = -math.dot(v, x.t1) * x.k1; o = x.j1; x.j1 = math.clamp(o + j, -lim, lim); Hit(x.t1 * (x.j1 - o), x.r, ref v1, ref w1, kk, R, ii);
                    v = v1 + math.cross(w1, x.r); j = -math.dot(v, x.t2) * x.k2; o = x.j2; x.j2 = math.clamp(o + j, -lim, lim); Hit(x.t2 * (x.j2 - o), x.r, ref v1, ref w1, kk, R, ii);
                }
            for (int i = 0; i < nc; i++) if (ct[i].n.y > 0.1f) gnd += ct[i].jn / dt; T.impact = 0;
            if (ground) { if (H.groundAge > 2 || (H.groundAge > 0.5f && hit0 > 1.5f)) { T.impact = hit0; T.impactPoint = hp; } H.groundAge = 0; w1 *= 1 - 0.8f * dt; }
            if (wall) { if (H.contactAge > 1.2f || (H.contactAge > 0.4f && hit0 > 1)) { T.impact = math.max(T.impact, hit0); T.impactPoint = hp; } H.contactAge = 0; }
            T.aground = H.groundAge < 0.6f && (gnd > mk * 0.02f || (T.aground && H.groundAge < 0.3f)); T.groundForce = math.lerp(T.groundForce, gnd, 0.1f); if (gnd <= 0 && T.groundForce < 1) T.groundForce = 0; T.underKeel = under;

            // calm water at rest: kill the last trembling
            if (moored && math.lengthsq(v1.xz) < 1e-4f) v1.xz *= 1 - 2 * dt; w1 = math.clamp(w1, -1.2f, 1.2f); v1 = math.clamp(v1, -20, 20);
            M.vel = v1; M.angVel = w1; pc += v1 * dt; float wl = math.length(w1); if (wl > 1e-7f) M.rot = math.normalize(math.mul(quaternion.AxisAngle(w1 / wl, wl * dt), M.rot)); M.pos = pc - math.mul(M.rot, cg);

            // --- water inside -----------------------------------------------------------------------------------------------------------------------------------------------
            float leak = math.max(0, Dm.leakRate) + (Dm.hull < 0.35f ? k.mRef * 0.00012f * (0.35f - Dm.hull) / 0.35f : 0); bool lost = Dm.hull <= 0.001f; if (lost) leak += k.mRef * 0.006f;
            float low = math.saturate((0.12f * k.D - free) / (0.12f * k.D)); leak += low * k.mRef * 0.007f; H.deck = math.lerp(H.deck, math.saturate(over * 3), over > 0 ? dt * 6 : dt * 0.5f); if (over > 0.12f) leak += over * k.mRef * 0.0006f;
            M.flood = math.clamp(M.flood + (leak - (M.flood > 0 && !lost ? Dm.pump + 0.004f : 0)) * dt, 0, math.max(1, Rho * k.volume * 1.10f - dry));

            // --- report ----------------------------------------------------------------------------------------------------------------------------------------------------------
            fwd = math.mul(M.rot, new float3(0, 0, 1)); sx = math.mul(M.rot, new float3(1, 0, 0)); T.speed = math.length(vw); T.forward = vf; T.leeway = vs; T.heel = math.degrees(-math.asin(math.clamp(sx.y, -1, 1))); T.trim = math.degrees(math.asin(math.clamp(fwd.y, -1, 1))); T.draft = H.draft;
            T.apparentSpeed = aws; T.apparentAngle = math.degrees(awa); T.drive = fx; T.side = fs2; T.turnRate = math.degrees(M.angVel.y); T.slam = math.max(math.saturate(slam), T.slam - dt * 1.5f); T.deckWet = H.deck; T.metacentre = H.gm;
            T.sailStress = carrying > 0 ? M.sailSet * f2(math.lerp(aws, ws, 0.5f) / 12.6f) : 0; H.warm = 1;
        }
        /// <summary>On a dead run a boom stays on its side until the wind is clearly on the other.</summary>
        static float Gybe(int kind, float yard, float awa, float side) => kind != 0 && math.abs(awa) > 2.75f && math.abs(yard) > 0.3f ? math.sign(yard) : side;
        static float f2(float x) => x * x;
        float RimHalf(float z)
        {   // the first half of rim is the starboard side from stern to bow
            int n = rimCount / 2; for (int i = 0; i < n - 1; i++) if (z <= rim[i + 1].y) return math.lerp(rim[i].x, rim[i + 1].x, math.saturate((z - rim[i].y) / math.max(0.01f, rim[i + 1].y - rim[i].y))); return rim[n - 1].x;
        }
        static void Wall(Contact* ct, ref int nc, float2 r2, float2 n, float d, float3 v1, float3 w1, float kk, in float3x3 R, float3 ii, bool push, float3 pc, float hy, ref float hit0, ref float3 hp, ref bool wall)
        {
            float3 r = new float3(r2.x, 0, r2.y), n3 = new float3(n.x, 0, n.y); float3 v = v1 + new float3(w1.y * r2.y, 0, -w1.y * r2.x); float vn = -math.dot(v, n3); if (vn > hit0) { hit0 = vn; hp = new float3(pc.x + r2.x, hy, pc.z + r2.y); } wall = true;
            ct[nc++] = Make(r, n3, math.min(0.45f, math.max(0, d - 0.02f) * 2.5f), push ? 0.02f : 0.12f, kk, R, ii);
        }
        static Contact Make(float3 r, float3 n, float bias, float mu, float kk, in float3x3 R, float3 ii)
        {
            var c = new Contact { r = r, n = n, bias = bias, mu = mu }; c.t1 = math.normalize(math.cross(n, math.abs(n.z) < 0.9f ? new float3(0, 0, 1) : new float3(1, 0, 0))); c.t2 = math.cross(n, c.t1);
            c.kn = Eff(r, n, kk, R, ii); c.k1 = Eff(r, c.t1, kk, R, ii); c.k2 = Eff(r, c.t2, kk, R, ii); return c;
        }
        static float Eff(float3 r, float3 n, float kk, in float3x3 R, float3 ii) { float3 a = math.cross(r, n), b = math.mul(math.transpose(R), a); return 1 / (kk + math.dot(b * ii, b)); }
        static void Hit(float3 j, float3 r, ref float3 v, ref float3 w, float kk, in float3x3 R, float3 ii) { v += j * kk; w += math.mul(R, math.mul(math.transpose(R), math.cross(r, j)) * ii); }
    }
}
