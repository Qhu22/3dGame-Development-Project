using System;
using System.Collections;
using System.Collections.Generic;
using Unity.Mathematics;
using UnityEngine;
using Voyage.Physics;
using Voyage.Ports;
using Voyage.Ships;
using Voyage.Sim;

namespace Voyage.Game
{
    /// <summary>The running order of the game: title, sailing, docking, walking ashore, resting, saving, being rescued.</summary>
    [DefaultExecutionOrder(-180)]
    public sealed class GameFlow : MonoBehaviour, IGameFlow
    {
        public static GameFlow I { get; private set; }
        float want = 1, now = 1, limit = 12, checkT, saveT, syncT, stuckT, sinkT; string why = ""; bool paused, busy; double sailedFrom; string prompt;
        float lastHull, lastSails; int lastCrew; readonly List<(double2 p, float b, float t)> safe = new List<(double2, float, float)>(); float safeT;
        public PortDef NearPort { get; private set; } public double NearDist { get; private set; } public bool CanDock { get; private set; }
        public IReadOnlyList<double2> Route => PlayerHelm.Route;
        public bool AutoSail { get => PlayerHelm.Auto; set => PlayerHelm.Auto = value && PlayerHelm.Route.Count > 1; }
        public float Travel { get => want; set => want = value >= 12 ? 12 : value >= 4 ? 4 : 1; }
        /// <summary>Speed-up in effect right now; follows Travel smoothly and never above TravelMax.</summary>
        public float TravelNow => now;
        public float TravelMax => limit; public string TravelWhy => why;
        public bool Paused { get => paused; set => paused = value; }
        /// <summary>Waves, people and ships stand still.</summary>
        public bool Frozen => paused || (Ui.I != null && Ui.I.AnyOpen && Bus.Mode != GameMode.Docked && Bus.Mode != GameMode.Title);

        void OnEnable() { I = this; Flow.I = this; Clock.DayPassed += OnDay; Bus.On += OnEvent; Supply.DaysTo = DaysTo; }
        void OnDisable() { Clock.DayPassed -= OnDay; Bus.On -= OnEvent; Time.timeScale = 1; if (I == this) { I = null; Flow.I = null; } }

        // ---------------------------------------------------------------- starting
        public void ShowTitle()
        {
            StopAllCoroutines(); busy = false; paused = false; Leave(); G.S = null; Bus.SetMode(GameMode.Title); want = now = 1; StartCoroutine(TitleScene());
        }
        IEnumerator TitleScene()
        {
            var p = PortDb.Get("lisbon") ?? PortDb.All[0]; Clock.Day = 160; Clock.Hour = 18.3f; var c = p.ToMap(0, 0); WorldSpace.Teleport(c.x, c.y); View.Focus = Vector3.zero; bool ok = false; PortManager.I.Ensure(p.id, _ => ok = true); float t = 0; while (!ok && t < 20) { t += Time.unscaledDeltaTime; yield return null; }
            var s = SpawnPlayer("caravel", p.ToMap(-30, 62), p.heading + 78, null); s.Ctl.anchor = true; Ui.I?.ShowHud(false); Ui.I?.ShowTitle(true); Ui.I?.Fade(0, 1.2f);
            var rig = CameraRig.I; rig.Mode = CamMode.Cinematic; rig.Target = s.transform; float a = 0;
            while (Bus.Mode == GameMode.Title) { a += Time.unscaledDeltaTime * 0.012f; double u = 150 * math.sin(a) + 40, v = 175 + 25 * math.cos(a * 0.7f); var q = p.ToMap(u, v); rig.CinePos = WorldSpace.ToScene(q.x, q.y, 17); var l = p.ToMap(-20, -20); rig.CineLook = WorldSpace.ToScene(l.x, l.y, 13); rig.CineFov = 46; yield return null; }
        }
        public void NewGame(string captain, int difficulty)
        {
            Options.I.difficulty = difficulty; var s = SaveFile.NewState(string.IsNullOrWhiteSpace(captain) ? "선장" : captain.Trim(), difficulty); s.dockedPort = s.dockedPort ?? G.D.Story.startPort; Begin(s, true);
        }
        public void Continue(string slot) { var r = SaveFile.Read(slot); if (!r.Ok) { Bus.Toast(r.Why ?? "저장 파일을 열지 못했습니다", ToastKind.Bad); return; } Begin(G.S, false); }
        public void Begin(GameState s, bool fresh) { StopAllCoroutines(); StartCoroutine(BeginCo(s, fresh)); }
        IEnumerator BeginCo(GameState s, bool fresh)
        {
            busy = true; paused = false; Ui.I?.CloseAll(); Ui.I?.Fade(1, 0.35f); yield return new WaitForSecondsRealtime(0.4f); Ui.I?.ShowTitle(false); Leave(); G.S = s; Bus.SetMode(GameMode.Cutscene);
            Clock.Day = s.day; Clock.Hour = s.hour; want = now = 1; PlayerHelm.SetRoute(null); PlayerHelm.SailOrder = 0; safe.Clear(); Ui.I?.Loading("항해 준비 중", 0.3f);
            var port = PortDb.Get(s.dockedPort); double2 at = port != null ? port.Pos : new double2(s.x, s.z); if (port == null && !Nav.Navigable(at.x, at.y)) { port = PortDb.Nearest(at.x, at.y, out _); s.dockedPort = port.id; at = port.Pos; }
            WorldSpace.Teleport(at.x, at.y); View.Focus = Vector3.zero; var ship = SpawnPlayer(s.ship.id, at, s.heading, LookOf(s)); Story.Begin();
            if (port != null) { PortRuntime rt = null; PortManager.I.Ensure(port.id, r => rt = r); float t = 0; while (rt == null && t < 25) { t += Time.unscaledDeltaTime; yield return null; } if (rt) Moor(rt); Ui.I?.Loading(null, -1); CamHarbour(port); Bus.SetMode(GameMode.Docked); }
            else { yield return null; Ui.I?.Loading(null, -1); CameraRig.I.Mode = CamMode.Orbit; CameraRig.I.Follow(ship.transform, 42, s.heading + 14); Bus.SetMode(GameMode.Sailing); PlayerHelm.SailOrder = 0.4f; if (!string.IsNullOrEmpty(s.course)) SetCourse(s.course); }
            Ui.I?.ShowHud(true); Ui.I?.Fade(0, 0.8f); busy = false; if (!fresh) Bus.Fire(Ev.Loaded); yield return new WaitForSecondsRealtime(0.5f); if (port != null) AfterArrival(port, fresh);
        }
        void Leave() { if (Captain.I) Destroy(Captain.I.gameObject); foreach (var s in Ship.All.ToArray()) if (s) Destroy(s.gameObject); Ship.Player = null; }
        static ShipLook LookOf(GameState s) => new ShipLook { nation = s.ship.flag, emblem = s.ship.emblem };
        Ship SpawnPlayer(string id, double2 at, float bearing, ShipLook look)
        {
            if (Ship.Player) Destroy(Ship.Player.gameObject); var s = Ship.Spawn(id, at.x, at.y, bearing, look ?? new ShipLook(), true); s.DisplayName = G.S != null ? G.S.ship.name : "바다제비"; Push(s); return s;
        }

        // ---------------------------------------------------------------- state <-> ship
        /// <summary>Copies the saved state onto the ship: load, strength, crew, guns.</summary>
        void Push(Ship s)
        {
            var g = G.S; if (g == null || !s) return; float cargo = 0; foreach (var l in g.cargo) cargo += l.tons; var gun = G.D.Part(g.ship.gunPart); int guns = gun != null ? gun.guns : math.min(4, s.Spec.gunsMax);
            s.Hull = g.ship.hull; s.Sails = g.ship.sails; s.Crew = g.crew; s.CrewFull = math.max(s.Spec.crewMin, g.crew); s.GunsPerSide = guns / 2; s.Nation = g.ship.flag; s.DisplayName = g.ship.name; lastHull = s.Hull; lastSails = s.Sails; lastCrew = s.Crew;
            s.Body.Load = new ShipLoad { cargo = cargo, supplies = g.water + g.food + g.fresh + g.timber + (g.shot + g.powder) * 0.006f, guns = guns * s.Spec.gunMass, crew = g.crew };
            s.Body.Damage.hull = g.ship.hull / 100f; s.Body.Damage.sailA = math.max(0.05f, g.ship.sails / 100f); s.Body.Damage.pump = 0.004f * g.crew * CrewOps.Handling; if (s.View) { s.View.CargoShown = cargo / math.max(1, s.Spec.cargoMax); s.View.CrewShown = math.min(30, g.crew); }
        }
        /// <summary>Takes over what happened to the ship (hits, groundings) since the last call, then pushes the result back.</summary>
        void Sync()
        {
            var s = Ship.Player; var g = G.S; if (!s || g == null) return; g.ship.hull = math.clamp(g.ship.hull + s.Hull - lastHull, 0, 100); g.ship.sails = math.clamp(g.ship.sails + s.Sails - lastSails, 0, 100); g.crew = math.max(0, g.crew + s.Crew - lastCrew); g.ship.flood = s.Body.M.flood;
            if (g.dockedPort == null) { var p = s.MapPos; g.x = p.x; g.z = p.y; g.heading = s.Heading; } g.day = Clock.Day; g.hour = Clock.Hour; Push(s);
        }
        public void ShipChanged()
        {
            if (G.S == null) return; var s = Ship.Player; if (s && s.DefId != G.S.ship.id) { lastHull = s.Hull; lastSails = s.Sails; lastCrew = s.Crew; var n = SpawnPlayer(G.S.ship.id, s.MapPos, s.Heading, LookOf(G.S)); if (G.S.dockedPort != null && PortManager.I.Current) Moor(PortManager.I.Current); CameraRig.I.Target = n.transform; }
            else if (s) { lastHull = s.Hull; lastSails = s.Sails; lastCrew = s.Crew; if (s.Body.M.flood > 0 && G.S.ship.hull > 99) s.Body.M.flood = 0; Push(s); }
        }

        // ---------------------------------------------------------------- every frame
        void Update()
        {
            float dt = Time.unscaledDeltaTime; Time.timeScale = Frozen ? 0 : 1; var mode = Bus.Mode; bool open = Ui.I != null && Ui.I.AnyOpen; Clock.Paused = Frozen || mode == GameMode.Title || mode == GameMode.Cutscene || (mode == GameMode.Docked && open);
            if (mode == GameMode.Title || G.S == null) { EnvSystem.Travel = 1; return; }
            G.S.playSeconds += dt; if (!open && !busy) { if (Controls.Down(Act.Pause)) Ui.I?.OpenPause(); else if (Controls.Down(Act.Map)) Ui.I?.OpenMap(); else if (Controls.Down(Act.Journal)) Ui.I?.OpenJournal(); }
            bool sea = mode == GameMode.Sailing || mode == GameMode.Battle; if (sea && !Frozen) { if (Controls.Down(Act.TravelFaster)) Step(1); if (Controls.Down(Act.TravelSlower)) Step(-1); }
            if ((checkT -= dt) <= 0) { checkT = 0.2f; Look(sea); }
            now = sea ? Mathf.MoveTowards(now, math.min(want, limit), Time.deltaTime * (limit < now ? 14 : 5)) : 1; EnvSystem.Travel = now; Clock.Tick(Time.deltaTime, sea ? now : 0.25f);
            var s = Ship.Player; if (sea && s && now > 1.01f) { var v = s.Body.M.vel; v.y = 0; WorldSpace.Scroll(-(Vector3)(v * ((now - 1) * Time.deltaTime))); }
            foreach (var o in Ship.All) o.Scale4Travel = now;
            if ((syncT -= dt) <= 0) { syncT = 1; Sync(); } if (sea && !Frozen) AtSea(s, Time.deltaTime);
            Prompt(mode, open || busy);
        }
        void Step(int d) { float a = want; want = d > 0 ? (want < 4 ? 4 : 12) : (want > 4 ? 4 : 1); if (want != a) Bus.Toast(want == 1 ? "보통 속도로 항해합니다" : $"항해 속도 ×{want:0}" + (limit < want ? " · " + why : "")); }
        /// <summary>Works out how much fast travel is safe here: along the way ahead the sea must be wide enough for a few seconds.</summary>
        void Look(bool sea)
        {
            var s = Ship.Player; if (!s || G.S == null) return; var me = s.MapPos; NearPort = PortDb.Nearest(me.x, me.y, out var nd); NearDist = nd; var l = NearPort.ToLocal(me.x, me.y); CanDock = Bus.Mode == GameMode.Sailing && math.abs(l.x) < NearPort.halfQuay + 50 && l.y > -10 && l.y < 150;
            if (Bus.Mode == GameMode.Sailing && nd < 900 && !G.S.Port(NearPort.id).sighted) { G.S.Port(NearPort.id).sighted = true; Bus.Fire(Ev.PortSighted, NearPort.id); }
            if (!sea) return; limit = 12; why = "";
            if (Bus.Mode == GameMode.Battle) { limit = 1; why = "전투 중입니다"; return; }
            foreach (var o in Ship.All) if (o != s && !o.Sinking) { double d = math.length(o.MapPos - me); if (o.Hostile && d < 1400) { limit = 1; why = "적선이 가까이 있습니다"; return; } if (d < 260 && limit > 4) { limit = 4; why = "다른 배가 가까이 있습니다"; } }
            if (s.Body.T.aground) { limit = 1; why = "배가 바닥에 닿았습니다"; return; } if (Env.Storm > 0.6f && limit > 4) { limit = 4; why = "폭풍 속입니다"; }
            float sp = math.max(2.5f, s.Speed); var dir = (double2)math.normalizesafe(s.Body.M.vel.xz, Geo.Dir(s.Heading)); float[] tries = { 12, 9, 6, 4, 2.5f }; float got = 1;
            foreach (float m in tries) { if (m > limit) continue; bool ok = true; for (int i = 0; i <= 8 && ok; i++) { double2 p = Ahead(me, dir, sp * m * 4.5f * i / 8f); ok = -MapData.I.Coast(p.x, p.y) > 45 + m * 11; } if (ok) { got = m; break; } }
            if (got < limit) { limit = got; why = "육지가 가깝습니다"; } if (nd < 330 && limit > 1) { limit = 1; why = "항구에 다가가고 있습니다"; }
        }
        static double2 Ahead(double2 me, double2 dir, float dist)
        {
            if (!PlayerHelm.Auto || PlayerHelm.Route.Count < 2) return me + dir * dist; var r = PlayerHelm.Route; int i = r.IndexOf(PlayerHelm.NextPoint); var p = me; double left = dist;
            for (; i >= 0 && i < r.Count; i++) { double d = math.length(r[i] - p); if (d >= left) return p + (r[i] - p) * (left / math.max(d, 1e-3)); left -= d; p = r[i]; } return p;
        }
        void AtSea(Ship s, float dt)
        {
            if (!s) return; var t = s.Body.T;
            if (t.impact > 1.2f) { float dmg = math.min(12, (t.impact - 1.2f) * 3.2f); s.Hull = math.max(4, s.Hull - dmg); if (dmg > 2) Bus.Toast(t.aground ? "암초에 부딪혔습니다" : "충돌했습니다", ToastKind.Bad); s.Body.T.impact = 0; }
            if ((safeT -= dt) <= 0) { safeT = 10; var p = s.MapPos; if (!t.aground && -MapData.I.Coast(p.x, p.y) > 70 && math.abs(t.heel) < 20 && now < 1.5f || safe.Count == 0 && Nav.Navigable(p.x, p.y)) { safe.Add((p, s.Heading, Time.time)); if (safe.Count > 6) safe.RemoveAt(0); } }
            stuckT = t.aground && s.Speed < 0.25f ? stuckT + dt : 0; if (stuckT > 20) { stuckT = -60; Bus.Toast($"빠져나오기 어려우면 [{Controls.KeyName(Act.PushOff)}] 밀어내기나 메뉴의 구조 요청을 쓰세요", ToastKind.Warn); }
            bool calm = Bus.Mode == GameMode.Sailing && s.Hull > 25 && !t.aground && s.Body.M.flood < 4 && !(Ui.I != null && Ui.I.AnyOpen); if ((saveT += dt) > 120 && calm) { saveT = 0; Save("auto"); }
            sinkT = s.Hull <= 0.01f || s.Sinking ? sinkT + dt : 0; if (sinkT > 0 && !busy) StartCoroutine(Sink(s));
        }
        void Prompt(GameMode mode, bool hidden)
        {
            string k = null, t = null; Action act = null; string e = Controls.KeyName(Act.Interact); var s = Ship.Player;
            if (!hidden && mode == GameMode.Sailing && CanDock && s) { if (s.Speed < 3.2f) { k = e; t = NearPort.ko + "에 정박하기"; act = () => StartCoroutine(Dock(NearPort)); } else { k = ""; t = $"정박하려면 돛을 줄이세요  {s.Speed / 0.9f:0.0} / {3.2f / 0.9f:0.0}노트"; } }
            else if (!hidden && mode == GameMode.Ashore && Captain.I) { var c = Captain.I; if (c.Near != null) { k = e; t = c.Near.name + " 들어가기"; act = () => Enter(c.Near); } else if (c.NearShip) { k = e; t = "배로 돌아가기"; act = BackAboard; } }
            string key = t == null ? null : k + "|" + t; if (key != prompt) { prompt = key; Ui.I?.Prompt(k, t); } if (act != null && Controls.Down(Act.Interact)) act();
        }

        // ---------------------------------------------------------------- ports
        void Moor(PortRuntime rt)
        {
            var s = Ship.Player; if (!s) return; var w = rt.World(rt.Berth); float b = rt.Def.heading + rt.BerthTurn; s.Body.Moorings.Clear(); s.Body.Reset(new float2(w.x, w.z), b); s.Ctl = new ShipControls { autoTrim = true }; PlayerHelm.SailOrder = 0; s.Snap();
            float L = s.Spec.length * 0.44f, side = Vector3.Dot(s.transform.right, -rt.transform.forward) > 0 ? 1 : -1; foreach (float z in new[] { -L, -L * 0.35f, L * 0.35f, L }) { var from = new float3(side * s.Spec.beam * 0.45f, s.Spec.depth, z); var at = (float3)s.transform.TransformPoint(from); var shore = (float3)rt.transform.InverseTransformPoint(at); shore = rt.World(new Vector3(shore.x + math.sign(z) * 2.5f, 2.6f, -1.2f)); s.Body.Moorings.Add(new Mooring { ship = from, shore = shore, length = math.length(shore - at) + 0.25f }); }
        }
        void CamHarbour(PortDef p) { var r = CameraRig.I; r.Mode = CamMode.Orbit; if (Ship.Player) r.Follow(Ship.Player.transform, 46, p.heading + 180 - 32); r.Pitch = 17; }
        IEnumerator Dock(PortDef p)
        {
            if (busy) yield break; if (!Fame.Welcome(p.id, out var w) && w != null) Bus.Toast(w, ToastKind.Warn); busy = true; PlayerHelm.Auto = false; PlayerHelm.SailOrder = 0; Bus.SetMode(GameMode.Cutscene); Ui.I?.Prompt(null, null); PortRuntime rt = null; PortManager.I.Ensure(p.id, r => rt = r); float t = 0; while (rt == null && t < 15) { t += Time.unscaledDeltaTime; yield return null; }
            if (rt == null) { Bus.Toast("항구를 준비하지 못했습니다. 잠시 뒤 다시 시도하세요", ToastKind.Bad); Bus.SetMode(GameMode.Sailing); busy = false; yield break; }
            var s = Ship.Player; Vector3 a = s.transform.position, b = rt.World(rt.Berth); float ha = s.Heading, hb = p.heading + rt.BerthTurn; if (math.abs(Geo.DeltaDeg(ha, hb)) > 100) hb += 180; rt.BerthTurn = Geo.DeltaDeg(p.heading, hb); float dur = math.clamp((b - a).magnitude / 14f, 2.5f, 6f);
            for (t = 0; t < 1; t += Time.deltaTime / dur) { float k = math.smoothstep(0, 1, t); var q = Vector3.Lerp(a, b, k); s.Body.M.pos.x = q.x; s.Body.M.pos.z = q.z; s.Body.M.vel = 0; s.Body.M.angVel = 0; s.Body.M.rot = quaternion.RotateY(math.radians(ha + Geo.DeltaDeg(ha, hb) * k)); yield return new WaitForFixedUpdate(); }
            Sync(); Moor(rt); G.S.dockedPort = p.id; Clock.Advance(0.02); CamHarbour(p); Bus.SetMode(GameMode.Docked); busy = false; AfterArrival(p, false);
        }
        void AfterArrival(PortDef p, bool fresh)
        {
            var st = G.S.Port(p.id); bool first = !st.visited; st.sighted = st.visited = true; st.visits++; st.lastVisit = Clock.Day; if (G.S.course == p.id) ClearCourse(); Market.Record(p.id); Bus.Fire(Ev.PortEntered, p.id, first ? "first" : null); var n = G.D.Nation(p.nation); Ui.I?.Banner(p.ko, (n != null ? n.name + " · " : "") + Clock.Today, 3.5f);
            foreach (var line in Jobs.Deliver(p.id)) Bus.Toast(line, ToastKind.Good); Save("auto"); Speak(p.id, null, () => Ui.I?.OpenPort(p.id, FacilityKind.Harbor));
        }
        /// <summary>Plays the dialogue waiting at a place, then goes on.</summary>
        void Speak(string port, FacilityKind? place, Action then) { var d = Story.Pending(port, place); if (d == null || Ui.I == null) { then?.Invoke(); return; } Ui.I.Talk(d, last => { Story.Spoken(d.id, last); Speak(port, place, then); }); }
        void Enter(Facility f) { Bus.Fire(Ev.FacilityEntered, G.S.dockedPort, f.kind.ToString()); Speak(G.S.dockedPort, f.kind, () => { if (f.kind != FacilityKind.Square) Ui.I?.OpenPort(G.S.dockedPort, f.kind); }); }
        public void Undock() { if (!busy && G.S?.dockedPort != null) StartCoroutine(UndockCo()); }
        IEnumerator UndockCo()
        {
            busy = true; Ui.I?.CloseAll(); Save("auto"); Bus.SetMode(GameMode.Cutscene); Ui.I?.Fade(1, 0.5f); yield return new WaitForSecondsRealtime(0.55f); if (Captain.I) Destroy(Captain.I.gameObject); var p = PortDb.Get(G.S.dockedPort); G.S.dockedPort = null; var s = Ship.Player; s.Body.Moorings.Clear();
            var at = p.ToMap(0, 78); float best = p.heading; var w = WorldSpace.ToScene(at.x, at.y); s.Body.Reset(new float2(w.x, w.z), best); s.Snap(); Push(s); s.Ctl.anchor = false; PlayerHelm.SailOrder = 0.35f; CameraRig.I.Mode = CamMode.Orbit; CameraRig.I.Follow(s.transform, 44, best + 12); Bus.SetMode(GameMode.Sailing); Bus.Fire(Ev.PortLeft, p.id);
            if (!string.IsNullOrEmpty(G.S.course)) SetCourse(G.S.course); Ui.I?.Fade(0, 0.7f); saveT = 60; busy = false;
        }
        public void GoAshore()
        {
            if (busy || G.S?.dockedPort == null || !PortManager.I.Current) return; Ui.I?.CloseAll(); var rt = PortManager.I.Current; if (!Captain.I) Captain.Spawn(rt); var r = CameraRig.I; r.Mode = CamMode.Walk; r.Follow(Captain.I.transform, 4.6f, rt.Def.heading + 180); r.Pitch = 12; Bus.SetMode(GameMode.Ashore);
        }
        public void BackAboard() { if (Captain.I) Destroy(Captain.I.gameObject); var p = PortDb.Get(G.S.dockedPort); CamHarbour(p); Bus.SetMode(GameMode.Docked); Ui.I?.OpenPort(p.id, FacilityKind.Harbor); }

        // ---------------------------------------------------------------- course
        public void SetCourse(string portId) { var p = PortDb.Get(portId); if (p == null) return; G.S.course = portId; var q = p.ToMap(0, 105); Plot(q, p.ko); }
        public void SetCourse(double x, double z) { G.S.course = null; Plot(new double2(x, z), "표시한 곳"); }
        void Plot(double2 to, string name)
        {
            if (G.S.dockedPort != null || !Ship.Player) { PlayerHelm.SetRoute(null); return; }
            Nav.Find(Ship.Player.MapPos, to, r => { if (r == null) { Bus.Toast("바닷길을 찾지 못했습니다. 직접 조종하세요", ToastKind.Warn); return; } bool auto = PlayerHelm.Auto; PlayerHelm.SetRoute(r); PlayerHelm.Auto = auto; Bus.Toast($"{name}까지 {Nav.Length(r) / 1000:0.0}km · [{Controls.KeyName(Act.AutoSail)}] 자동 항해"); });
        }
        public void ClearCourse() { if (G.S != null) G.S.course = null; PlayerHelm.SetRoute(null); }
        float DaysTo(string port) { var p = PortDb.Get(port); if (p == null || G.S == null) return 0; var me = G.S.dockedPort != null ? PortDb.Get(G.S.dockedPort).Pos : Ship.Player ? Ship.Player.MapPos : new double2(G.S.x, G.S.z); return (float)(math.length(p.Pos - me) * 1.35 / 5.5 / Clock.SecondsPerDay) + 0.3f; }

        // ---------------------------------------------------------------- days, saving, trouble
        void OnDay(int day) { if (G.S == null || Bus.Mode == GameMode.Title) return; G.S.day = day; bool sea = G.S.dockedPort == null; foreach (var l in CrewOps.Daily(sea)) { G.S.Note(l); Bus.Toast(l); } Bus.Fire(Ev.DayPassed, n: day); if (Ship.Player) Push(Ship.Player); }
        void OnEvent(GameEvent e)
        {
            if (e.Id == Ev.BattleStarted) { want = 1; Bus.SetMode(GameMode.Battle); } else if ((e.Id == Ev.BattleWon || e.Id == Ev.BattleEscaped || e.Id == Ev.BattleLost) && Bus.Mode == GameMode.Battle) { Bus.SetMode(GameMode.Sailing); saveT = 100; }
            else if (e.Id == Ev.GoodsBought || e.Id == Ev.GoodsSold || e.Id == Ev.SuppliesBought || e.Id == Ev.CrewHired || e.Id == Ev.CrewLost) { if (Ship.Player) { lastCrew = Ship.Player.Crew; Push(Ship.Player); } }
        }
        public void SaveNow(string slot) { if (Bus.Mode == GameMode.Battle) { Bus.Toast("전투 중에는 저장할 수 없습니다", ToastKind.Warn); return; } var r = Save(slot); Bus.Toast(r.Ok ? "저장했습니다" : r.Why ?? "저장하지 못했습니다", r.Ok ? ToastKind.Good : ToastKind.Bad); }
        Result Save(string slot) { if (G.S == null) return Result.No("진행 중인 게임이 없습니다"); Sync(); G.S.savedAt = DateTime.Now.ToString("yyyy-MM-dd HH:mm"); var r = SaveFile.Write(slot); if (r.Ok) Bus.Fire(Ev.Saved, slot); return r; }
        public void QuitToTitle() { if (G.S != null && Bus.Mode != GameMode.Battle) Save("auto"); Ui.I?.CloseAll(); Ui.I?.Fade(1, 0.4f, ShowTitle); if (Ui.I == null) ShowTitle(); }
        public void QuitGame()
        {
            if (G.S != null && Bus.Mode != GameMode.Battle) Save("auto");
#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
#else
            Application.Quit();
#endif
        }
        public void Rest(int days, Action done) => StartCoroutine(RestCo(days, done));
        IEnumerator RestCo(int days, Action done) { busy = true; Ui.I?.Fade(1, 0.4f); yield return new WaitForSecondsRealtime(0.5f); Clock.Advance(days); Clock.Hour = 7.2f; if (G.S.dockedPort != null) Market.Record(G.S.dockedPort); Ui.I?.Fade(0, 0.6f); busy = false; done?.Invoke(); }
        IEnumerator Sink(Ship s)
        {
            busy = true; s.Sinking = true; Bus.Fire(Ev.ShipSunk, s.DefId, "player", pos: s.transform.position); Ui.I?.Banner("배가 가라앉습니다", "선원들이 구명정에 오릅니다", 4); yield return new WaitForSeconds(6); Ui.I?.Fade(1, 1.2f); yield return new WaitForSecondsRealtime(1.3f); busy = false; Rescue(RescueKind.LastPort);
        }
        public void Rescue(RescueKind k)
        {
            if (G.S == null || busy) return; var s = Ship.Player; if (k == RescueKind.FreeShip)
            {
                if (Bus.Mode == GameMode.Battle) { Bus.Toast("전투 중에는 쓸 수 없습니다", ToastKind.Warn); return; }
                (double2 p, float b, float t) to = default; for (int i = safe.Count - 1; i >= 0; i--) if (Time.time - safe[i].t > 25 || i == 0) { to = safe[i]; break; } if (to.t == 0 && safe.Count == 0) { k = RescueKind.TowToPort; } else { Clock.Advance(0.25); Place(to.p, to.b); Bus.Toast("안전한 바다로 옮겼습니다", ToastKind.Good); return; }
            }
            bool lost = k == RescueKind.LastPort; string port = null; double best = double.MaxValue; var me = s ? s.MapPos : new double2(G.S.x, G.S.z); foreach (var q in PortDb.All) if (G.S.ports.TryGetValue(q.id, out var ps) && ps.visited) { double d = math.length(q.Pos - me); if (d < best) { best = d; port = q.id; } } port = port ?? G.D.Story.startPort;
            int gold = (int)math.max(0, math.min(G.S.gold - 300, G.S.gold * (lost ? 0.2f : 0.05f))), tons = 0; for (int i = G.S.cargo.Count - 1; i >= 0; i--) { var c = G.S.cargo[i]; int n = lost && c.jobId == null ? c.tons : c.tons / 10; tons += n; c.tons -= n; if (c.tons <= 0) G.S.cargo.RemoveAt(i); }
            int crew = lost ? math.max(0, math.min(G.S.crew * 3 / 10, G.S.crew - (G.D.Ship(G.S.ship.id)?.crewMin ?? 8))) : 0; if (gold > 0) G.Gold(-gold); G.S.crew -= crew; if (lost) { G.S.ship.hull = 40; G.S.ship.sails = math.max(40, G.S.ship.sails); foreach (var j in G.S.jobs) if (j.deadline > 0) j.deadline += 7; } else G.S.ship.hull = math.max(30, G.S.ship.hull);
            G.S.ship.flood = 0; double days = lost ? 7 : 1; for (int i = 0; i < (int)days; i++) { G.S.day += 1; } Clock.Day = G.S.day; G.S.dockedPort = port; G.S.Note(lost ? "배를 잃을 뻔했다. 어선에 구조되어 항구로 돌아왔다." : "항구의 예인선이 배를 끌어 주었다."); var rows = new List<(string, string, int)> { ("돌아온 항구", PortDb.Get(port).ko, 0), ("잃은 화물", tons + "톤", tons > 0 ? -1 : 0), ("잃은 돈", gold.ToString("N0") + "닢", gold > 0 ? -1 : 0), ("잃은 선원", crew + "명", crew > 0 ? -1 : 0), ("지난 날", days + "일", 0), ("배와 이야기", "그대로", 1) };
            var st = G.S; if (Ui.I != null) Ui.I.Report(lost ? "구조되었습니다" : "항구로 예인되었습니다", rows, "항구에서 계속", () => Begin(st, false)); else Begin(st, false);
        }
        void Place(double2 p, float bearing) { WorldSpace.Teleport(p.x, p.y); View.Focus = Vector3.zero; var s = Ship.Player; s.Body.Moorings.Clear(); s.Body.Reset(float2.zero, bearing); s.Ctl.anchor = false; PlayerHelm.SailOrder = 0; s.Snap(); CameraRig.I.SnapNow(); }
    }
}
