using System;
using Unity.Mathematics;
using UnityEngine;

namespace Voyage
{
    /// <summary>
    /// The map is 88 km wide, so Unity positions are kept near zero and the map position of the scene origin is stored in double.
    /// Map coordinates: x = east, z = north, metres. Scene position = map position - origin.
    /// Shift  : re-centres the scene. EVERY object in the scene adds the delta.
    /// Scroll : fast travel. Only things fixed to the map (land, ports, other ships) add the delta; the player's ship and the water around it stay.
    /// </summary>
    public static class WorldSpace
    {
        public static double OriginX { get; private set; }
        public static double OriginZ { get; private set; }
        /// <summary>Wave-field coordinate of the scene origin. Differs from the map origin after a Scroll.</summary>
        public static double WaveX { get; private set; }
        public static double WaveZ { get; private set; }

        public static event Action<Vector3> Shifted;
        public static event Action<Vector3> Scrolled;
        public static event Action Teleported;

        static readonly int OriginId = Shader.PropertyToID("_VoyOrigin");

        public static double2 ToMap(Vector3 p) => new double2(OriginX + p.x, OriginZ + p.z);
        public static Vector3 ToScene(double x, double z, float y = 0f) => new Vector3((float)(x - OriginX), y, (float)(z - OriginZ));

        public static void Shift(Vector3 d)
        {
            d.y = 0; OriginX -= d.x; OriginZ -= d.z; WaveX -= d.x; WaveZ -= d.z; Push(); Shifted?.Invoke(d);
        }
        public static void Scroll(Vector3 d)
        {
            d.y = 0; OriginX -= d.x; OriginZ -= d.z; Push(); Scrolled?.Invoke(d);
        }
        /// <summary>Puts the scene origin on a map position. Everything that depends on the place rebuilds itself.</summary>
        public static void Teleport(double x, double z)
        {
            OriginX = x; OriginZ = z; WaveX = x; WaveZ = z; Push(); Teleported?.Invoke();
        }
        public static void Push() => Shader.SetGlobalVector(OriginId, new Vector4((float)OriginX, (float)OriginZ, 0, 0));

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset() { OriginX = OriginZ = WaveX = WaveZ = 0; Shifted = null; Scrolled = null; Teleported = null; }
    }

    /// <summary>Keeps a transform on a fixed map position.</summary>
    [DisallowMultipleComponent]
    public sealed class WorldAnchor : MonoBehaviour
    {
        public double MapX, MapZ;
        public float Y;
        void OnEnable() { WorldSpace.Shifted += Move; WorldSpace.Scrolled += Move; WorldSpace.Teleported += Apply; Apply(); }
        void OnDisable() { WorldSpace.Shifted -= Move; WorldSpace.Scrolled -= Move; WorldSpace.Teleported -= Apply; }
        void Move(Vector3 d) => Apply();
        public void Apply() => transform.position = WorldSpace.ToScene(MapX, MapZ, Y);
        public static WorldAnchor Attach(GameObject go, double x, double z, float y = 0)
        {
            if (!go.TryGetComponent<WorldAnchor>(out var a)) a = go.AddComponent<WorldAnchor>();
            a.MapX = x; a.MapZ = z; a.Y = y; a.Apply(); return a;
        }
    }
}
