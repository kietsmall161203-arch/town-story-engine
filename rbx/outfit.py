"""Clean, consistent painted outfits for R6 avatars.

Instead of a catalog shirt (every one has a different art style), this paints simple solid-colour clothes
straight onto Roblox's real body meshes, in their real texture layout: one sweater/tee/hoodie style,
one jeans/shorts style, soft shading. Characters differ by colour and silhouette, not by art style.

paint_atlas(spec) -> PIL image (same 1024x512 layout the engine uses).
spec: dict(skin="#F5CDB0", top=dict(style, color, trim=None, inner=None), bottom=dict(style, color, shoes, sole))
top styles:    sweater, hoodie, tee, stripes, jacket, shirt_tie, suit, dress, santa,
               ao_dai, ao_ba_ba, pioneer (white shirt + red scarf), star_tee (red, yellow star), shirt (open collar)
bottom styles: jeans, slacks, shorts, skirt
"""
import os

import numpy as np
from PIL import Image

from .composite import ATLAS_H, ATLAS_W, roblox_content_dir
from .mesh import parse_mesh

PARTS = dict(torso="torso", left_arm="leftarm", right_arm="rightarm", left_leg="leftleg", right_leg="rightleg")


def rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)])


def shade(c, k):
    """k < 0 darker, k > 0 lighter."""
    c = np.asarray(c, dtype=float)
    return c * (1 + k) if k < 0 else c + (1 - c) * k


def _top(part, x, y, z, nz, ny, S):
    """Colour for every texel of the torso or an arm. Coordinates are in studs, origin at the part centre."""
    t = S["top"]
    style = t.get("style", "sweater")
    base, skin = rgb(t["color"]), rgb(S.get("skin", "#F5CDB0"))
    trim = rgb(t["trim"]) if t.get("trim") else shade(base, -0.22)
    inner = rgb(t["inner"]) if t.get("inner") else np.array([0.95, 0.95, 0.95])
    n = x.shape[0]
    out = np.tile(base, (n, 1))
    front = nz < -0.5
    if part == "torso":
        if style == "stripes":
            band = (np.floor((y + 1) / 0.25) % 2) == 0
            out[band] = trim
        # neckline: a shallow scoop on the front showing skin, with a rim in the trim colour
        scoop = 0.80 - 0.16 * (1 - np.clip(np.abs(x) / 0.5, 0, 1) ** 2)
        neck = front & (np.abs(x) < 0.5) & (y > scoop)
        rim = front & (np.abs(x) < 0.58) & (y > scoop - 0.07) & ~neck
        if style in ("jacket", "suit", "shirt_tie"):
            # open front: a V of the inner shirt, and a centre line
            v = front & (np.abs(x) < (y - 0.05) * 0.5) & (y > 0.05)
            out[v] = inner
            out[front & (np.abs(x) < 0.025) & (y <= 0.05)] = shade(base, -0.35)
            if style in ("suit", "shirt_tie"):
                tie = rgb(t.get("tie", "#B3261E"))
                out[front & (np.abs(x) < 0.09 + 0.05 * (0.9 - y)) & (y > -0.25) & (y < 0.78)] = tie
            if style == "shirt_tie":
                out[~(front & (np.abs(x) < 0.09 + 0.05 * (0.9 - y)) & (y > -0.25) & (y < 0.78))] = base
                out[front & (np.abs(x) < 0.09 + 0.05 * (0.9 - y)) & (y > -0.25) & (y < 0.78)] = tie
        out[rim] = trim
        out[neck] = skin
        if style == "hoodie":
            pocket = front & (np.abs(x) < 0.55) & (y < -0.25) & (y > -0.72)
            edge = pocket & ((np.abs(np.abs(x) - 0.55) < 0.03) | (np.abs(y + 0.25) < 0.03))
            out[edge] = shade(base, -0.3)
            for sx in (-0.16, 0.16):
                out[front & (np.abs(x - sx) < 0.022) & (y < scoop - 0.07) & (y > 0.2)] = np.array([0.96, 0.96, 0.96])
        if style == "dress":
            out[y < -0.55] = shade(base, -0.12)
        out[(y < -0.88) & (np.abs(ny) < 0.5)] = shade(base, -0.16) if style != "stripes" else trim      # hem
        if style == "santa":
            fur = np.array([0.97, 0.97, 0.97])
            out[front & (np.abs(x) < 0.14) & (y < scoop - 0.07)] = fur             # white fur down the front
            out[(y < -0.78) & (np.abs(ny) < 0.5)] = fur                           # fur hem
            out[(np.abs(y + 0.45) < 0.12) & (np.abs(ny) < 0.5)] = np.array([0.08, 0.08, 0.08])   # black belt
            out[front & (np.abs(y + 0.45) < 0.15) & (np.abs(x) < 0.17)] = np.array([0.95, 0.76, 0.2])  # buckle
            out[front & (np.abs(y + 0.45) < 0.07) & (np.abs(x) < 0.09)] = np.array([0.08, 0.08, 0.08])
            out[rim | neck] = fur                                                  # fur collar
        _vn_top(style, t, out, x, y, front, base, trim, skin)
    else:
        long_sleeve = style not in ("tee", "stripes", "dress") or t.get("sleeves") == "long"
        if t.get("sleeves") == "short":
            long_sleeve = False
        cut = -0.60 if long_sleeve else 0.30
        if style == "stripes":
            band = (np.floor((y + 1) / 0.25) % 2) == 0
            out[band] = trim
        cuff = (y <= cut + 0.10) & (y > cut)
        out[cuff] = trim if style != "stripes" else shade(base, -0.2)
        if style == "santa":
            out[(y <= cut + 0.22) & (y > cut)] = np.array([0.97, 0.97, 0.97])     # fur cuffs
        out[y <= cut] = skin
        out[ny < -0.5] = skin                    # underside of the hand
        out[ny > 0.5] = base                     # top of the shoulder
    return out


def _bottom(part, x, y, z, nz, ny, S):
    b = S["bottom"]
    style = b.get("style", "jeans")
    base, skin = rgb(b["color"]), rgb(S.get("skin", "#F5CDB0"))
    shoe, sole = rgb(b.get("shoes", "#F2F2F2")), rgb(b.get("sole", "#FFFFFF"))
    n = x.shape[0]
    out = np.tile(base, (n, 1))
    front = nz < -0.5
    if style == "jeans":
        out[(np.abs(x) > 0.40) & (np.abs(nz) > 0.5)] = shade(base, -0.10)        # side seams
        out[front & (np.abs(y - 0.72) < 0.02) & (np.abs(x) < 0.3)] = shade(base, -0.25)   # pocket line
    cut = {"shorts": 0.15, "skirt": 0.30}.get(style)
    if cut is not None:
        out[y < cut] = skin
        out[(y < cut + 0.07) & (y >= cut)] = shade(base, -0.2)
    out[(y < -0.70) & (y >= -0.74)] = shade(base, -0.25) if cut is None else skin   # trouser hem
    out[y < -0.74] = shoe
    out[y < -0.93] = sole
    out[ny < -0.5] = shade(sole, -0.5)           # underside of the shoe
    out[ny > 0.5] = base
    if style == "jeans":
        out[front & (y < -0.74) & (y > -0.86) & (np.abs(x) < 0.22)] = shade(shoe, -0.12)   # laces patch
    if S["top"].get("style") == "ao_dai":       # the dress's front and back panels over the trousers
        panel = (np.abs(nz) > 0.5) & (y > -0.55)
        out[panel] = rgb(S["top"]["color"])
    return out


def _star(x, y, cx, cy, R):
    """Inside a five-pointed star (one point up)?"""
    dx, dy = x - cx, y - cy
    r = np.hypot(dx, dy)
    a = np.mod(np.arctan2(dx, dy), 2 * np.pi / 5)            # angle from the nearest point, 0..72 deg
    phi = np.minimum(a, 2 * np.pi / 5 - a)
    ri = R * 0.382
    p0, p1 = np.array([R, 0.0]), np.array([ri * np.cos(np.pi / 5), ri * np.sin(np.pi / 5)])
    d = p1 - p0
    # ray (cos phi, sin phi) * t hits the segment p0 + s d
    den = np.cos(phi) * d[1] - np.sin(phi) * d[0]
    t = (p0[0] * d[1] - p0[1] * d[0]) / den
    return r < t


def _vn_top(style, t, out, x, y, front, base, trim, skin):
    """Vietnamese tops, painted on the torso."""
    white = np.array([0.97, 0.97, 0.96])
    if style == "ao_dai":
        out[:] = base
        out[front & (np.abs(x) < 0.40) & (y > 0.80)] = trim                       # mandarin collar
        line = np.abs((y - 0.80) + x * 0.62)                                      # closure to the right armpit
        out[front & (x > 0.02) & (x < 0.75) & (line < 0.035)] = trim
        for fx, fy in t.get("flowers", []):
            f = front & (np.hypot(x - fx, y - fy) < 0.09)
            out[f] = trim
            out[front & (np.hypot(x - fx, y - fy) < 0.035)] = white
    elif style == "ao_ba_ba":
        out[front & (np.abs(x) < 0.025) & (y < 0.62)] = shade(base, -0.25)        # the opening
        for by in (0.42, 0.08, -0.26, -0.6):
            out[front & (np.hypot(x - 0.07, y - by) < 0.045)] = trim
        for px in (-0.5, 0.5):
            pocket = front & (np.abs(x - px) < 0.24) & (y < -0.42) & (y > -0.82)
            edge = pocket & ((np.abs(np.abs(x - px) - 0.24) < 0.025) | (np.abs(y + 0.42) < 0.025))
            out[edge] = shade(base, -0.28)
    elif style == "pioneer":                     # white school shirt and the red scarf
        red = np.array([0.84, 0.13, 0.11])
        collar = front & (y > 0.58) & (np.abs(x) > 0.10) & (np.abs(x) < 0.55) & (y > 0.95 - (np.abs(x) - 0.1) * 0.9)
        out[collar] = shade(base, -0.08)
        out[front & (y > 0.24 + np.abs(x) * 1.25) & (y < 0.9)] = red             # scarf triangle
        out[front & (np.hypot(x / 1.4, y - 0.74) < 0.09)] = shade(red, -0.25)      # knot
        for by in (0.05, -0.32, -0.69):
            out[front & (np.hypot(x, y - by) < 0.04)] = np.array([0.75, 0.75, 0.78])
        pk = front & (np.abs(x + 0.5) < 0.18) & (y < 0.42) & (y > 0.12)
        out[pk & ((np.abs(np.abs(x + 0.5) - 0.18) < 0.02) | (np.abs(y - 0.12) < 0.02))] = np.array([0.8, 0.8, 0.82])
    elif style == "star_tee":
        out[front & _star(x, y, 0.0, 0.12, 0.48)] = np.array([1.0, 0.85, 0.1])
    elif style == "shirt":                       # open collar, buttons, a chest pocket
        v = front & (np.abs(x) < (y - 0.45) * 0.55) & (y > 0.45)
        out[v] = skin
        flap = front & ~v & (y > 0.5) & (np.abs(x) < (y - 0.45) * 0.55 + 0.16) & (np.abs(x) < 0.6)
        out[flap] = shade(base, -0.12)
        for by in (0.25, -0.1, -0.45, -0.8):
            out[front & (np.hypot(x, y - by) < 0.035)] = shade(base, -0.3)
        pk = front & (np.abs(x + 0.5) < 0.18) & (y < 0.4) & (y > 0.08)
        out[pk & ((np.abs(np.abs(x + 0.5) - 0.18) < 0.02) | (np.abs(y - 0.08) < 0.02))] = shade(base, -0.22)


RIG_NAMES = dict(torso="Torso", left_arm="Left Arm", right_arm="Right Arm", left_leg="Left Leg", right_leg="Right Leg")


def paint_atlas(S, scale=2, meshes=None):
    """meshes: optional {"Torso": {verts, normals, uvs, faces}, ...} (the parts of a built avatar.json), so no
    Roblox install is needed."""
    W, H = ATLAS_W * scale, ATLAS_H * scale
    img = np.zeros((H, W, 3))
    filled = np.zeros((H, W), dtype=bool)
    mesh_dir = None if meshes else os.path.join(roblox_content_dir(), "avatar", "meshes")
    rnd = np.random.RandomState(7)
    for part, fname in PARTS.items():
        m = meshes[RIG_NAMES[part]] if meshes else parse_mesh(open(os.path.join(mesh_dir, fname + ".mesh"), "rb").read())
        V, N, T = np.array(m["verts"]), np.array(m["normals"]), np.array(m["uvs"])
        P = T * np.array([W, H])
        fn = _top if part in ("torso", "left_arm", "right_arm") else _bottom
        for f in m["faces"]:
            (x0, y0), (x1, y1), (x2, y2) = P[f[0]], P[f[1]], P[f[2]]
            area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
            if abs(area) < 1e-9:
                continue
            xa, xb = max(int(np.floor(min(x0, x1, x2))) - 1, 0), min(int(np.ceil(max(x0, x1, x2))) + 1, W)
            ya, yb = max(int(np.floor(min(y0, y1, y2))) - 1, 0), min(int(np.ceil(max(y0, y1, y2))) + 1, H)
            gx, gy = np.meshgrid(np.arange(xa, xb) + 0.5, np.arange(ya, yb) + 0.5)
            w1 = ((gx - x0) * (y2 - y0) - (x2 - x0) * (gy - y0)) / area
            w2 = ((x1 - x0) * (gy - y0) - (gx - x0) * (y1 - y0)) / area
            w0 = 1 - w1 - w2
            mask = (w0 >= -0.02) & (w1 >= -0.02) & (w2 >= -0.02)       # slight overdraw hides seams
            if not mask.any():
                continue
            b0, b1, b2 = w0[mask][:, None], w1[mask][:, None], w2[mask][:, None]
            pos = b0 * V[f[0]] + b1 * V[f[1]] + b2 * V[f[2]]
            nrm = N[f[0]]
            col = fn(part, pos[:, 0], pos[:, 1], pos[:, 2], np.full(len(pos), nrm[2]), np.full(len(pos), nrm[1]), S)
            # soft shading: a little darker toward the bottom and on the sides, like the reference characters
            k = 1.0 - 0.10 * (1 - (pos[:, 1] + 1) / 2) - (0.05 if abs(nrm[0]) > 0.5 else 0.0)
            col = col * k[:, None]
            yy, xx = np.nonzero(mask)
            img[yy + ya, xx + xa] = col
            filled[yy + ya, xx + xa] = True
    img += rnd.normal(0, 0.006, img.shape[:2])[:, :, None] * filled[:, :, None]       # faint fabric grain
    for _ in range(8):                         # bleed into empty texels so texture filtering never shows black
        if filled.all():
            break
        acc, cnt = np.zeros_like(img), np.zeros(filled.shape)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            sh = np.roll(filled, (dy, dx), (0, 1))
            acc += np.roll(img, (dy, dx), (0, 1)) * sh[:, :, None]
            cnt += sh
        new = (~filled) & (cnt > 0)
        img[new] = acc[new] / cnt[new][:, None]
        filled |= new
    return Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB").convert("RGBA")
