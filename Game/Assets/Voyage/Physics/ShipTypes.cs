using System;
using System.Collections.Generic;
using Unity.Collections;
using Unity.Mathematics;

namespace Voyage.Physics
{
    // Ship frame used everywhere: +z = bow, +x = starboard, +y = up, origin on the centre line at the keel's lowest point amidships.
    // Units: metres, tonnes for loads, newtons and kilograms inside the solver.

    public enum SailKind { Square, Lateen, Sprit }

    /// <summary>Hull shape as half-breadths: rows are stations along the ship, columns are heights above the keel.</summary>
    [Serializable]
    public sealed class HullTable
    {
        public float[] stations;       // z of every station, stern to bow
        public float[] heights;        // y of every column, 0 = keel
        public float[][] halfBreadth;  // [station][height]
        public float[] keelY;          // rise of the keel line at each station (0 amidships)
        public float[] sheerY;         // top edge of the watertight side at each station
    }
    [Serializable]
    public sealed class SailSpec
    {
        public string node;            // name of the sail mesh in the model
        public SailKind kind; public int mast;
        public float area;             // m2 fully set
        public float x, y, z;          // centre of the sail
        public float width, height;    // rough size, for the renderer
    }
    [Serializable] public sealed class GunSpec { public string node; public float x, y, z; public int side; } // side -1 port, +1 starboard, 0 bow

    /// <summary>Physical description of one ship type: ships.json (numbers) joined with ship_geometry.json (shape written by the Blender script).</summary>
    [Serializable]
    public sealed class ShipSpec
    {
        public string id, name;
        public float length, beam, depth;          // depth = keel to main deck
        public float hullMass, hullCgY;            // t, m above keel
        public float ballastMass, ballastCgY;
        public float cargoMax, cargoCgY;           // t
        public float gunMass, gunCgY;              // t each including powder and shot
        public float crewCgY; public int crewMin, crewMax, gunsMax;
        public float keelArea, rudderArea;         // m2 of lateral plane and rudder
        public float windageSide, windageFront;    // m2 of hull and rigging
        public int oars; public float oarForce;    // N per oar at full effort
        public float cd0;                          // hull resistance factor, tuned so top speed is right
        // feel: the solver calibrates its forces so that these hold at normal load, whatever the sail plan and hull look like
        public float topSpeed;                     // m/s, best speed under full sail in 9 m/s of wind
        public float accelTime;                    // s, time scale of speeding up and slowing down
        public float turnRate, turnLag, rudderTime;// deg/s at 6 m/s with full rudder; s until the hull follows; s from middle to hard over
        public float leewayDeg, heelAt9;           // deg of side slip close-hauled; deg of heel in 9 m/s of beam wind
        public float oarSpeed;                     // m/s under oars in calm
        public float[] helm, camera, bow, stern;   // xyz points of interest
        public HullTable hull; public List<SailSpec> sails = new List<SailSpec>(); public List<GunSpec> guns = new List<GunSpec>();
        public List<float[]> masts = new List<float[]>(); // x, foot y, z, height
    }

    /// <summary>What is aboard right now, tonnes. Written by the game when cargo, crew or guns change.</summary>
    public struct ShipLoad { public float cargo, supplies, guns, crew; /* crew = people */ public float cargoShiftX; }
    /// <summary>0 = destroyed, 1 = whole.</summary>
    public struct ShipDamage { public float hull, rudder; public float4 mastA, sailA; /* per mast, up to 4 */ public float leakRate; /* t/s now */ public float pump; /* t/s */ }
    /// <summary>What the crew is told to do.</summary>
    public struct ShipControls
    {
        public float sail;      // 0 furled .. 1 full
        public float rudder;    // -1 hard to port .. +1 hard to starboard (turns the bow that way)
        public float oars;      // -1..1
        public bool anchor;
        public float brace;     // manual yard angle -1..1, used only when autoTrim is false
        public bool autoTrim;
        public float push;      // 0..1 crew shoves the ship off with poles and boats, up to 0.8 m/s; sails, anchor and lines do nothing meanwhile
        public float2 pushDir;  // scene xz direction of the shove
    }
    /// <summary>Flat obstacle in scene coordinates: quay, pier, breakwater, moored ship. dir is a unit vector along half.x.</summary>
    public struct Obstacle { public float2 center, dir, half; public float top; }

    /// <summary>Everything around the ship for one step. Scene coordinates; Origin turns them into map coordinates.</summary>
    public struct ShipEnv
    {
        public float2 wind, current; public WaveSampler waves; public MapSampler map; public double originX, originZ;
        [ReadOnly] public NativeArray<Obstacle> obstacles; public int obstacleCount;
        public float gravity;
    }
    public struct ShipMotion
    {
        public float3 pos;             // scene position of the ship frame origin
        public quaternion rot; public float3 vel, angVel; // world space, m/s and rad/s
        public float flood;            // t of water inside
        public float sailSet, rudderNow, anchorOut; // actual positions, they follow the orders with a delay
        public float3 anchorPos;
        /// <summary>Yard or boom angle per mast in radians about +y (Unity sign). Square: 0 = yard across the ship, minus = starboard arm forward (wind from starboard).
        /// Lateen: 0 = fore and aft, plus = after end to port (wind from starboard).</summary>
        public float4 yard;
    }
    /// <summary>Measured each step; the HUD, sound, camera and tests read it.</summary>
    public struct ShipTelemetry
    {
        public float speed, forward, leeway;      // m/s through the water: total, along the bow, sideways
        public float heel, trim, draft;           // deg (+ = starboard down / bow up), m
        public float apparentSpeed, apparentAngle;// m/s, deg off the bow, + = from starboard
        public float drive, side;                 // sail force along and across the ship, N
        public float sailEfficiency;              // 0..1 of the best drive possible in this wind
        public float sailStress;                  // 1 = sails start tearing
        public float turnRate;                    // deg/s, + = to starboard
        public float underKeel;                   // least water below the hull, m
        public float groundForce, impact;         // N, m/s of the hardest contact this step
        public float3 impactPoint; public bool aground, stalled; // stalled = pointing too close to the wind
        public float slam;                        // 0..1 bow hitting a wave, for spray and sound
        public float deckWet, metacentre;         // 0..1 water over the side; GM in metres
        public float ropeLoad;                    // 0..1 anchor or mooring load
    }
}
