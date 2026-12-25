using UnityEngine;

namespace Voyage
{
    /// <summary>Publishes the shared texture arrays to all shaders.</summary>
    public static class SurfaceSet
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        public static void Publish()
        {
            foreach (var (k, n) in new[] { ("diff", "_VoyAlbedo"), ("nor", "_VoyNormal"), ("arm", "_VoyArm") }) { var t = Resources.Load<Texture2DArray>("Voyage/Kit/Surface_" + k); if (t) Shader.SetGlobalTexture(n, t); else Debug.LogWarning("재질 묶음이 없습니다. 메뉴 Voyage/3을 실행하세요"); }
        }
    }
}
