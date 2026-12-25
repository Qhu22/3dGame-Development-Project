using System;
using UnityEngine;

namespace Voyage
{
    /// <summary>Calendar and time of day. At normal speed one day lasts 300 s. The date follows fast travel; the light is capped so it never flickers.</summary>
    public static class Clock
    {
        public const float SecondsPerDay = 300f;
        /// <summary>Whole and part days since 1 January 1530.</summary>
        public static double Day = 78;
        /// <summary>Time of day for the light, 0..24.</summary>
        public static float Hour = 7.5f;
        public static bool Paused;
        public static event Action<int> DayPassed;
        static readonly int[] M = { 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31 };

        /// <param name="mult">Travel multiplier (1, 4, 12).</param>
        public static void Tick(float dt, float mult)
        {
            if (Paused) return;
            Hour = Mathf.Repeat(Hour + dt * Mathf.Min(mult, 3f) * 24f / SecondsPerDay, 24f);
            Advance(dt * mult / SecondsPerDay);
        }
        /// <summary>Moves the calendar without touching the light (waiting, repairs, fast travel).</summary>
        public static void Advance(double days)
        {
            int a = (int)Math.Floor(Day); Day += days; int b = (int)Math.Floor(Day);
            for (int i = a + 1; i <= b; i++) DayPassed?.Invoke(i);
        }
        public static void Date(double day, out int year, out int month, out int dayOfMonth)
        {
            int d = (int)Math.Floor(day); year = 1530 + d / 365; d %= 365; month = 0; while (d >= M[month]) { d -= M[month]; month++; } month++; dayOfMonth = d + 1;
        }
        public static string DateText(double day) { Date(day, out var y, out var m, out var d); return $"{y}년 {m}월 {d}일"; }
        public static string Today => DateText(Day);
        /// <summary>0 = winter (Dec-Feb), 1 = spring, 2 = summer, 3 = autumn.</summary>
        public static int Season { get { Date(Day, out _, out var m, out _); return (m % 12) / 3; } }
        /// <summary>Continuous season 0..4, 0.5 = middle of winter, for blending tables.</summary>
        public static float SeasonPhase => Mathf.Repeat((float)((Day % 365 + 31) / 365.0 * 4.0), 4f);
        public static bool Night => Hour < 5.6f || Hour > 19.4f;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset() { Day = 78; Hour = 7.5f; Paused = false; DayPassed = null; }
    }
}
