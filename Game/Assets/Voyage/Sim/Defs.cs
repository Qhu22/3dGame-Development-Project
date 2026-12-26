using System;
using System.Collections.Generic;

namespace Voyage.Sim
{
    // Static data, read from Resources/Voyage/Data/*.json. Ids are lower-case latin; every text the player sees is Korean.

    [Serializable] public sealed class GoodDef { public string id, name, category, desc; public int price; public float spoilPerDay; public string[] bannedIn; public string icon; } // price = gold per ton at an average port
    [Serializable] public sealed class NationDef { public string id, name, adj, color, color2, flag, capital; } // flag = pattern id for the flag shader
    [Serializable]
    public sealed class ShipDef
    {
        public string id, name, desc, use; public int price, minFame; public string patent;       // patent needed to buy, or null
        public int cargo, crewMin, crewMax, gunsMax; public float hull, sails;                      // hull = strength points; cargo in tons
        public string[] soldAt;                                                                     // port kits or port ids whose shipyards sell it
        public float bestWind, pointing, speed, turning; /* for the comparison table, 1-5 */ public bool shallow, oars;
    }
    public enum PartSlot { Sail, Gun, Hull }
    [Serializable] public sealed class PartDef { public string id, name, desc; public PartSlot slot; public int price; public float tons; public int crew; public float upwind = 1, beam = 1, downwind = 1, hull = 1, reload = 1; public int guns; }
    public enum OfficerRole { None, Navigator, Purser, Gunner, Surgeon, Carpenter, Boatswain }
    [Serializable] public sealed class OfficerDef { public string id, name, title, desc, home; public OfficerRole role; public int skill, wage, hireCost, minFame; public string[] lines; }
    [Serializable] public sealed class DiscoveryDef { public string id, name, kind, hint, desc; public double lat, lon, x, z; public float radius; public int gold, fame; public string model; public string season; public bool night; }
    [Serializable] public sealed class CharacterDef { public string id, name, role, color, portrait; public string look; }

    // ---- dialogue ----
    /// <summary>set / cond syntax: "key=3", "key+=1", "gold+=200", "fame+=10", "item:sealed_box=1"; conditions "key>=2", "!key", "gold>=100", joined by ';'.</summary>
    [Serializable] public sealed class DialogueLine { public string who, text, mood, set, cond; }
    [Serializable] public sealed class DialogueChoice { public string text, set, cond, go, hint; }
    [Serializable] public sealed class DialogueNode { public string id, go; public List<DialogueLine> lines = new List<DialogueLine>(); public List<DialogueChoice> choices = new List<DialogueChoice>(); }
    [Serializable] public sealed class Dialogue { public string id, title; public List<DialogueNode> nodes = new List<DialogueNode>(); }

    // ---- story ----
    /// <summary>goal: enter_port, talk, buy, sell, win_battle, escape_battle, discover, reach (map point), have_gold, fame, choice, days. target = port id, character id, good id, discovery id or "x,z".</summary>
    [Serializable]
    public sealed class StoryStep
    {
        public string id, chapter, title, goal, target, target2; public int count = 1;
        public string objective;   // up to 40 characters: "세비야 · 서기에게 편지 전하기"
        public string why;         // up to 60 characters
        public string recap;       // what happened, shown when a save is loaded
        public string port, npc;   // where the marker points
        public string before, after; // dialogue ids
        public int gold, fame; public string give, next, spawn; // spawn = encounter id placed near the target
        public float radius;
    }
    [Serializable] public sealed class StoryChapter { public string id, title, intro; public string[] steps; }
    [Serializable] public sealed class StoryData { public string startPort = "lisbon"; public List<CharacterDef> characters = new List<CharacterDef>(); public List<StoryChapter> chapters = new List<StoryChapter>(); public List<StoryStep> steps = new List<StoryStep>(); public List<Dialogue> dialogues = new List<Dialogue>(); }

    /// <summary>All static game data.</summary>
    public sealed class GameData
    {
        static GameData i; public static GameData I { get { if (i == null) { i = new GameData(); i.Load(); } return i; } }
        public GoodDef[] Goods; public NationDef[] Nations; public ShipDef[] Ships; public PartDef[] Parts; public OfficerDef[] Officers; public DiscoveryDef[] Discoveries; public StoryData Story;
        readonly Dictionary<string, object> by = new Dictionary<string, object>();
        void Load()
        {
            Goods = DataFile.Load<GoodDef[]>("goods") ?? new GoodDef[0]; Nations = DataFile.Load<NationDef[]>("nations") ?? new NationDef[0]; Ships = DataFile.Load<ShipDef[]>("shipdefs") ?? new ShipDef[0];
            Parts = DataFile.Load<PartDef[]>("parts") ?? new PartDef[0]; Officers = DataFile.Load<OfficerDef[]>("officers") ?? new OfficerDef[0]; Discoveries = DataFile.Load<DiscoveryDef[]>("discoveries") ?? new DiscoveryDef[0];
            Story = DataFile.Load<StoryData>("story") ?? new StoryData();
            foreach (var g in Goods) by["g:" + g.id] = g; foreach (var n in Nations) by["n:" + n.id] = n; foreach (var s in Ships) by["s:" + s.id] = s; foreach (var p in Parts) by["p:" + p.id] = p;
            foreach (var o in Officers) by["o:" + o.id] = o; foreach (var c in Story.characters) by["c:" + c.id] = c;
            foreach (var d in Discoveries) { by["d:" + d.id] = d; if (d.x == 0 && d.z == 0) { var q = Geo.FromLonLat(d.lon, d.lat); d.x = q.x; d.z = q.y; } }
            foreach (var s in Story.steps) by["t:" + s.id] = s; foreach (var d in Story.dialogues) by["l:" + d.id] = d;
        }
        T Find<T>(string k) where T : class => by.TryGetValue(k, out var o) ? (T)o : null;
        public GoodDef Good(string id) => Find<GoodDef>("g:" + id); public NationDef Nation(string id) => Find<NationDef>("n:" + id); public ShipDef Ship(string id) => Find<ShipDef>("s:" + id);
        public PartDef Part(string id) => Find<PartDef>("p:" + id); public OfficerDef Officer(string id) => Find<OfficerDef>("o:" + id); public CharacterDef Character(string id) => Find<CharacterDef>("c:" + id);
        public DiscoveryDef Discovery(string id) => Find<DiscoveryDef>("d:" + id); public StoryStep Step(string id) => Find<StoryStep>("t:" + id); public Dialogue Talk(string id) => Find<Dialogue>("l:" + id);
        [UnityEngine.RuntimeInitializeOnLoadMethod(UnityEngine.RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() => i = null;
    }
}
