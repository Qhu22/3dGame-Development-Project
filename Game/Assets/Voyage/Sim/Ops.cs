using System.Collections.Generic;

namespace Voyage.Sim
{
    /// <summary>One line of the market screen.</summary>
    public sealed class MarketRow { public GoodDef good; public int buy, sell, stock, held; public float avgCost; public int trend; /* -1 cheap, 0, 1 dear */ public bool supply, demand, banned; public string bestPort; public int bestSell, bestProfit; public bool bestIsRumor; public double bestDay; }
}
