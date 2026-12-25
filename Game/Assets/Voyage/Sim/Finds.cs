using System.Collections.Generic;

namespace Voyage.Sim
{
    /// <summary>Things to find with the telescope. (story owner) STUB: bodies are placeholders, signatures are fixed.</summary>
    public static partial class Finds
    {
        /// <summary>Undiscovered places within range of a map position.</summary>
        public static List<DiscoveryDef> Near(double x, double z, double range) => new List<DiscoveryDef>();
        public static bool Known(string id) => G.S != null && G.S.discoveries.Contains(id);
        public static Result Discover(string id) => Result.No("준비 중");
        /// <summary>Hint sold or told in taverns; null if none left.</summary>
        public static string AskHint(string port) => null;
    }
}
