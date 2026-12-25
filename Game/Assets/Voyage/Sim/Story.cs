using System.Collections.Generic;

namespace Voyage.Sim
{
    /// <summary>Main story, conditions and dialogue. (story owner) STUB: bodies are placeholders, signatures are fixed.</summary>
    public static partial class Story
    {
        /// <summary>Starts listening to the Bus. Called once when a game starts or loads.</summary>
        public static void Begin() { }
        public static StoryStep Now => G.S == null ? null : G.D.Step(G.S.story.step);
        /// <summary>"3/10" or empty.</summary>
        public static string Progress => "";
        /// <summary>Map position of the present goal; false if it has none.</summary>
        public static bool Goal(out double x, out double z, out string label) { x = z = 0; label = null; return false; }
        /// <summary>Dialogue waiting to be shown at this place, or null. The caller shows it with Ui.I.Talk and then calls Spoken.</summary>
        public static Dialogue Pending(string port, FacilityKind? place) => null;
        public static void Spoken(string dialogueId, string lastNode) { }
        public static bool Check(string cond) => true;
        public static void Apply(string set) { }
        /// <summary>Three lines for the "지난 항해" card after loading.</summary>
        public static string[] Recap() => new string[0];
        /// <summary>A short line somebody aboard or ashore says now (idle talk), or null.</summary>
        public static DialogueLine Chatter(string situation) => null;
    }
}
