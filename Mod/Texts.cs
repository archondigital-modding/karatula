using System.Collections.Generic;
using Colossal.Localization;
using Game.SceneFlow;

namespace Karatula
{
    /// <summary>English in every language of the game.</summary>
    internal static class Texts
    {
        private static readonly Dictionary<string, List<KeyValuePair<string, MemorySource>>> Added = new Dictionary<string, List<KeyValuePair<string, MemorySource>>>();

        public static void Set(string part, Dictionary<string, string> texts)
        {
            var manager = GameManager.instance?.localizationManager;
            if (manager == null) return;
            Drop(part); var list = Added[part] = new List<KeyValuePair<string, MemorySource>>();
            foreach (var locale in manager.GetSupportedLocales()) { var source = new MemorySource(texts); manager.AddSource(locale, source); list.Add(new KeyValuePair<string, MemorySource>(locale, source)); }
        }

        private static void Drop(string part)
        {
            var manager = GameManager.instance?.localizationManager;
            if (Added.TryGetValue(part, out var list) && manager != null) foreach (var a in list) manager.RemoveSource(a.Key, a.Value);
            Added.Remove(part);
        }

        public static void Remove() { foreach (string part in new List<string>(Added.Keys)) Drop(part); }
    }
}
