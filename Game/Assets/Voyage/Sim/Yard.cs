using System.Collections.Generic;

namespace Voyage.Sim
{
    /// <summary>Repairs, ships, parts. (economy owner) STUB: bodies are placeholders, signatures are fixed.</summary>
    public static partial class Yard
    {
        public static int RepairCost(string port, out int days) { days = 0; return 0; }
        public static Result Repair(string port) => Result.No("준비 중");
        /// <summary>Emergency repair at sea with timber, up to 40 percent hull.</summary>
        public static Result Patch() => Result.No("준비 중");
        public static List<ShipDef> ShipsFor(string port) => new List<ShipDef>();
        /// <summary>Price after trading in the present ship.</summary>
        public static int PriceOf(string port, string shipId, out int tradeIn) { tradeIn = 0; return 0; }
        public static Result BuyShip(string port, string shipId) => Result.No("준비 중");
        public static List<PartDef> PartsFor(string port) => new List<PartDef>();
        public static Result Fit(string port, string partId) => Result.No("준비 중");
        /// <summary>Comparison numbers: 순풍·옆바람·역풍 속도(노트), 화물(톤), 대포, 내구, 필요 선원. part may be null.</summary>
        public static float[] Numbers(string shipId, string sail, string gun, string hull) => new float[7];
    }
}
