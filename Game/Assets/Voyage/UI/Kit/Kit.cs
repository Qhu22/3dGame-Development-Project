using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace Voyage.UI
{
    /// <summary>Building blocks for every screen, so that all of them look and sound the same. Styles: Resources/Voyage/UI/Voyage.uss (ink = over the sea, vellum = paper sheets).</summary>
    public static class Kit
    {
        /// <summary>A full-screen layer. Higher order is drawn on top: 10 HUD, 20 pages, 30 dialogue and questions, 40 toasts, 90 fade and loading.</summary>
        public static UIDocument Layer(string name, int order, Transform parent)
        {
            var ps = ScriptableObject.CreateInstance<PanelSettings>(); ps.name = name; ps.themeStyleSheet = Resources.Load<ThemeStyleSheet>("Voyage/UI/VoyageTheme"); ps.scaleMode = PanelScaleMode.ScaleWithScreenSize; ps.referenceResolution = new Vector2Int(1920, 1080); ps.screenMatchMode = PanelScreenMatchMode.MatchWidthOrHeight; ps.match = 0.5f; ps.sortingOrder = order;
            var go = new GameObject(name); go.transform.SetParent(parent, false); var d = go.AddComponent<UIDocument>(); d.panelSettings = ps; d.rootVisualElement.AddToClassList("fill"); d.rootVisualElement.pickingMode = PickingMode.Ignore; return d;
        }
        public static T Cls<T>(this T e, string classes) where T : VisualElement { if (!string.IsNullOrEmpty(classes)) foreach (var c in classes.Split(' ')) if (c.Length > 0) e.AddToClassList(c); return e; }
        public static T Put<T>(this T e, params VisualElement[] kids) where T : VisualElement { foreach (var k in kids) if (k != null) e.Add(k); return e; }
        public static VisualElement Div(string cls, params VisualElement[] kids) => new VisualElement().Cls(cls).Put(kids);
        public static VisualElement Row(params VisualElement[] kids) => Div("row", kids);
        public static VisualElement Col(params VisualElement[] kids) => Div("col", kids);
        public static Label Text(string s, string cls = "text") => new Label(s) { pickingMode = PickingMode.Ignore }.Cls(cls);
        public static VisualElement Rule() => Div("rule");
        public static VisualElement Gap(float px) { var v = new VisualElement(); v.style.width = v.style.height = px; v.style.flexShrink = 0; return v; }
        /// <summary>Button with click sound. why: when given, the button is refused with this text instead of doing nothing.</summary>
        public static Button Btn(string text, Action go, string cls = null, string why = null)
        {
            var b = new Button { text = text }.Cls("btn " + cls); b.RemoveFromClassList("unity-button");
            b.clicked += () => { if (!string.IsNullOrEmpty(why)) { Bus.Fire(Ev.UiDeny); Bus.Toast(why, ToastKind.Warn); return; } Bus.Fire(Ev.UiClick); go?.Invoke(); }; if (!string.IsNullOrEmpty(why)) { b.style.opacity = 0.5f; Tip(b, why); } return b;
        }
        /// <summary>A key with its meaning, for example [E] 교역소 들어가기.</summary>
        public static VisualElement Key(Act a, string text) => Row(Text(Controls.KeyName(a), "keycap"), Text(text));
        public static VisualElement Meter(float v01, string cls = null) { var m = Div("meter " + (cls ?? (v01 < 0.25f ? "low" : v01 < 0.5f ? "warn" : ""))); var b = Div("bar"); b.style.width = Length.Percent(Mathf.Clamp01(v01) * 100); m.Add(b); return m; }
        public static void SetMeter(VisualElement m, float v01) { m[0].style.width = Length.Percent(Mathf.Clamp01(v01) * 100); m.EnableInClassList("low", v01 < 0.25f); m.EnableInClassList("warn", v01 >= 0.25f && v01 < 0.5f); }
        public static ScrollView Scroll(string cls = "grow") => new ScrollView(ScrollViewMode.Vertical) { horizontalScrollerVisibility = ScrollerVisibility.Hidden, mouseWheelScrollSize = 60 }.Cls(cls);
        public static void Show(this VisualElement e, bool on) => e.style.display = on ? DisplayStyle.Flex : DisplayStyle.None;

        /// <summary>Amount picker: −10 −1 [slider] +1 +10 전부. changed runs on every change.</summary>
        public static VisualElement Amount(int min, int max, int value, Action<int> changed, string unit = "")
        {
            var s = new SliderInt(min, Mathf.Max(min, max)) { value = value }.Cls("grow"); var n = Text(value + unit, "num strong"); n.style.minWidth = 90; void Set(int v) => s.value = Mathf.Clamp(v, min, max); s.RegisterValueChangedCallback(e => { n.text = e.newValue + unit; changed?.Invoke(e.newValue); });
            return Row(Btn("−10", () => Set(s.value - 10), "tiny"), Btn("−1", () => Set(s.value - 1), "tiny"), s, Btn("+1", () => Set(s.value + 1), "tiny"), Btn("+10", () => Set(s.value + 10), "tiny"), Btn("전부", () => Set(max), "tiny"), n);
        }
        static Label tip;
        public static T Tip<T>(this T e, string text) where T : VisualElement
        {
            e.pickingMode = PickingMode.Position; void Hide() { tip?.RemoveFromHierarchy(); tip = null; }
            e.RegisterCallback<PointerEnterEvent>(ev => { Hide(); var root = e.panel?.visualTree; if (root == null) return; tip = Text(text, "tip"); root.Add(tip); var r = e.worldBound; tip.style.left = Mathf.Min(r.xMin, root.worldBound.width - 440); tip.style.top = r.yMax + 6 > root.worldBound.height - 120 ? r.yMin - 60 : r.yMax + 6; });
            e.RegisterCallback<PointerLeaveEvent>(ev => Hide()); e.RegisterCallback<DetachFromPanelEvent>(ev => Hide()); return e;
        }
    }
}
