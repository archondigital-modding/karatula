// Karatula: billboards with Filipino ads and hand-painted movie boards, by hand on any roof or wall, or by themselves where people look.
using System;
using Colossal.IO.AssetDatabase;
using Colossal.Logging;
using Game;
using Game.Modding;
using Game.SceneFlow;

namespace Karatula
{
    public sealed class Mod : IMod
    {
        public static readonly ILog Log = LogManager.GetLogger(nameof(Karatula)).SetShowsErrorsInUI(false);
        internal static Settings Options { get; private set; }

        public void OnLoad(UpdateSystem updateSystem)
        {
            Log.Info($"Karatula {typeof(Mod).Assembly.GetName().Version} loading");
            try
            {
                Options = new Settings(this); Options.RegisterInOptionsUI();
                AssetDatabase.global.LoadSettings(nameof(Karatula), Options, new Settings(this));
                Texts.Set("options", Options.Words());
            }
            catch (Exception e) { Log.Error(e, "no options page"); }
            // Prefabs made at run time must be there before the game initialises new prefabs in the same phase.
            Try("make its billboards", () => updateSystem.UpdateBefore<BoardSystem, Game.Prefabs.PrefabInitializeSystem>(SystemUpdatePhase.PrefabUpdate));
            Try("help with placing", () =>
            {
                updateSystem.UpdateAt<HandSystem>(SystemUpdatePhase.PreTool);
                updateSystem.UpdateBefore<CheckSystem, Game.Tools.ValidationSystem>(SystemUpdatePhase.ModificationEnd); updateSystem.UpdateAfter<CheckedSystem, Game.Tools.ValidationSystem>(SystemUpdatePhase.ModificationEnd);
            });
            Try("put any up by itself", () => { updateSystem.UpdateAt<RaySystem>(SystemUpdatePhase.Raycast); updateSystem.UpdateAt<RoofSystem>(SystemUpdatePhase.Modification1); });
        }

        private static void Try(string what, Action act) { try { act(); } catch (Exception e) { Log.Error(e, "Karatula cannot " + what); } }

        public void OnDispose() { Texts.Remove(); Options?.UnregisterInOptionsUI(); Options = null; }
    }
}
