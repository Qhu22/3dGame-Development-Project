using System.Collections.Generic;
using Unity.Mathematics;
using UnityEngine;
using Voyage.Sim;

namespace Voyage.Ports
{
    public sealed class Facility { public FacilityKind kind; public string name; public Vector3 door; public float facing; } // door in port-local space of PortRuntime.transform

    /// <summary>A built port in the scene. Its transform sits on the quay centre: +z towards the sea, +x to the right when facing the sea, y = 0 at sea level.</summary>
    public sealed partial class PortRuntime : MonoBehaviour
    {
        public PortDef Def; public bool Ready;
        public readonly List<Facility> Facilities = new List<Facility>();
        /// <summary>Where the player's ship lies when moored: position and bearing in port-local space.</summary>
        public Vector3 Berth = new Vector3(0, 0, 9); public float BerthTurn = 90;
        /// <summary>Where the captain steps ashore, port-local.</summary>
        public Vector3 Landing = new Vector3(0, 2.4f, -4);
        public Vector3 World(Vector3 local) => transform.TransformPoint(local);
    }
    /// <summary>Builds ports near the player, keeps the ground patch and obstacles of the nearest one, shows far ports as simple shapes. STUB: ports owner implements the partial methods.</summary>
    [WorldSystem(200)]
    public sealed partial class PortManager : MonoBehaviour
    {
        public static PortManager I { get; private set; }
        /// <summary>Nearest port with full detail, or null.</summary>
        public PortRuntime Current { get; private set; }
        void OnEnable() { I = this; Begin(); } void OnDisable() { End(); if (I == this) I = null; }
        partial void Begin(); partial void End();
        /// <summary>Makes sure this port is fully built (used when a game starts or loads in port). done runs when it is ready.</summary>
        public void Ensure(string portId, System.Action<PortRuntime> done) => EnsureImpl(portId, done);
        partial void EnsureImpl(string portId, System.Action<PortRuntime> done);
        /// <summary>Everything the port draws or collides with is loaded.</summary>
        public bool Busy { get; private set; }
    }
}
