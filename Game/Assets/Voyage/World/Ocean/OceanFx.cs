using UnityEngine;

namespace Voyage.World
{
    /// <summary>Marks and splashes on the sea that anybody may ask for: cannonballs, sinking ships, oars, whales. Scene coordinates. Cheap; does nothing while there is no sea.</summary>
    public static class OceanFx
    {
        internal struct Disc { public Vector3 pos; public float radius, foam, push; }
        internal struct Puff { public Vector3 pos, dir; public float size; public int kind; }
        internal static readonly Disc[] Discs = new Disc[32]; internal static int DiscCount;
        internal static readonly Puff[] Puffs = new Puff[32]; internal static int PuffCount;

        /// <summary>Column of water with a ring of foam and waves. size = radius of the hole in metres (musket 0.2, cannonball 0.8, mast 3, magazine 8).</summary>
        public static void Splash(Vector3 pos, float size) { Ring(pos, Mathf.Max(0.8f, size * 1.6f), 0.95f, -1.2f * Mathf.Min(2, size)); Add(pos, Vector3.up, size, 0); }
        /// <summary>Flat patch of foam that dissolves in about half a minute. Call every frame for lasting foam. strength 0..1.</summary>
        public static void Foam(Vector3 pos, float radius, float strength) => Ring(pos, radius, Mathf.Clamp01(strength), 0);
        /// <summary>Drops torn off a wave by a bow or an oar. dir = where they fly, strength 0..1.</summary>
        public static void Spray(Vector3 pos, Vector3 dir, float strength) { if (strength > 0.01f) Add(pos, dir, strength, 1); }
        /// <summary>Pushes the surface down (below 0) or up without foam: diving whales, oars.</summary>
        public static void Ripple(Vector3 pos, float radius, float push) => Ring(pos, radius, 0, push);

        static void Ring(Vector3 p, float r, float foam, float push) { if (DiscCount < Discs.Length) Discs[DiscCount++] = new Disc { pos = p, radius = Mathf.Max(0.6f, r), foam = foam, push = push }; }
        static void Add(Vector3 p, Vector3 d, float size, int kind) { if (PuffCount < Puffs.Length) Puffs[PuffCount++] = new Puff { pos = p, dir = d.sqrMagnitude > 1e-4f ? d.normalized : Vector3.up, size = size, kind = kind }; }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() { DiscCount = PuffCount = 0; }
    }
}
