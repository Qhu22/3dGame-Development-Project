using Voyage.Sim;
namespace Voyage.UI
{
    /// <summary>Everything done in port on one page. STUB: the uiport owner replaces the body; keep the constructor.</summary>
    public sealed class PortPage : Page { readonly string port; readonly FacilityKind start; public PortPage(string port, FacilityKind start) { this.port = port; this.start = start; } public override void Build() => Root.Put(Kit.Div("vellum", Kit.Text(port + " " + start, "h1"), Kit.Btn("출항", () => { Close(); Flow.I?.Undock(); }, "main"), Kit.Btn("항구 걷기", () => { Close(); Flow.I?.GoAshore(); }))); public override bool Back() { Close(); Flow.I?.GoAshore(); return true; } }
}
