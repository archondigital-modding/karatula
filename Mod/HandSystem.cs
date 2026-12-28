// Billboards by hand: any roof, any wall, ours and the game's own.
using System;
using System.Collections.Generic;
using Game;
using Game.Common;
using Game.Prefabs;
using Game.Tools;
using Unity.Entities;
using UnityEngine.Scripting;

namespace Karatula
{
    /// <summary>
    /// Billboards by hand, on roofs and walls. The game can snap an object to the surface of a building, but offers that only to things that hover;
    /// so a billboard counts as hovering for as long as it is in the player's hand, and as an ordinary object once it is up.
    /// </summary>
    public sealed partial class HandSystem : GameSystemBase
    {
        private ToolSystem _tools;
        private PrefabSystem _prefabs;
        private Entity _held;
        private EntityQuery _objects, _loose;

        internal bool Holding => _held != Entity.Null;

        [Preserve]
        protected override void OnCreate()
        {
            base.OnCreate();
            _tools = World.GetOrCreateSystemManaged<ToolSystem>(); _prefabs = World.GetOrCreateSystemManaged<PrefabSystem>();
            _objects = GetEntityQuery(ComponentType.ReadOnly<PrefabData>(), ComponentType.ReadOnly<ObjectGeometryData>(), ComponentType.ReadOnly<PlaceableObjectData>());
            _loose = GetEntityQuery(ComponentType.ReadOnly<Game.Objects.Static>(), ComponentType.ReadOnly<PrefabRef>(), ComponentType.Exclude<Owner>(), ComponentType.Exclude<Temp>(), ComponentType.Exclude<Deleted>());
        }

        [Preserve]
        protected override void OnUpdate()
        {
            try { Work(); } catch (Exception e) { Enabled = false; _held = Entity.Null; Mod.Log.Error(e, "Karatula: the help with placing stopped"); }
        }

        private void Work()
        {
            var p = _tools.activeTool is ObjectToolSystem ? _tools.activePrefab : null; var now = Entity.Null;
            if (Board(p)) _prefabs.TryGetEntity(p, out now);
            if (now == _held) return;
            Hover(_held, false); Hover(now, true); _held = now;
        }

        private static bool Ours(PrefabBase p) => p is StaticObjectPrefab && !(p is BuildingPrefab) && p.name.StartsWith("Karatula ", StringComparison.Ordinal);

        private static bool Board(PrefabBase p) => Ours(p) || p is StaticObjectPrefab && !(p is BuildingPrefab) && p.name.StartsWith("Billboard", StringComparison.Ordinal);

        internal bool Board(Entity prefab) => _prefabs.TryGetPrefab(prefab, out PrefabBase p) && Board(p);

        // The game hides a loose object that touches a building as soon as anything near it changes. A board on a wall always touches one,
        // so it may not hide ours, nor those kinds of its own that hang somewhere in this city.
        [Preserve]
        protected override void OnGameLoadingComplete(Colossal.Serialization.Entities.Purpose purpose, GameMode mode)
        {
            base.OnGameLoadingComplete(purpose, mode);
            if (mode != GameMode.Game) return;
            int kept = 0; var seen = new HashSet<Entity>();
            using (var all = _objects.ToEntityArray(Unity.Collections.Allocator.Temp))
                foreach (var e in all) if (_prefabs.TryGetPrefab(e, out PrefabBase p) && Ours(p) && Keep(e)) kept++;
            using (var all = _loose.ToComponentDataArray<PrefabRef>(Unity.Collections.Allocator.Temp))
                foreach (var r in all) if (seen.Add(r.m_Prefab) && Board(r.m_Prefab) && Keep(r.m_Prefab)) kept++;
            Mod.Log.Info($"Karatula: {kept} kinds of billboard stay up on walls and roofs.");
        }

        internal bool Keep(Entity prefab)
        {
            if (!EntityManager.HasComponent<ObjectGeometryData>(prefab)) return false;
            var d = EntityManager.GetComponentData<ObjectGeometryData>(prefab); if ((d.m_Flags & Game.Objects.GeometryFlags.Overridable) == 0) return false;
            d.m_Flags &= ~Game.Objects.GeometryFlags.Overridable; EntityManager.SetComponentData(prefab, d); return true;
        }

        private void Hover(Entity prefab, bool on)
        {
            if (prefab == Entity.Null || !EntityManager.Exists(prefab) || !EntityManager.HasComponent<PlaceableObjectData>(prefab)) return;
            var d = EntityManager.GetComponentData<PlaceableObjectData>(prefab);
            d.m_Flags = on ? d.m_Flags | Game.Objects.PlacementFlags.Hovering : d.m_Flags & ~Game.Objects.PlacementFlags.Hovering;
            EntityManager.SetComponentData(prefab, d);
        }
    }

    /// <summary>
    /// A board on a wall or a roof always touches the building, and the game would refuse it for that. So just before the game checks what is being placed,
    /// the billboard under the cursor (for a random one: the one it shows now) gets the mark of things that collide with nothing, and just after, it loses it.
    /// Only that one kind, only for that moment: every other object and tool is checked as always.
    /// </summary>
    public sealed partial class CheckSystem : GameSystemBase
    {
        internal static readonly List<Entity> Marked = new List<Entity>();
        private HandSystem _tool;
        private EntityQuery _shown;

        [Preserve]
        protected override void OnCreate()
        {
            base.OnCreate(); _tool = World.GetOrCreateSystemManaged<HandSystem>();
            _shown = GetEntityQuery(ComponentType.ReadOnly<Temp>(), ComponentType.ReadOnly<Updated>(), ComponentType.ReadOnly<Game.Objects.Static>(), ComponentType.ReadOnly<PrefabRef>(), ComponentType.Exclude<Owner>(), ComponentType.Exclude<Deleted>());
        }

        [Preserve]
        protected override void OnUpdate()
        {
            if (!_tool.Holding || _shown.IsEmptyIgnoreFilter) return;
            try { Mark(); } catch (Exception e) { Enabled = false; Mod.Log.Error(e, "Karatula: the help with placing stopped"); }
        }

        private void Mark()
        {
            using (var temps = _shown.ToComponentDataArray<Temp>(Unity.Collections.Allocator.Temp))
            using (var refs = _shown.ToComponentDataArray<PrefabRef>(Unity.Collections.Allocator.Temp))
                for (int i = 0; i < refs.Length; i++)
                {
                    var e = refs[i].m_Prefab; if ((temps[i].m_Flags & TempFlags.Create) == 0 || Marked.Contains(e) || !_tool.Board(e) || !EntityManager.HasComponent<ObjectGeometryData>(e)) continue;
                    _tool.Keep(e); var d = EntityManager.GetComponentData<ObjectGeometryData>(e); if ((d.m_Flags & Game.Objects.GeometryFlags.Marker) != 0) continue;
                    d.m_Flags |= Game.Objects.GeometryFlags.Marker; EntityManager.SetComponentData(e, d); Marked.Add(e);
                }
        }
    }

    /// <summary>Takes the mark of <see cref="CheckSystem"/> off again.</summary>
    public sealed partial class CheckedSystem : GameSystemBase
    {
        [Preserve]
        protected override void OnUpdate()
        {
            if (CheckSystem.Marked.Count == 0) return;
            foreach (var e in CheckSystem.Marked)
            {
                if (!EntityManager.Exists(e)) continue;
                var d = EntityManager.GetComponentData<ObjectGeometryData>(e); d.m_Flags &= ~Game.Objects.GeometryFlags.Marker; EntityManager.SetComponentData(e, d);
            }
            CheckSystem.Marked.Clear();
        }
    }
}
