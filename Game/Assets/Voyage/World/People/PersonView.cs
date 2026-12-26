using UnityEngine;

namespace Voyage.World
{
    public enum PersonAct { Stand, Walk, Run, Talk, Sit, Carry, Haul, Hammer, Sweep, Row, Wave, Steer, Fight, Swim, Lean, Fish, Dance, Drink }

    /// <summary>One visible person close to the camera (captain ashore, quest givers). look: captain, sailor, merchant, guard, noble, priest, woman, worker, child, pirate, or a character id from story.json.
    /// STUB: the people owner implements Build and Animate, keeping these members. Until then a capsule stands in.</summary>
    public sealed partial class PersonView : MonoBehaviour
    {
        public string Look; public int Seed; public PersonAct Act;
        /// <summary>Walking speed in m/s; the legs follow it.</summary>
        public float Speed;
        bool built;
        public static PersonView Create(string look, int seed, Transform parent)
        {
            var go = new GameObject("Person " + look); go.transform.SetParent(parent, false); var v = go.AddComponent<PersonView>(); v.Look = look; v.Seed = seed; v.Build(ref v.built);
            if (!v.built) { var c = GameObject.CreatePrimitive(PrimitiveType.Capsule); Destroy(c.GetComponent<Collider>()); c.transform.SetParent(go.transform, false); c.transform.localPosition = new Vector3(0, 0.87f, 0); c.transform.localScale = new Vector3(0.45f, 0.87f, 0.45f); }
            return v;
        }
        partial void Build(ref bool done);
        partial void Animate(float dt);
        void Update() => Animate(Time.deltaTime);
    }

    /// <summary>One member of a crowd. Without parent, pos is a scene position; with parent it is local to it (sailors on a moving deck).</summary>
    public struct Person { public Vector3 pos; public float yaw; public PersonAct act; public float speed, phase; public string look; public int seed; public Transform parent; }
    /// <summary>Hundreds of people drawn with instancing. STUB: the people owner fills the partial methods. Ids stay valid until Remove. Scene positions are moved automatically on WorldSpace.Shifted and Scrolled.</summary>
    public static partial class Crowd
    {
        public static int Add(in Person p) { int id = 0; AddImpl(p, ref id); return id; }
        public static void Set(int id, in Person p) => SetImpl(id, p);
        /// <summary>Cheap per-frame update for walkers.</summary>
        public static void Move(int id, Vector3 pos, float yaw, PersonAct act, float speed) => MoveImpl(id, pos, yaw, act, speed);
        public static void Remove(int id) => RemoveImpl(id);
        static partial void AddImpl(in Person p, ref int id); static partial void SetImpl(int id, in Person p); static partial void MoveImpl(int id, Vector3 pos, float yaw, PersonAct act, float speed); static partial void RemoveImpl(int id);
    }
}
