"""cung_trang: on the moon (saved set; metadata in cung_trang.json). Night look, starry sky.

Pale grey moon ground with craters around the origin. Behind the stage (-y, screen-right: -x is screen-right from the front) the big old banyan tree
(cây đa) of the man in the moon; a flat rock to sit on at (3, -3) (seat "rock" in core/propinfo.py SEATS);
grey hills on the horizon and the blue-green Earth hanging low in the sky (screen-left). Built for "Đêm Trung Thu" (2026-12-05).
"""
import math

import proplib
from sets import Batch, mat, emit_mat, _noise_mat, plane

ROCK = (3.0, -3.0)


def _lights(points, color, soft=6.0):
    try:
        import bpy
        for (x, y, z, e) in points:
            L = bpy.data.lights.new("ct_fill", "POINT")
            L.energy = e
            L.color = color
            L.shadow_soft_size = soft
            L.use_shadow = False
            ob = bpy.data.objects.new("ct_fill", L)
            bpy.context.scene.collection.objects.link(ob)
            ob.location = (x, y, z)
    except Exception:
        pass


def build(rng, lk):
    dust = _noise_mat("ct_dust", "#a9a7a0", "#c9c6bd", scale=6.0, rough=0.95, bump=0.35, detail=6)
    plane("ct_ground", -900, -900, 900, 900, 0.0, dust)
    k = proplib.Kit("ct_craters")
    for i in range(46):                                   # craters: a raised rim with a darker floor
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(7, 160)
        x, y = d * math.cos(a), d * math.sin(a) - 20
        if abs(x) < 6 and -6 < y < 10:
            continue
        r = rng.uniform(1.2, 4.5) * (1 + d / 120)
        k.cyl(r * 1.15, 0.5, (x, y, 0.1), "#b9b6ad", r2=r * 0.95, sides=20, rough=0.95, bevel=0.1)
        k.cyl(r * 0.92, 0.12, (x, y, 0.33), "#8f8c84", sides=20, rough=0.95, bevel=0.0)
    for (x, y, s) in ((-40, -90, 14), (-10, -110, 20), (30, -100, 16), (65, -80, 12), (-75, -70, 13),
                      (90, -60, 10), (-100, -40, 11)):           # grey hills on the horizon
        k.sphere(1.0, (x, y, 0.0), "#9d9a92", scale=(s * 1.8, s, s * 0.7), rough=0.95)
    # the rock seat and a few boulders
    k.box((3.4, 2.4, 1.5), (ROCK[0], ROCK[1], 0.75), "#8c8981", rot=(0, 0, 8), rough=0.95, bevel=0.45)
    for (x, y, s) in ((-12, -2, 1.4), (12, -9, 1.1), (-4, -16, 0.9), (16, 4, 0.8)):
        k.box((2.2 * s, 1.8 * s, 1.4 * s), (x, y, 0.6 * s), "#94918a", rot=(0, 0, x * 7), rough=0.95, bevel=0.5 * s)
    # the Earth, low in the sky
    k.sphere(26.0, (40.0, -330.0, 78.0), "#2f6fd0", emit=0.55, rough=0.6)
    for (dx, dz, sx, sz) in ((-8, 6, 9, 7), (6, -4, 7, 9), (10, 12, 5, 4), (-4, -14, 8, 4)):
        k.sphere(1.0, (40.0 + dx, -330.0 + 24.5, 78.0 + dz), "#3fa34d", scale=(sx, 2.0, sz), emit=0.45, rough=0.7)
    for (dx, dz) in ((-14, 14), (12, -12), (0, 20)):
        k.sphere(1.0, (40.0 + dx, -330.0 + 25.5, 78.0 + dz), "#ffffff", scale=(7, 1.0, 2.2), emit=0.7)
    # the banyan tree of the man in the moon
    r = proplib.build("cay_da")
    r.location = (-8.0, -10.0, 0.0)
    r.rotation_euler = (0, 0, math.radians(20))
    # soft cool fills so faces read; a pale bluish bounce from the ground
    _lights([(-7.0, 12.0, 7.0, 1300.0), (7.0, 12.0, 7.0, 1300.0), (0.0, 4.0, 9.0, 700.0), (0.0, -3.0, 6.0, 500.0)],
            (0.85, 0.88, 1.0))
