using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Voyage.UI
{
    /// <summary>One full-window screen. Build fills Root once each time it is opened.</summary>
    public abstract class Page
    {
        public VisualElement Root { get; internal set; }
        /// <summary>False for pages that leave the world running (GameFlow pauses the world while Ui.AnyOpen, except in port).</summary>
        public virtual bool Blocks => true;
        public abstract void Build();
        public virtual void Closed() { } public virtual void Tick(float dt) { }
        /// <summary>Esc or B. Return true when the page used it itself, for example to close a sub-window.</summary>
        public virtual bool Back() => false;
        public void Close() => Pages.Close(this);
        /// <summary>Builds the page again after something changed (bought, sold, hired).</summary>
        public void Rebuild() { Root.Clear(); Build(); }
    }
    /// <summary>The stack of open pages. The newest gets the input; gameplay input is locked while any is open.</summary>
    public static class Pages
    {
        static readonly List<Page> open = new List<Page>(); public static VisualElement Host;
        public static bool Any { get { foreach (var p in open) if (p.Blocks) return true; return false; } }
        public static Page Top => open.Count > 0 ? open[open.Count - 1] : null;
        public static T Get<T>() where T : Page { foreach (var p in open) if (p is T t) return t; return null; }
        public static T Open<T>(T p) where T : Page
        {
            if (Host == null) return p; if (Top != null) Top.Root.Show(false); p.Root = Kit.Div("fill"); Host.Add(p.Root); open.Add(p); if (p.Blocks) Controls.UiLocks++; p.Build(); Bus.Fire(Ev.UiOpen); return p;
        }
        public static void Close(Page p)
        {
            if (!open.Remove(p)) return; if (p.Blocks) Controls.UiLocks = Math.Max(0, Controls.UiLocks - 1); p.Closed(); p.Root.RemoveFromHierarchy(); if (Top != null) Top.Root.Show(true); Bus.Fire(Ev.UiClose);
        }
        public static void CloseAll() { for (int i = open.Count - 1; i >= 0; i--) if (i < open.Count) Close(open[i]); }
        static int openedFrame = -1, count;
        public static void Tick(float dt)
        {
            if (open.Count != count) { count = open.Count; openedFrame = Time.frameCount; } var t = Top; if (t == null) return; t.Tick(dt);
            if (Time.frameCount > openedFrame + 1 && t == Top && (Controls.DownAlways(Act.Pause) || (UnityEngine.InputSystem.Gamepad.current?.buttonEast.wasPressedThisFrame ?? false)) && !t.Back()) Close(t);
        }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() { open.Clear(); Host = null; openedFrame = -1; count = 0; }
    }
}
