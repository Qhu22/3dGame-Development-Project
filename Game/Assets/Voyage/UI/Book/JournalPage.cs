namespace Voyage.UI { /// <summary>Journal: story, jobs, discoveries, price notes, log. STUB (uiport owner).</summary>
    public sealed class JournalPage : Page { public override void Build() => Root.Put(Kit.Div("vellum", Kit.Text("항해 일지", "h1"), Kit.Btn("닫기", Close))); } }
