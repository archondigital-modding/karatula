"""Pictures for the game's own billboard frames, in front of its advertisers. usage: python build_boards.py   (writes ../Assets and ../Mod/Data/boards.json)
A picture of your own: put it in ads/pictures or movies/pictures and add a line below. The frames are 2.133 times as wide as they are high; a picture
of nearly that shape is squeezed to it, so that nothing is cut off. All six sizes share one texture."""
import sys, os, json, shutil, numpy as np, bpy
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
# half the width, from height to height, from the board to its face; metres, measured on the game's models. Then the frame, and how Find It lists it.
SIZE = {"Large": (4.6127, 1.0560, 5.3810, .32, .386, "BillboardLarge01", "rooftop"), "Huge": (6.5399, 1.4800, 7.6119, 1.724, 1.814, "BillboardHuge02", "rooftop, huge"), "Tall": (6.5399, 3.4800, 9.6119, 1.724, 1.814, "BillboardHuge01", "rooftop, huge, with catwalk"),
        "Wall": (4.1930, -1.9460, 1.9860, .12, .18, "BillboardWallLarge02", "on a wall"), "WallHuge": (6.2780, -2.5050, 3.3820, .269, .355, "BillboardWallHuge01", "on a wall, huge"), "WallSmall": (1.9510, -.8760, .8760, .06, .103, "BillboardWallMedium01", "on a wall, small")}
# file: (name in the mod, no underscores; title; how often the random ones pick it). cut: how much of what is too high goes off the top, for the two that are 2:1 photographs of a layout made for cropping.
ADS = {"malabanantruth": ("MalabananTruth", "Malabanan, The truth goes in", 100, .5), "malabananbridge": ("MalabananBridge", "Malabanan, The bridge", 100, .3)} | {k: (k.title(), n, 60, None) for k, n in dict(
    ratsilog="Ratsilog", meowsilog="Meowsilog", manok="Bida Manok", mart="24 Oras Mart", pautang="Pautangna and Pautangnanaman", sisig="Planet Sisig", laba="LabadabaDoo", shoge="Hotel Shoge", balikan="Balikan Travel",
    pasado="Basta Pasado Training Center", boyet="Boyet's Sound", kahapon="Gran Hotel Kahapon", gising="Gising Pa Security").items()}
MOVIES = {k: (n, t, 60, None) for k, n, t in (("boy", "BoyBastos", "Boy Bastos"), ("ligaya", "Ligaya", "Ligaya"), ("sweldo", "Sweldo", "Thank God It's Sweldo"), ("tagulan", "Tagulan", "Tag-ulan sa Escolta"), ("balete", "Balete", "Balete sa Ika-13 Kanto"),
    ("itlog", "TatlongItlog", "Tatlong Itlog, Isang Kawali!"), ("dambuhala", "Dambuhala", "Dambuhala ng Ilog Pasig"), ("diwata", "Diwata", "Diwata ng Bulkan"), ("verdict", "IronVerdict", "Iron Verdict 2"), ("kamao", "Kamao", "Kamao ng Mami Master"), ("letra", "Bistado", "Bistado Ka Na! and Puso sa Tricycle"))}


def mesh(name, quads):
    v, f, uv = [], [], []
    for q, t in quads: i = len(v); v += q; f.append((i, i + 1, i + 2, i + 3)); uv += t
    me = bpy.data.meshes.new(name); me.from_pydata([(x * 100, y * 100, z * 100) for x, y, z in v], [], f); layer = me.uv_layers.new(name="UVMap")
    for i, t in enumerate(uv): layer.data[i].uv = t
    me.materials.append(bpy.data.materials.get("Karatula") or bpy.data.materials.new("Karatula")); me.update(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


def main():
    out = f"{HERE}/../Assets"; shutil.rmtree(out, ignore_errors=True); os.makedirs(out); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.unit_settings.scale_length = .01; made = []; plain = None
    for group, folder, boards in (("Ads", "ads", ADS), ("Movies", "movies", MOVIES)):
        for file, (art, title, chance, cut) in boards.items():
            im = Image.open(f"{HERE}/{folder}/pictures/{file}.png").convert("RGB")
            if cut is not None: h = round(im.width * 4.325 / 9.2254); t = round((im.height - h) * cut); im = im.crop((0, t, im.width, t + h))
            im = im.resize((2048, 1024), Image.LANCZOS); first = f"KRT{art}"
            for size, (x, z0, z1, a, b, frame, how) in SIZE.items():
                name = first + ("" if size == "Large" else size); d = f"{out}/{name}"; os.makedirs(d); x += .008; z0 -= .008; z1 += .008; f, r = -b - .012, -a + .02; e = .002
                o = mesh(name, [([(-x, f, z0), (x, f, z0), (x, f, z1), (-x, f, z1)], [(0, 0), (1, 0), (1, 1), (0, 1)]),   # the face, and the picture runs on around the edges, over the game's own
                    ([(-x, r, z0), (-x, f, z0), (-x, f, z1), (-x, r, z1)], [(0, 0), (e, 0), (e, 1), (0, 1)]), ([(x, f, z0), (x, r, z0), (x, r, z1), (x, f, z1)], [(1 - e, 0), (1, 0), (1, 1), (1 - e, 1)]),
                    ([(-x, f, z1), (x, f, z1), (x, r, z1), (-x, r, z1)], [(0, 1 - e), (1, 1 - e), (1, 1), (0, 1)]), ([(-x, r, z0), (x, r, z0), (x, f, z0), (-x, f, z0)], [(0, 0), (1, 0), (1, e), (0, e)])])
                if name == first: im.save(f"{d}/{name}_BaseColor.png")
                if plain is None:   # the very first one lends all the others its flat maps
                    plain = name; m = np.zeros((1024, 2048, 4), np.uint8); m[..., 3] = 90; Image.fromarray(m).save(f"{d}/{name}_MaskMap.png", optimize=True); n = np.zeros((1024, 2048, 3), np.uint8) + np.array((128, 128, 255), np.uint8); Image.fromarray(n).save(f"{d}/{name}_Normal.png", optimize=True)
                share = {f"*{{Model}}/_{k}Map": f"../{w}/{w}_{g}.png" for k, g, w in (("BaseColor", "BaseColor", first), ("Normal", "Normal", plain), ("Mask", "MaskMap", plain)) if w != name}
                if share: json.dump({"sharedAssets": share}, open(f"{d}/settings.json", "w"), indent=2)
                bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
                bpy.ops.export_scene.fbx(filepath=f"{d}/{name}.fbx", use_selection=True, axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", object_types={"MESH"}, use_triangles=True, mesh_smooth_type="FACE", use_tspace=False, bake_anim=False, path_mode="STRIP"); bpy.data.objects.remove(o)
                made.append(dict(mesh=name, group=group, size=size, frame=frame, chance=chance, name=f"{title} ({how})"))
    json.dump(dict(sizes={k: dict(frame=v[5], how=v[6]) for k, v in SIZE.items()}, boards=made), open(f"{HERE}/../Mod/Data/boards.json", "w"), indent=1); print(len(made), "boards")


if __name__ == "__main__": main()
