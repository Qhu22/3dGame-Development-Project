using System;
using Unity.Mathematics;
using UnityEngine;
using Voyage.Physics;

namespace Voyage.Ships
{
    [Serializable] public sealed class ShipLook { public string nation = "por", emblem = "cross"; public Color sail = new Color(0.93f, 0.89f, 0.80f); public int variation; public bool pirate; }

    /// <summary>What a ship looks like: hull, rigging, moving sails, flags, lanterns, sailors, damage. STUB: the ship-art owner implements it in Ships/View/, keeping these members.</summary>
    public sealed partial class ShipView : MonoBehaviour
    {
        public string ShipId { get; private set; }
        public ShipLook Look { get; private set; }
        /// <summary>Builds the model under parent, at the ship frame origin. Adds colliders on layer "Ship".</summary>
        public static ShipView Create(string shipId, ShipLook look, Transform parent)
        {
            var go = new GameObject("View"); go.transform.SetParent(parent, false); var v = go.AddComponent<ShipView>(); v.ShipId = shipId; v.Look = look ?? new ShipLook(); v.Build(); return v;
        }
        partial void Build();
        partial void Animate(in ShipMotion m, in ShipTelemetry t, in ShipDamage d, float2 wind, float dt);
        /// <summary>Called once per rendered frame by Ship.</summary>
        public void Refresh(in ShipMotion m, in ShipTelemetry t, in ShipDamage d, float2 wind, float dt) => Animate(m, t, d, wind, dt);
        /// <summary>Named point of the model: helm, camera, flag, gunL0.., gunR0.., lantern0.., plank. Null if missing.</summary>
        public Transform Node(string name) { foreach (var t in GetComponentsInChildren<Transform>(true)) if (t.name == name) return t; return null; }
        /// <summary>People visible on deck, 0 hides them.</summary>
        public int CrewShown = 8;
        /// <summary>0 empty .. 1 full hold, for cargo on deck.</summary>
        public float CargoShown;
        public bool Lights;
    }
}
