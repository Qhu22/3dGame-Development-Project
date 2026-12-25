using System.Collections.Generic;

namespace Voyage.Sim
{
    /// <summary>Fame, ranks, nations and patents. (story owner) STUB: bodies are placeholders, signatures are fixed.</summary>
    public static partial class Fame
    {
        public static string RankName => "무명 선장"; public static int NextAt => 0;
        public static void Add(int n, string why) { }
        public static int Standing(string nation) => 0;
        /// <summary>Changes the standing with a nation; its enemies move the other way.</summary>
        public static void Relate(string nation, int change, string why) { }
        /// <summary>0..1 extra duty in ports of this nation.</summary>
        public static float Duty(string nation) => 0.05f;
        /// <summary>False with the reason when the port refuses trade; docking and supplies always stay possible.</summary>
        public static bool Welcome(string port, out string why) { why = null; return true; }
        public static bool AtWar(string a, string b) => false;
    }
}
