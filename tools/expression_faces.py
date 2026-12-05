"""Expression faces in several styles: Sú's own, and kid/teen/adult/elder boys and girls, men and women.

    python tools/expression_faces.py            -> every style
    python tools/expression_faces.py su woman   -> just those styles

Writes 24 expressions per style (the same names as assets/generated/faces: shock, cry, joy, sleep...):
    su            -> assets/avatars_classic/su/faces/<expression>.png
    other styles  -> assets/generated/faces_styles/<style>/<expression>.png
and a picture of each set: out/faces_<style>.jpg

An avatar uses a style by "faces": "assets/generated/faces_styles/<style>" in its avatar.json (or by having its own
faces/ folder, like Sú). A beat that sets "face": "shock" then shows that character's own shock face; characters
without a style use the generic faces.
"""
import math
import os
import sys
from dataclasses import dataclass, field

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 4                                    # supersampling
W = 1024 * S
INK = (20, 18, 18, 255)
WHITE = (248, 248, 248, 255)
MOUTH = (70, 18, 24, 255)
TONGUE = (228, 110, 120, 255)
BLUE = (110, 190, 245, 255)
LW = 20                                   # outline width (1024 space)


@dataclass
class Style:
    L: tuple = (370, 495)                 # eye centres
    R: tuple = (654, 495)
    asym: bool = False                    # Sú: left eye a bit smaller, eyes tilted
    eye: float = 1.0                      # eye size
    brow_w: int = 26
    brow_col: tuple = INK
    brow_arch: float = 0.0                # curve of the brow (women: thin arched brows)
    brow_len: float = 1.0
    lash: bool = False
    iris: tuple = None                    # brown iris ring + highlight (kids, women)
    lip: tuple = INK                      # colour of the mouth lines
    blush: float = 1.0
    wrinkles: bool = False
    stubble: bool = False
    mustache: tuple = None
    nose: tuple = (200, 130, 100, 255)


STYLES = {
    "su": Style(L=(375, 500), R=(650, 480), asym=True, brow_w=34),
    "kid_boy": Style(eye=1.12, brow_w=22, iris=(78, 50, 36, 255), blush=1.2),
    "kid_girl": Style(eye=1.14, brow_w=16, brow_arch=14, lash=True, iris=(78, 50, 36, 255), lip=(190, 60, 80, 255),
                      blush=1.5),
    "boy": Style(eye=1.0, brow_w=30),
    "girl": Style(eye=1.06, brow_w=16, brow_arch=16, lash=True, iris=(70, 45, 34, 255), lip=(185, 55, 75, 255),
                  blush=1.3),
    "man": Style(eye=0.9, brow_w=36, brow_len=1.05, blush=0.4),
    "man_stubble": Style(eye=0.9, brow_w=36, brow_len=1.05, blush=0.3, stubble=True),
    "man_mustache": Style(eye=0.9, brow_w=36, brow_len=1.05, blush=0.3, mustache=(35, 28, 26, 255)),
    "woman": Style(eye=0.98, brow_w=15, brow_arch=18, lash=True, iris=(60, 40, 30, 255), lip=(200, 50, 70, 255),
                   blush=1.0),
    "old_man": Style(eye=0.82, brow_w=34, brow_col=(150, 150, 150, 255), brow_len=1.1, wrinkles=True, blush=0.3,
                     mustache=(200, 200, 200, 255)),
    "old_woman": Style(eye=0.86, brow_w=15, brow_arch=14, brow_col=(140, 140, 140, 255), lash=True,
                       lip=(170, 70, 85, 255), wrinkles=True, blush=0.7),
}


def k(*v):
    return [c * S for c in v]


class Face:
    def __init__(self, st):
        self.st = st
        self.im = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    # ---------------------------------------------------------------- pieces
    def soft(self, draw, blur):
        lay = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        draw(ImageDraw.Draw(lay))
        self.im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(blur * S)))

    def blush(self, strength=120, big=False):
        a = int(min(255, strength * self.st.blush))
        if a <= 0:
            return
        e = 30 if big else 0
        self.soft(lambda d: [d.ellipse(k(225 - e, 600 - e // 2, 395 + e, 690 + e // 2), fill=(240, 120, 125, a)),
                             d.ellipse(k(630 - e, 600 - e // 2, 800 + e, 690 + e // 2), fill=(240, 120, 125, a))], 18)

    def age(self):
        st = self.st
        if st.wrinkles:
            c = (165, 105, 80, 255)
            for y, w in ((240, 200), (285, 150)):
                self.d.arc(k(512 - w, y, 512 + w, y + 60), 200, 340, fill=c, width=8 * S)
            for (x, y), s in ((st.L, -1), (st.R, 1)):                      # crow's feet
                ox = x + s * 150 * st.eye
                for dy in (-25, 0, 25):
                    self.line([(ox, y + dy * 0.6), (ox + s * 40, y + dy * 1.6)], 7, c)
                self.d.arc(k(x - 80, y + 95 * st.eye, x + 80, y + 150 * st.eye), 20, 160, fill=c, width=7 * S)   # bags
            self.d.arc(k(330, 600, 470, 780), 110, 190, fill=c, width=8 * S)        # smile lines
            self.d.arc(k(554, 600, 694, 780), 350, 70, fill=c, width=8 * S)
        if st.stubble:
            rnd = np.random.RandomState(3)
            def dots(d):
                for _ in range(1400):
                    x, y = rnd.uniform(300, 724), rnd.uniform(660, 930)
                    if ((x - 512) / 240) ** 2 + ((y - 760) / 190) ** 2 > 1:
                        continue
                    d.ellipse(k(x - 5, y - 5, x + 5, y + 5), fill=(90, 80, 85, 120))
            self.soft(dots, 1.5)

    def stache(self):
        c = self.st.mustache
        if not c:
            return
        pts = [(512, 652), (560, 640), (620, 652), (672, 690), (640, 700), (590, 688), (512, 690),
               (434, 688), (384, 700), (352, 690), (404, 652), (464, 640)]
        self.d.polygon(k(*sum(pts, ())), fill=c, outline=INK, width=8 * S)

    def nose(self):
        self.d.arc(k(490, 600, 545, 640), 20, 160, fill=self.st.nose, width=9 * S)

    def line(self, pts, w=LW, fill=INK):
        self.d.line(k(*sum(pts, ())), fill=fill, width=int(w * S), joint="curve")
        r = w / 2
        for x, y in (pts[0], pts[-1]):
            self.d.ellipse(k(x - r, y - r, x + r, y + r), fill=fill)

    def brow(self, c, dy_in, dy_out, lift=0, w=None):
        """A brow over eye centre c. dy_in/dy_out: height of the inner/outer end (negative = up)."""
        st = self.st
        x, y = c
        inner = 1 if x < 512 else -1
        w = st.brow_w if w is None else max(st.brow_w, w * st.brow_w / 34)
        y0 = y - 140 * max(st.eye, 0.92) - lift
        n = st.brow_len
        a, b = (x - inner * 110 * n, y0 + dy_out), (x + inner * 100 * n, y0 + dy_in)
        arch = st.brow_arch
        pts = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - arch * math.sin(math.pi * (t * 0.8 + 0.1)))
               for t in np.linspace(0, 1, 20)]
        self.line(pts, w, st.brow_col)

    def eye(self, c, rx=112, ry=112, look=(0, 0), pupil=34, top=None, bot=None):
        """White eye, pupil, optional lids. top/bot = (y at the inner side, y at the outer side) relative
        to the centre: the eye is cut above `top` / below `bot` and the lid line is drawn."""
        st = self.st
        x, y = c
        inner = 1 if x < 512 else -1
        s = st.eye * ((1.035 if inner > 0 else 0.965) if not st.asym else 1.0)
        rx, ry, pupil = rx * s, ry * s, pupil * s
        look = (look[0] * s, look[1] * s)
        top = top and (top[0] * s, top[1] * s)
        bot = bot and (bot[0] * s, bot[1] * s)
        lay = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        e = ImageDraw.Draw(lay)
        e.ellipse(k(x - rx, y - ry, x + rx, y + ry), fill=WHITE, outline=INK, width=LW * S)
        px, py = x + look[0], y + look[1]
        if pupil:
            if st.iris and pupil > 20:
                ir = pupil * 1.55
                e.ellipse(k(px - ir, py - ir * 1.08, px + ir, py + ir * 1.08), fill=st.iris)
                e.ellipse(k(px - pupil * 0.8, py - pupil * 0.88, px + pupil * 0.8, py + pupil * 0.88), fill=INK)
                hx, hy, hr = px - ir * 0.38, py - ir * 0.42, ir * 0.3
                e.ellipse(k(hx - hr, hy - hr, hx + hr, hy + hr), fill=(255, 255, 255, 255))
            else:
                e.ellipse(k(px - pupil, py - pupil * 1.1, px + pupil, py + pupil * 1.1), fill=INK)
        cut = Image.new("L", (W, W), 255)
        cd = ImageDraw.Draw(cut)
        xi, xo = x + inner * (rx + 40), x - inner * (rx + 40)
        if top:
            cd.polygon(k(xi, y - ry - 60, xo, y - ry - 60, xo, y + top[1], xi, y + top[0]), fill=0)
        if bot:
            cd.polygon(k(xi, y + ry + 60, xo, y + ry + 60, xo, y + bot[1], xi, y + bot[0]), fill=0)
        lay.putalpha(Image.fromarray(np.minimum(np.array(lay.getchannel("A")), np.array(cut))))
        self.im.alpha_composite(lay)
        half = lambda dy: rx * math.sqrt(max(0.0, 1 - (dy / ry) ** 2)) + 4
        for lid in (top, bot):
            if lid:                       # the lid line ends on the eye's outline
                self.line([(x - inner * half(lid[1]), y + lid[1]), (x + inner * half(lid[0]), y + lid[0])])
        if st.lash:                       # three lashes at the outer top corner, on the lid if there is one
            for i, ang in enumerate((150, 165, 180)):
                a = math.radians(ang)
                ex, ey = x + inner * rx * math.cos(a), y - ry * math.sin(a) * 0.9 - (8 if i == 2 else 0)
                if top:
                    ey = max(ey, y + top[1] + (top[0] - top[1]) * (1 - abs(math.cos(a))) - 4)
                d = (-inner * (0.8 - 0.25 * i), -(0.6 - 0.3 * i))
                self.line([(ex, ey), (ex + d[0] * 40, ey + d[1] * 40)], 12)

    def arc_eye(self, c, up=True, w=24, size=95):
        x, y = c
        size *= self.st.eye
        inner = 1 if x < 512 else -1
        if up:                                # ^ : happy squeeze
            self.d.arc(k(x - size, y - size * 0.7, x + size, y + size * 0.7), 200, 340, fill=INK, width=w * S)
            end = (x - inner * size * 0.94, y - size * 0.24)
        else:                                 # u : shut, asleep
            self.d.arc(k(x - size, y - size * 0.9, x + size, y + size * 0.3), 20, 160, fill=INK, width=w * S)
            end = (x - inner * size * 0.94, y - size * 0.15)
        if self.st.lash:
            self.line([end, (end[0] - inner * 32, end[1] + (-28 if up else 16))], 12)

    def squeeze_eye(self, c):                 # > <
        x, y = c
        s = 1 if x < 512 else -1
        e = self.st.eye
        self.line([(x - s * 80 * e, y - 60 * e), (x + s * 70 * e, y), (x - s * 80 * e, y + 60 * e)], 24)

    def heart_eye(self, c, size=120):
        x, y = c
        size *= self.st.eye
        pts = []
        for i in range(80):
            t = i / 80 * 2 * math.pi
            hx = 16 * math.sin(t) ** 3
            hy = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
            pts.append((x + hx * size / 17, y - hy * size / 17))
        self.d.polygon(k(*sum(pts, ())), fill=(230, 50, 70, 255), outline=INK, width=16 * S)
        self.d.ellipse(k(x - 70, y - 70, x - 38, y - 38), fill=(255, 190, 200, 255))

    def spiral_eye(self, c, size=105):
        x, y = c
        size *= self.st.eye
        pts = [(x + size * (i / 199) * math.cos(i / 199 * 6 * math.pi), y + size * (i / 199) * math.sin(i / 199 * 6 * math.pi))
               for i in range(200)]
        self.line(pts, 18)

    def dot_eye(self, c, r=26):
        x, y = c
        self.d.ellipse(k(x - r, y - r * 1.15, x + r, y + r * 1.15), fill=INK)

    # mouths
    def smile(self, x0=380, x1=660, y=700, depth=90, w=LW):
        pts = [(x0 + (x1 - x0) * t, y + depth * math.sin(math.pi * t)) for t in np.linspace(0, 1, 30)]
        self.line(pts, w, self.st.lip)

    def frown(self, x0=420, x1=620, y=770, depth=50):
        self.smile(x0, x1, y, -depth)

    def smirk(self):
        self.line([(420, 735), (520, 745), (600, 725), (650, 690)], LW, self.st.lip)
        self.d.arc(k(640, 660, 690, 710), 220, 60, fill=self.st.lip, width=12 * S)

    def wavy(self, x0=410, x1=630, y=760, amp=18, waves=3, w=LW):
        self.line([(x0 + (x1 - x0) * t, y + amp * math.sin(t * waves * 2 * math.pi)) for t in np.linspace(0, 1, 60)],
                  w, self.st.lip)

    def flat(self, x0=440, x1=590, y=760, tilt=10):
        self.line([(x0, y + tilt), (x1, y - tilt)], LW, self.st.lip)

    def open_mouth(self, pts, teeth_top=True, teeth_bot=False, tongue=True):
        self.d.polygon(k(*sum(pts, ())), fill=MOUTH)
        ys = [p[1] for p in pts]
        xs = [p[0] for p in pts]
        top, bot, x0, x1 = min(ys), max(ys), min(xs), max(xs)
        mask = Image.new("L", (W, W), 0)
        ImageDraw.Draw(mask).polygon(k(*sum(pts, ())), fill=255)
        lay = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        h = bot - top
        if teeth_top:
            ld.rectangle(k(x0, top, x1, top + max(26, h * 0.22)), fill=(250, 250, 250, 255))
        if teeth_bot:
            ld.rectangle(k(x0, bot - max(22, h * 0.18), x1, bot), fill=(250, 250, 250, 255))
        if tongue:
            cx = (x0 + x1) / 2
            ld.ellipse(k(cx - (x1 - x0) * 0.28, bot - h * 0.42, cx + (x1 - x0) * 0.28, bot + h * 0.25), fill=TONGUE)
        lay.putalpha(Image.fromarray(np.minimum(np.array(lay.getchannel("A")), np.array(mask))))
        self.im.alpha_composite(lay)
        self.line(pts + [pts[0]], LW, self.st.lip if self.st.lip != INK else INK)

    def o_mouth(self, cx=515, cy=760, rx=50, ry=60):
        self.d.ellipse(k(cx - rx, cy - ry, cx + rx, cy + ry), fill=MOUTH, outline=self.st.lip, width=LW * S)
        if rx > 30:
            self.d.ellipse(k(cx - rx * 0.5, cy + ry * 0.1, cx + rx * 0.5, cy + ry * 0.75), fill=TONGUE)

    def gritted(self, x0=380, x1=650, y0=715, y1=800):
        self.d.rounded_rectangle(k(x0, y0, x1, y1), radius=30 * S, fill=(250, 250, 250, 255), outline=self.st.lip,
                                 width=LW * S)
        self.d.line(k(x0 + 10, (y0 + y1) / 2, x1 - 10, (y0 + y1) / 2), fill=INK, width=9 * S)
        for x in np.linspace(x0, x1, 7)[1:-1]:
            self.d.line(k(x, y0 + 6, x, y1 - 6), fill=INK, width=9 * S)

    # extras
    def sweat(self, x=790, y=330, s=1.0):
        pts = [(x, y - 30 * s)] + [(x + 36 * s * math.sin(t), y + 40 * s + 36 * s * math.cos(t)) for t in np.linspace(-2.2, 2.2, 30)]
        self.d.polygon(k(*sum(pts, ())), fill=BLUE, outline=INK, width=12 * S)
        self.d.ellipse(k(x - 18 * s, y + 30 * s, x - 4 * s, y + 50 * s), fill=(235, 248, 255, 255))

    def stream(self, c, length=330):
        x, y = c
        self.d.rounded_rectangle(k(x - 26, y + 60, x + 26, y + 60 + length), radius=26 * S, fill=BLUE, outline=INK, width=12 * S)

    def tear(self, x, y, s=0.8):
        self.sweat(x, y, s)

    def vein(self, x=800, y=290, s=55):
        red = (220, 40, 40, 255)
        for ax, ay in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            self.d.arc(k(x + ax * s - s, y + ay * s - s, x + ax * s + s, y + ay * s + s),
                       {(-1, -1): 0, (1, -1): 90, (-1, 1): 270, (1, 1): 180}[(ax, ay)] - 5,
                       {(-1, -1): 90, (1, -1): 180, (-1, 1): 360, (1, 1): 270}[(ax, ay)] + 5, fill=red, width=16 * S)

    def done(self):
        return self.im.resize((1024, 1024), Image.LANCZOS)


# ------------------------------------------------------------------ the expressions
def make(name, st):
    f = Face(st)
    L, R = st.L, st.R
    f.age()
    if name in ("blushing", "love", "joy", "happy"):
        f.blush(150 if name != "happy" else 90, big=name == "blushing")
    else:
        f.blush(60)

    if name == "neutral":
        if st.asym:
            f.brow(L, 0, 0); f.brow(R, 5, -10, lift=10)
            f.eye(L, 108, 100, look=(-20, 5)); f.eye(R, 116, 116, look=(-25, 5))
            f.nose(); f.smirk()
        else:
            f.brow(L, -5, 5); f.brow(R, -5, 5)
            f.eye(L, 108, 108, look=(0, 5)); f.eye(R, 116, 116, look=(0, 5))
            f.nose(); f.smile(450, 580, 735, 28)
    elif name == "blank":
        f.dot_eye((L[0], L[1] + 10)); f.dot_eye((R[0], R[1] + 10))
        f.nose(); f.flat(470, 570, 760, 0)
    elif name == "happy":
        f.brow(L, -10, 10, lift=10); f.brow(R, -10, 10, lift=10)
        f.eye(L, 108, 108, look=(-15, 0)); f.eye(R, 116, 116, look=(-20, 0))
        f.nose(); f.smile(380, 660, 705, 85)
    elif name == "joy":
        f.brow(L, -20, 10, lift=30); f.brow(R, -20, 10, lift=30)
        f.arc_eye(L); f.arc_eye(R)
        f.nose(); f.open_mouth([(320, 690), (710, 680), (680, 770), (600, 850), (430, 850), (350, 770)])
    elif name == "grin":
        if st.asym:
            f.brow(L, 0, 0, lift=-20, w=36); f.brow(R, -30, 15, lift=25)
            f.eye(L, 112, 70, look=(-40, 5), top=(-15, -45)); f.eye(R, 118, 118, look=(-20, 0))
        else:
            f.brow(L, -15, 10, lift=15); f.brow(R, -15, 10, lift=15)
            f.eye(L, 108, 108, look=(0, 0)); f.eye(R, 116, 116, look=(0, 0))
        f.nose(); f.open_mouth([(300, 690), (720, 660), (700, 745), (650, 820), (560, 860), (470, 860), (380, 815), (325, 755)])
    elif name == "talk":
        f.brow(L, -5, 5, lift=10); f.brow(R, -15, 10, lift=15)
        f.eye(L, 108, 104, look=(-15, 0)); f.eye(R, 116, 116, look=(-20, 0))
        f.nose(); f.open_mouth([(440, 725), (600, 718), (590, 790), (515, 815), (450, 790)], teeth_top=True)
    elif name == "shock":
        f.brow(L, -20, -10, lift=60); f.brow(R, -20, -10, lift=60)
        f.eye(L, 124, 130, pupil=18); f.eye(R, 130, 136, pupil=18)
        f.nose(); f.o_mouth(515, 775, 48, 62)
    elif name == "scream":
        f.brow(L, -45, 0, lift=60); f.brow(R, -45, 0, lift=60)
        f.eye(L, 126, 134, pupil=15); f.eye(R, 132, 140, pupil=15)
        f.nose(); f.open_mouth([(400, 690), (630, 690), (660, 790), (600, 900), (430, 900), (370, 790)], teeth_bot=True)
        f.sweat(820, 300, 1.2)
    elif name == "terror":
        f.brow(L, -50, 10, lift=50); f.brow(R, -50, 10, lift=50)
        f.eye(L, 124, 130, pupil=14, look=(10, 10)); f.eye(R, 130, 136, pupil=14, look=(10, 10))
        f.nose(); f.wavy(400, 630, 775, 22, 4); f.sweat(820, 300, 1.2); f.sweat(200, 360, 0.8)
    elif name == "worried":
        f.brow(L, -45, 10, lift=25); f.brow(R, -45, 10, lift=25)
        f.eye(L, 108, 108, look=(0, 15)); f.eye(R, 116, 116, look=(0, 15))
        f.nose(); f.wavy(420, 610, 770, 15, 2.5); f.sweat(810, 320)
    elif name == "sad":
        f.brow(L, -40, 15, lift=10); f.brow(R, -40, 15, lift=10)
        f.eye(L, 108, 100, look=(5, 35), top=(-35, -10)); f.eye(R, 116, 110, look=(5, 35), top=(-40, -10))
        f.nose(); f.frown(430, 610, 790, 45)
    elif name == "teary":
        f.brow(L, -45, 15, lift=10); f.brow(R, -45, 15, lift=10)
        f.eye(L, 108, 104, look=(0, 25), top=(-30, -5)); f.eye(R, 116, 112, look=(0, 25), top=(-35, -5))
        f.nose(); f.wavy(430, 600, 780, 14, 2)
        f.tear(L[0] + 30, L[1] + 70); f.tear(R[0] - 30, R[1] + 80)
    elif name == "cry":
        f.brow(L, -45, 15, lift=10); f.brow(R, -45, 15, lift=10)
        f.eye(L, 108, 100, look=(0, 30), top=(-30, -5)); f.eye(R, 116, 110, look=(0, 30), top=(-35, -5))
        f.nose(); f.frown(440, 600, 800, 40)
        f.stream((L[0] + 10, L[1])); f.stream((R[0] - 10, R[1]))
    elif name == "sob":
        f.brow(L, -45, 15, lift=0); f.brow(R, -45, 15, lift=0)
        f.squeeze_eye(L); f.squeeze_eye(R)
        f.nose(); f.open_mouth([(400, 720), (640, 715), (620, 810), (520, 850), (420, 810)], teeth_top=False)
        f.stream((L[0], L[1] - 20), 360); f.stream((R[0], R[1] - 20), 360)
    elif name == "angry":
        f.brow(L, 40, -10, w=38); f.brow(R, 40, -10, w=38)
        f.eye(L, 108, 100, look=(20, 10), top=(-5, -45)); f.eye(R, 116, 108, look=(-20, 10), top=(-5, -45))
        f.nose(); f.frown(420, 620, 790, 40)
    elif name == "furious":
        f.brow(L, 55, -15, w=40); f.brow(R, 55, -15, w=40)
        f.eye(L, 108, 100, pupil=22, top=(10, -40)); f.eye(R, 116, 108, pupil=22, top=(10, -40))
        f.nose(); f.gritted(); f.vein()
    elif name == "evil":
        f.brow(L, 45, -20, w=38); f.brow(R, 45, -20, w=38)
        f.eye(L, 110, 90, look=(20, 10), top=(-5, -30), bot=(45, 50)); f.eye(R, 116, 96, look=(-25, 10), top=(-5, -30), bot=(45, 55))
        f.nose(); f.open_mouth([(330, 690), (700, 690), (650, 780), (515, 820), (380, 780)], teeth_top=True, tongue=False)
    elif name == "smug":
        f.brow(L, 15, -5, lift=-15, w=36); f.brow(R, -25, 15, lift=30)
        f.eye(L, 110, 80, look=(-30, 10), top=(-10, -30), bot=(45, 50)); f.eye(R, 116, 100, look=(-30, 10), top=(-20, -40))
        f.nose(); f.smirk()
    elif name == "sus":
        f.brow(L, 0, 0, lift=-25); f.brow(R, 0, 0, lift=-25)
        f.eye(L, 110, 90, look=(-50, 15), top=(-25, -25), bot=(45, 45)); f.eye(R, 116, 96, look=(-50, 15), top=(-25, -25), bot=(45, 45))
        f.nose(); f.flat(450, 580, 770, -8)
    elif name == "love":
        f.heart_eye(L, 115); f.heart_eye(R, 125 if st.asym else 115)
        f.nose(); f.open_mouth([(350, 700), (680, 690), (640, 790), (515, 830), (390, 790)])
    elif name == "blushing":
        f.brow(L, -30, 10, lift=15); f.brow(R, -30, 10, lift=15)
        f.eye(L, 104, 100, look=(-45, 20)); f.eye(R, 112, 108, look=(-45, 20))
        f.nose(); f.wavy(440, 590, 760, 12, 2)
    elif name == "dizzy":
        f.spiral_eye(L, 100); f.spiral_eye(R, 108 if st.asym else 100)
        f.nose(); f.wavy(400, 630, 760, 20, 3)
        f.d.ellipse(k(540, 765, 600, 830), fill=TONGUE, outline=INK, width=12 * S)
    elif name == "pain":
        f.brow(L, -40, 20); f.brow(R, -40, 20)
        f.squeeze_eye(L); f.squeeze_eye(R)
        f.nose(); f.gritted(400, 630, 720, 795); f.sweat(810, 320)
    elif name == "sleep":
        f.arc_eye((L[0], L[1] + 20), up=False); f.arc_eye((R[0], R[1] + 20), up=False)
        f.nose(); f.o_mouth(520, 770, 22, 26)
    else:
        raise KeyError(name)
    f.stache()
    return f.done()


NAMES = ["neutral", "blank", "happy", "joy", "grin", "talk", "shock", "scream", "terror", "worried", "sad", "teary",
         "cry", "sob", "angry", "furious", "evil", "smug", "sus", "love", "blushing", "dizzy", "pain", "sleep"]
SKIN = {"su": (236, 196, 160), "old_man": (226, 186, 150), "old_woman": (232, 194, 160)}


def out_dir(style):
    if style == "su":
        return os.path.join(ROOT, "assets", "avatars_classic", "su", "faces")
    return os.path.join(ROOT, "assets", "generated", "faces_styles", style)


def build(style):
    st = STYLES[style]
    out = out_dir(style)
    os.makedirs(out, exist_ok=True)
    tw = 256
    sheet = Image.new("RGB", (tw * 6, tw * 4), SKIN.get(style, (240, 202, 168)))
    d = ImageDraw.Draw(sheet)
    for i, n in enumerate(NAMES):
        im = make(n, st)
        im.quantize(colors=96, method=Image.Quantize.FASTOCTREE).save(os.path.join(out, n + ".png"),
                                                                                      optimize=True)
        t = im.resize((tw, tw), Image.LANCZOS)
        x, y = i % 6 * tw, i // 6 * tw
        sheet.paste(t, (x, y), t)
        d.text((x + 8, y + 6), n, fill=(60, 40, 30))
    os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
    sheet.save(os.path.join(ROOT, "out", "faces_%s.jpg" % style), quality=90)
    print("%-13s %d faces -> %s" % (style, len(NAMES), os.path.relpath(out, ROOT)))


def main():
    for style in sys.argv[1:] or list(STYLES):
        build(style)


if __name__ == "__main__":
    main()
