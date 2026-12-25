using System.Collections.Generic;
using Unity.Mathematics;
using UnityEngine;
using Voyage.Physics;

namespace Voyage.Ships
{
    /// <summary>Steers a ship that the player does not: called before every physics step.</summary>
    public interface IShipBrain { void Think(Ship s, float dt); }

    /// <summary>One ship in the world: runs its physics at 50 Hz, moves its model smoothly and carries the fighting condition.</summary>
    [DefaultExecutionOrder(-50)]
    public sealed class Ship : MonoBehaviour
    {
        public static readonly List<Ship> All = new List<Ship>();
        public static Ship Player;
        public string DefId, DisplayName, Nation = "por"; public bool IsPlayer, Hostile, Sinking;
        public ShipBody Body; public ShipControls Ctl; public ShipView View; public IShipBrain Brain; public Rigidbody Rb;
        /// <summary>Strength in percent. The player's values are copied to and from GameState.ship.</summary>
        public float Hull = 100, Sails = 100, CrewPct = 100; public int Crew = 12, CrewFull = 12;
        /// <summary>1 = loaded. Port side and starboard side.</summary>
        public float ReadyL = 1, ReadyR = 1; public int GunsPerSide = 2;
        public float Scale4Travel = 1;       // extra time factor for ships that belong to the map, set by WorldRig during fast travel
        float3 p0, p1; quaternion r0, r1; float lastFixed;

        public double2 MapPos => WorldSpace.ToMap(transform.position);
        public float Heading => Geo.Bearing(transform.forward.x, transform.forward.z);
        public float Speed => Body.T.speed;
        public ShipSpec Spec => Body.Spec;

        public static Ship Spawn(string defId, double x, double z, float bearing, ShipLook look, bool player = false)
        {
            var go = new GameObject((player ? "PlayerShip " : "Ship ") + defId); var s = go.AddComponent<Ship>(); s.DefId = defId; s.IsPlayer = player; if (player) Player = s;
            s.Body = new ShipBody(ShipSpecs.Get(defId)); var p = WorldSpace.ToScene(x, z); s.Body.Reset(new float2(p.x, p.z), bearing);
            s.Rb = go.AddComponent<Rigidbody>(); s.Rb.isKinematic = true; s.Rb.useGravity = false; s.Nation = look?.nation ?? "por";
            s.Ctl.autoTrim = true; s.CrewFull = s.Crew = s.Spec.crewMin; s.Snap(); s.View = ShipView.Create(defId, look, go.transform); return s;
        }
        /// <summary>Applies Body.M to the transform at once, for teleports.</summary>
        public void Snap() { p0 = p1 = Body.M.pos; r0 = r1 = Body.M.rot; transform.SetPositionAndRotation(p1, r1); }
        void OnEnable() { All.Add(this); WorldSpace.Shifted += OnShift; WorldSpace.Scrolled += OnScroll; }
        void OnDisable() { All.Remove(this); WorldSpace.Shifted -= OnShift; WorldSpace.Scrolled -= OnScroll; if (Player == this) Player = null; }
        void OnDestroy() => Body?.Dispose();
        void OnShift(Vector3 d) { Body.Shift(d); p0 += (float3)d; p1 += (float3)d; transform.position += d; }
        void OnScroll(Vector3 d) { if (!IsPlayer) OnShift(d); }

        void FixedUpdate()
        {
            if (Body == null || PhysicsWorld.Waves == null || MapData.I == null) return;
            float dt = Time.fixedDeltaTime; Brain?.Think(this, dt);
            var env = PhysicsWorld.MakeEnv(Env.Wind, Env.Current); Body.Step(env, Ctl, dt);
            if (Scale4Travel > 1 && !IsPlayer) { var v = Body.M.vel; v.y = 0; Body.Shift(v * ((Scale4Travel - 1) * dt)); }
            p0 = p1; r0 = r1; p1 = Body.M.pos; r1 = Body.M.rot; lastFixed = Time.fixedTime;
            if (IsPlayer) { if (Body.T.impact > 0.6f) { Bus.Fire(Body.T.aground ? Ev.Grounded : Ev.Collision, DefId, f: math.saturate(Body.T.impact / 5f), pos: Body.T.impactPoint); View_Shake(Body.T.impact); } }
        }
        static void View_Shake(float v) => Voyage.View.Shake = math.max(Voyage.View.Shake, math.saturate(v / 6f));
        void Update()
        {
            if (Body == null) return; float t = Time.fixedDeltaTime > 0 ? math.saturate((Time.time - lastFixed) / Time.fixedDeltaTime) : 1;
            transform.SetPositionAndRotation(math.lerp(p0, p1, t), math.slerp(r0, r1, t));
            View.Refresh(Body.M, Body.T, Body.Damage, Env.Wind, Time.deltaTime);
        }
    }

    /// <summary>Joins ships.json (numbers) with ship_geometry.json (shape from Blender). Falls back to a plain hull so everything runs before the art exists.</summary>
    public static class ShipSpecs
    {
        static Dictionary<string, ShipSpec> by;
        public static ShipSpec Get(string id) { if (by == null) Load(); return by.TryGetValue(id, out var s) ? s : by["caravel"]; }
        public static IEnumerable<ShipSpec> All { get { if (by == null) Load(); return by.Values; } }
        static void Load()
        {
            by = new Dictionary<string, ShipSpec>(); var a = DataFile.Load<ShipSpec[]>("ships"); if (a != null) foreach (var s in a) by[s.id] = s;
            var res = Resources.Load<TextAsset>("Voyage/Data/ship_geometry"); if (res == null) return;
            foreach (var g in DataFile.Load<ShipSpec[]>("ship_geometry"))
                if (by.TryGetValue(g.id, out var s)) { s.hull = g.hull; if (g.sails.Count > 0) s.sails = g.sails; if (g.guns.Count > 0) s.guns = g.guns; if (g.masts.Count > 0) s.masts = g.masts; s.helm = g.helm ?? s.helm; s.camera = g.camera ?? s.camera; s.bow = g.bow ?? s.bow; s.stern = g.stern ?? s.stern; if (g.keelArea > 0) s.keelArea = g.keelArea; if (g.rudderArea > 0) s.rudderArea = g.rudderArea; }
        }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() => by = null;
    }
}
