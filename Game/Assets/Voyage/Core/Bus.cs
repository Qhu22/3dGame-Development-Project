using System;
using System.Collections.Generic;
using UnityEngine;

namespace Voyage
{
    public enum ToastKind { Info, Good, Warn, Bad }
    /// <summary>What the player is doing. Set by GameFlow.</summary>
    public enum GameMode { Title, Sailing, Docked, Ashore, Battle, Cutscene }

    /// <summary>One game event. Id says what happened, Key what it concerns, N how much.</summary>
    public struct GameEvent
    {
        public Ev Id; public string Key; public string Key2; public int N; public Vector3 Pos; public float F; public GameObject Obj;
    }
    public enum Ev
    {
        PortSighted, PortEntered, PortLeft, FacilityEntered,        // Key = port id, Key2 = facility kind
        GoodsBought, GoodsSold,                                       // Key = good id, Key2 = port id, N = tons, F = profit when sold
        SuppliesBought, CrewHired, CrewLost, WagesPaid,               // N = amount
        ShipBought, ShipRepaired, PartFitted,                         // Key = id
        BattleStarted, ShotFired, ShotHit, ShotSplash, ShipSunk, BattleWon, BattleLost, BattleEscaped, Boarded, // Key = ship id
        Discovery,                                                    // Key = discovery id
        JobAccepted, JobDone, JobFailed, StoryStep, StoryChoice,      // Key = id
        FameGained, TitleGained, GoldChanged,                         // N = change
        Grounded, Collision, AnchorDropped, AnchorUp, SailsSet, SailTorn, LeakStarted, LeakFixed, ManOverboard, // F = strength 0..1
        WeatherChanged, StormNear, DayPassed, Saved, Loaded,
        UiOpen, UiClose, UiClick, UiDeny, LineSpoken,                 // interface sounds
    }

    /// <summary>The only way modules tell each other that something happened. Subscribe in OnEnable, unsubscribe in OnDisable.</summary>
    public static class Bus
    {
        public static event Action<GameEvent> On;
        public static event Action<string, ToastKind> OnToast;
        public static event Action<GameMode, GameMode> ModeChanged;
        public static GameMode Mode { get; private set; } = GameMode.Title;

        public static void Fire(in GameEvent e)
        {
            var h = On; if (h == null) return;
            foreach (Action<GameEvent> d in h.GetInvocationList()) { try { d(e); } catch (Exception x) { Debug.LogException(x); } }
        }
        public static void Fire(Ev id, string key = null, string key2 = null, int n = 0, float f = 0, Vector3 pos = default, GameObject obj = null)
            => Fire(new GameEvent { Id = id, Key = key, Key2 = key2, N = n, F = f, Pos = pos, Obj = obj });
        public static void Toast(string text, ToastKind kind = ToastKind.Info) => OnToast?.Invoke(text, kind);
        public static void SetMode(GameMode m) { if (m == Mode) return; var a = Mode; Mode = m; ModeChanged?.Invoke(a, m); }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset() { On = null; OnToast = null; ModeChanged = null; Mode = GameMode.Title; }
    }
}
