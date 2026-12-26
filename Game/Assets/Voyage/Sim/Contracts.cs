using System;
using System.Collections.Generic;
using UnityEngine;

namespace Voyage.Sim
{
    public enum FacilityKind { Harbor, Market, Shipyard, Tavern, Guild, Church, Palace, Square }

    /// <summary>What the screens offer to the game. Implemented by Voyage.UI, reached through Ui.I.</summary>
    public interface IGameUI
    {
        bool AnyOpen { get; }
        void ShowTitle(bool on);
        void ShowHud(bool on);
        /// <summary>The one screen for everything needed in port: 팔기 / 사기 / 보급·선원 / 의뢰 / 조선소 / 주점 / 출항.</summary>
        void OpenPort(string portId, FacilityKind start);
        void OpenMap(); void OpenJournal(); void OpenPause(); void OpenShip();
        void Talk(Dialogue d, Action<string> done);          // done gets the id of the last node
        void Confirm(string title, string body, string yes, string no, Action<bool> done);
        void Prompt(string key, string text);                // "E  교역소 들어가기"; null hides it
        void Banner(string title, string sub, float seconds); // arriving at a port, new chapter
        void Report(string title, List<(string label, string value, int sign)> rows, string button, Action done); // battle or voyage results
        void Fade(float target, float seconds, Action done = null); // 0 clear .. 1 black
        void Loading(string text, float progress);            // progress < 0 hides it
        void CloseAll();
    }
    public static class Ui { public static IGameUI I; [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() => I = null; }

    public enum RescueKind { FreeShip, TowToPort, LastPort }
    /// <summary>What the screens may ask of the game. Implemented by Voyage.Game.GameFlow, reached through Flow.I.</summary>
    public interface IGameFlow
    {
        void NewGame(string captain, int difficulty); void Continue(string slot); void SaveNow(string slot); void QuitToTitle(); void QuitGame();
        void Undock(); void GoAshore(); void BackAboard();
        void SetCourse(string portId); void SetCourse(double x, double z); void ClearCourse();
        /// <summary>Remaining route in map coordinates, empty if none.</summary>
        IReadOnlyList<Unity.Mathematics.double2> Route { get; }
        bool AutoSail { get; set; }
        /// <summary>1, 4 or 12. TravelMax says what is allowed here and TravelWhy why it is limited.</summary>
        float Travel { get; set; } float TravelMax { get; } string TravelWhy { get; }
        bool Paused { get; set; }
        void Rescue(RescueKind k);
        /// <summary>Lets days pass at the inn or in the yard: fades, advances calendar and simulation.</summary>
        void Rest(int days, Action done);
        void ShipChanged();                                  // after buying, refitting or repairing
    }
    public static class Flow { public static IGameFlow I; [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() => I = null; }
}
