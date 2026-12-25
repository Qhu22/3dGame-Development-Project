using Unity.Mathematics;
using UnityEngine;

namespace Voyage
{
    public enum WeatherKind { Clear, Cloudy, Overcast, Rain, Storm, Fog, Snow }

    /// <summary>Weather and sea around the player. Written once per frame by EnvSystem (Voyage.Game); everybody else only reads.</summary>
    public static class Env
    {
        /// <summary>True wind in m/s as the direction the air MOVES (scene x = east, z = north).</summary>
        public static float2 Wind = new float2(0, -7);
        /// <summary>Surface current in m/s, direction of movement.</summary>
        public static float2 Current;
        public static WeatherKind Weather;
        public static float Cloud = 0.3f, Rain, Snow, Fog, Storm;     // all 0..1, already smoothed
        /// <summary>Visibility in metres.</summary>
        public static float Visibility = 14000f;
        /// <summary>Significant wave height in open water, metres.</summary>
        public static float WaveHeight = 1f;
        /// <summary>Seconds used for wave phase; keeps running in port, stops when the game is paused.</summary>
        public static double SeaTime;
        /// <summary>1 = day, 0 = night (smooth).</summary>
        public static float Daylight = 1f;
        /// <summary>Unit vector towards the sun (or the moon at night).</summary>
        public static float3 SunDir = new float3(0.3f, 0.8f, 0.4f);
        /// <summary>Name of the sea the player is in, for the HUD.</summary>
        public static string SeaName = "";
        /// <summary>Sea region id used by trade and wind tables: baltic, norway, lowcountries, england, biscay, iberia, westmed, adriatic, levant.</summary>
        public static string SeaId = "iberia";
        public static float WindSpeed => math.length(Wind);
        /// <summary>Compass bearing the wind comes FROM.</summary>
        public static float WindFrom => Geo.Bearing(-Wind.x, -Wind.y);

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset() { Wind = new float2(0, -7); Current = 0; Weather = WeatherKind.Clear; Cloud = 0.3f; Rain = Snow = Fog = Storm = 0; Visibility = 14000; WaveHeight = 1; SeaTime = 0; Daylight = 1; SeaName = ""; SeaId = "iberia"; }
    }
}
