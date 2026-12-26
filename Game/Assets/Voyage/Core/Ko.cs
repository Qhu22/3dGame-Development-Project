namespace Voyage
{
    /// <summary>Korean text helpers used by every screen and message.</summary>
    public static class Ko
    {
        /// <summary>True when the last letter ends in a consonant. rieul tells whether that consonant is ㄹ.</summary>
        public static bool Tail(string w, out bool rieul)
        {
            rieul = false; if (string.IsNullOrEmpty(w)) return false; int i = w.Length - 1; while (i > 0 && !char.IsLetterOrDigit(w[i])) i--; char c = w[i];
            if (c >= '가' && c <= '힣') { int t = (c - '가') % 28; rieul = t == 8; return t != 0; }
            if (c >= '0' && c <= '9') { rieul = c == '1' || c == '7' || c == '8'; return "013678".IndexOf(c) >= 0; }
            c = char.ToLowerInvariant(c); rieul = c == 'l'; return "lmn".IndexOf(c) >= 0;
        }
        static string P(string w, string yes, string no) => w + (Tail(w, out _) ? yes : no);
        public static string Eul(string w) => P(w, "을", "를"); public static string I(string w) => P(w, "이", "가"); public static string Eun(string w) => P(w, "은", "는"); public static string Gwa(string w) => P(w, "과", "와"); public static string Ira(string w) => P(w, "이라", "라");
        public static string Euro(string w) => w + (Tail(w, out var r) && !r ? "으로" : "로");
        /// <summary>1,250 두카트</summary>
        public static string Gold(int n) => n.ToString("N0") + " 두카트";
        public static string Signed(int n) => (n > 0 ? "+" : n < 0 ? "−" : "") + System.Math.Abs(n).ToString("N0");
        public static string Days(double d) => d < 1 ? "하루 안" : System.Math.Ceiling(d).ToString("0") + "일";
    }
}
