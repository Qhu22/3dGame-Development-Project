using System.Collections.Generic;

namespace Voyage.Sim
{
    /// <summary>Save files, written safely and with a version. (economy owner) STUB: bodies are placeholders, signatures are fixed.</summary>
    public static partial class SaveFile
    {
        public static readonly string[] Slots = { "auto", "1", "2", "3" };
        public static GameState NewState(string captain, int difficulty) => new GameState { captain = captain };
        public static Result Write(string slot) => Result.No("준비 중");
        /// <summary>Loads into G.S. Falls back to the previous copy when the file is damaged.</summary>
        public static Result Read(string slot) => Result.No("준비 중");
        /// <summary>Head of a save without loading it, or null.</summary>
        public static GameState Peek(string slot) => null;
        public static string Newest => null;
    }
}
