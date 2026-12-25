using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using Unity.Mathematics;
using UnityEngine;
using Voyage.Physics;
using Voyage.Ships;

namespace Voyage.Game
{
    /// <summary>Weather, wind, waves and light around the player, once per frame, before everything else.</summary>
    [WorldSystem(0), DefaultExecutionOrder(-200)]
    public sealed class EnvSystem : MonoBehaviour
    {
        /// <summary>Set by tests and by scripted storms: replaces parts of the climate sample.</summary>
        public static Func<WeatherSample, WeatherSample> Override;
        /// <summary>Travel multiplier, written by GameFlow.</summary>
        public static float Travel = 1; bool first = true;
        void OnEnable() { PhysicsWorld.Waves = new WaveField(); first = true; Tick(0.02f); }
        void OnDisable() => PhysicsWorld.Dispose();
        void Update() => Tick(Time.deltaTime);
        void Tick(float dt)
        {
            var c = WorldSpace.ToMap(View.Focus); var w = Climate.Sample(c.x, c.y, Clock.Day); if (Override != null) w = Override(w); float k = first ? 1 : 1 - math.exp(-dt * 0.5f);
            Env.Wind = math.lerp(Env.Wind, w.wind, k); Env.Current = math.lerp(Env.Current, w.current, k); Env.Cloud = math.lerp(Env.Cloud, w.cloud, k); Env.Rain = math.lerp(Env.Rain, w.rain, k); Env.Snow = math.lerp(Env.Snow, w.snow, k);
            Env.Fog = math.lerp(Env.Fog, w.fog, k); Env.Storm = math.lerp(Env.Storm, w.storm, k); Env.Visibility = math.lerp(Env.Visibility, w.visibility, k); Env.WaveHeight = math.lerp(Env.WaveHeight, w.waveHeight, k);
            if (w.kind != Env.Weather) { Env.Weather = w.kind; Bus.Fire(Ev.WeatherChanged, w.kind.ToString(), f: w.storm); }
            Env.SeaId = w.seaId; Env.SeaName = w.seaName; if (!Clock.Paused) Env.SeaTime += dt;
            float h = Clock.Hour, lat = 45, dec = 23.4f * math.sin((float)(Clock.Day - 81) / 365f * 2 * math.PI), ha = math.radians((h - 12) * 15), la = math.radians(lat), de = math.radians(dec);
            var sun = math.normalize(new float3(-math.cos(de) * math.sin(ha), math.sin(la) * math.sin(de) + math.cos(la) * math.cos(de) * math.cos(ha), math.cos(la) * math.sin(de) - math.sin(la) * math.cos(de) * math.cos(ha)));
            Env.Daylight = math.smoothstep(-0.10f, 0.16f, sun.y); Env.SunDir = sun.y > -0.06f ? sun : math.normalize(new float3(-sun.x, math.max(0.35f, -sun.y), -sun.z));
            PhysicsWorld.Waves?.Update(Env.SeaTime, Env.Wind, Env.WaveHeight, first ? 1000 : dt); first = false;
            Shader.SetGlobalVector("_VoyWind", new Vector4(Env.Wind.x, Env.Wind.y, Env.WindSpeed, (float)(Env.SeaTime % 3600))); Shader.SetGlobalVector("_VoySky", new Vector4(Env.Cloud, Env.Rain, Env.Fog, Env.Storm)); Shader.SetGlobalVector("_VoySun", new Vector4(Env.SunDir.x, Env.SunDir.y, Env.SunDir.z, Env.Daylight));
        }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() { Override = null; Travel = 1; }
    }

    /// <summary>Creates every [WorldSystem] and keeps the scene near zero.</summary>
    [DefaultExecutionOrder(-190)]
    public sealed class WorldRig : MonoBehaviour
    {
        public static WorldRig Create()
        {
            if (MapData.I == null) MapData.Load(); var go = new GameObject("World"); var rig = go.AddComponent<WorldRig>();
            foreach (var t in Systems()) { var c = new GameObject(t.Name); c.transform.SetParent(go.transform, false); try { c.AddComponent(t); } catch (Exception e) { Debug.LogException(e); } }
            Nav.Init(); return rig;
        }
        public static IEnumerable<Type> Systems() => AppDomain.CurrentDomain.GetAssemblies().Where(a => a.FullName.StartsWith("Voyage.")) /* not GetName(): Mono fails on it when the user folder has a Korean name */.SelectMany(a => a.GetTypes()).Where(t => typeof(MonoBehaviour).IsAssignableFrom(t) && t.GetCustomAttribute<WorldSystemAttribute>() != null).OrderBy(t => t.GetCustomAttribute<WorldSystemAttribute>().Order).ThenBy(t => t.Name);
        void Update()
        {
            Nav.Pump(); var p = View.Focus; p.y = 0;
            if (p.sqrMagnitude > 1500f * 1500f) { var d = -new Vector3(math.round(p.x / 16) * 16, 0, math.round(p.z / 16) * 16); View.Focus += d; WorldSpace.Shift(d); }
        }
        void OnDestroy() { Nav.Dispose(); MapData.I?.Dispose(); }
    }
}
