using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Voyage
{
    public enum Act { SailUp, SailDown, Left, Right, Anchor, PushOff, Interact, Map, Journal, Telescope, Aim, Fire, TravelFaster, TravelSlower, AutoSail, Look, Run, Help, Pause, Camera, Forward, Back, Pump }

    /// <summary>Keyboard, mouse and gamepad through one place. Keys can be rebound; automated play tests write to Sim* fields instead of pressing keys.</summary>
    public static class Controls
    {
        public static readonly Dictionary<Act, Key> Keys = new Dictionary<Act, Key>();
        public static readonly Dictionary<Act, Key> Defaults = new Dictionary<Act, Key>
        {
            { Act.SailUp, Key.W }, { Act.SailDown, Key.S }, { Act.Left, Key.A }, { Act.Right, Key.D }, { Act.Forward, Key.W }, { Act.Back, Key.S },
            { Act.Anchor, Key.Space }, { Act.PushOff, Key.X }, { Act.Interact, Key.E }, { Act.Map, Key.M }, { Act.Journal, Key.J }, { Act.Telescope, Key.Q },
            { Act.TravelFaster, Key.T }, { Act.TravelSlower, Key.G }, { Act.AutoSail, Key.R }, { Act.Run, Key.LeftShift }, { Act.Help, Key.H }, { Act.Pause, Key.Escape }, { Act.Camera, Key.C }, { Act.Pump, Key.P },
        };
        /// <summary>While above 0 a screen has the focus and gameplay input reads as nothing. Screens add 1 when opened and subtract 1 when closed.</summary>
        public static int UiLocks;
        public static bool Blocked => UiLocks > 0;

        // written by automated tests and by the autopilot demo
        public static bool SimOn; public static float SimRudder, SimSail; public static readonly HashSet<Act> SimDown = new HashSet<Act>(); public static readonly HashSet<Act> SimHeld = new HashSet<Act>();

        static Controls() { ResetKeys(); }
        public static void ResetKeys() { foreach (var k in Defaults) Keys[k.Key] = k.Value; }
        public static string KeyName(Act a)
        {
            if (a == Act.Aim) return "오른쪽 클릭"; if (a == Act.Fire) return "왼쪽 클릭"; if (a == Act.Look) return "마우스";
            if (!Keys.TryGetValue(a, out var k)) return "?";
            switch (k) { case Key.Space: return "스페이스"; case Key.LeftShift: return "Shift"; case Key.Escape: return "Esc"; default: return k.ToString(); }
        }
        static bool Btn(Act a, bool down)
        {
            if (SimOn && (down ? SimDown.Contains(a) : SimHeld.Contains(a))) return true;
            var m = Mouse.current; var g = Gamepad.current;
            if (a == Act.Aim) return (m != null && (down ? m.rightButton.wasPressedThisFrame : m.rightButton.isPressed)) || (g != null && (down ? g.leftTrigger.wasPressedThisFrame : g.leftTrigger.isPressed));
            if (a == Act.Fire) return (m != null && (down ? m.leftButton.wasPressedThisFrame : m.leftButton.isPressed)) || (g != null && (down ? g.rightTrigger.wasPressedThisFrame : g.rightTrigger.isPressed));
            var kb = Keyboard.current;
            if (kb != null && Keys.TryGetValue(a, out var k) && k != Key.None) { var c = kb[k]; if (down ? c.wasPressedThisFrame : c.isPressed) return true; }
            if (g == null) return false;
            switch (a)
            {
                case Act.Interact: return down ? g.buttonSouth.wasPressedThisFrame : g.buttonSouth.isPressed;
                case Act.Anchor: return down ? g.buttonEast.wasPressedThisFrame : g.buttonEast.isPressed;
                case Act.Map: return down ? g.selectButton.wasPressedThisFrame : g.selectButton.isPressed;
                case Act.Pause: return down ? g.startButton.wasPressedThisFrame : g.startButton.isPressed;
                case Act.Journal: return down ? g.dpad.up.wasPressedThisFrame : g.dpad.up.isPressed;
                case Act.Telescope: return down ? g.leftShoulder.wasPressedThisFrame : g.leftShoulder.isPressed;
                case Act.TravelFaster: return down ? g.dpad.right.wasPressedThisFrame : g.dpad.right.isPressed;
                case Act.TravelSlower: return down ? g.dpad.left.wasPressedThisFrame : g.dpad.left.isPressed;
                case Act.Run: return g.leftStickButton.isPressed;
                default: return false;
            }
        }
        /// <summary>Pressed this frame, only while no screen is open.</summary>
        public static bool Down(Act a) => !Blocked && Btn(a, true);
        public static bool Held(Act a) => !Blocked && Btn(a, false);
        /// <summary>Pressed this frame even when a screen is open (Esc, map, journal toggles).</summary>
        public static bool DownAlways(Act a) => Btn(a, true);

        public static float Rudder { get { if (Blocked) return 0; if (SimOn) return SimRudder; float v = (Held(Act.Right) ? 1 : 0) - (Held(Act.Left) ? 1 : 0); var g = Gamepad.current; if (g != null && Mathf.Abs(g.leftStick.x.value) > 0.15f) v = g.leftStick.x.value; return v; } }
        public static float SailAxis { get { if (Blocked) return 0; if (SimOn) return SimSail; float v = (Held(Act.SailUp) ? 1 : 0) - (Held(Act.SailDown) ? 1 : 0); var g = Gamepad.current; if (g != null && Mathf.Abs(g.leftStick.y.value) > 0.3f) v = g.leftStick.y.value; return v; } }
        public static Vector2 Move { get { if (Blocked) return Vector2.zero; if (SimOn) return new Vector2(SimRudder, SimSail); var v = new Vector2((Held(Act.Right) ? 1 : 0) - (Held(Act.Left) ? 1 : 0), (Held(Act.Forward) ? 1 : 0) - (Held(Act.Back) ? 1 : 0)); var g = Gamepad.current; if (g != null && g.leftStick.value.sqrMagnitude > 0.03f) v = g.leftStick.value; return Vector2.ClampMagnitude(v, 1); } }
        /// <summary>Mouse movement in pixels (or stick) this frame, already scaled by the sensitivity setting.</summary>
        public static Vector2 LookDelta { get { if (Blocked) return Vector2.zero; var v = Vector2.zero; if (Mouse.current != null) v = Mouse.current.delta.value; if (Gamepad.current != null) v += Gamepad.current.rightStick.value * (900f * Time.unscaledDeltaTime); return v * Options.I.lookSpeed; } }
        public static float Zoom { get { if (Blocked || Mouse.current == null) return 0; return Mathf.Clamp(Mouse.current.scroll.value.y / 120f, -3f, 3f); } }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset() { UiLocks = 0; SimOn = false; SimRudder = SimSail = 0; SimDown.Clear(); SimHeld.Clear(); ResetKeys(); }
    }
}
