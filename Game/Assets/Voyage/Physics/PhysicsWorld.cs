using System.Collections.Generic;
using Unity.Collections;
using Unity.Mathematics;
using UnityEngine;

namespace Voyage.Physics
{
    /// <summary>A moving hull that leaves foam behind it. Ships update their entry every frame; the ocean renderer reads the list.</summary>
    public struct Wake { public Vector3 pos, dir; public float speed, beam, length, bowFoam; }

    /// <summary>Shared physical surroundings: the wave field and the quays, piers and moored hulls near the player (scene coordinates).</summary>
    public static class PhysicsWorld
    {
        public static WaveField Waves;
        public static readonly List<Wake> Wakes = new List<Wake>();
        static NativeArray<Obstacle> obstacles; static int count;
        /// <summary>Replaces all obstacles. Call again after WorldSpace.Shifted or Scrolled.</summary>
        public static void SetObstacles(List<Obstacle> list)
        {
            if (!obstacles.IsCreated || obstacles.Length < list.Count) { if (obstacles.IsCreated) obstacles.Dispose(); obstacles = new NativeArray<Obstacle>(math.max(256, list.Count * 2), Allocator.Persistent); }
            for (int i = 0; i < list.Count; i++) obstacles[i] = list[i]; count = list.Count;
        }
        public static ShipEnv MakeEnv(float2 wind, float2 current)
        {
            if (!obstacles.IsCreated) obstacles = new NativeArray<Obstacle>(256, Allocator.Persistent);
            return new ShipEnv { wind = wind, current = current, waves = Waves.Sampler, map = MapData.I.Sampler, originX = WorldSpace.OriginX, originZ = WorldSpace.OriginZ, obstacles = obstacles, obstacleCount = count, gravity = 9.81f };
        }
        /// <summary>Water height at a scene position, including shelter near land.</summary>
        public static float WaterHeight(Vector3 p)
        {
            if (Waves == null || MapData.I == null) return 0;
            return Waves.Sampler.Height(new float2(p.x, p.z), MapData.I.Sampler.WaveDamp(WorldSpace.OriginX + p.x, WorldSpace.OriginZ + p.z));
        }
        public static void Dispose() { if (obstacles.IsCreated) obstacles.Dispose(); obstacles = default; count = 0; Waves?.Dispose(); Waves = null; Wakes.Clear(); }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset() => Dispose();
    }
}
