using UnityEngine;

namespace Voyage
{
    /// <summary>The camera everybody draws for. Set by CameraRig (Voyage.Game).</summary>
    public static class View
    {
        public static Camera Cam;
        /// <summary>What the camera is looking at (player's ship or captain), scene space.</summary>
        public static Vector3 Focus;
        /// <summary>1 normally; about 6-8 while the telescope is up.</summary>
        public static float Magnify = 1f;
        public static bool Telescope;
        public static Vector3 Position => Cam ? Cam.transform.position : Vector3.zero;
        /// <summary>Adds camera shake, 0..1. The rig reads and fades it.</summary>
        public static float Shake;
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset() { Cam = null; Focus = default; Magnify = 1; Telescope = false; Shake = 0; }
    }
}
