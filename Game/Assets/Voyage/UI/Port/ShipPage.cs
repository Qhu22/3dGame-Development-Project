namespace Voyage.UI { /// <summary>Own ship: condition, cargo, crew, officers, parts. STUB (uiport owner).</summary>
    public sealed class ShipPage : Page { public override void Build() => Root.Put(Kit.Div("vellum", Kit.Text("배", "h1"), Kit.Btn("닫기", Close))); } }
