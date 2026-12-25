using System;

namespace Voyage
{
    /// <summary>
    /// Put this on a MonoBehaviour that belongs to the running world (sea, land, sky, sound...). WorldRig creates one of each, in Order, after
    /// MapData, the wave field and Env are ready. Nobody has to register anything. Use OnEnable/OnDisable for setup and cleanup.
    /// Orders: 0-99 environment, 100-199 rendering, 200-299 ports, 300-399 ships and encounters, 400-499 sound, 500+ the rest.
    /// </summary>
    [AttributeUsage(AttributeTargets.Class, Inherited = false)]
    public sealed class WorldSystemAttribute : Attribute { public readonly int Order; public WorldSystemAttribute(int order) { Order = order; } }
}
