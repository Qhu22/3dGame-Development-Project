using System;
using Unity.Mathematics;

namespace Voyage.Physics
{
    /// <summary>
    /// Six-degree-of-freedom ship simulation. Hull shape gives buoyancy, the sail plan gives the forces, and the constants are calibrated once so that
    /// the ship reaches the speeds, turn rates and heel named in ships.json. The solver itself is Solver/ShipCore.cs (Burst).
    /// </summary>
    public sealed partial class ShipBody : IDisposable
    {
        public readonly ShipSpec Spec;
        public ShipMotion M; public ShipTelemetry T; public ShipLoad Load; public ShipDamage Damage;
        /// <summary>Mooring lines in scene coordinates: point on ship (ship frame) and point ashore. Kept short enough to hold the ship at the quay.</summary>
        public readonly System.Collections.Generic.List<Mooring> Moorings = new System.Collections.Generic.List<Mooring>();
        /// <summary>Smallest angle to the true wind, in degrees, at which this ship still sails at all. For the HUD's red sector.</summary>
        public float NoGo { get; private set; }
        /// <summary>Best true wind angle for gaining ground to windward, degrees. Autopilots should beat at this angle.</summary>
        public float BeatAngle { get; private set; }
        /// <summary>Fastest true wind angle, degrees.</summary>
        public float BestAngle { get; private set; }

        /// <summary>True while the ship hangs in the wind without way; it falls off by itself within 25 s.</summary>
        public bool InIrons => hidden.stalled != 0;

        /// <summary>Puts the ship at rest on calm water.</summary>
        public void Reset(float2 xz, float bearing)
        {
            var yard = M.yard; M = default; M.yard = yard; M.rot = quaternion.RotateY(math.radians(bearing)); M.pos = new float3(xz.x, -Equilibrium(), xz.y); T = new ShipTelemetry { draft = -M.pos.y, underKeel = 1e3f }; ResetSolver();
        }
        /// <summary>Moves the ship with the scene when the origin shifts.</summary>
        public void Shift(float3 d) { M.pos += d; M.anchorPos += d; good.M.pos += d; good.M.anchorPos += d; for (int i = 0; i < Moorings.Count; i++) { var m = Moorings[i]; m.shore += d; Moorings[i] = m; } }
    }
    public struct Mooring { public float3 ship, shore; public float length; }
}
