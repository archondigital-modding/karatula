"""The picture for the Paradox Mods page, in the style of Eskinita and Biyahe: python thumbnail.py"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); S = 2; N = 1024 * S
F = lambda px: ImageFont.truetype(os.environ.get("DEJAVU", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"), px * S)
im = Image.new("RGB", (N, N), (30, 27, 30))
def board(name, w, cx, cy, turn):
    """One billboard: the picture in a steel frame, with a shadow."""
    p = Image.open(f"{H}/movies/pictures/{name}.png").convert("RGBA"); w *= S; h = round(w * .46875); f = 9 * S
    p = p.resize((w, h), Image.LANCZOS); b = Image.new("RGBA", (w + 2 * f, h + 2 * f), (52, 50, 52, 255)); ImageDraw.Draw(b).rectangle((0, 0, b.width - 1, b.height - 1), outline=(120, 116, 112, 255), width=2 * S); b.paste(p, (f, f))
    b = b.rotate(turn, Image.BICUBIC, expand=True); at = (round(cx * S - b.width / 2), round(cy * S - b.height / 2))
    sh = Image.new("L", (N, N), 0); sh.paste(b.getchannel("A").point(lambda v: v * 200 // 255), (at[0], at[1] + 12 * S)); im.paste((8, 7, 9), (0, 0), sh.filter(ImageFilter.GaussianBlur(16 * S))); im.paste(b, at, b)
board("boy", 1070, 508, 256, 2)
board("ligaya", 1080, 508, 668, -2)
# the lockup the other mods have: dark foot, name, BETA, one line
fade = Image.new("L", (1, 1024)); fade.putdata([0 if y < 690 else min(248, int(248 * ((y - 690) / 150) ** .85)) for y in range(1024)]); im.paste((16, 14, 15), (0, 0), fade.resize((N, N)))
d = ImageDraw.Draw(im); cream = (255, 246, 226)
d.text((62 * S, 919 * S), "KARATULA", font=F(127), fill=cream, anchor="ls")
d.rounded_rectangle((60 * S, 940 * S, 222 * S, 995 * S), 9 * S, fill=(217, 62, 42)); d.text((141 * S, 967 * S), "BETA", font=F(35), fill=cream, anchor="mm")
d.text((245 * S, 967 * S), "Hand-painted movie billboards", font=F(33), fill=(240, 230, 208), anchor="lm")
im.resize((1024, 1024), Image.LANCZOS).save(f"{H}/../Mod/Properties/Thumbnail.jpg", quality=92)
