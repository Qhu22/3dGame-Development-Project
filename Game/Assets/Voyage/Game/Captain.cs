using System.Collections.Generic;
using UnityEngine;
using Voyage.Physics;
using Voyage.Ports;
using Voyage.Sim;
using Voyage.World;

namespace Voyage.Game
{
    /// <summary>The player on foot in a port: walks, runs, enters buildings, goes back to the ship.</summary>
    [DefaultExecutionOrder(-40)]
    public sealed class Captain : MonoBehaviour
    {
        public static Captain I { get; private set; }
        public PortRuntime Port; public Facility Near { get; private set; } public bool NearShip { get; private set; }
        CharacterController cc; PersonView view; float fall; Vector3 last; float step;
        public static Captain Spawn(PortRuntime port)
        {
            var go = new GameObject("Captain") { layer = Mathf.Max(0, LayerMask.NameToLayer("Walker")) }; var c = go.AddComponent<Captain>(); I = c; c.Port = port;
            go.transform.SetPositionAndRotation(port.World(port.Landing) + Vector3.up * 0.15f, Quaternion.LookRotation(-port.transform.forward));
            c.cc = go.AddComponent<CharacterController>(); c.cc.height = 1.74f; c.cc.radius = 0.28f; c.cc.center = new Vector3(0, 0.89f, 0); c.cc.stepOffset = 0.42f; c.cc.slopeLimit = 50; c.cc.skinWidth = 0.03f;
            c.view = PersonView.Create("captain", 1, go.transform); return c;
        }
        void OnEnable() { WorldSpace.Shifted += Move; WorldSpace.Scrolled += Move; }
        void OnDisable() { WorldSpace.Shifted -= Move; WorldSpace.Scrolled -= Move; if (I == this) I = null; }
        void Move(Vector3 d) { cc.enabled = false; transform.position += d; cc.enabled = true; }
        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0 || !Port) return; var m = Controls.Move; float yaw = CameraRig.I ? CameraRig.I.Yaw : 0; var dir = Quaternion.Euler(0, yaw, 0) * new Vector3(m.x, 0, m.y); float speed = (Controls.Held(Act.Run) ? 5.6f : 2.7f) * m.magnitude;
            if (dir.sqrMagnitude > 0.01f) transform.rotation = Quaternion.RotateTowards(transform.rotation, Quaternion.LookRotation(dir), 620 * dt);
            fall = cc.isGrounded ? -2f : Mathf.Max(fall - 9.81f * dt, -25); cc.Move((dir.normalized * speed + Vector3.up * fall) * dt); view.Speed = speed;
            var p = transform.position; float ground = MapData.I.HeightAt(p); float water = PhysicsWorld.WaterHeight(p);
            if (p.y < ground - 0.6f) Put(new Vector3(p.x, ground + 0.1f, p.z)); if (p.y < water - 1.1f && ground < -0.5f) { Put(last); Bus.Toast("물에 빠질 뻔했습니다", ToastKind.Warn); }
            if (cc.isGrounded && ground > 0.8f) { step += speed * dt; if (step > 3) { step = 0; last = p; } } if (last == default) last = Port.World(Port.Landing);
            Near = null; float best = 3.4f * 3.4f; foreach (var f in Port.Facilities) { float d = (Port.World(f.door) - p).sqrMagnitude; if (d < best) { best = d; Near = f; } }
            var berth = Port.World(Port.Berth); berth.y = p.y; NearShip = (Port.World(Port.Landing) - p).sqrMagnitude < 5 * 5 || (berth - p).sqrMagnitude < 9 * 9;
        }
        void Put(Vector3 p) { cc.enabled = false; transform.position = p; cc.enabled = true; fall = 0; }
        public void TeleportTo(Vector3 p) => Put(p);
    }
}
