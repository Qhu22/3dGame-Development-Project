using System.Collections.Generic;

namespace Voyage.Sim
{
    /// <summary>Water, food, powder and hold space. (economy owner) STUB: bodies are placeholders, signatures are fixed.</summary>
    public static partial class Supply
    {
        public static float HoldUsed => 0; public static float HoldMax => 50; public static float HoldFree => HoldMax - HoldUsed;
        public static float DaysOfWater => 0; public static float DaysOfFood => 0; public static float DaysLeft => 0;
        /// <summary>item: water, food, fresh, timber, shot, powder. Amount in tons (rounds for shot and powder).</summary>
        public static int Cost(string port, string item, float amount) => 0;
        public static Result Buy(string port, string item, float amount) => Result.No("준비 중");
        public static Result Drop(string item, float amount) => Result.No("준비 중");
        /// <summary>Fills up for a number of days at sea, within gold and hold.</summary>
        public static Result Resupply(string port, float days) => Result.No("준비 중");
        /// <summary>Estimated days to a port along the sea route, 0 if unknown.</summary>
        public static System.Func<string, float> DaysTo = _ => 0;
    }
}
