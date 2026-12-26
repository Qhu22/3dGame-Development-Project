using Unity.Mathematics;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using Voyage.Physics;
using Voyage.Ships;

namespace Voyage.Game
{
    public enum CamMode { Orbit, Helm, Walk, Telescope, Cinematic }

    /// <summary>One camera for the whole game. The horizon stays level; the camera never goes under water or into land.</summary>
    [DefaultExecutionOrder(500)]
    public sealed class CameraRig : MonoBehaviour
    {
        public static CameraRig I { get; private set; }
        public CamMode Mode = CamMode.Orbit; public Transform Target; public float Distance = 38, Yaw, Pitch = 14, WalkHeight = 1.6f;
        public Vector3 CinePos, CineLook; public float CineFov = 50;
        Camera cam; float dist, fov = 55, tele = 0, idle, shake; Vector3 focus, vel; bool snap = true; CamMode before;
        void Awake()
        {
            I = this; cam = gameObject.AddComponent<Camera>(); cam.tag = "MainCamera"; cam.nearClipPlane = 0.25f; cam.farClipPlane = 24000; cam.fieldOfView = 55; cam.allowHDR = true;
            var d = cam.GetUniversalAdditionalCameraData(); d.renderPostProcessing = true; d.antialiasing = AntialiasingMode.SubpixelMorphologicalAntiAliasing; d.requiresDepthTexture = true; d.requiresColorTexture = true; d.dithering = true;
            gameObject.AddComponent<AudioListener>(); View.Cam = cam; WorldSpace.Shifted += OnShift;
        }
        void OnDestroy() { WorldSpace.Shifted -= OnShift; if (I == this) I = null; }
        void OnShift(Vector3 d) { focus += d; transform.position += d; CinePos += d; CineLook += d; }
        public void Follow(Transform t, float distance, float yaw) { Target = t; Distance = distance; dist = distance; Yaw = yaw; snap = true; }
        public void SnapNow() => snap = true;
        void LateUpdate()
        {
            float dt = Time.unscaledDeltaTime; var look = Controls.LookDelta * 0.11f; if (Options.I.invertY) look.y = -look.y;
            bool wantTele = Mode != CamMode.Cinematic && Bus.Mode == GameMode.Sailing && Controls.Held(Act.Telescope); tele = Mathf.MoveTowards(tele, wantTele ? 1 : 0, dt * 4); View.Telescope = tele > 0.5f; View.Magnify = Mathf.Lerp(1, 7, tele); look /= Mathf.Lerp(1, 5, tele);
            Yaw += look.x; Pitch = Mathf.Clamp(Pitch - look.y, Mode == CamMode.Walk ? -30 : -12, 78);
            if (Mode == CamMode.Cinematic) { transform.position = CinePos; transform.LookAt(CineLook); cam.fieldOfView = CineFov; View.Focus = Target ? Target.position : CineLook; return; }
            if (!Target) { View.Focus = transform.position; return; }
            Distance = Mathf.Clamp(Distance * (1 - Controls.Zoom * 0.12f), Mode == CamMode.Walk ? 1.8f : 12, Mode == CamMode.Walk ? 9 : 160); dist = Mathf.Lerp(dist, Distance, 1 - Mathf.Exp(-dt * 6));
            // follow without copying roll and pitch of the ship, and damp the heave so the horizon stays calm
            float up = Mode == CamMode.Walk ? WalkHeight : Mathf.Lerp(5, 13, Mathf.InverseLerp(12, 90, dist)); var want = Target.position + Vector3.up * up; if (Mode != CamMode.Walk) want.y = Mathf.Lerp(focus.y, want.y, snap ? 1 : 1 - Mathf.Exp(-dt * (Options.I.reduceMotion ? 0.8f : 2f)));
            focus = snap ? want : new Vector3(want.x, Mode == CamMode.Walk ? Mathf.SmoothDamp(focus.y, want.y, ref vel.y, 0.12f) : want.y, want.z); snap = false;
            var rot = Quaternion.Euler(Pitch, Yaw, 0); var dir = rot * Vector3.back; float d = tele > 0 ? Mathf.Lerp(dist, 0.1f, tele) : dist;
            if (Mode == CamMode.Walk && UnityEngine.Physics.SphereCast(focus, 0.22f, dir, out var hit, d, ~LayerMask.GetMask("Ignore Raycast", "Walker", "Trigger"), QueryTriggerInteraction.Ignore)) d = Mathf.Max(0.5f, hit.distance);
            var pos = focus + dir * d + Vector3.up * (tele * 4); float floor = MapData.I != null ? Mathf.Max(MapData.I.HeightAt(pos) + 1.2f, Mode == CamMode.Walk ? -99 : PhysicsWorld.WaterHeight(pos) + 1.4f) : 0; if (pos.y < floor) pos.y = floor;
            shake = Mathf.Max(shake, View.Shake * Options.I.cameraShake * (Options.I.reduceMotion ? 0.2f : 1)); View.Shake = 0; if (shake > 0.001f) { float t = Time.unscaledTime * 27; pos += rot * new Vector3(Mathf.PerlinNoise(t, 1) - 0.5f, Mathf.PerlinNoise(2, t) - 0.5f, 0) * (shake * 1.6f); shake = Mathf.MoveTowards(shake, 0, dt * 1.6f); }
            transform.SetPositionAndRotation(pos, rot); float speedFov = EnvSystem.Travel > 1 && !Options.I.reduceMotion ? 6 : 0; fov = Mathf.Lerp(fov, 55 + speedFov, 1 - Mathf.Exp(-dt * 2)); cam.fieldOfView = Mathf.Lerp(fov, 8.5f, tele); View.Focus = Target.position;
        }
    }
}
