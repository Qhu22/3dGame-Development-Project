using System;
using UnityEngine;

namespace Voyage
{
    /// <summary>Player settings, stored outside the save files.</summary>
    [Serializable]
    public sealed class Options
    {
        public float master = 0.8f, music = 0.55f, sfx = 0.9f, ambience = 0.8f, ui = 0.7f;
        public float lookSpeed = 1f; public bool invertY;
        public float textScale = 1f; public bool highContrast; public bool colorSafe; public bool reduceMotion; public float cameraShake = 1f;
        public int quality = 2;            // 0 low, 1 medium, 2 high
        public bool fullscreen = true; public bool vsync = true; public int fpsLimit = 0;
        public int difficulty = 1;         // 0 easy, 1 normal, 2 hard
        public bool sailAssist = true;     // sails trim themselves
        public bool markers = true; public bool autoSlow = true;

        static Options i;
        public static event Action Changed;
        public static Options I { get { if (i == null) Load(); return i; } }
        static void Load() { i = new Options(); try { var s = PlayerPrefs.GetString("voyage.options", ""); if (s.Length > 2) JsonUtility.FromJsonOverwrite(s, i); } catch (Exception e) { Debug.LogWarning("설정을 읽지 못해 기본값을 씁니다: " + e.Message); i = new Options(); } }
        public static void Save() { PlayerPrefs.SetString("voyage.options", JsonUtility.ToJson(I)); PlayerPrefs.Save(); Changed?.Invoke(); }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset() { i = null; Changed = null; }
    }
}
