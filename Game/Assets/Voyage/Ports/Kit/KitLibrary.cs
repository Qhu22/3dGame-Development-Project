using System;
using System.Collections.Generic;
using UnityEngine;

namespace Voyage.Ports
{
    /// <summary>One building or prop. Model frame: origin on the ground at the middle of the footprint, front (door side, street side, water side) = +z, +x to the right when looking out of the front door... seen from above x right, z front.</summary>
    [Serializable]
    public sealed class KitItem
    {
        public string id, category, style, model;     // model = Resources path without extension, e.g. "Voyage/Kit/house_iberian_1"
        public float w, d, h;                          // width along x, depth along z, height
        public float weight = 1; public int minSize;   // how often it is picked; smallest port size that uses it
        public float[] door, sign; public float[][] lights, spots; // xyz; spots = xyz + yaw + PersonAct number, where people work
        public bool solid = true;                      // gets a collider
    }
    /// <summary>All pieces towns are built from: kit_*.json plus models. STUB of the lookup; rendering is up to the ports owner, who may combine meshes (all use the one material Surface).
    /// Categories: house, market, shipyard, tavern, harbor, guild, church, palace, warehouse, wall, tower, gate, fountain, quay, steps, pier, crane, slipway, stall, prop, lamp, boat, cart, landmark, farm, windmill, far. Styles: iberian italian french english hanse nordic maghreb ottoman aegean, or any.</summary>
    public static class Kit
    {
        static List<KitItem> all; static Dictionary<string, KitItem> by; static readonly Dictionary<string, Mesh> meshes = new Dictionary<string, Mesh>();
        public static List<KitItem> All { get { if (all == null) Load(); return all; } }
        static void Load()
        {
            all = new List<KitItem>(); by = new Dictionary<string, KitItem>();
            foreach (var f in new[] { "kit_buildings", "kit_harbour" }) { if (Resources.Load<TextAsset>("Voyage/Data/" + f) == null) continue; var l = DataFile.Load<KitItem[]>(f); if (l != null) all.AddRange(l); }
            foreach (var i in all) by[i.id] = i;
        }
        public static KitItem Get(string id) { if (all == null) Load(); return by.TryGetValue(id, out var i) ? i : null; }
        /// <summary>Pieces of a category for a style; falls back to style "any", then to any style.</summary>
        public static List<KitItem> Find(string category, string style)
        {
            var r = All.FindAll(i => i.category == category && i.style == style); r.AddRange(All.FindAll(i => i.category == category && i.style == "any")); return r.Count > 0 ? r : All.FindAll(i => i.category == category);
        }
        /// <summary>Readable mesh of a piece in the model frame. part "" = full detail, "lod1" = simple version if the model has one.</summary>
        public static Mesh Mesh(KitItem i, string part = "")
        {
            string k = i.model + part; if (meshes.TryGetValue(k, out var m)) return m; var go = Resources.Load<GameObject>(i.model); if (go) foreach (var f in go.GetComponentsInChildren<MeshFilter>(true)) { bool lod = f.name.EndsWith("lod1"); if (lod == (part == "lod1")) m = f.sharedMesh; }
            if (!m && part == "lod1") m = Mesh(i); return meshes[k] = m;
        }
        static Material mat; public static Material Material { get { if (!mat) mat = Resources.Load<Material>("Voyage/Kit/Surface"); return mat; } }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() { all = null; by = null; meshes.Clear(); mat = null; }
    }
}
