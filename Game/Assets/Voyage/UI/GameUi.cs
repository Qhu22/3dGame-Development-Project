using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Voyage.Sim;

namespace Voyage.UI
{
    /// <summary>All screens. Created once by Bootstrap before the world exists. PARTLY STUB: the ui owner fills HUD, title, map, pause, dialogue and messages; port, ship and journal pages belong to the uiport owner.</summary>
    public sealed class GameUi : MonoBehaviour, IGameUI
    {
        public static GameUi Create() { var go = new GameObject("UI"); DontDestroyOnLoad(go); var u = go.AddComponent<GameUi>(); Ui.I = u; return u; }
        UIDocument pages;
        void Awake() { pages = Kit.Layer("Pages", 20, transform); Pages.Host = pages.rootVisualElement; }
        void Update() => Pages.Tick(Time.unscaledDeltaTime);
        public bool AnyOpen => Pages.Any;
        public void OpenPort(string portId, FacilityKind start) => Pages.Open(new PortPage(portId, start)); public void OpenJournal() => Pages.Open(new JournalPage()); public void OpenShip() => Pages.Open(new ShipPage()); public void CloseAll() => Pages.CloseAll();
        public void ShowTitle(bool on) { } public void ShowHud(bool on) { } public void OpenMap() { } public void OpenPause() { }
        public void Talk(Dialogue d, Action<string> done) => done?.Invoke(d.nodes.Count > 0 ? d.nodes[d.nodes.Count - 1].id : null);
        public void Confirm(string title, string body, string yes, string no, Action<bool> done) => done?.Invoke(true);
        public void Prompt(string key, string text) { } public void Banner(string title, string sub, float seconds) { }
        public void Report(string title, List<(string label, string value, int sign)> rows, string button, Action done) => done?.Invoke();
        public void Fade(float target, float seconds, Action done = null) => done?.Invoke(); public void Loading(string text, float progress) { }
    }
}
