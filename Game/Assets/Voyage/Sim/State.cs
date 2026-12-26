using System;
using System.Collections.Generic;

namespace Voyage.Sim
{
    // Everything that is saved. Plain data only, no Unity objects. Add fields freely; never rename or remove one.

    public sealed class CargoLot { public string good; public int tons; public float avgCost; public string from; public double day; public string jobId; } // jobId set = consigned goods, cannot be sold
    public sealed class PortState { public bool sighted, visited; public double lastVisit = -1; public int visits; public Dictionary<string, float> pressure = new Dictionary<string, float>(); public Dictionary<string, int> stock = new Dictionary<string, int>(); public double priceDay; public int favor; public int recruits; public double recruitDay = -99; public double rumorDay = -99; public List<string> officers = new List<string>(); }
    public sealed class PriceNote { public string port, good; public int buy, sell; public double day; public bool rumor; public int errorPct; }
    public enum JobKind { Delivery, Consignment, Letter, Passenger, Bounty, Escort, Survey, Rescue }
    public enum JobStatus { Offered, Active, Done, Failed }
    public sealed class JobState { public string id, title, desc, from, to, good, targetShip, giver; public JobKind kind; public JobStatus status; public int tons, reward, fame, deposit, minFame, count, need; public double offered, deadline; public double x, z; public bool story; }
    public sealed class OfficerState { public string id; public OfficerRole post; public double hired; public int bond; }
    public sealed class ShipCondition
    {
        public string id = "caravel", name = "바다제비"; public float hull = 100, sails = 100;            // percent
        public float flood, fouling, wear; public string sailPart = "sail_mixed", gunPart = "gun_4", hullPart = "hull_std"; public List<string> ownedParts = new List<string>();
        public string flag = "por"; public string emblem = "cross";
    }
    public sealed class StoryState { public string step; public List<string> done = new List<string>(); public double stepDay; public int progress; public bool finished; }
    public sealed class LogEntry { public double day; public string text, kind; }

    public sealed class GameState
    {
        public int version = 1; public string captain = "선장"; public string savedAt; public double playSeconds;
        public double day = 78; public float hour = 7.5f; public int gold = 1000; public int fame, infamy, titleRank;
        public double x, z; public float heading; public string dockedPort; public string course;          // course = port id the autopilot is heading for
        public ShipCondition ship = new ShipCondition(); public List<CargoLot> cargo = new List<CargoLot>();
        public float water = 6, food = 6, fresh = 1, timber = 1, shot = 60, powder = 60;                    // tons; shot and powder in rounds
        public int crew = 12, sick; public float morale = 70, fatigue; public int wagesOwed; public double lastWage, scurvyDays;
        public List<OfficerState> officers = new List<OfficerState>(); public Dictionary<string, PortState> ports = new Dictionary<string, PortState>(); public List<PriceNote> notes = new List<PriceNote>();
        public List<JobState> jobs = new List<JobState>(); public StoryState story = new StoryState(); public Dictionary<string, int> memory = new Dictionary<string, int>(); public Dictionary<string, int> items = new Dictionary<string, int>();
        public HashSet<string> discoveries = new HashSet<string>(); public HashSet<string> hints = new HashSet<string>(); public Dictionary<string, int> nations = new Dictionary<string, int>(); public List<string> patents = new List<string>();
        public List<LogEntry> log = new List<LogEntry>(); public Dictionary<string, int> stats = new Dictionary<string, int>(); public int seed = 1530; public string trackedJob;

        public PortState Port(string id) { if (!ports.TryGetValue(id, out var p)) ports[id] = p = new PortState(); return p; }
        public int Mem(string k) => memory.TryGetValue(k, out var v) ? v : 0;
        public int Item(string k) => items.TryGetValue(k, out var v) ? v : 0;
        public void Stat(string k, int add = 1) { stats.TryGetValue(k, out var v); stats[k] = v + add; }
        public void Note(string text, string kind = "sea") { log.Add(new LogEntry { day = day, text = text, kind = kind }); if (log.Count > 400) log.RemoveAt(0); }
    }

    /// <summary>Answer of every action that can be refused. Why is Korean text ready for the screen.</summary>
    public readonly struct Result { public readonly bool Ok; public readonly string Why; public readonly int Gold; public Result(bool ok, string why = null, int gold = 0) { Ok = ok; Why = why; Gold = gold; } public static Result Yes(int gold = 0) => new Result(true, null, gold); public static Result No(string why) => new Result(false, why); }

    /// <summary>The running game. S is null on the title screen.</summary>
    public static class G
    {
        public static GameState S;
        public static GameData D => GameData.I;
        /// <summary>Changes gold, never below zero, and announces it.</summary>
        public static void Gold(int change) { int a = S.gold; S.gold = Math.Max(0, S.gold + change); if (S.gold != a) Bus.Fire(Ev.GoldChanged, n: S.gold - a); }
        [UnityEngine.RuntimeInitializeOnLoadMethod(UnityEngine.RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() => S = null;
    }
}
