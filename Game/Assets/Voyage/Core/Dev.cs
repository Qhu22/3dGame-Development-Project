using System.Collections.Generic;
using UnityEngine;

namespace Voyage
{
    /// <summary>Start options for tests: PlayerPrefs "voyage.dev" (used once) or the command line -voyage "port=lisbon;mode=sail;hour=9;wind=8;windfrom=20;weather=Storm;dist=300;day=90".</summary>
    public static class Dev
    {
        static Dictionary<string, string> v;
        static void Read()
        {
            v = new Dictionary<string, string>(); string s = PlayerPrefs.GetString("voyage.dev", ""); if (s.Length > 0) PlayerPrefs.DeleteKey("voyage.dev");
            var a = System.Environment.GetCommandLineArgs(); for (int i = 0; i + 1 < a.Length; i++) if (a[i] == "-voyage") s = a[i + 1];
            foreach (var p in s.Split(';')) { int k = p.IndexOf('='); if (k > 0) v[p.Substring(0, k).Trim()] = p.Substring(k + 1).Trim(); }
        }
        public static bool Active { get { if (v == null) Read(); return v.Count > 0; } }
        public static string Get(string k, string d = null) { if (v == null) Read(); return v.TryGetValue(k, out var s) ? s : d; }
        public static float Num(string k, float d) => float.TryParse(Get(k, ""), System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var f) ? f : d;
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() => v = null;
    }
}
