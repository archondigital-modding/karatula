"""Puts the mod together the way players get it: python pack.py BUILD IMPORTED OUT
BUILD: Mod/bin/Release. IMPORTED: the game's ImportedData folder with the folders of Assets/ imported. OUT: a new folder, best called Karatula."""
import os, re, shutil, sys

build, imported, out = sys.argv[1:4]
if os.path.exists(out): sys.exit(f"{out} is there already: give a new folder")
os.makedirs(out); shutil.copyfile(os.path.join(build, "Karatula.dll"), os.path.join(out, "Karatula.dll"))
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
shutil.copyfile(os.path.join(root, "LICENSE.md"), os.path.join(out, "LICENSE.md")); shutil.copyfile(os.path.join(root, "Mod", "LICENSE"), os.path.join(out, "LICENSE-GPL-3.0.txt"))
n, seen = {}, {}
for folder, _, files in os.walk(imported):
    for f in files:
        if not f.startswith("KRT"): continue
        if f in seen: sys.exit(f"twice in {imported}: {f}")
        seen[f] = 1; to = os.path.join(out, "Models", re.match(r"KRT[A-Za-z]+", f).group(0)); os.makedirs(to, exist_ok=True)
        shutil.copyfile(os.path.join(folder, f), os.path.join(to, f)); kind = f.rsplit(".", 1)[1]; n[kind] = n.get(kind, 0) + 1
lone = [f for f in seen if not f.endswith(".cid") and f + ".cid" not in seen]
if lone: sys.exit("without their .cid: " + ", ".join(lone[:5]))
print(n, f"{sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(out) for f in fs) / 1e6:.0f} MB")
if (n.get("Geometry"), n.get("Prefab"), n.get("Surface"), n.get("Texture")) != (156, 156, 156, 28): sys.exit("expected 156 models, and 28 textures: 26 pictures and two that they share")
