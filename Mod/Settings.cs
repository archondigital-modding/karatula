using System.Collections.Generic;
using Colossal.IO.AssetDatabase;
using Game.Modding;
using Game.Settings;

namespace Karatula
{
    [FileLocation("ModsSettings/Karatula/Karatula")]
    [SettingsUIGroupOrder(Up, On)]
    [SettingsUIShowGroupName(Up, On)]
    public sealed class Settings : ModSetting
    {
        internal const string Page = "Main", Up = "Up", On = "On";
        public enum HowMany { Few, Some, Many }

        public Settings(IMod mod) : base(mod) => SetDefaults();

        [SettingsUISection(Page, Up)] public bool Automatic { get; set; }
        [SettingsUISection(Page, Up)] [SettingsUIDisableByCondition(typeof(Settings), nameof(Manual))] public HowMany Amount { get; set; }
        [SettingsUISection(Page, Up)] [SettingsUIButton] [SettingsUIConfirmation] public bool TakeDown { set => RoofSystem.TakeAllDown = true; }

        [SettingsUISection(Page, On)] [SettingsUIDisableByCondition(typeof(Settings), nameof(Manual))] public bool Brands { get; set; }
        [SettingsUISection(Page, On)] [SettingsUIDisableByCondition(typeof(Settings), nameof(Manual))] public bool Movies { get; set; }
        [SettingsUISection(Page, On)] [SettingsUIDisableByCondition(typeof(Settings), nameof(Manual))] public bool GameAds { get; set; }

        public bool Manual() => !Automatic;

        public override void SetDefaults() { Automatic = true; Amount = HowMany.Some; Brands = Movies = GameAds = true; }

        internal Dictionary<string, string> Words() => new Dictionary<string, string>
        {
            [GetSettingsLocaleID()] = "Karatula",
            [GetOptionTabLocaleID(Page)] = "Karatula",
            [GetOptionGroupLocaleID(Up)] = "Billboards that go up by themselves",
            [GetOptionGroupLocaleID(On)] = "What is on them",
            [GetOptionLabelLocaleID(nameof(Automatic))] = "Put billboards on roofs",
            [GetOptionDescLocaleID(nameof(Automatic))] = "On flat roofs near junctions, wide roads and highways, and now and then on a building of level 5. One you bulldoze stays away. Off: only the ones you place yourself, and those already up stay.",
            [GetOptionLabelLocaleID(nameof(Amount))] = "How many",
            [GetOptionDescLocaleID(nameof(Amount))] = "Counts for buildings that have not been looked at yet: new ones, and all others the next time the city is loaded.",
            [GetEnumValueLocaleID(HowMany.Few)] = "A few", [GetEnumValueLocaleID(HowMany.Some)] = "Some", [GetEnumValueLocaleID(HowMany.Many)] = "Many",
            [GetOptionLabelLocaleID(nameof(TakeDown))] = "Take them all down",
            [GetOptionDescLocaleID(nameof(TakeDown))] = "Removes every billboard that went up by itself in this city, and stops putting up new ones. Those you placed by hand stay.",
            [GetOptionWarningLocaleID(nameof(TakeDown))] = "Remove every billboard that went up by itself in this city?",
            [GetOptionLabelLocaleID(nameof(Brands))] = "Made-up brands",
            [GetOptionDescLocaleID(nameof(Brands))] = "Ratsilog, Bida Manok, 24 Oras Mart, Malabanan and the others.",
            [GetOptionLabelLocaleID(nameof(Movies))] = "Hand-painted movies",
            [GetOptionDescLocaleID(nameof(Movies))] = "Boy Bastos, Ligaya, Thank God It's Sweldo and the others.",
            [GetOptionLabelLocaleID(nameof(GameAds))] = "The game's own ads",
            [GetOptionDescLocaleID(nameof(GameAds))] = "The advertisers that come with the game.",
        };
    }
}
