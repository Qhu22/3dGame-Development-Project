using System;
using Unity.Collections;
using Unity.Jobs;
using Unity.Mathematics;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Voyage.World
{
    /// <summary>Sun, moon, sky, clouds, haze and ambient light for the whole game. Everything follows Clock and Env; colours come from SkyTableJob, clouds from SkyClouds.shader.</summary>
    [WorldSystem(10), DefaultExecutionOrder(-150)]
    public sealed class SkySystem : MonoBehaviour
    {
        public static SkySystem I { get; private set; }
        /// <summary>Lightning light 0..1 this frame and the direction it comes from (written by SkyWeather).</summary>
        public static float Flash; public static Vector3 FlashDir = Vector3.up;
        /// <summary>Height of the real sun: sine of its elevation. Below 0 it has set.</summary>
        public static float SunHeight { get; private set; }
        /// <summary>0 by day, 1 when lamps should burn (night, and partly in fog and storm).</summary>
        public static float Lamps { get; private set; }
        /// <summary>Colour of the haze at the horizon (linear HDR) and mean sky brightness.</summary>
        public static Color HorizonColor { get; private set; }

        const int Size = 2048, Bands = 32; const double Tile = 24000;
        SkyPost post; Light sun; Material dome, cloudMat; Texture2D lut, map; Texture3D noise; Cubemap refl; readonly RenderTexture[] maps = new RenderTexture[3]; CommandBuffer cb; int band, a = 0, b = 1, work = 2; bool cloudsReady, sync = true;
        NativeArray<float3> trans, res; NativeArray<half4> lutData, cubeData; SkyTableJob job; JobHandle handle; bool running; double2 drift, fogDrift; float evolve, bow, cubeAge = 9, rainPast; double3 latch;
        static readonly int PSun = Shader.PropertyToID("_VoySunCol"), PZen = Shader.PropertyToID("_VoyZenith"), PHor = Shader.PropertyToID("_VoyHorizon"), PAir = Shader.PropertyToID("_VoyAir"), PSkyP = Shader.PropertyToID("_VoySkyP"), PAir2 = Shader.PropertyToID("_VoyAir2"), PDrift = Shader.PropertyToID("_VoyDrift"), PCS = Shader.PropertyToID("_VoyCloudSun"), PCA = Shader.PropertyToID("_VoyCloudAmb"),
            PA = Shader.PropertyToID("_VoyCloudA"), PB = Shader.PropertyToID("_VoyCloudB"), PCW = Shader.PropertyToID("_CW"), PCL = Shader.PropertyToID("_CL"), PCP = Shader.PropertyToID("_CP"), PST = Shader.PropertyToID("_SunTrue"), PSD = Shader.PropertyToID("_SunDisc"), PMD = Shader.PropertyToID("_MoonDir"), PMC = Shader.PropertyToID("_MoonCol"), PCC = Shader.PropertyToID("_CirrusCol"), PCi = Shader.PropertyToID("_Cirrus"), PNi = Shader.PropertyToID("_Night"), PSR = Shader.PropertyToID("_StarRot");

        void OnEnable()
        {
            I = this; trans = new NativeArray<float3>(SkyTableJob.NH * SkyTableJob.NM, Allocator.Persistent); res = new NativeArray<float3>(SkyTableJob.Count, Allocator.Persistent); lutData = new NativeArray<half4>(SkyTableJob.NU * SkyTableJob.NV, Allocator.Persistent); int cn = 0; for (int m = 0; m < SkyTableJob.CubeMips; m++) cn += 6 * (SkyTableJob.Cube >> m) * (SkyTableJob.Cube >> m); cubeData = new NativeArray<half4>(cn, Allocator.Persistent);
            new SkyTransJob { T = trans }.Run();
            lut = new Texture2D(SkyTableJob.NU, SkyTableJob.NV, TextureFormat.RGBAHalf, false, true) { name = "SkyTable", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear }; refl = new Cubemap(SkyTableJob.Cube, TextureFormat.RGBAHalf, SkyTableJob.CubeMips) { name = "SkyReflection", filterMode = FilterMode.Trilinear };
            map = new Texture2D(512, 512, TextureFormat.RGBA32, true, true) { name = "SkyMap", wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Trilinear, anisoLevel = 4 }; var tm = Resources.Load<TextAsset>("Voyage/Sky/skymap"); if (tm) map.SetPixelData(tm.bytes, 0); map.Apply(true, true);
            noise = new Texture3D(64, 64, 64, TextureFormat.RG16, true) { name = "CloudNoise", wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Trilinear }; var tn = Resources.Load<TextAsset>("Voyage/Sky/cloud3d"); if (tn) noise.SetPixelData(tn.bytes, 0); noise.Apply(true, true);
            dome = new Material(Load("SkyDome")) { name = "SkyDome" }; cloudMat = new Material(Load("SkyClouds")); cb = new CommandBuffer { name = "Clouds" };
            for (int i = 0; i < 3; i++) { maps[i] = new RenderTexture(Size, Size, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Linear) { name = "CloudMap" + i, useMipMap = true, autoGenerateMips = false, filterMode = FilterMode.Trilinear, wrapMode = TextureWrapMode.Clamp }; maps[i].Create(); }
            Shader.SetGlobalTexture("_VoySkyLut", lut); Shader.SetGlobalTexture("_VoySkyMap", map); Shader.SetGlobalTexture("_VoyCloud3D", noise);
            post = new SkyPost(transform); sun = TryGetComponent<Light>(out var had) ? had : gameObject.AddComponent<Light>(); sun.type = LightType.Directional; sun.shadows = LightShadows.Soft; sun.shadowStrength = 1; sun.shadowBias = 0.6f; sun.shadowNormalBias = 0.7f; var ex = sun.GetUniversalAdditionalLightData(); ex.usePipelineSettings = false; ex.softShadowQuality = SoftShadowQuality.High;
            RenderSettings.sun = sun; RenderSettings.skybox = dome; RenderSettings.fog = false; RenderSettings.ambientMode = AmbientMode.Custom; RenderSettings.defaultReflectionMode = DefaultReflectionMode.Custom; RenderSettings.customReflectionTexture = refl; RenderSettings.reflectionIntensity = 1; WorldSpace.Teleported += Snap; sync = true; cloudsReady = false; band = 0; Tick(0.02f);
        }
        static Shader Load(string n) { var s = Resources.Load<Shader>("Voyage/Sky/" + n); if (!s) Debug.LogError("sky shader missing: " + n); return s ? s : Shader.Find("Hidden/InternalErrorShader"); }
        void OnDisable()
        {
            WorldSpace.Teleported -= Snap; post.Dispose(); handle.Complete(); trans.Dispose(); res.Dispose(); lutData.Dispose(); cubeData.Dispose(); cb.Release(); foreach (var m in maps) if (m) { m.Release(); Destroy(m); } Destroy(lut); Destroy(map); Destroy(noise); Destroy(refl); Destroy(dome); Destroy(cloudMat); if (I == this) I = null;
        }
        /// <summary>Next frame computes everything at once (after a jump in place, hour or weather).</summary>
        public void Snap() { sync = true; cloudsReady = false; }
        void Update() => Tick(Time.deltaTime);
        /// <summary>For tests and title pictures: applies the present Clock and Env completely now.</summary>
        public void Now() { Snap(); rainPast = Env.Rain; Tick(0.0001f); Tick(0.0001f); }

        static float Smooth(float x, float lo, float hi) { x = Mathf.Clamp01((x - lo) / (hi - lo)); return x * x * (3 - 2 * x); }
        void Tick(float dt)
        {
            // the real sun; Env.SunDir shows the moon at night
            float ha = math.radians((Clock.Hour - 12) * 15), la = math.radians(45), de = math.radians(23.4f * math.sin((float)(Clock.Day - 81) / 365f * 2 * math.PI)); math.sincos(la, out float sl, out float cl); math.sincos(de, out float sd, out float cd); math.sincos(ha, out float sH, out float cH);
            var s = math.normalize(new float3(-cd * sH, sl * sd + cl * cd * cH, cl * sd - sl * cd * cH)); SunHeight = s.y; bool day = s.y > -0.06f; var moon = day ? math.normalize(new float3(-s.x, math.max(0.35f, -s.y), -s.z)) : Env.SunDir; float moonUp = Smooth(-s.y, 0.06f, 0.20f), grey = Smooth(Env.Cloud, 0.55f, 0.95f); grey = Mathf.Max(grey, Env.Fog, Env.Storm); float disc = 1 - grey; var opt = Options.I;

            if (running) { handle.Complete(); running = false; } bool cube = false; cubeAge += Mathf.Max(dt, 0); if (cubeAge > 0.5f || sync) { cube = true; cubeAge = 0; }
            void Go() => job = new SkyTableJob { Trans = trans, Lut = lutData, Refl = cubeData, Out = res, SunY = s.y, SunDir = s, MoonDir = moon, Moon = moonUp, Grey = grey * 0.96f, Storm = Env.Storm, Rain = Env.Rain, Fog = Env.Fog, Snow = Env.Snow, Floor = opt.highContrast ? 1.7f : 1f, Haze = 1f + 0.9f * Env.Cloud, DoCube = cube };
            if (sync) { Go(); job.Run(); cube = true; }
            Apply(s, moon, moonUp, disc, dt, cube || job.DoCube); if (!sync) { Go(); handle = job.Schedule(); running = true; }
            Clouds(day ? s : moon, dt); sync = false;
        }
        void Apply(float3 s, float3 moon, float moonUp, float disc, float dt, bool cube)
        {
            lut.SetPixelData(lutData, 0); lut.Apply(false, false); if (cube) { int o = 0; for (int m = 0; m < SkyTableJob.CubeMips; m++) for (int f = 0; f < 6; f++) { refl.SetPixelData(cubeData, m, (CubemapFace)f, o); o += (SkyTableJob.Cube >> m) * (SkyTableJob.Cube >> m); } refl.Apply(false, false); }
            float fl = Flash, amb = 1; float3 avg = res[SkyTableJob.Avg], key = res[SkyTableJob.Sun], hor = res[SkyTableJob.Horizon]; float night = 1 - res[15].x; var sh = new SphericalHarmonicsL2(); float3 lift = new float3(.012f, .017f, .028f) * (night * (Options.I.highContrast ? 2.2f : 1f)) + new float3(.55f, .65f, .9f) * (fl * 0.35f);
            for (int i = 0; i < 9; i++) { float3 v = res[SkyTableJob.Sh + i] * amb + (i == 0 ? lift : 0); sh[0, i] = v.x; sh[1, i] = v.y; sh[2, i] = v.z; } RenderSettings.ambientProbe = sh;
            var dir = (Vector3)Env.SunDir; float peak = Mathf.Max(key.x, key.y, key.z, 1e-4f); if (fl > 0.02f) { key += new float3(.75f, .85f, 1f) * (fl * 1.6f); peak = Mathf.Max(key.x, key.y, key.z); if (fl > 0.25f) dir = Vector3.Slerp(dir, FlashDir, 0.8f); }
            if (dir.y < 0.02f) dir = new Vector3(dir.x, 0.02f, dir.z).normalized; transform.rotation = Quaternion.LookRotation(-dir); sun.color = new Color(key.x / peak, key.y / peak, key.z / peak).gamma; sun.intensity = peak; sun.enabled = peak > 0.004f; sun.shadowStrength = Mathf.Lerp(0.55f, 1, disc);
            Lamps = Mathf.Max(1 - Smooth(Env.Daylight, 0.12f, 0.62f), 0.75f * Env.Storm, 0.65f * Env.Fog); HorizonColor = new Color(hor.x, hor.y, hor.z);
            // haze: 5% of the contrast is left at the visibility distance
            float vis = Mathf.Max(80, Env.Visibility), height = Mathf.Lerp(900, 150, Env.Fog); var L = (float3)Env.SunDir; double2 cw = new double2(WorldSpace.WaveX, WorldSpace.WaveZ) - drift; double2 sd = cw + (double2)(L.xz * (1500 / Mathf.Max(L.y, 0.22f))); fogDrift = Wrap(new double2(WorldSpace.WaveX, WorldSpace.WaveZ) - drift * 0.35, 2400);
            float shade = Smooth(Env.Cloud, 0.08f, 0.3f) * (1 - Smooth(Env.Cloud, 0.65f, 0.95f)) * 0.42f * Smooth(s.y, 0.03f, 0.25f) * (1 - Env.Fog); sd = Wrap(sd, Tile);
            Shader.SetGlobalVector(PSun, new Vector4(key.x, key.y, key.z, 1)); float3 z = res[SkyTableJob.Zenith]; Shader.SetGlobalVector(PZen, new Vector4(z.x, z.y, z.z, 1)); Shader.SetGlobalVector(PHor, new Vector4(hor.x, hor.y, hor.z, 1)); Shader.SetGlobalVector(PAir, new Vector4(hor.x, hor.y, hor.z, 3f / vis)); Shader.SetGlobalVector(PAir2, new Vector4(1 / height, Mathf.Max(Env.Fog, 0.45f * Env.Storm, 0.25f * Env.Rain), shade, Env.Cloud)); Shader.SetGlobalVector(PDrift, new Vector4((float)sd.x, (float)sd.y, (float)fogDrift.x, (float)fogDrift.y));
            float3 cs = res[SkyTableJob.CloudSun], ca = avg * math.lerp(1.12f, 0.92f, disc) * (1 - 0.35f * Env.Storm) + math.lerp(0, hor * 0.10f, disc) + lift * 0.7f + new float3(.7f, .8f, 1.1f) * (fl * 0.8f); Shader.SetGlobalVector(PCS, new Vector4(cs.x, cs.y, cs.z, 1)); Shader.SetGlobalVector(PCA, new Vector4(ca.x, ca.y, ca.z, 1));
            float2 az = math.normalizesafe(s.xz, new float2(0, 1)); Shader.SetGlobalVector(PSkyP, new Vector4(az.x, az.y, cloudsReady ? band / (float)Bands : 1, 1));
            // things only the dome draws
            float3 hs = res[SkyTableJob.HighSun]; float3 sc = res[SkyTableJob.Sun]; float up = Smooth(s.y, -0.06f, 0.01f); if (s.y <= -0.06f) sc = 0; else if (disc < 1) sc = math.lerp(sc, sc / math.max(0.06f, 1 - 0.94f * (1 - disc) * 0.96f), 1); var cam = View.Cam; float px = cam ? cam.pixelHeight / (2 * Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad)) : 900;
            dome.SetVector(PST, new Vector4(s.x, s.y, s.z, 0)); dome.SetVector(PSD, new Vector4(sc.x, sc.y, sc.z, up * disc)); dome.SetVector(PMD, new Vector4(moon.x, moon.y, moon.z, moonUp * Mathf.Clamp01(disc * 1.2f))); dome.SetVector(PMC, new Vector4(0.80f, 0.86f, 0.98f, 1)); dome.SetVector(PCC, new Vector4(hs.x, hs.y, hs.z, 1));
            rainPast = Mathf.Lerp(rainPast, Env.Rain, 1 - Mathf.Exp(-dt * 0.03f)); bow = Smooth(rainPast, 0.12f, 0.4f) * (1 - Env.Storm) * Smooth(s.y, 0.02f, 0.1f) * (1 - Smooth(s.y, 0.5f, 0.68f)) * (1 - Smooth(Env.Cloud, 0.6f, 0.85f)); var cd = Wrap(drift * 0.00002, 1); float hi = Mathf.Lerp(0.55f, 0.9f, Smooth(Env.Cloud, 0.15f, 0.5f)) * disc;
            dome.SetVector(PCi, new Vector4((float)-cd.x, (float)-cd.y, hi, bow)); float star = Smooth(-s.y, 0.09f, 0.24f) * disc; dome.SetVector(PNi, new Vector4(star, star, px, Options.I.reduceMotion ? 0 : (float)(Env.SeaTime % 1000)));
            var axis = new Vector3(0, 0.7071f, 0.7071f); dome.SetMatrix(PSR, Matrix4x4.Rotate(Quaternion.AngleAxis(Clock.Hour * 15f + (float)(Clock.Day % 365) * 0.986f, axis)));
            post.Tick(night, disc); if (cam && cam.clearFlags != CameraClearFlags.Skybox) cam.clearFlags = CameraClearFlags.Skybox; if (RenderSettings.sun != sun) RenderSettings.sun = sun;
        }
        static double2 Wrap(double2 v, double t) => v - math.floor(v / t) * t;

        /// <summary>Renders the next band of the cloud map. A finished map fades in while the following one is made, so nothing jumps.</summary>
        void Clouds(float3 light, float dt)
        {
            if (!Clock.Paused) { var w = (double2)Env.Wind; double sp = math.length(w); drift = Wrap(drift + (sp > 0.1 ? w / sp * math.min(4 + sp * 1.1, 26) : 0) * dt, Tile * 50); evolve = Mathf.Repeat(evolve + dt * (0.0010f + 0.0010f * Env.Storm), 1); }
            if (!cloudsReady) { Latch(light); Draw(b, 0, Bands); maps[b].GenerateMips(); Latch(light); Draw(a, 0, Bands); maps[a].GenerateMips(); band = 0; cloudsReady = true; Bind(); Latch(light); return; }
            int n = Mathf.Clamp(Mathf.CeilToInt(Bands * dt / 0.45f), 1, 8), end = Mathf.Min(Bands, band + n); Draw(work, band, end); band = end; if (band < Bands) return;
            maps[work].GenerateMips(); int old = a; a = b; b = work; work = old; band = 0; Bind(); Latch(light);
        }
        void Bind() { Shader.SetGlobalTexture(PA, maps[a]); Shader.SetGlobalTexture(PB, maps[b]); var p = Shader.GetGlobalVector(PSkyP); p.z = 0; Shader.SetGlobalVector(PSkyP, p); }
        void Latch(float3 light)
        {
            float st = Env.Storm, c = Env.Cloud, g = Smooth(c, 0.6f, 0.95f); var p = View.Position; var o = Wrap(new double2(WorldSpace.WaveX + p.x, WorldSpace.WaveZ + p.z) - drift, Tile); if (light.y < 0.03f) light = math.normalize(new float3(light.x, 0.03f, light.z));
            cloudMat.SetVector(PCW, new Vector4((float)o.x, (float)o.y, Mathf.Lerp(c * 0.95f, c * 1.1f, g), st)); cloudMat.SetVector(PCL, new Vector4(light.x, light.y, light.z, evolve)); cloudMat.SetVector(PCP, new Vector4(Mathf.Lerp(Mathf.Lerp(1150, 900, g), 650, st), Mathf.Lerp(Mathf.Lerp(1500, 1700, g), 3200, st), Mathf.Lerp(0.015f, 0.017f, st), 0));
        }
        void Draw(int target, int from, int to)
        {
            cb.Clear(); cb.SetRenderTarget(new RenderTargetIdentifier(maps[target], 0), RenderBufferLoadAction.Load, RenderBufferStoreAction.Store); cb.SetViewport(new Rect(0, 0, Size, Size)); int h = Size / Bands; cb.EnableScissorRect(new Rect(0, from * h, Size, (to - from) * h)); cb.DrawProcedural(Matrix4x4.identity, cloudMat, 0, MeshTopology.Triangles, 3, 1); cb.DisableScissorRect(); Graphics.ExecuteCommandBuffer(cb);
        }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() { I = null; Flash = 0; FlashDir = Vector3.up; SunHeight = 1; Lamps = 0; HorizonColor = Color.gray; }
    }
}
