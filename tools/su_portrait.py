"""Sú's channel portrait: a close-up on an orange background.

    python tools/su_portrait.py          -> assets/channel/su_portrait.png (1080x1080, close-up)
                                         and assets/channel/su_full.png (1080x1920, whole body)

Run tools/make_su.py first if Sú doesn't exist yet.
"""
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "channel")
SIZE = 1080


def render(mode, name):
    blender = json.load(open(os.path.join(ROOT, "settings.json"))).get("blender", "blender")
    raw = os.path.join(OUT, "_su_raw.png")
    subprocess.run([blender, "-b", "--factory-startup", "--python",
                    os.path.join(ROOT, "tools", "su_portrait_blender.py"), "--", raw, str(SIZE), mode], check=True)
    fg = Image.open(raw).convert("RGBA")
    w, h = fg.size
    yy, xx = np.mgrid[:h, :w]
    d = np.clip(np.hypot(xx / w - 0.45, (yy - h * 0.42) / w) / 0.75, 0, 1)[..., None]
    inner, outer = np.array([255, 214, 120]), np.array([255, 148, 66])
    bg = Image.fromarray((inner * (1 - d) + outer * d).astype(np.uint8), "RGB").convert("RGBA")
    bg.alpha_composite(fg)
    path = os.path.join(OUT, name)
    bg.convert("RGB").save(path)
    os.remove(raw)
    print("picture ->", path)


def main():
    os.makedirs(OUT, exist_ok=True)
    render("close", "su_portrait.png")
    render("full", "su_full.png")


if __name__ == "__main__":
    main()
