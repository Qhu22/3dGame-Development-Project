using System.Collections.Generic;

namespace Voyage.Sim
{
    /// <summary>Crew, morale, wages, sickness, officers and the daily tick. (economy owner) STUB: bodies are placeholders, signatures are fixed.</summary>
    public static partial class CrewOps
    {
        /// <summary>Runs once per calendar day. atSea = sailing. Returns lines for the log.</summary>
        public static List<string> Daily(bool atSea) => new List<string>();
        public static int DailyWage => 0;
        public static int Recruits(string port) => 0;
        public static int HireCost(string port, int n) => 0;
        public static Result Hire(string port, int n) => Result.No("준비 중");
        public static Result Dismiss(int n) => Result.No("준비 중");
        public static Result PayWages() => Result.No("준비 중");
        /// <summary>Buys a round in the tavern: morale up.</summary>
        public static Result Treat(string port) => Result.No("준비 중");
        public static Result ExtraRation() => Result.No("준비 중");
        /// <summary>Why morale moves, largest first: text and change per day.</summary>
        public static List<(string why, float perDay)> MoraleReasons() => new List<(string, float)>();
        /// <summary>1 = enough healthy hands for the sails; lower slows sail handling, rowing and reloading.</summary>
        public static float Handling => 1f;
        public static List<OfficerDef> OfficersIn(string port) => new List<OfficerDef>();
        public static Result HireOfficer(string port, string id) => Result.No("준비 중");
        public static Result DismissOfficer(string id) => Result.No("준비 중");
        /// <summary>0..5 skill of the officer holding the post, 0 if empty.</summary>
        public static int Skill(OfficerRole r) => 0;
        public static void Lose(int n, string why) { }
    }
}
