# Karatula (beta)

*Karatula* is Filipino for a sign. Billboards for Cities: Skylines II: ads of Filipino brands that do not exist, and hand-painted movie boards like the ones that used to line the avenues of Manila. Put them on any roof or wall, or let them go up by themselves.

![Boy Bastos and Ligaya on a roof in Manila, at night](docs/hatinggabi-night.jpg)
![Painted movies on roofs and walls along a street](docs/street-night.jpg)
![The ads](docs/ads.jpg)
![The movies](docs/movies.jpg)

**Get it:** subscribe to [Karatula: Filipino Billboards](https://mods.paradoxplaza.com/mods/175027/Windows) on Paradox Mods. One subscribe brings everything. It is a beta, for game version 1.7.

**By hand:** download [Karatula 0.2.0-beta](https://github.com/archondigital-modding/karatula/releases/tag/v0.2.0-beta), close the game and unpack the zip into `%USERPROFILE%\AppData\LocalLow\Colossal Order\Cities Skylines II\Mods\`, so that you get `Mods\Karatula\Karatula.dll`. Use one or the other, not both, or everything loads twice.

- **26 pictures:** 13 made-up brands, two for Malabanan, and 11 movies. The figures on the movie boards were painted with an image generator (Meshy).
- **Six sizes each**, on the game's own frames: on the roof (9 m, 13 m, and 13 m with a catwalk) and on the wall (4, 8 and 13 m).
- Every movie board says COMING SOON or NOW SHOWING. All have their own lamps, so you can read the whole picture at night.

## By hand

Search for "Karatula" in Find It. Point at a roof or a wall and the billboard snaps to it. "Any made-up brand", "any movie" and "anything" show another one every time.

This works for the game's own billboards too. While a billboard is in your hand, the game does not refuse it for touching a building, so look out where you put it. One that hangs somewhere is not hidden by the game when the building next to it changes.

## By themselves

Where somebody sees them: near a junction, along a wide road or in sight of a highway, and now and then on a building of level 5. The mod looks for a level spot near the front of the roof, 5 to 21 m above the street, with nothing standing on it. It only does so for buildings that grow in zones, and when the camera comes by, because the game does not know the shape of a roof far away. Many of the game's roofs have no such spot, so do not expect them everywhere.

- Two are never closer than 30 m, and the same picture does not come back within 250 m if there is another one.
- They come down with their building, and when it changes into another one.
- One that you bulldoze stays away.

Under Options, Karatula: switch it off, choose how many, choose between brands, movies and the game's own ads, or take them all down.

Kalye, a pack of Manila row buildings that is not out yet, has places of its own for billboards and uses the ones from here. Neither mod needs the other.

## Good to know

- A save remembers the billboards in it. Try it on a copy of your city first, and keep the mod installed for cities that use it.
- Before you remove the mod: "Take them all down" under Options, bulldoze the ones you placed yourself, and save.
- It puts billboards up by itself from the start. Switch that off under Options if you only want to place them by hand.

## Your own picture

1. Put a PNG in `Kit/ads/pictures` or `Kit/movies/pictures`, 2.13 times as wide as it is high.
2. Add a line for it in `Kit/build_boards.py`.
3. `pip install bpy numpy pillow`, then `python Kit/build_boards.py`.
4. Import the new folders, and build the mod again.

`Kit/ads/draw_billboards.py` and `Kit/movies/draw_movies.py` draw the ones that are here.

## Build it yourself

1. Close the game. Import the folders in `Assets/` with the asset editor. All of them have to be there while you do: they share their textures.
2. `dotnet build Mod/Karatula.csproj -c Release -p:ManagedPath="<game>/Cities2_Data/Managed"`
3. Copy `Mod/bin/Release/Karatula.dll` to `Mods/Karatula/` in the game's user folder. `Logs/Karatula.log` says how many billboards there are and where they went up.

To put both into one folder, the way players get it: `python tools/pack.py Mod/bin/Release <user folder>/ImportedData Karatula`. Do not keep that folder in `Mods` next to the imported ones, or everything loads twice.

## Security

The mod does not go online and writes no files except its own options. What it can and cannot do, and how to report a problem, is in [SECURITY.md](SECURITY.md).

## AI disclosure

I'm a developer by profession, and I made Karatula with the same agentic AI workflow I use in my professional work. AI helped with the scripts, drawings, made-up brands and texts. The creative direction, detailing and reviewing were done by me, by hand and through that workflow.

## Licensing

Pictures and models: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), credit "Karatula by archondigital". Code in `Mod/` and `Kit/`: GPL-3.0. The full list is in [LICENSE.md](LICENSE.md).

All brands, films, people and companies on the boards are made up. Some are jokes on well-known names. They are not those companies, and have nothing to do with them. "Boy Bastos" is also the title of a 2022 film; this board is not about it.

If you like it: [buymeacoffee.com/archondigital](https://buymeacoffee.com/archondigital).
