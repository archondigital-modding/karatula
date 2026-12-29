// Makes the billboards: copies of the game's own frames with a picture of ours in front of the advertiser (Data/boards.json),
// and stand-ins that show another one every time, as the game's own plain frames do.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using Colossal.Serialization.Entities;
using Game;
using Game.Prefabs;
using Newtonsoft.Json.Linq;
using Unity.Collections;
using Unity.Entities;
using Unity.Mathematics;
using UnityEngine.Scripting;

namespace Karatula
{
    public sealed partial class BoardSystem : GameSystemBase
    {
        internal const string Prefix = "Karatula ";
        private const int ScanEvery = 30;

        private PrefabSystem _prefabs;
        private EntityQuery _all;
        private JObject _data;
        private int _tick, _seen = -1, _told = -1;
        private bool _failed;

        /// <summary>The stand-in for a size: "Any", "AnyAd" or "AnyMovie", then "Large", "Huge", "Tall", "Wall", "WallHuge" or "WallSmall".</summary>
        internal Entity Any(string kind, string size) => _prefabs.TryGetPrefab(new PrefabID(nameof(StaticObjectPrefab), Prefix + kind + size), out var p) && _prefabs.TryGetEntity(p, out var e) ? e : Entity.Null;
        internal Entity Frame(string size) => _prefabs.TryGetPrefab(new PrefabID(nameof(StaticObjectPrefab), (string)_data["sizes"][size]["frame"]), out var p) && _prefabs.TryGetEntity(p, out var e) ? e : Entity.Null;

        [Preserve]
        protected override void OnCreate()
        {
            base.OnCreate();
            _prefabs = World.GetOrCreateSystemManaged<PrefabSystem>(); _all = GetEntityQuery(ComponentType.ReadOnly<PrefabData>());
            using (var s = Assembly.GetExecutingAssembly().GetManifestResourceStream("boards.json")) using (var r = new StreamReader(s)) _data = JObject.Parse(r.ReadToEnd());
        }

        /// <summary>Before a city loads: its save may refer to our billboards.</summary>
        protected override void OnGamePreload(Purpose purpose, GameMode mode) { base.OnGamePreload(purpose, mode); Scan(); }

        [Preserve]
        protected override void OnUpdate() { if (_tick++ % ScanEvery == 0) Scan(); }

        private void Scan()
        {
            if (_failed) return;
            int count = _all.CalculateEntityCount(); if (count == _seen) return;
            try
            {
                var frames = new Dictionary<string, StaticObjectPrefab>(StringComparer.Ordinal); var pictures = new Dictionary<string, RenderPrefab>(StringComparer.Ordinal);
                var wanted = new HashSet<string>(((JObject)_data["sizes"]).Properties().Select(p => (string)p.Value["frame"]), StringComparer.Ordinal);
                using (var entities = _all.ToEntityArray(Allocator.Temp))
                    foreach (var e in entities)
                    {
                        if (!_prefabs.TryGetPrefab<PrefabBase>(e, out var p) || p == null || string.IsNullOrEmpty(p.name)) continue;
                        if (p is StaticObjectPrefab f && f.isBuiltin && wanted.Contains(f.name)) frames[f.name] = f;
                        else if (p is RenderPrefab r && !r.isBuiltin && r.name.StartsWith("KRT", StringComparison.Ordinal) && r.name.IndexOf("_LOD", StringComparison.Ordinal) < 0) pictures[r.name.Split(' ')[0]] = r;
                    }
                if (frames.Count == 0 || pictures.Count == 0) { _seen = count; return; }
                Make(frames, pictures); _seen = _all.CalculateEntityCount();
            }
            catch (Exception e) { _failed = true; Mod.Log.Error(e, "Karatula: making the billboards failed"); }
        }

        private void Make(Dictionary<string, StaticObjectPrefab> frames, Dictionary<string, RenderPrefab> pictures)
        {
            int made = 0, there = 0; var any = new Dictionary<string, StaticObjectPrefab>(StringComparer.Ordinal); var words = new Dictionary<string, string>(); var missing = new List<string>();
            if (_lamp == null) _lamp = frames.Values.Where(f => f.Has<EffectSource>()).SelectMany(f => f.GetComponent<EffectSource>().m_Effects).Select(e => e.m_Effect).FirstOrDefault(e => e != null && e.name == Lamp);
            foreach (var size in ((JObject)_data["sizes"]).Properties())
                foreach (var kind in new[] { ("Any", "anything"), ("AnyAd", "any made-up brand"), ("AnyMovie", "any movie") })
                {
                    string name = Prefix + kind.Item1 + size.Name; Say(words, name, $"Karatula: {kind.Item2} ({size.Value["how"]})", "Another one every time.", size.Name);
                    if (_prefabs.TryGetPrefab(new PrefabID(nameof(StaticObjectPrefab), name), out var had)) { any[kind.Item1 + size.Name] = (StaticObjectPrefab)had; continue; }
                    if (!frames.TryGetValue((string)size.Value["frame"], out var frame)) continue;
                    var p = Copy(frame, name, size.Name, kind.Item1 == "AnyAd" ? "Kalye KLYBoardAny" + Old(size.Name, "Large") : null); p.AddComponent<PlaceholderObject>();
                    if (_prefabs.AddPrefab(p)) any[kind.Item1 + size.Name] = p;
                }
            foreach (JObject b in (JArray)_data["boards"])
            {
                string mesh = (string)b["mesh"], size = (string)b["size"], name = Prefix + mesh.Substring(3); bool movie = (string)b["group"] == "Movies";
                Say(words, name, $"Karatula: {b["name"]}", movie ? "A hand-painted movie billboard, as they used to line the avenues of Manila. The film does not exist." : "An ad of a brand that does not exist.", size);
                if (_prefabs.TryGetPrefab(new PrefabID(nameof(StaticObjectPrefab), name), out _)) { there++; continue; }
                if (!pictures.TryGetValue(mesh, out var picture)) { missing.Add(mesh); continue; }
                if (!frames.TryGetValue((string)b["frame"], out var frame)) continue;
                string art = mesh.Substring(3, mesh.Length - 3 - (size == "Large" ? 0 : size.Length)); if (art.StartsWith("Malabanan", StringComparison.Ordinal)) art = art.Substring(9);
                var p = Copy(frame, name, size, movie ? null : "Kalye KLYBoard" + art + Old(size, ""));
                p.m_Meshes = frame.m_Meshes.Append(new ObjectMeshInfo { m_Mesh = picture, m_Position = float3.zero, m_Rotation = quaternion.identity }).ToArray();
                var groups = new List<ObjectPrefab>(); foreach (string k in new[] { "Any", movie ? "AnyMovie" : "AnyAd" }) if (any.TryGetValue(k + size, out var g)) groups.Add(g);
                var s = p.AddComponent<SpawnableObject>(); s.m_Placeholders = groups.ToArray(); s.m_Probability = (int)b["chance"];
                if (_prefabs.AddPrefab(p)) made++;
            }
            if (made == 0 && _told == missing.Count) return;
            _told = missing.Count; Texts.Set("boards", words);
            Mod.Log.Info($"Karatula: {made + there} billboards.{(missing.Count > 0 ? $" Not imported yet: {missing.Count}, such as {missing[0]}." : "")}");
        }

        /// <summary>The names that Kalye 0.5.0 had for them, so that a city with some placed by hand keeps them.</summary>
        private static string Old(string size, string large) => size == "Large" ? large : size == "WallHuge" ? "Wallhuge" : size == "WallSmall" ? "Wallsmall" : size;

        // The lamps of the game's frames leave the upper half of the big ones in the dark and bleach the smaller ones, and two frames have none at all.
        // So ours get the same lamp in other places: across, up and out from the frame in metres, how far it is tilted up in degrees, and how strong.
        private const string Lamp = "BillboardLightSource01";
        private static readonly Dictionary<string, (float[] across, float up, float front, float tilt, float strength)[]> Lamps = new Dictionary<string, (float[], float, float, float, float)[]>
        {
            ["Large"] = new[] { (new[] { 2.7f, 0f, -2.7f }, 1.3f, 1.8f, 55f, 0.3f) },
            ["Tall"] = new[] { (new[] { 4.5f, 0f, -4.5f }, 2.8f, 4.6f, 50f, 0.55f), (new[] { 4.5f, 0f, -4.5f }, 6.2f, 5.2f, 15f, 0.75f) },
            ["Huge"] = new[] { (new[] { 4.5f, 0f, -4.5f }, 0.8f, 4.6f, 50f, 0.55f), (new[] { 4.5f, 0f, -4.5f }, 4.2f, 5.2f, 15f, 0.75f) },
            ["Wall"] = new[] { (new[] { 2.4f, 0f, -2.4f }, 1.8f, 1.9f, -65f, 0.45f) },
            ["WallHuge"] = new[] { (new[] { 4.3f, 1.4f, -1.4f, -4.3f }, 3.3f, 2.2f, -65f, 0.6f), (new[] { 4.3f, 0f, -4.3f }, -0.2f, 3f, -12f, 0.5f) },
            ["WallSmall"] = new[] { (new[] { 0.9f, -0.9f }, 1f, 1.2f, -52f, 0.25f) },
        };
        private EffectPrefab _lamp;

        private void Light(StaticObjectPrefab p, string size)
        {
            if (_lamp == null || !Lamps.TryGetValue(size, out var rows)) return;   // the lamp is gone from the game: ours keep what their frame has
            var lights = new List<EffectSource.EffectSettings>();
            foreach (var row in rows)
                foreach (float x in row.across)
                {
                    float t = math.radians(row.tilt);
                    lights.Add(new EffectSource.EffectSettings { m_Effect = _lamp, m_PositionOffset = new float3(x, row.up, row.front), m_Rotation = quaternion.LookRotation(new float3(0f, math.sin(t), -math.cos(t)), math.up()), m_Scale = new float3(1f), m_Intensity = row.strength });
                }
            p.Remove<EffectSource>(); p.AddComponent<EffectSource>().m_Effects = lights;
        }

        private StaticObjectPrefab Copy(StaticObjectPrefab frame, string name, string size, string old)
        {
            var p = (StaticObjectPrefab)frame.Clone(name); Light(p, size);
            p.Remove<ObsoleteIdentifiers>(); p.Remove<Unlockable>(); p.Remove<UIObject>(); p.Remove<AssetPackItem>();
            p.Remove<PlaceholderObject>(); p.Remove<SpawnableObject>(); p.Remove<SpawnableBrandDummy>(); p.Remove<EditorAssetCategoryOverride>();
            p.Remove<PlaceableObject>(); p.AddComponent<PlaceableObject>().m_ConstructionCost = 0u;
            if (size.StartsWith("Wall", StringComparison.Ordinal)) { p.Remove<AttachedObject>(); p.AddComponent<AttachedObject>().m_AttachType = AttachedObjectType.Wall; }   // after the line above, which would put it on the ground
            if (old != null) p.AddComponent<ObsoleteIdentifiers>().m_PrefabIdentifiers = new[] { new PrefabIdentifierInfo { m_Name = old, m_Type = nameof(StaticObjectPrefab) } };
            return p;
        }

        private static void Say(Dictionary<string, string> words, string id, string name, string about, string size)
        {
            words[$"Assets.NAME[{id}]"] = name;
            words[$"Assets.DESCRIPTION[{id}]"] = about + (size.StartsWith("Wall", StringComparison.Ordinal) ? " Snaps to walls and facades." : " Stands on the ground, and snaps to roofs.");
        }
    }
}
