using System.Collections.Generic;
using Unity.Mathematics;
using UnityEngine;
using Voyage.Physics;
using Voyage.Ships;
using Voyage.Sim;

namespace Voyage.Game
{
    /// <summary>Turns keys, or the autopilot, into orders for the player's ship.</summary>
    [WorldSystem(320)]
    public sealed class PlayerHelm : MonoBehaviour
    {
        public static float SailOrder; public static List<double2> Route = new List<double2>(); public static bool Auto; static int leg; float tackSide = 1, tackTimer, beat;
        public static void SetRoute(List<double2> r) { Route = r ?? new List<double2>(); leg = Route.Count > 1 ? 1 : 0; Auto = Route.Count > 1; }
        public static double2 NextPoint => leg < Route.Count ? Route[leg] : default;
        void Update()
        {
            var s = Ship.Player; if (!s || Bus.Mode == GameMode.Docked || Bus.Mode == GameMode.Ashore) return;
            float axis = Controls.SailAxis, r = Controls.Rudder; if (axis != 0) { float a = SailOrder; SailOrder = Mathf.Clamp01(SailOrder + axis * Time.deltaTime * 0.7f); if ((a < 0.02f) != (SailOrder < 0.02f)) Bus.Fire(Ev.SailsSet, f: SailOrder); }
            if (Controls.Down(Act.Anchor)) { s.Ctl.anchor = !s.Ctl.anchor; if (s.Ctl.anchor) SailOrder = 0; Bus.Fire(s.Ctl.anchor ? Ev.AnchorDropped : Ev.AnchorUp, pos: s.transform.position); Bus.Toast(s.Ctl.anchor ? "닻을 내렸습니다" : "닻을 올렸습니다"); }
            if (Controls.Down(Act.AutoSail)) { if (Route.Count > 1) { Auto = !Auto; Bus.Toast(Auto ? "자동 항해를 시작합니다" : "직접 조종합니다"); } else Bus.Toast("먼저 지도에서 목적지를 고르세요", ToastKind.Warn); }
            if (Auto && math.abs(r) > 0.1f) { Auto = false; Bus.Toast("직접 조종합니다"); }
            s.Ctl.rudder = Auto ? Steer(s) : r; s.Ctl.sail = SailOrder * CrewSpeed(); s.Ctl.autoTrim = true;
            if (s.Spec.oars > 0) s.Ctl.oars = SailOrder > 0.02f && (s.Body.T.speed < 3.2f || s.Body.T.stalled) ? 1 : 0;
        }
        static float CrewSpeed() => 1f;
        /// <summary>Steers for the next route point; beats to windward when the point lies in the no-go zone.</summary>
        float Steer(Ship s)
        {
            if (leg >= Route.Count) { Auto = false; return 0; }
            var me = s.MapPos; double dist = math.length(Route[leg] - me); double reach = 45 * math.max(1, EnvSystem.Travel * 0.8f);
            while (leg < Route.Count - 1 && (dist < reach || math.dot(Route[leg + 1] - Route[leg], me - Route[leg]) > 0 && dist < reach * 4)) { leg++; dist = math.length(Route[leg] - me); }
            if (leg == Route.Count - 1 && dist < 60) { Auto = false; Bus.Toast("목적지에 도착했습니다", ToastKind.Good); return 0; }
            float want = Geo.Bearing(me, Route[leg]), from = Env.WindFrom, off = Geo.DeltaDeg(from, want); const float close = 62; beat -= Time.deltaTime * EnvSystem.Travel;
            if (math.abs(off) < close && s.Spec.oars == 0 && Env.WindSpeed > 1.5f)
            {   // zigzag: change side when the point is clearly on the other side, or before running ashore
                float side = off >= 0 ? 1 : -1; var probe = me + (double2)Geo.Dir(from + tackSide * close) * 260; bool land = !Nav.Navigable(probe.x, probe.y); if ((side != tackSide && math.abs(off) > 38 && beat < 0) || (land && tackTimer <= 0)) { tackSide = land ? -tackSide : side; beat = 40; tackTimer = 14; }
                want = from + tackSide * close;
            }
            else tackSide = off >= 0 ? 1 : -1;
            tackTimer -= Time.deltaTime; if (SailOrder < 0.85f && !s.Ctl.anchor) SailOrder = Mathf.MoveTowards(SailOrder, 1, Time.deltaTime * 0.3f);
            float err = Geo.DeltaDeg(s.Heading, want); return math.clamp(err / 26f - s.Body.T.turnRate * 0.09f, -1, 1);
        }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() { SailOrder = 0; Route = new List<double2>(); Auto = false; leg = 0; }
    }
}
