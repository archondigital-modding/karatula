// Billboards by themselves, where somebody sees them: on flat roofs near junctions, wide roads and highways, and on some buildings of the highest level.
// Nobody marked a place for them on other people's buildings. So the mod feels its way over the roof with the rays that the game's own tools use,
// a metre apart, and looks for a level spot near the front edge that is big enough and has nothing standing on it or in front of it.
// The game only knows the shapes of buildings near the camera, so a billboard goes up when the camera comes by.
using System;
using System.Collections.Generic;
using System.Linq;
using Colossal.Mathematics;
using Colossal.Serialization.Entities;
using Game;
using Game.Buildings;
using Game.Common;
using Game.Net;
using Game.Objects;
using Game.Prefabs;
using Game.Simulation;
using Game.Tools;
using Unity.Collections;
using Unity.Entities;
using Unity.Mathematics;
using UnityEngine;
using UnityEngine.Scripting;
using Building = Game.Buildings.Building;
using Edge = Game.Net.Edge;
using Transform = Game.Objects.Transform;

namespace Karatula
{
    /// <summary>On a billboard that went up by itself: the building under it.</summary>
    public struct OnRoof : IComponentData, IQueryTypeParameter, ISerializable
    {
        public Entity Building;
        public void Serialize<TWriter>(TWriter writer) where TWriter : IWriter { writer.Write((byte)1); writer.Write(Building); }
        public void Deserialize<TReader>(TReader reader) where TReader : IReader { reader.Read(out byte _); reader.Read(out Building); }
    }

    /// <summary>On a building that was given a billboard. It stays when the billboard is bulldozed, so that it does not come back. The number tells whether the building is still the same one.</summary>
    public struct GivenBoard : IComponentData, IQueryTypeParameter, ISerializable
    {
        public Entity Board; public uint Shape;
        public void Serialize<TWriter>(TWriter writer) where TWriter : IWriter { writer.Write((byte)1); writer.Write(Board); writer.Write(Shape); }
        public void Deserialize<TReader>(TReader reader) where TReader : IReader { reader.Read(out byte _); reader.Read(out Board); reader.Read(out Shape); }
    }

    /// <summary>On a building that was looked at since the city was loaded. Not saved.</summary>
    public struct LookedAt : IComponentData, IQueryTypeParameter { public Entity Prefab; }

    /// <summary>Hands the rays to the game in the phase in which it collects them.</summary>
    public sealed partial class RaySystem : GameSystemBase
    {
        internal static readonly object Ours = new object();
        internal static readonly List<Line3.Segment> Lines = new List<Line3.Segment>();
        internal static int Sent;
        private RaycastSystem _rays;

        [Preserve] protected override void OnCreate() { base.OnCreate(); _rays = World.GetOrCreateSystemManaged<RaycastSystem>(); }

        [Preserve]
        protected override void OnUpdate()
        {
            Sent = Lines.Count;
            foreach (var l in Lines)
                _rays.AddInput(Ours, new RaycastInput { m_Line = l, m_TypeMask = TypeMask.StaticObjects, m_CollisionMask = CollisionMask.OnGround | CollisionMask.Overground });
            Lines.Clear();
        }
    }

    public sealed partial class RoofSystem : GameSystemBase
    {
        internal static bool TakeAllDown;

        private const int Look = 150, Every = 60, HighwaysEvery = 40;              // buildings at a time, frames
        private const float Crossing = 24f, Wide = 30f, Sight = 90f, Apart = 30f, Near = 700f;   // metres; a road with six lanes is 32 wide
        private const float Lowest = 5f, Highest = 21f;                            // of the roof above the street: too high up, and nobody on foot sees it
        private const float Level = 0.3f, Parapet = 1f, Back = 7f;                 // how uneven the spot may be, what may stand in front, how far from the front edge
        private static readonly float[] Seen01 = { 0.2f, 0.45f, 0.8f }, Rich01 = { 0.08f, 0.2f, 0.45f };

        private PrefabSystem _prefabs; private BoardSystem _boards; private HandSystem _hand; private RaycastSystem _rays; private TerrainSystem _terrain;
        private EntityQuery _new, _changed, _given, _ours, _roads, _statics, _looked;
        private readonly Dictionary<int2, List<float2>> _highways = new Dictionary<int2, List<float2>>();
        private readonly List<(Entity e, int tries)> _queue = new List<(Entity, int)>();
        private readonly List<(float2 at, Entity prefab)> _up = new List<(float2, Entity)>();
        private readonly Dictionary<Entity, bool> _isBoard = new Dictionary<Entity, bool>();
        private int _tick, _told, _put, _felt, _looks, _crowded, _unknown, _said; private readonly Dictionary<string, int> _why = new Dictionary<string, int>(); private bool _fresh = true;
        private Probe _probe;

        private sealed class Probe { public Entity Building; public int Tries, Nx, Nz, Frames; public float2 From; public float Top, Base; public Transform At; }

        [Preserve]
        protected override void OnCreate()
        {
            base.OnCreate();
            _prefabs = World.GetOrCreateSystemManaged<PrefabSystem>(); _boards = World.GetOrCreateSystemManaged<BoardSystem>(); _hand = World.GetOrCreateSystemManaged<HandSystem>();
            _rays = World.GetOrCreateSystemManaged<RaycastSystem>(); _terrain = World.GetOrCreateSystemManaged<TerrainSystem>();
            var building = new[] { ComponentType.ReadOnly<Building>(), ComponentType.ReadOnly<PrefabRef>(), ComponentType.ReadOnly<Transform>(), ComponentType.ReadOnly<BuildingCondition>() };
            var not = new[] { ComponentType.ReadOnly<Deleted>(), ComponentType.ReadOnly<Destroyed>(), ComponentType.ReadOnly<Temp>(), ComponentType.ReadOnly<Abandoned>(), ComponentType.ReadOnly<Condemned>(), ComponentType.ReadOnly<UnderConstruction>(), ComponentType.ReadOnly<Signature>(), ComponentType.ReadOnly<LookedAt>(), ComponentType.ReadOnly<GivenBoard>() };
            _new = GetEntityQuery(new EntityQueryDesc { All = building, None = not });
            _changed = GetEntityQuery(ComponentType.ReadOnly<LookedAt>(), ComponentType.ReadOnly<Updated>(), ComponentType.ReadOnly<PrefabRef>(), ComponentType.Exclude<Deleted>());
            _looked = GetEntityQuery(ComponentType.ReadOnly<LookedAt>());
            _given = GetEntityQuery(ComponentType.ReadOnly<GivenBoard>(), ComponentType.ReadOnly<PrefabRef>(), ComponentType.Exclude<Deleted>());
            _ours = GetEntityQuery(ComponentType.ReadOnly<OnRoof>(), ComponentType.Exclude<Deleted>());
            _roads = GetEntityQuery(ComponentType.ReadOnly<Edge>(), ComponentType.ReadOnly<Road>(), ComponentType.ReadOnly<Curve>(), ComponentType.ReadOnly<PrefabRef>(), ComponentType.Exclude<Deleted>(), ComponentType.Exclude<Temp>());
            _statics = GetEntityQuery(ComponentType.ReadOnly<Static>(), ComponentType.ReadOnly<PrefabRef>(), ComponentType.ReadOnly<Transform>(), ComponentType.Exclude<Deleted>(), ComponentType.Exclude<Temp>());
            Enabled = false;
        }

        protected override void OnGameLoadingComplete(Purpose purpose, GameMode mode)
        {
            base.OnGameLoadingComplete(purpose, mode);
            Enabled = mode == GameMode.Game; _queue.Clear(); _probe = null; _fresh = true; _isBoard.Clear(); _told = _put = _felt = _looks = _tick = _crowded = _unknown = _said = 0; _why.Clear(); TakeAllDown = false; RaySystem.Lines.Clear();
        }

        /// <summary>If something goes wrong it stops until a city is loaded again, instead of failing every frame. Billboards that are up stay up.</summary>
        [Preserve]
        protected override void OnUpdate()
        {
            try { Work(); }
            catch (Exception e) { Enabled = false; _probe = null; _queue.Clear(); RaySystem.Lines.Clear(); Mod.Log.Error(e, "Karatula: no more billboards go up by themselves until a city is loaded again"); }
        }

        private void Work()
        {
            var options = Mod.Options; if (options == null) return;
            if (TakeAllDown) { TakeAllDown = false; Clear(options); }
            if (!_changed.IsEmptyIgnoreFilter) Changed();
            if (_tick++ % Every == 0) { Tidy(); if (options.Automatic) LookAround(options); }
            if (!options.Automatic) { _probe = null; _queue.Clear(); return; }
            if (_probe != null) Read(options); else if (_queue.Count > 0 && _tick % 3 == 0) Ask();
            if (_tick % 1800 == 0 && _said != _felt + _crowded) { _said = _felt + _crowded; Mod.Log.Info($"Karatula: {_put} billboards up; {_felt} roofs felt, {_queue.Count} waiting, {_crowded} too near another one, {_unknown} times no shape yet; no room: {string.Join(", ", _why.Select(q => q.Value + " " + q.Key))}."); }
        }

        /// <summary>A building that was replaced or went up a level is looked at again.</summary>
        private void Changed()
        {
            using (var all = _changed.ToEntityArray(Allocator.Temp))
                foreach (var e in all) if (EntityManager.GetComponentData<LookedAt>(e).Prefab != EntityManager.GetComponentData<PrefabRef>(e).m_Prefab) EntityManager.RemoveComponent<LookedAt>(e);
        }

        /// <summary>Billboards come down with their building, and when another one takes its place.</summary>
        private void Tidy()
        {
            using (var all = _given.ToEntityArray(Allocator.Temp))
                foreach (var e in all)
                {
                    var g = EntityManager.GetComponentData<GivenBoard>(e);
                    if (g.Shape == Shape(EntityManager.GetComponentData<PrefabRef>(e).m_Prefab) && !EntityManager.HasComponent<Destroyed>(e)) continue;
                    if (g.Board != Entity.Null && EntityManager.Exists(g.Board) && EntityManager.HasComponent<OnRoof>(g.Board)) Delete(g.Board);
                    EntityManager.RemoveComponent<GivenBoard>(e); if (EntityManager.HasComponent<LookedAt>(e)) EntityManager.RemoveComponent<LookedAt>(e);
                }
            using (var all = _ours.ToEntityArray(Allocator.Temp))
                foreach (var e in all) { var b = EntityManager.GetComponentData<OnRoof>(e).Building; if (b == Entity.Null || !EntityManager.Exists(b) || EntityManager.HasComponent<Deleted>(b)) Delete(e); }
        }

        private void Clear(Settings options)
        {
            options.Automatic = false; options.ApplyAndSave(); int n = 0;
            using (var all = _ours.ToEntityArray(Allocator.Temp)) foreach (var e in all) { Delete(e); n++; }
            EntityManager.RemoveComponent<GivenBoard>(_given); EntityManager.RemoveComponent<LookedAt>(_looked); _queue.Clear(); _probe = null; _up.Clear(); _fresh = true;
            Mod.Log.Info($"Karatula: took down {n} billboards.");
        }

        private void Delete(Entity e) { if (!EntityManager.HasComponent<Deleted>(e)) EntityManager.AddComponent<Deleted>(e); }

        private uint Shape(Entity prefab)
        {
            uint h = 2166136261u; string name = _prefabs.GetPrefabName(prefab); if (name != null) foreach (char c in name) h = (h ^ c) * 16777619u;
            return h;
        }

        // ── Which buildings ──

        private void LookAround(Settings options)
        {
            if (_new.IsEmptyIgnoreFilter || _queue.Count > 60) return;
            if (_fresh || _looks % HighwaysEvery == 0) { FindHighways(); FindBoards(); _fresh = false; }
            _looks++; int n = 0, right = 0; float seen01 = Seen01[(int)options.Amount], rich01 = Rich01[(int)options.Amount];
            using (var all = _new.ToEntityArray(Allocator.Temp))
                foreach (var e in all)
                {
                    if (n++ >= Look) break;
                    var prefab = EntityManager.GetComponentData<PrefabRef>(e).m_Prefab; EntityManager.AddComponentData(e, new LookedAt { Prefab = prefab });
                    if (!Suits(prefab, out bool rich, out float width, out float length)) continue;
                    var t = EntityManager.GetComponentData<Transform>(e); float3 ahead = math.mul(t.m_Rotation, new float3(0f, 0f, 1f));
                    bool seen = Seen(e, t.m_Position + ahead * length * 0.5f, ahead, width);
                    // The same draw every time for the same spot, or sooner or later they would all have one.
                    if (!seen && !rich || new Unity.Mathematics.Random(math.hash((int2)math.round(t.m_Position.xz)) | 1u).NextFloat() > (seen ? seen01 : rich01)) continue;
                    _queue.Add((e, 0)); right++;
                }
            if (right > 0 && _told++ < 20) Mod.Log.Info($"Karatula: looked at {n} buildings, {right} of them were drawn; {_queue.Count} roofs to look at when the camera is near.");
        }

        /// <summary>Homes, shops, offices and works that grow in a zone, wide enough, not too low and not too high.</summary>
        private bool Suits(Entity prefab, out bool rich, out float width, out float length)
        {
            rich = false; width = length = 0f;
            if (!EntityManager.HasComponent<SpawnableBuildingData>(prefab) || !EntityManager.HasComponent<BuildingData>(prefab) || !EntityManager.HasComponent<ObjectGeometryData>(prefab)) return false;
            var lot = EntityManager.GetComponentData<BuildingData>(prefab).m_LotSize; width = lot.x * 8f; length = lot.y * 8f; rich = EntityManager.GetComponentData<SpawnableBuildingData>(prefab).m_Level >= 5;
            float top = EntityManager.GetComponentData<ObjectGeometryData>(prefab).m_Bounds.max.y;
            return lot.x >= 2 && lot.y >= 2 && top >= Lowest && top < 80f && !_prefabs.GetPrefabName(prefab).StartsWith("Kalye ", StringComparison.Ordinal);   // Kalye has places of its own for them
        }

        private bool Seen(Entity e, float3 front, float3 ahead, float width)
        {
            var road = EntityManager.GetComponentData<Building>(e).m_RoadEdge;
            if (road != Entity.Null && EntityManager.HasComponent<Edge>(road) && EntityManager.HasComponent<PrefabRef>(road))
            {
                var prefab = EntityManager.GetComponentData<PrefabRef>(road).m_Prefab;
                if (EntityManager.HasComponent<NetGeometryData>(prefab) && EntityManager.GetComponentData<NetGeometryData>(prefab).m_DefaultWidth >= Wide) return true;
                var ends = EntityManager.GetComponentData<Edge>(road);
                if (IsCrossing(ends.m_Start, front, width) || IsCrossing(ends.m_End, front, width)) return true;
            }
            // A highway somewhere out in front.
            var c = (int2)math.floor(front.xz / 100f);
            for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++)
                if (_highways.TryGetValue(c + new int2(x, y), out var list))
                    foreach (var h in list) { float2 to = h - front.xz; float far = math.length(to); if (far < Sight && math.dot(to, ahead.xz) > far * 0.5f) return true; }
            return false;
        }

        private bool IsCrossing(Entity node, float3 front, float width)
        {
            if (!EntityManager.HasComponent<Node>(node) || !EntityManager.HasBuffer<ConnectedEdge>(node) || math.distance(EntityManager.GetComponentData<Node>(node).m_Position.xz, front.xz) > width * 0.5f + Crossing) return false;
            int roads = 0;
            foreach (var c in EntityManager.GetBuffer<ConnectedEdge>(node, true))
                if (EntityManager.HasComponent<Road>(c.m_Edge) && EntityManager.HasComponent<Edge>(c.m_Edge)) { var q = EntityManager.GetComponentData<Edge>(c.m_Edge); if (q.m_Start == node || q.m_End == node) roads++; }
            return roads >= 3;
        }

        private void FindHighways()
        {
            _highways.Clear();
            using (var all = _roads.ToEntityArray(Allocator.Temp))
                foreach (var e in all)
                {
                    var prefab = EntityManager.GetComponentData<PrefabRef>(e).m_Prefab;
                    if (!EntityManager.HasComponent<RoadData>(prefab) || (EntityManager.GetComponentData<RoadData>(prefab).m_Flags & Game.Prefabs.RoadFlags.UseHighwayRules) == 0) continue;
                    var curve = EntityManager.GetComponentData<Curve>(e); int n = math.max(1, (int)(curve.m_Length / 25f));
                    for (int i = 0; i <= n; i++)
                    {
                        float2 p = MathUtils.Position(curve.m_Bezier, i / (float)n).xz; var c = (int2)math.floor(p / 100f);
                        if (!_highways.TryGetValue(c, out var list)) _highways[c] = list = new List<float2>();
                        list.Add(p);
                    }
                }
        }

        /// <summary>Every billboard in the city, whoever put it there: they should not crowd each other.</summary>
        private void FindBoards()
        {
            _up.Clear();
            using (var refs = _statics.ToComponentDataArray<PrefabRef>(Allocator.Temp)) using (var at = _statics.ToComponentDataArray<Transform>(Allocator.Temp))
                for (int i = 0; i < refs.Length; i++)
                {
                    var p = refs[i].m_Prefab; if (!_isBoard.TryGetValue(p, out bool board)) _isBoard[p] = board = _hand.Board(p);
                    if (board) _up.Add((at[i].m_Position.xz, p));
                }
        }

        private bool Crowded(float2 at) { foreach (var o in _up) if (math.distance(o.at, at) < Apart) return true; return false; }

        // ── Where on the roof ──

        private void Ask()
        {
            var camera = Camera.main; if (camera == null) return;
            float3 eye = camera.transform.position; int k = -1; float best = Near;
            for (int i = _queue.Count - 1; i >= 0; i--)
            {
                var e = _queue[i].e;
                if (!EntityManager.Exists(e) || EntityManager.HasComponent<Deleted>(e) || !EntityManager.HasComponent<Transform>(e) || EntityManager.HasComponent<GivenBoard>(e) || _queue[i].tries > 12) { _queue.RemoveAt(i); if (k > i) k--; continue; }
                float far = math.distance(eye, EntityManager.GetComponentData<Transform>(e).m_Position) + _queue[i].tries * 60f; if (far < best) { best = far; k = i; }
            }
            if (k < 0) return;
            var (b, tries) = _queue[k]; _queue.RemoveAt(k);
            var t = EntityManager.GetComponentData<Transform>(b); if (Crowded(t.m_Position.xz)) { _crowded++; return; }
            var size = EntityManager.GetComponentData<ObjectGeometryData>(EntityManager.GetComponentData<PrefabRef>(b).m_Prefab).m_Bounds;
            int nx = math.clamp((int)math.ceil(size.max.x - size.min.x), 8, 48), nz = math.clamp((int)math.ceil(size.max.z - size.min.z), 6, 48);
            // From the front edge backwards; on a long building the back does not matter.
            _probe = new Probe { Building = b, Tries = tries, Nx = nx, Nz = nz, From = new float2((size.min.x + size.max.x - nx + 1f) * 0.5f, size.max.z - 0.5f), Top = size.max.y + 4f, Base = t.m_Position.y, At = t };
            RaySystem.Lines.Clear(); RaySystem.Sent = 0;
            for (int z = 0; z < nz; z++) for (int x = 0; x < nx; x++)
            {
                float2 p = _probe.From + new float2(x, -z);
                RaySystem.Lines.Add(new Line3.Segment(t.m_Position + math.mul(t.m_Rotation, new float3(p.x, _probe.Top, p.y)), t.m_Position + math.mul(t.m_Rotation, new float3(p.x, 1f, p.y))));
            }
        }

        private void Read(Settings options)
        {
            var p = _probe; var found = _rays.GetResult(RaySystem.Ours);
            if (!found.IsCreated || found.Length != p.Nx * p.Nz) { if (++p.Frames > 10) { _probe = null; _queue.Add((p.Building, p.Tries + 1)); } return; }
            _probe = null; if (!EntityManager.Exists(p.Building) || EntityManager.HasComponent<Deleted>(p.Building)) return;
            var height = new float[p.Nx, p.Nz]; var level = new bool[p.Nx, p.Nz]; int hits = 0;
            for (int z = 0; z < p.Nz; z++) for (int x = 0; x < p.Nx; x++)
            {
                var r = found[z * p.Nx + x]; height[x, z] = -1f; if (r.m_Owner == Entity.Null) continue;
                height[x, z] = r.m_Hit.m_HitPosition.y - p.Base; if (r.m_Hit.m_HitEntity != p.Building) continue;   // an aircon, a tree, the neighbour
                hits++; level[x, z] = math.abs(r.m_Hit.m_HitDirection.y) > 0.985f;
            }
            if (hits < 12) { _unknown++; _queue.Add((p.Building, p.Tries + 1)); return; }   // the game has not loaded its shape yet
            _felt++; string why = null;
            foreach (string size in Sizes(p))
            {
                var model = _boards.Frame(size); if (model == Entity.Null || !EntityManager.HasComponent<ObjectGeometryData>(model)) continue;
                if (!Fit(p, height, level, EntityManager.GetComponentData<ObjectGeometryData>(model).m_Bounds, out var spot, out why)) continue;
                var what = Choose(options, size, p.At.m_Position.xz); if (what == Entity.Null) return;
                Put(p, what, spot); return;
            }
            why = why ?? "no frame"; _why.TryGetValue(why, out int w); _why[why] = w + 1;
        }

        private IEnumerable<string> Sizes(Probe p)
        {
            var roll = new Unity.Mathematics.Random(math.hash((int2)math.round(p.At.m_Position.xz) + 77) | 1u);
            if (roll.NextFloat() < 0.5f) yield return roll.NextFloat() < 0.5f ? "Tall" : "Huge";
            yield return "Large";
        }

        /// <summary>The level spot nearest to the front edge, and of those the one nearest to the middle.</summary>
        private static bool Fit(Probe p, float[,] height, bool[,] level, Bounds3 board, out float3 spot, out string why)
        {
            spot = default; int flat = 0, high1 = 0, blocked = 0, deep = 0; float best = float.MaxValue; int half = (int)math.ceil((board.max.x - board.min.x) * 0.5f), ahead = math.max(1, (int)math.ceil(board.max.z)), behind = math.max(1, (int)math.ceil(-board.min.z));
            for (int z = ahead; z + behind < p.Nz; z++)
                for (int x = half; x + half < p.Nx; x++)
                {
                    float low = float.MaxValue, high = float.MinValue; bool good = level[x, z];
                    for (int j = z - ahead; good && j <= z + behind; j++) for (int i = x - half; i <= x + half; i++) { if (!level[i, j]) { good = false; break; } low = math.min(low, height[i, j]); high = math.max(high, height[i, j]); }
                    if (!good || high - low > Level) continue;
                    flat++; if (high < Lowest || high > Highest) { high1++; continue; }
                    // Nothing between it and the street but a parapet, and not far from the edge.
                    int edge = z - ahead; for (int j = z - ahead - 1; good && j >= 0; j--) for (int i = x - half; i <= x + half; i++) { if (height[i, j] > high + Parapet) { good = false; break; } if (height[i, j] > high - 1.5f) edge = j; }
                    if (!good) { blocked++; continue; }
                    if (z - edge > Back) { deep++; continue; }
                    float at = p.From.x + x, score = (z - edge) * 3f + math.abs(at) * 0.5f; if (score >= best) continue;
                    best = score; spot = new float3(at, high, p.From.y - z);
                }
            why = flat == 0 ? "no level spot big enough" : high1 == flat ? "too low or too high" : blocked > deep ? "something in front" : "too far back";
            return best < float.MaxValue;
        }

        // ── What goes on it ──

        private Entity Choose(Settings options, string size, float2 at)
        {
            var from = new List<(Entity e, float chance)>(); var roll = new Unity.Mathematics.Random(math.hash((int2)math.round(at) + 191) | 1u);
            var groups = new List<Entity>(); if (options.Brands) groups.Add(_boards.Any("AnyAd", size)); if (options.Movies) groups.Add(_boards.Any("AnyMovie", size)); if (options.GameAds) groups.Add(_boards.Frame(size));
            groups.RemoveAll(g => g == Entity.Null || !EntityManager.HasBuffer<PlaceholderObjectElement>(g)); if (groups.Count == 0) return Entity.Null;
            var group = groups[roll.NextInt(groups.Count)]; var near = new HashSet<string>(_up.Where(o => math.distance(o.at, at) < 250f).Select(o => Art(o.prefab)));
            for (int again = 0; again < 2 && from.Count == 0; again++)
                foreach (var o in EntityManager.GetBuffer<PlaceholderObjectElement>(group, true))
                    if (EntityManager.HasComponent<SpawnableObjectData>(o.m_Object) && (again > 0 || !near.Contains(Art(o.m_Object)))) from.Add((o.m_Object, math.max(1, EntityManager.GetComponentData<SpawnableObjectData>(o.m_Object).m_Probability)));
            if (from.Count == 0) return Entity.Null;
            float left = roll.NextFloat() * from.Sum(f => f.chance); foreach (var f in from) if ((left -= f.chance) <= 0f) return f.e;
            return from[from.Count - 1].e;
        }

        /// <summary>The same picture on another size is still the same picture.</summary>
        private string Art(Entity prefab)
        {
            string n = _prefabs.GetPrefabName(prefab) ?? ""; if (!n.StartsWith(BoardSystem.Prefix, StringComparison.Ordinal)) { int dash = n.IndexOf(" - ", StringComparison.Ordinal); return dash > 0 ? n.Substring(dash) : n; }
            foreach (string s in new[] { "WallHuge", "WallSmall", "Wall", "Huge", "Tall" }) if (n.EndsWith(s, StringComparison.Ordinal)) return n.Substring(0, n.Length - s.Length);
            return n;
        }

        private void Put(Probe p, Entity prefab, float3 spot)
        {
            if (!EntityManager.HasComponent<ObjectData>(prefab)) return;
            _hand.Keep(prefab);
            var at = new Transform(p.At.m_Position + math.mul(p.At.m_Rotation, spot), p.At.m_Rotation); var heights = _terrain.GetHeightData(true);
            var e = EntityManager.CreateEntity(EntityManager.GetComponentData<ObjectData>(prefab).m_Archetype);
            EntityManager.SetComponentData(e, new PrefabRef(prefab)); EntityManager.SetComponentData(e, at);
            EntityManager.AddComponentData(e, new Game.Objects.Elevation(math.max(0.1f, at.m_Position.y - TerrainUtils.SampleHeight(ref heights, at.m_Position)), 0));
            if (EntityManager.HasComponent<PseudoRandomSeed>(e)) EntityManager.SetComponentData(e, new PseudoRandomSeed((ushort)math.hash((int2)math.round(at.m_Position.xz))));
            if (!EntityManager.HasComponent<Created>(e)) EntityManager.AddComponent<Created>(e);
            if (!EntityManager.HasComponent<Updated>(e)) EntityManager.AddComponent<Updated>(e);
            EntityManager.AddComponentData(e, new OnRoof { Building = p.Building });
            EntityManager.AddComponentData(p.Building, new GivenBoard { Board = e, Shape = Shape(EntityManager.GetComponentData<PrefabRef>(p.Building).m_Prefab) });
            _up.Add((at.m_Position.xz, prefab));
            if (_put++ < 40) Mod.Log.Info($"Karatula: '{_prefabs.GetPrefabName(prefab)}' on '{_prefabs.GetPrefabName(EntityManager.GetComponentData<PrefabRef>(p.Building).m_Prefab)}', {spot.y:0.0} m up, at {at.m_Position.x:0}, {at.m_Position.z:0}.");
        }
    }
}
