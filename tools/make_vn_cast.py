"""Vietnamese characters of every age, built here (no Roblox install or key needed).

    python tools/make_vn_cast.py           -> all of them
    python tools/make_vn_cast.py na bi     -> just those

Each character: the standard R6 body (from "red"), painted clothes (rbx/outfit.py: áo dài, áo bà ba, the white
school shirt with the red scarf...), hair borrowed from the bundled cast and recoloured (black, or grey for
grandparents), an optional nón lá (made here), and a face style from tools/expression_faces.py, so every
expression in a video is drawn for their age (kid, teen, man, woman, grandpa, grandma).
Writes assets/avatars_classic/<name>/ and avatars_classic/<name>.json (the cast list).
"""
import json
import math
import os
import shutil
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from rbx import outfit  # noqa: E402

AV = os.path.join(ROOT, "assets", "avatars_classic")
FACES = "assets/generated/faces_styles"

BLACK = (0.07, 0.06, 0.06)
DARK_BROWN = (0.16, 0.10, 0.07)
GREY = (0.74, 0.74, 0.74)
SALT = (0.48, 0.47, 0.46)

SKIN = dict(fair="#F3D0B0", light="#EDC4A0", warm="#E3B48C", tan="#D19F74", deep="#BE8A5E")

# name: role, height, skin, face style, hair [(from, accessory index, colour)], extras, outfit
CAST = {
    # little kids
    "na": dict(role="Na, bé gái 6 tuổi (em gái Sú)", h=0.85, skin="fair", face="kid_girl",
               hair=[("dex", 0, BLACK)],
               top=dict(style="dress", color="#F48FB1", trim="#E06C97", sleeves="short"),
               bottom=dict(style="skirt", color="#F48FB1", shoes="#E53935", sole="#FFFFFF")),
    "bi": dict(role="Bi, bé trai 6 tuổi", h=0.85, skin="light", face="kid_boy",
               hair=[("ben", 0, BLACK)],
               top=dict(style="star_tee", color="#D7261E", trim="#B71C1C", sleeves="short"),
               bottom=dict(style="shorts", color="#283593", shoes="#FFFFFF")),
    "tun": dict(role="Tũn, bé trai 8 tuổi", h=0.9, skin="warm", face="kid_boy",
                hair=[("jax", 0, BLACK)],
                top=dict(style="stripes", color="#FBC02D", trim="#1E88E5", sleeves="short"),
                bottom=dict(style="shorts", color="#A1887F", shoes="#5D4037")),
    "mit": dict(role="Mít, bé gái 8 tuổi, học sinh tiểu học", h=0.9, skin="light", face="kid_girl",
                hair=[("zoe", 0, BLACK)],
                top=dict(style="pioneer", color="#F7F7F5", trim="#DDDDDD", sleeves="short"),
                bottom=dict(style="skirt", color="#1A237E", shoes="#212121")),
    # teens
    "tuan": dict(role="Tuấn, nam sinh 13 tuổi (khăn quàng đỏ)", h=1.0, skin="warm", face="boy",
                 hair=[("kai", 0, BLACK)],
                 top=dict(style="pioneer", color="#F7F7F5", trim="#DDDDDD", sleeves="short"),
                 bottom=dict(style="slacks", color="#1A237E", shoes="#212121")),
    "khoa": dict(role="Khoa, con trai 15 tuổi", h=1.0, skin="light", face="boy",
                 hair=[("remy", 0, BLACK)],
                 top=dict(style="hoodie", color="#78909C"),
                 bottom=dict(style="jeans", color="#33476B", shoes="#F2F2F2")),
    "hung": dict(role="Hùng, con trai 14 tuổi, mê bóng đá", h=1.0, skin="tan", face="boy",
                 hair=[("red", 1, BLACK)],
                 top=dict(style="star_tee", color="#D7261E", trim="#B71C1C", sleeves="short"),
                 bottom=dict(style="shorts", color="#FFFFFF", shoes="#212121")),
    "linh": dict(role="Linh, nữ sinh 16 tuổi (áo dài trắng)", h=1.05, skin="fair", face="girl",
                 hair=[("nora", 0, BLACK)],
                 top=dict(style="ao_dai", color="#F8F8F4", trim="#E3E3DC"),
                 bottom=dict(style="slacks", color="#FFFFFF", shoes="#F2F2F2")),
    "thao": dict(role="Thảo, nữ sinh 13 tuổi (khăn quàng đỏ)", h=1.0, skin="light", face="girl",
                 hair=[("tess", 0, BLACK)],
                 top=dict(style="pioneer", color="#F7F7F5", trim="#DDDDDD", sleeves="short"),
                 bottom=dict(style="skirt", color="#1A237E", shoes="#212121")),
    # grown-ups
    "ba_minh": dict(role="Ba Minh, người cha 40 tuổi", h=1.2, skin="warm", face="man",
                    hair=[("dad", 0, BLACK)],
                    top=dict(style="shirt", color="#9EC5E8"),
                    bottom=dict(style="slacks", color="#3E3E46", shoes="#2B1E16")),
    "me_hoa": dict(role="Mẹ Hoa, người mẹ 38 tuổi (áo dài đỏ)", h=1.15, skin="fair", face="woman",
                   hair=[("mom", 0, BLACK)],
                   top=dict(style="ao_dai", color="#C62828", trim="#F2C14E",
                            flowers=[(-0.45, 0.2), (0.35, -0.3), (-0.2, -0.65), (0.55, 0.45)]),
                   bottom=dict(style="slacks", color="#FFFFFF", shoes="#C62828")),
    "co_thu": dict(role="Cô Thu, cô giáo (áo dài xanh)", h=1.15, skin="light", face="woman",
                   hair=[("rosa", 0, BLACK)],
                   top=dict(style="ao_dai", color="#3F6FD8", trim="#DCE6FA"),
                   bottom=dict(style="slacks", color="#FFFFFF", shoes="#1B1B1B")),
    "chu_nam": dict(role="Chú Nam, chạy xe ôm", h=1.2, skin="tan", face="man_stubble",
                    hair=[("doctor", 0, BLACK)],
                    top=dict(style="jacket", color="#2E7D32", inner="#F2F2F2"),
                    bottom=dict(style="slacks", color="#8D7B5F", shoes="#3B2A20")),
    "co_lan": dict(role="Cô Lan, bán hàng rong (nón lá, áo bà ba)", h=1.12, skin="tan", face="woman",
                   hair=[("lily", 0, BLACK)], non_la=True,
                   top=dict(style="ao_ba_ba", color="#8D6E63", trim="#5D4037"),
                   bottom=dict(style="slacks", color="#1E1E1E", shoes="#5D4037")),
    "anh_duc": dict(role="Anh Đức, thanh niên 22 tuổi", h=1.18, skin="light", face="man",
                    hair=[("skye", 0, BLACK)],
                    top=dict(style="tee", color="#FFFFFF", trim="#DDDDDD"),
                    bottom=dict(style="jeans", color="#2F4A78", shoes="#212121")),
    "chi_mai": dict(role="Chị Mai, cô gái 20 tuổi", h=1.12, skin="fair", face="woman",
                    hair=[("mia", 0, BLACK)],
                    top=dict(style="shirt", color="#FFE082"),
                    bottom=dict(style="jeans", color="#4A6FA5", shoes="#FFFFFF")),
    "chu_bao": dict(role="Chú Bảo, bác bảo vệ trường", h=1.22, skin="warm", face="man_mustache",
                    hair=[("principal", 0, BLACK)],
                    top=dict(style="shirt", color="#7C8A4A"),
                    bottom=dict(style="slacks", color="#5E6B35", shoes="#1B1B1B")),
    "cuoi": dict(role="Chú Cuội, chàng tiều phu sống trên cung trăng (áo nâu)", h=1.18, skin="tan", face="man_stubble",
                 hair=[("dad", 0, BLACK)],
                 top=dict(style="ao_ba_ba", color="#6D4C41", trim="#3E2723"),
                 bottom=dict(style="slacks", color="#3E3A36", shoes="#2B1E16")),
    # grandparents
    "ong_noi": dict(role="Ông Nội, ông cụ 75 tuổi", h=1.12, skin="warm", face="old_man",
                    hair=[("teacher", 0, GREY), ("teacher", 1, None)],
                    top=dict(style="shirt", color="#F1F1EC"),
                    bottom=dict(style="slacks", color="#6D5443", shoes="#2B1E16")),
    "ba_noi": dict(role="Bà Nội, bà cụ 72 tuổi (áo bà ba tím)", h=1.08, skin="warm", face="old_woman",
                   hair=[("grandma", 0, GREY)],
                   top=dict(style="ao_ba_ba", color="#7E57C2", trim="#4527A0"),
                   bottom=dict(style="slacks", color="#1E1E1E", shoes="#3E2723")),
    "ba_ngoai": dict(role="Bà Ngoại, bà cụ 70 tuổi (áo dài nâu, kính)", h=1.08, skin="light", face="old_woman",
                     hair=[("mrsclaus", 0, GREY), ("mrsclaus", 1, None)],
                     top=dict(style="ao_dai", color="#795548", trim="#E0C097",
                              flowers=[(-0.4, 0.15), (0.45, -0.35), (-0.15, -0.7)]),
                     bottom=dict(style="slacks", color="#1E1E1E", shoes="#3E2723")),
    "ong_ngoai": dict(role="Ông Ngoại, ông cụ 78 tuổi (áo bà ba trắng)", h=1.12, skin="tan", face="old_man",
                      hair=[("principal", 0, SALT)],
                      top=dict(style="ao_ba_ba", color="#F3F1EA", trim="#9E9E9E"),
                      bottom=dict(style="slacks", color="#2A2A2A", shoes="#3E2723")),
}


def recolor(src, dst, color):
    """Hair texture -> the same shading in a new colour (keeps highlights and strands)."""
    im = np.array(Image.open(src).convert("RGBA")).astype(np.float32) / 255
    lum = im[..., :3] @ np.array([0.3, 0.59, 0.11])
    a = im[..., 3] > 0.05
    lo, hi = (np.percentile(lum[a], 5), np.percentile(lum[a], 95)) if a.any() else (0.0, 1.0)
    n = np.clip((lum - lo) / max(hi - lo, 1e-3), 0, 1)[..., None]
    c = np.array(color, np.float32)
    bright = max(c) > 0.3                                    # grey/white hair: softer contrast
    out = c * (0.72 + 0.5 * n) if bright else c * 0.7 + n * (0.16 + c * 1.2)
    im[..., :3] = np.clip(out, 0, 1)
    Image.fromarray((im * 255).astype(np.uint8), "RGBA").save(dst)


def non_la(color=(0.86, 0.76, 0.5)):
    """The conical hat: a shallow cone, outside and underside, sitting on top of the head."""
    V, N, F = [], [], []

    def add(v, n):
        V.append([round(x, 5) for x in v]); N.append([round(x, 5) for x in n]); return len(V) - 1

    SEG, R0, Y0, H = 48, 1.32, 0.42, 0.78
    slope = math.atan2(H, R0)
    apex_o, apex_u = add((0, Y0 + H, 0), (0, 1, 0)), add((0, Y0 + H - 0.03, 0), (0, -1, 0))
    ring_o, ring_u = [], []
    for j in range(SEG):
        a = j / SEG * 2 * math.pi
        x, z = math.sin(a), -math.cos(a)
        n = (x * math.sin(slope), math.cos(slope), z * math.sin(slope))
        ring_o.append(add((R0 * x, Y0, R0 * z), n))
        ring_u.append(add((R0 * x, Y0 - 0.03, R0 * z), (-n[0], -n[1], -n[2])))
    for j in range(SEG):
        b, c = ring_o[j], ring_o[(j + 1) % SEG]
        F.append([apex_o, c, b])
        b, c = ring_u[j], ring_u[(j + 1) % SEG]
        F.append([apex_u, b, c])
    return dict(id="non_la", name="Non La", part="Head", texture=None, tint=list(color), verts=V, normals=N,
                uvs=[[0.5, 0.5]] * len(V), faces=F)


def build(name, c):
    out = os.path.join(AV, name)
    if os.path.isdir(out):
        shutil.rmtree(out)
    os.makedirs(out)
    base = json.load(open(os.path.join(AV, "red", "avatar.json")))
    skin = SKIN.get(c["skin"], c["skin"])
    S = dict(skin=skin, top=c["top"], bottom=c["bottom"])
    outfit.paint_atlas(S, scale=2, meshes=base["parts"]).save(os.path.join(out, "body.png"))
    parts = base["parts"]
    parts["Head"]["color"] = list(outfit.rgb(skin))
    face_dir = "%s/%s" % (FACES, c["face"])
    Image.open(os.path.join(ROOT, face_dir, "neutral.png")).convert("RGBA").save(os.path.join(out, "face.png"))

    accs = []
    for src, idx, color in c.get("hair", []):
        a = dict(json.load(open(os.path.join(AV, src, "avatar.json")))["accessories"][idx])
        if a.get("texture"):
            tex = os.path.join(AV, src, a["texture"])
            if color is None:
                shutil.copy(tex, os.path.join(out, a["texture"]))
            else:
                recolor(tex, os.path.join(out, a["texture"]), color)
        elif color is not None:
            a["tint"] = list(color)
        accs.append(a)
    if c.get("non_la"):
        accs.append(non_la())
    json.dump(dict(name=name, rig="R6", height=c["h"], parts=parts, accessories=accs, faces=face_dir),
              open(os.path.join(out, "avatar.json"), "w"))
    json.dump(dict(name=name, role=c["role"] + " (python tools/make_vn_cast.py)", height=c["h"]),
              open(os.path.join(ROOT, "avatars_classic", name + ".json"), "w", encoding="utf8"),
              indent=2, ensure_ascii=False)
    print("  %-10s %s" % (name, c["role"]))


def main():
    names = sys.argv[1:] or list(CAST)
    for n in names:
        build(n, CAST[n])
    print(len(names), "characters ready in assets/avatars_classic/")


if __name__ == "__main__":
    main()
