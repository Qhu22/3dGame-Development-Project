using System.Collections.Generic;

namespace Voyage.Sim
{
    /// <summary>Trade. Prices in gold per ton. (economy owner) STUB: bodies are placeholders, signatures are fixed.</summary>
    public static partial class Market
    {
        public static List<MarketRow> Rows(string port) => new List<MarketRow>();
        /// <summary>Price of the next ton. buying = the player buys.</summary>
        public static int Price(string port, string good, bool buying) => 0;
        /// <summary>Total for a lot, including the price moving while trading.</summary>
        public static int Quote(string port, string good, int tons, bool buying) => 0;
        /// <summary>Most the player can buy now (gold, stock, hold) and what limits it.</summary>
        public static int MaxBuy(string port, string good, out string limit) { limit = ""; return 0; }
        public static Result Buy(string port, string good, int tons) => Result.No("준비 중");
        public static Result Sell(string port, string good, int tons) => Result.No("준비 중");
        /// <summary>Throws cargo overboard.</summary>
        public static int Dump(string good, int tons) => 0;
        /// <summary>Writes today's prices of a visited port into the ledger.</summary>
        public static void Record(string port) { }
        /// <summary>One free rumour a day about prices nearby; null if none.</summary>
        public static string AskRumor(string port) => null;
    }
}
