using System.Collections;
using Unity.Mathematics;
using UnityEngine;
using Voyage.Physics;
using Voyage.Ships;
using Voyage.Sim;

namespace Voyage.Game
{
    /// <summary>The only object in the scene. Builds the camera, screens and world, then shows the title or the situation asked for by Dev options.</summary>
    public sealed class Bootstrap : MonoBehaviour
    {
        /// <summary>True when the world is standing and the first situation is ready. Automated tests wait for it.</summary>
        public static bool Ready;
        IEnumerator Start()
        {
            Ready = false; Application.runInBackground = true; Time.fixedDeltaTime = 0.02f; Time.maximumDeltaTime = 0.1f; ApplyOptions(); Options.Changed += ApplyOptions;
            new GameObject("Camera").AddComponent<CameraRig>(); if (Ui.I == null) UI.GameUi.Create(); Ui.I?.Fade(1, 0); Ui.I?.Loading("유럽 지도를 펼치는 중", 0.05f); yield return null; yield return null;
            MapData.Load(); Ui.I?.Loading("바다를 채우는 중", 0.4f); yield return null; WorldRig.Create(); var flow = new GameObject("GameFlow").AddComponent<GameFlow>(); Ui.I?.Loading("항구를 짓는 중", 0.7f); yield return null; Ui.I?.Loading(null, -1);
            if (Dev.Active) yield return Staged(flow); else { flow.ShowTitle(); yield return null; } Ready = true;
        }
        void OnDestroy() => Options.Changed -= ApplyOptions;
        static void ApplyOptions()
        {
            var o = Options.I; QualitySettings.vSyncCount = o.vsync ? 1 : 0; Application.targetFrameRate = o.fpsLimit > 0 ? o.fpsLimit : -1; if (QualitySettings.names.Length > 0) QualitySettings.SetQualityLevel(QualitySettings.names.Length - 1, false);
            AudioListener.volume = o.master; QualitySettings.shadowDistance = o.quality == 0 ? 120 : o.quality == 1 ? 220 : 340; QualitySettings.lodBias = o.quality == 0 ? 0.8f : o.quality == 1 ? 1.2f : 1.8f;
        }
        /// <summary>port, mode=title|dock|walk|sail|sea, x, z (or lon, lat), dist, bearing, ship, day, hour, wind, windfrom, hs, weather, sail, travel, gold.</summary>
        static IEnumerator Staged(GameFlow flow)
        {
            string mode = Dev.Get("mode", "dock"), port = Dev.Get("port", "lisbon"); if (mode == "title") { flow.ShowTitle(); yield return new WaitForSecondsRealtime(1); yield break; }
            if (Dev.Get("wind") != null || Dev.Get("weather") != null || Dev.Get("hs") != null) EnvSystem.Override = w =>
            {
                float u = Dev.Num("wind", math.length(w.wind)), from = Dev.Num("windfrom", Geo.Bearing(-w.wind.x, -w.wind.y)); w.wind = -Geo.Dir(from) * u; w.waveHeight = Dev.Num("hs", WaveField.HeightForWind(u)); string k = Dev.Get("weather"); if (k != null && System.Enum.TryParse(k, true, out WeatherKind q)) { w.kind = q; w.storm = q == WeatherKind.Storm ? 1 : 0; w.rain = q == WeatherKind.Storm ? 1 : q == WeatherKind.Rain ? 0.7f : 0; w.snow = q == WeatherKind.Snow ? 0.8f : 0; w.fog = q == WeatherKind.Fog ? 1 : 0; w.cloud = q == WeatherKind.Clear ? 0.2f : q == WeatherKind.Cloudy ? 0.5f : 0.95f; w.visibility = q == WeatherKind.Fog ? 350 : q == WeatherKind.Storm ? 3000 : q == WeatherKind.Clear ? 16000 : 9000; } return w;
            };
            var s = SaveFile.NewState("시험 선장", 1); s.day = Dev.Num("day", 100); s.hour = Dev.Num("hour", 9.5f); s.gold = (int)Dev.Num("gold", 5000); s.ship.id = Dev.Get("ship", s.ship.id); s.crew = math.max(s.crew, G.D.Ship(s.ship.id)?.crewMin ?? 12); var p = PortDb.Get(port) ?? PortDb.All[0];
            if (mode == "sail" || mode == "sea") { double2 at = Dev.Get("x") != null ? new double2(Dev.Num("x", 0), Dev.Num("z", 0)) : Dev.Get("lon") != null ? Geo.FromLonLat(Dev.Num("lon", 0), Dev.Num("lat", 45)) : p.ToMap(0, Dev.Num("dist", 160)); s.dockedPort = null; s.x = at.x; s.z = at.y; s.heading = Dev.Num("bearing", p.heading); } else s.dockedPort = p.id;
            flow.Begin(s, true); float t = 0; while (Bus.Mode == GameMode.Cutscene || Bus.Mode == GameMode.Title) { t += Time.unscaledDeltaTime; if (t > 40) break; yield return null; } yield return new WaitForSecondsRealtime(0.6f); if (mode == "walk") { Ui.I?.CloseAll(); flow.GoAshore(); }
            if (mode == "sail" || mode == "sea") { PlayerHelm.SailOrder = Dev.Num("sail", 1); flow.Travel = Dev.Num("travel", 1); } if (Dev.Get("course") != null) { flow.SetCourse(Dev.Get("course")); yield return new WaitForSecondsRealtime(0.5f); flow.AutoSail = true; }
            var c = CameraRig.I; if (Dev.Get("camdist") != null) c.Distance = Dev.Num("camdist", 40); if (Dev.Get("yaw") != null) c.Yaw = Dev.Num("yaw", 0); if (Dev.Get("pitch") != null) c.Pitch = Dev.Num("pitch", 14); c.SnapNow();
        }
    }
}
