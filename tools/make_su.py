"""Sú, the channel's main character, built by hand (no Roblox install needed).

    python tools/make_su.py          -> assets/avatars_classic/su/ (+ avatars_classic/su.json for the cast list)

Starts from "red" (body shapes, jeans), then:
- the shirt is recoloured teal, with a yellow stripe and white buttons down the front
- a black bowl-cut hair with spikes on top (a mesh made here)
- his own cheeky face (one squinting eye, one big round eye, open grin with the tongue out, a blush)
  used whenever a beat sets no expression; expressions still swap in as usual.
"""
import colorsys
import json
import math
import os
import shutil

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets", "avatars_classic", "red")
OUT = os.path.join(ROOT, "assets", "avatars_classic", "su")

TEAL = (38, 168, 138)
YELLOW = (232, 204, 92)
HAIR = (0.075, 0.065, 0.06)


# ------------------------------------------------------------------ shirt
def shirt(body):
    a = np.array(body.convert("RGBA")).astype(np.float32) / 255
    rgb = a[..., :3]
    mx, mn = rgb.max(-1), rgb.min(-1)
    # red's shirt: strongly red pixels (skin is pale peach, jeans are blue)
    red = (rgb[..., 0] > rgb[..., 1] * 1.6) & (rgb[..., 0] > rgb[..., 2] * 1.6) & (mx - mn > 0.25)
    yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
    red &= ~((xx >= 1200) & (yy < 640))      # the pants/shoes columns: keep the shoes' red trim
    lum = rgb.mean(-1)
    shade = np.clip(lum / np.median(lum[red]), 0.55, 1.35)[..., None]
    teal = np.array(TEAL, np.float32) / 255
    rgb[red] = np.clip(teal * shade[red] ** 0.6, 0, 1)
    a[..., :3] = rgb
    im = Image.fromarray((a * 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)
    # torso front in the atlas: px = 68 + (y + .94) / 1.88 * 248, py = 132 + (.94 - x) / 1.88 * 248
    px = lambda y: 68 + (y + 0.94) / 1.88 * 248
    py = lambda x: 132 + (0.94 - x) / 1.88 * 248
    d.rectangle([px(-0.94), py(0.17), px(0.94), py(-0.17)], fill=YELLOW + (255,))
    for y in (0.45, -0.15, -0.65):
        cx, cy, r = px(y), py(0.32), 9
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(245, 245, 240, 255))
    return im


# ------------------------------------------------------------------ face
def face():
    S = 4
    W = 1024 * S
    im = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = lambda *v: [c * S for c in v]
    INK, LW = (20, 18, 18, 255), 20 * S

    # blush under the squinting eye (soft)
    bl = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ImageDraw.Draw(bl).ellipse(k(240, 600, 400, 690), fill=(240, 130, 130, 120))
    im.alpha_composite(bl.filter(ImageFilter.GaussianBlur(18 * S)))

    # left (viewer's) eye: squinting, lid slanting down toward the middle
    lx, ly = 375, 500
    eye = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    e = ImageDraw.Draw(eye)
    e.ellipse(k(lx - 115, ly - 70, lx + 115, ly + 70), fill=(248, 248, 248, 255), outline=INK, width=LW)
    e.ellipse(k(lx - 70, ly - 25, lx - 10, ly + 35), fill=INK)            # pupil looking toward the middle-left
    cut = Image.new("L", (W, W), 255)
    ImageDraw.Draw(cut).polygon(k(lx - 160, ly - 140, lx + 160, ly - 140, lx + 160, ly - 15, lx - 160, ly - 45), fill=0)
    eye.putalpha(Image.fromarray(np.minimum(np.array(eye.getchannel("A")), np.array(cut))))
    im.alpha_composite(eye)
    d.line(k(lx - 128, ly - 47, lx + 128, ly - 15), fill=INK, width=LW)       # the lid
    d.line(k(lx - 120, ly - 145, lx + 105, ly - 105), fill=INK, width=34 * S)  # thick raised-and-slanted brow
    # right eye: big and round
    rx, ry, R = 650, 480, 118
    d.ellipse(k(rx - R, ry - R, rx + R, ry + R), fill=(248, 248, 248, 255), outline=INK, width=LW)
    d.ellipse(k(rx - 38, ry - 22, rx + 6, ry + 22), fill=INK)
    # nose: a small curve
    d.arc(k(490, 600, 545, 640), 20, 160, fill=(200, 130, 100, 255), width=9 * S)
    # mouth: wide open grin, tongue out
    mouth = [(300, 690), (720, 660), (700, 745), (650, 820), (560, 860), (470, 860), (380, 815), (325, 755)]
    d.polygon(k(*sum(mouth, ())), fill=(70, 18, 24, 255))
    # teeth: a white band under the top lip, split into teeth
    top = lambda x: 690 - (x - 300) * 30 / 420
    teeth = [(x, top(x)) for x in range(318, 702, 4)] + [(x, top(x) + 38) for x in range(696, 322, -4)]
    d.polygon(k(*sum(teeth, ())), fill=(250, 250, 250, 255))
    for x in range(380, 700, 64):
        d.line(k(x, top(x) - 2, x, top(x) + 38), fill=INK, width=7 * S)
    d.line(k(*sum(mouth + [mouth[0]], ())), fill=INK, width=LW, joint="curve")
    d.ellipse(k(440, 785, 585, 905), fill=(228, 110, 120, 255), outline=INK, width=14 * S)   # tongue, over the lip
    d.line(k(512, 815, 516, 875), fill=(190, 70, 85, 255), width=8 * S)
    d.arc(k(705, 640, 765, 700), 230, 100, fill=INK, width=14 * S)            # smirk curl at the corner
    return im.resize((1024, 1024), Image.LANCZOS)


# ------------------------------------------------------------------ hair mesh (head-local Roblox space: x right, y up, -z front)
def hair_mesh():
    V, N, F = [], [], []

    def add(v, n):
        V.append([round(c, 5) for c in v]); N.append([round(c, 5) for c in n]); return len(V) - 1

    # bowl: rings from the crown down to a flared rim, a bit lower at the back
    SEG, RINGS = 48, 14
    rim = lambda a: 0.17 - 0.12 * (1 - math.cos(a)) / 2            # a=0 front (-z), a=pi back
    grid = []
    for i in range(RINGS + 1):
        t = i / RINGS
        phi = t * math.pi / 2
        row = []
        for j in range(SEG):
            a = j / SEG * 2 * math.pi
            r = 0.70 * math.sin(phi) + 0.025 * t ** 6
            y = rim(a) + (0.80 - rim(a)) * math.cos(phi)
            x, z = r * math.sin(a), -r * math.cos(a)
            n = np.array([x / 0.72, (y - rim(a)) / (0.80 - rim(a)) * 0.9, z / 0.72])
            n /= np.linalg.norm(n) + 1e-9
            row.append(add((x, y, z), n))
        grid.append(row)
    for i in range(RINGS):
        for j in range(SEG):
            a, b = grid[i][j], grid[i][(j + 1) % SEG]
            c, e = grid[i + 1][j], grid[i + 1][(j + 1) % SEG]
            F += [[a, b, c], [b, e, c]]
    # rim underside: from the outer edge in to the head
    inner = []
    outer = []
    for j in range(SEG):
        a = j / SEG * 2 * math.pi
        y = rim(a)
        outer.append(add((0.725 * math.sin(a), y, -0.725 * math.cos(a)), (0, -1, 0)))
        inner.append(add((0.56 * math.sin(a), y + 0.02, -0.56 * math.cos(a)), (0, -1, 0)))
    for j in range(SEG):
        a, b, c, e = outer[j], outer[(j + 1) % SEG], inner[j], inner[(j + 1) % SEG]
        F += [[a, b, c], [b, e, c]]

    # spikes: cones on the crown
    def dome_y(x, z):
        r = min(0.69, math.hypot(x, z))
        return 0.17 + (0.80 - 0.17) * math.cos(math.asin(r / 0.70))
    SP = [(-0.30, -0.22, 0.52), (0.0, -0.30, 0.58), (0.30, -0.20, 0.55),
          (-0.17, 0.08, 0.68), (0.17, 0.06, 0.70), (0.0, 0.32, 0.62), (-0.36, 0.28, 0.48), (0.36, 0.26, 0.50)]
    for x, z, h in SP:
        base = np.array([x, dome_y(x, z) - 0.06, z])
        ax = np.array([x * 0.55, 1.0, z * 0.45 + 0.12]); ax /= np.linalg.norm(ax)
        tip = base + ax * h
        u = np.cross(ax, [0, 0, 1.0]); u /= np.linalg.norm(u)
        w = np.cross(ax, u)
        n_seg, rad = 12, 0.125
        ring = [base + rad * (math.cos(2 * math.pi * s / n_seg) * u + math.sin(2 * math.pi * s / n_seg) * w)
                for s in range(n_seg)]
        for s in range(n_seg):
            p0, p1 = ring[s], ring[(s + 1) % n_seg]
            nrm = np.cross(p1 - p0, tip - p0); nrm /= np.linalg.norm(nrm)
            mid = (p0 + p1) / 2 - base
            if np.dot(nrm, mid) < 0:
                nrm = -nrm
            i0, i1, it = add(p0, nrm), add(p1, nrm), add(tip, nrm)
            F.append([i0, i1, it] if np.dot(np.cross(p1 - p0, tip - p0), nrm) > 0 else [i1, i0, it])
    return dict(verts=V, normals=N, uvs=[[0.5, 0.5]] * len(V), faces=F)


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    data = json.load(open(os.path.join(SRC, "avatar.json")))
    data["name"] = "su"
    shirt(Image.open(os.path.join(SRC, "body.png"))).save(os.path.join(OUT, "body.png"))
    face().save(os.path.join(OUT, "face.png"))
    data["accessories"] = [dict(id="su_hair", name="Bowl Cut Spikes", part="Head", texture=None, tint=list(HAIR),
                                **hair_mesh())]
    json.dump(data, open(os.path.join(OUT, "avatar.json"), "w"))
    spec = dict(name="su", role="Sú, the channel's main character (handmade: python tools/make_su.py)", height=1.0)
    json.dump(spec, open(os.path.join(ROOT, "avatars_classic", "su.json"), "w", encoding="utf8"),
              indent=2, ensure_ascii=False)
    print("Sú is ready -> assets/avatars_classic/su")


if __name__ == "__main__":
    main()
