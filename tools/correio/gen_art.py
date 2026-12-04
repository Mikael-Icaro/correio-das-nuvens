"""Arte original de Correio das Nuvens: cartoon de traço grosso e sombra chapada, 64 px por unidade."""
import os, sys, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "correio-das-nuvens")
OUT = os.path.join(ROOT, "Assets", "Resources", "Art")
FONT = os.path.join(ROOT, "Assets", "Resources", "Fonts", "texto.otf")
S = 4
INK = "#2b2350"
TAU = math.tau


def col(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def mix(a, b, t):
    a, b = col(a), col(b)
    return "#%02x%02x%02x" % tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Art:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))

    def _m(self):
        m = Image.new("L", self.im.size, 0)
        return m, ImageDraw.Draw(m)

    def ellipse(self, cx, cy, rx, ry):
        m, d = self._m()
        d.ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S], fill=255)
        return m

    def rect(self, x, y, w, h, r=0):
        m, d = self._m()
        d.rounded_rectangle([x * S, y * S, (x + w) * S, (y + h) * S], radius=r * S, fill=255)
        return m

    def poly(self, pts):
        m, d = self._m()
        d.polygon([(x * S, y * S) for x, y in pts], fill=255)
        return m

    def line(self, pts, width):
        m, d = self._m()
        q = [(x * S, y * S) for x, y in pts]
        d.line(q, fill=255, width=int(width * S), joint="curve")
        r = width * S / 2
        for x, y in (q[0], q[-1]):
            d.ellipse([x - r, y - r, x + r, y + r], fill=255)
        return m

    @staticmethod
    def union(*ms):
        from PIL import ImageChops
        out = ms[0]
        for m in ms[1:]:
            out = ImageChops.lighter(out, m)
        return out

    def fill(self, mask, color, alpha=255, clip=None):
        from PIL import ImageChops
        if clip is not None:
            mask = ImageChops.multiply(mask, clip)
        if alpha < 255:
            mask = mask.point(lambda v: v * alpha // 255)
        layer = Image.new("RGBA", self.im.size, col(color))
        layer.putalpha(mask)
        self.im.alpha_composite(layer)

    def part(self, mask, color, ink=2.2, shade=5, light=True, line=INK):
        """peça cartoon: contorno grosso, cor chapada, uma faixa de sombra e um brilho"""
        from PIL import ImageChops
        if ink:
            k = int(ink * S) * 2 + 1
            big = mask.filter(ImageFilter.GaussianBlur(ink * S * .55)).point(lambda v: 255 if v > 14 else 0)
            self.fill(big, line)
        self.fill(mask, color)
        if shade:
            moved = ImageChops.offset(mask, int(-shade * .7 * S), int(-shade * S))
            self.fill(ImageChops.subtract(mask, moved), mix(color, "#3a2a7a", .28))
        if light:
            moved = ImageChops.offset(mask, int(3 * S), int(3.4 * S))
            self.fill(ImageChops.subtract(mask, moved), mix(color, "#ffffff", .38))

    def glow(self, cx, cy, r, color, alpha=150):
        m = self.ellipse(cx, cy, r * .6, r * .6).filter(ImageFilter.GaussianBlur(r * .32 * S))
        layer = Image.new("RGBA", self.im.size, col(color))
        layer.putalpha(m.point(lambda v: v * alpha // 255))
        layer.alpha_composite(self.im)
        self.im = layer

    def image(self):
        return self.im.convert("RGBa").resize((self.w, self.h), Image.LANCZOS).convert("RGBA")

    def save(self, name):
        self.image().save(os.path.join(OUT, name + ".png"))


SKIN, CAP, JACKET, SCARF, PANTS, BOOT, BAG = "#ffd0a8", "#8a4f34", "#2f7fd0", "#ff7a3d", "#4a4278", "#6b3b2e", "#d99b4e"


# ================= NICO =================
def nico(pose, f):
    a = Art(96, 104)
    cx, base = 48, 101
    bob, legs, scarf, arms, lean = 0, ((0, 0), (0, 0)), 0.1, "down", 0
    if pose == "idle":
        bob = [0, 1, 2, 1][f]; scarf = [.05, .15, .25, .15][f]
    if pose in ("walk", "run"):
        ph = f / 8 * TAU
        amp, lift = (10, 6) if pose == "walk" else (15, 11)
        legs = tuple((math.sin(ph + o) * amp, -max(0, math.cos(ph + o)) * lift) for o in (0, math.pi))
        bob = -abs(math.sin(ph)) * 3
        scarf = (.5 if pose == "walk" else 1.0) + math.sin(ph * 2) * .15
        arms = "swing"; lean = 2 if pose == "walk" else 6
    if pose == "jump":
        legs, scarf, arms = ((-8, -12), (9, -6)), .55, "up"
    if pose == "fall":
        legs, scarf, arms = ((-7, -3), (8, -9)), -.7, "out"
    if pose == "wind":
        legs, scarf, arms, lean = ((-18, -12), (-8, -6)), 1.15 + f * .2, "fly", 9
    if pose == "hurt":
        legs, scarf, arms, lean = ((-10, -8), (12, -8)), -.3, "out", -6
    if pose == "cheer":
        bob = [0, -6][f]; legs = ((-5, -f * 6), (5, -f * 6)); arms = "up"; scarf = [.2, .6][f]
    if pose == "climb":
        return nico_back(f)

    hipy = base - 24 + bob
    chest = hipy - 14
    hx, hy = cx + lean, chest - 23

    # cachecol (cauda atrás)
    wave = math.sin(f * 1.6) * 4
    sx, sy = cx + lean - 6, chest - 8
    L = 30
    end = (sx - math.cos(scarf * .9 - .9) * L, sy + math.sin(.9 - scarf * .9) * L * .8 + wave)
    mid = ((sx + end[0]) / 2 - 3, (sy + end[1]) / 2 + 5 - wave)
    a.part(a.line([(sx, sy), mid, end], 9), SCARF, shade=4)

    # braço de trás
    def arm(front):
        s = (cx + lean + (3 if front else -6), chest - 3)
        sw = (legs[0][0] if front else legs[1][0])
        h = {"down": (s[0] + (7 if front else -5), s[1] + 18), "swing": (s[0] - sw * 1.1, s[1] + 14),
             "up": (s[0] + (18 if front else -16), s[1] - 16), "out": (s[0] + (21 if front else -20), s[1] + 1),
             "fly": (s[0] + (25 if front else 18), s[1] - (3 if front else 8))}[arms]
        a.part(a.line([s, h], 9), JACKET if front else mix(JACKET, "#2b2350", .25), shade=4)
        a.part(a.ellipse(h[0], h[1], 5.5, 5.5), "#f2ede0", shade=3)

    arm(False)
    # pernas
    for i, ((lx, ly), side) in enumerate(zip(legs, (-7, 7))):
        hip = (cx + side * .7, hipy)
        foot = (cx + side + lx, base - 7 + ly)
        a.part(a.line([hip, foot], 10), PANTS if i else mix(PANTS, "#2b2350", .25), shade=4)
        a.part(a.rect(foot[0] - 7, foot[1] - 3, 17, 10, 5), BOOT, shade=4)

    # tronco
    a.part(a.poly([(cx + lean - 12, chest - 9), (cx + lean + 12, chest - 9), (cx + 15, hipy + 2), (cx - 15, hipy + 2)]), JACKET, shade=7)
    a.fill(a.rect(cx - 14, hipy - 5, 28, 5, 2), "#27386b")
    a.part(a.ellipse(cx + 2, hipy - 3, 3.4, 3.4), "#ffd24a", ink=1.4, shade=2)
    # alça e bolsa de cartas
    a.part(a.line([(cx + lean + 9, chest - 10), (cx - 11, hipy - 6)], 4.5), "#8a5a32", ink=1.2, shade=0)
    a.part(a.rect(cx - 27, hipy - 15, 21, 19, 6), BAG, shade=6)
    a.part(a.rect(cx - 24, hipy - 20, 13, 9, 2), "#fff8e6", ink=1.6, shade=0)
    a.fill(a.line([(cx - 23, hipy - 18), (cx - 17.5, hipy - 14), (cx - 12, hipy - 18)], 1.4), "#c9544a")
    a.part(a.rect(cx - 28, hipy - 14, 23, 8, 4), mix(BAG, "#6b3b2e", .35), shade=3)

    # cabeça
    a.part(a.ellipse(hx + 2, hy, 22, 21), SKIN, shade=7)
    # capacete de couro
    cap = a.poly([(hx - 24, hy - 2), (hx - 20, hy - 17), (hx - 4, hy - 24), (hx + 15, hy - 20), (hx + 25, hy - 7),
                  (hx + 8, hy - 9), (hx - 8, hy - 7), (hx - 12, hy + 8), (hx - 22, hy + 10)])
    a.part(cap, CAP, shade=6)
    a.part(a.rect(hx - 17, hy - 1, 11, 17, 5), mix(CAP, "#2b2350", .15), shade=4)
    # cabelo
    a.part(a.poly([(hx + 4, hy - 10), (hx + 20, hy - 11), (hx + 15, hy - 3), (hx + 11, hy - 8), (hx + 8, hy - 4)]), "#5a2f26", ink=1.4, shade=0)
    # óculos de aviador na testa
    a.part(a.line([(hx - 21, hy - 11), (hx + 23, hy - 14)], 4.5), "#3b2f58", ink=1, shade=0, light=False)
    for gx in (hx + 1, hx + 17):
        a.part(a.ellipse(gx, hy - 16, 8, 7.5), "#ffd24a", shade=3)
        a.part(a.ellipse(gx, hy - 16, 5, 4.6), "#8fe6f2", ink=1.2, shade=3)
        a.fill(a.ellipse(gx - 1.5, hy - 18, 1.8, 1.8), "#ffffff")
    # rosto
    ey = hy + 2
    if pose == "hurt":
        for ex in (hx + 4, hx + 17):
            a.fill(a.line([(ex - 3, ey - 3), (ex + 3, ey), (ex - 3, ey + 3)], 2.2), INK)
    elif pose == "cheer" or (pose == "idle" and f == 3):
        for ex in (hx + 4, hx + 17):
            a.fill(a.line([(ex - 3.5, ey + 1), (ex, ey - 2), (ex + 3.5, ey + 1)], 2.2), INK)
    else:
        for ex in (hx + 4, hx + 17):
            a.fill(a.ellipse(ex, ey, 3.6, 5), INK)
            a.fill(a.ellipse(ex + 1, ey - 2, 1.5, 1.7), "#ffffff")
    a.fill(a.ellipse(hx - 3, hy + 10, 4.5, 3), "#ff9a8a", 190)
    a.fill(a.ellipse(hx + 21, hy + 9, 3, 2.6), "#ff9a8a", 190)
    if pose in ("jump", "cheer", "wind"):
        a.part(a.ellipse(hx + 11, hy + 12, 4.5, 4.5), "#8a2f46", ink=1.2, shade=0, light=False)
    elif pose in ("hurt", "fall"):
        a.part(a.ellipse(hx + 11, hy + 12, 2.6, 3.2), "#8a2f46", ink=1.2, shade=0, light=False)
    else:
        a.fill(a.line([(hx + 6, hy + 10), (hx + 11, hy + 13), (hx + 16, hy + 10)], 2), INK)
    # cachecol no pescoço
    a.part(a.rect(cx + lean - 13, chest - 12, 27, 10, 5), SCARF, shade=4)
    arm(True)
    return a


def nico_back(f):
    a = Art(96, 104)
    cx, base = 48, 101
    d = [7, 2, -7, -2][f]
    hipy, chest, hy = base - 30, base - 44, base - 66
    for side, off in ((-9, d), (9, -d)):
        foot = (cx + side, base - 10 - max(0, off))
        a.part(a.line([(cx + side * .6, hipy), foot], 10), PANTS, shade=4)
        a.part(a.rect(foot[0] - 7, foot[1] - 3, 14, 11, 5), BOOT)
        hand = (cx + side * 2.3, hy - 4 - off * 1.4)
        a.part(a.line([(cx + side, chest - 4), hand], 9), JACKET, shade=4)
        a.part(a.ellipse(hand[0], hand[1], 5.5, 5.5), "#f2ede0", shade=3)
    a.part(a.poly([(cx - 13, chest - 10), (cx + 13, chest - 10), (cx + 15, hipy + 2), (cx - 15, hipy + 2)]), JACKET, shade=7)
    a.part(a.ellipse(cx, hy, 22, 21), CAP, shade=8)
    a.fill(a.line([(cx, hy - 20), (cx, hy + 14)], 2), mix(CAP, "#2b2350", .4))
    a.part(a.line([(cx - 21, hy - 4), (cx + 21, hy - 4)], 4.5), "#3b2f58", ink=1, shade=0)
    a.part(a.rect(cx - 14, chest - 13, 28, 10, 5), SCARF)
    a.part(a.line([(cx + 4, chest - 6), (cx + 6 + d * .5, hipy - 2)], 9), SCARF)
    a.part(a.rect(cx - 15, chest, 24, 22, 7), BAG, shade=6)
    a.part(a.rect(cx - 16, chest, 26, 9, 4), mix(BAG, "#6b3b2e", .35))
    return a


# ================= INIMIGOS =================
def bird(f):
    a = Art(96, 80)
    wing = [-24, -10, 12, -6][f]
    BODY = "#8a5fd0"
    a.part(a.poly([(24, 44), (6, 34), (12, 46), (4, 56), (26, 52)]), mix(BODY, "#2b2350", .2))
    a.part(a.poly([(34, 40), (30 - 8, 40 + wing), (50, 34 + wing * .6), (56, 42)]), mix(BODY, "#2b2350", .3))
    a.part(a.ellipse(46, 46, 26, 21), BODY, shade=10)
    a.part(a.ellipse(52, 54, 15, 10), "#e6d6ff", ink=0, shade=4)
    a.part(a.ellipse(62, 34, 17, 16), BODY, shade=7)
    for x in (58, 71):
        a.part(a.ellipse(x, 32, 7, 8), "#ffffff", ink=1.4, shade=0)
        a.fill(a.ellipse(x + 2, 33, 3.4, 4), INK)
    a.fill(a.line([(51, 21), (63, 27)], 4), INK)
    a.fill(a.line([(79, 22), (69, 27)], 4), INK)
    a.part(a.poly([(66, 39), (90, 45), (66, 50)]), "#ffb12e", shade=4)
    for i, x in enumerate((52, 58, 64)):
        a.part(a.line([(x, 18), (x - 6 - i * 2, 8 + i * 2)], 4), "#ff5a7a", ink=1.4, shade=0)
    a.part(a.poly([(30, 44), (16, 44 + wing), (28, 40 + wing * 1.1), (52, 44 + wing * .35), (56, 50)]), mix(BODY, "#ffffff", .15), shade=5)
    for x in (42, 54):
        a.part(a.line([(x, 65), (x + 2, 73)], 3.5), "#ffb12e", ink=1.2, shade=0)
    return a


def robot(f, dead=False):
    a = Art(80, 80)
    METAL = "#7fb8b0"
    y = 0 if not dead else 22
    st = [4, 0, -4, 0][f % 4]
    if not dead:
        for x, o in ((26, st), (50, -st)):
            a.part(a.rect(x - 4, 58, 9, 14, 3), "#5a5a86")
            a.part(a.rect(x - 9 + o, 68, 20, 10, 5), "#43406e")
    a.part(a.rect(14, 24 + y, 52, 42 if not dead else 30, 16), METAL, shade=9)
    a.part(a.rect(21, 31 + y, 40, 22 if not dead else 14, 9), "#2f2f58", ink=1.6, shade=0)
    if dead:
        for x in (32, 50):
            a.fill(a.line([(x - 4, 55), (x + 4, 63)], 3), "#ff7a9a")
            a.fill(a.line([(x + 4, 55), (x - 4, 63)], 3), "#ff7a9a")
    else:
        for x in (35, 52):
            a.fill(a.ellipse(x, 42, 4.6, 5.6), "#7df5ff")
        a.fill(a.line([(28, 33), (40, 36)], 3), "#ff7a9a")
        a.fill(a.line([(59, 33), (47, 36)], 3), "#ff7a9a")
    a.part(a.line([(40, 24 + y), (40, 13 + y)], 4), "#5a5a86", shade=0)
    a.part(a.ellipse(40, 11 + y, 6, 6), "#ff7a3d" if f % 2 == 0 else "#ffd24a")
    a.part(a.ellipse(14, 46 + y * .8, 6, 9), "#ffb12e")
    a.part(a.line([(62, 50 + y * .6), (72, 56 + y * .6 + st)], 7), "#5a5a86")
    a.part(a.ellipse(73, 57 + y * .6 + st, 5, 5), "#ffb12e", shade=2)
    for x in (22, 58):
        a.fill(a.ellipse(x, 60 + y * .6, 2.4, 2.4), "#2f5a64")
    return a


# ================= ITENS =================
def letter(f):
    a = Art(64, 56)
    y = [0, -2, -4, -4, -2, 0][f]
    tilt = math.sin(f / 6 * TAU) * 2.5
    pts = [(10, 18 + y + tilt), (54, 18 + y - tilt), (54, 46 + y - tilt), (10, 46 + y + tilt)]
    a.part(a.poly(pts), "#fff6e0", shade=5)
    a.fill(a.line([(11, 20 + y + tilt), (32, 34 + y), (53, 20 + y - tilt)], 2.4), "#c9a27a")
    a.part(a.ellipse(32, 34 + y, 7, 7), "#e84a5f", ink=1.4, shade=3)
    a.fill(a.ellipse(30, 32 + y, 2, 2), "#ffd0d6")
    a.glow(32, 32 + y, 30, "#fff2a0", 190)
    return a


def coin(f):
    a = Art(40, 40)
    w = [13, 9, 3, 9][f]
    a.part(a.ellipse(20, 20, w, 13), "#ffc62e", shade=4)
    if w > 5:
        a.part(a.ellipse(20, 20, w * .55, 7.5), "#ffe27a", ink=1, shade=0, light=False)
    return a


def umbrella_shape(a, cx, cy, r, open_=True):
    a.part(a.line([(cx, cy), (cx, cy + r * 1.1), (cx - r * .15, cy + r * 1.28), (cx - r * .32, cy + r * 1.12)], r * .12), "#8a5a32", ink=1.4, shade=0)
    from PIL import ImageChops
    dome = ImageChops.multiply(a.ellipse(cx, cy, r, r * .85), a.rect(cx - r - 2, cy - r - 2, 2 * r + 4, r + 2))
    a.part(dome, "#ff5a7a", shade=5)
    for k in (-.66, 0, .66):
        a.part(a.ellipse(cx + k * r, cy, r * .33, r * .12), "#ff5a7a", ink=1.4, shade=0)
    for k in (-.45, .45):
        a.fill(a.poly([(cx, cy - r * .83), (cx + k * r - r * .17, cy - 1), (cx + k * r + r * .17, cy - 1)]), "#ffd0d8", clip=dome)
    a.part(a.line([(cx, cy - r * .85), (cx, cy - r * 1.03)], 3), "#8a5a32", ink=1, shade=0)


def umbrella(f):
    a = Art(56, 60)
    umbrella_shape(a, 28, 28 + [0, -2, -3, -2][f], 21)
    a.glow(28, 28, 28, "#ffffff", 150)
    return a


def shieldfx(f):
    a = Art(112, 96)
    umbrella_shape(a, 56, 46 + f * 1.5, 46)
    return a


def clock(f):
    a = Art(56, 56)
    y = [0, -2, -3, -2][f]
    for x in (17, 39):
        a.part(a.ellipse(x, 13 + y, 7, 7), "#ffb12e")
    a.part(a.ellipse(28, 30 + y, 19, 19), "#46c6b0", shade=6)
    a.part(a.ellipse(28, 30 + y, 13.5, 13.5), "#fffaf0", ink=1.4, shade=3)
    ang = f / 4 * TAU
    a.fill(a.line([(28, 30 + y), (28 + math.sin(ang) * 10, 30 + y - math.cos(ang) * 10)], 2.6), INK)
    a.fill(a.line([(28, 30 + y), (34, 32 + y)], 3), "#e84a5f")
    a.glow(28, 30 + y, 27, "#a0fff0", 160)
    return a


def heart_shape(a, cx, cy, r, color):
    m = a.union(a.ellipse(cx - r * .48, cy - r * .2, r * .56, r * .56), a.ellipse(cx + r * .48, cy - r * .2, r * .56, r * .56),
                a.poly([(cx - r * 1.01, cy - r * .02), (cx + r * 1.01, cy - r * .02), (cx, cy + r)]))
    a.part(m, color, shade=5)


def heal(f):
    a = Art(56, 56)
    heart_shape(a, 28, 28 + [0, -2, -3, -2][f], 19, "#ff4f6e")
    a.glow(28, 28, 27, "#ffb0c0", 160)
    return a


# ================= OBJETOS =================
def checkpoint(on, f):
    """cata-vento de aviso: apagado e cinza, aceso e girando"""
    a = Art(64, 128)
    a.part(a.line([(32, 124), (32, 40)], 6), "#8a6a9a" if not on else "#e8e0ff")
    a.part(a.rect(22, 114, 20, 14, 5), "#6a5a86")
    cols = ["#ff7a3d", "#ffd24a", "#46c6b0", "#ff5a7a"] if on else ["#9a94b4", "#b4aec8", "#8a84a6", "#a8a2c0"]
    rot = f * TAU / 16 if on else .4
    for i, c in enumerate(cols):
        an = rot + i * TAU / 4
        a.part(a.poly([(32, 36), (32 + math.cos(an) * 27, 36 + math.sin(an) * 27),
                       (32 + math.cos(an + .95) * 19, 36 + math.sin(an + .95) * 19)]), c, shade=3)
    a.part(a.ellipse(32, 36, 6, 6), "#ffd24a" if on else "#6a6488", shade=2)
    if on:
        a.glow(32, 36, 32, "#fff2a0", 130)
    return a


def mailpost(stage):
    """posto do correio com farol de sinal"""
    a = Art(192, 224)
    a.part(a.rect(34, 100, 124, 120, 12), "#f7e6c4", shade=14)
    a.part(a.poly([(18, 106), (96, 46), (174, 106)]), "#d9534f", shade=12)
    for i in range(1, 6):
        a.fill(a.line([(18 + i * 15, 106 - i * 11.5), (174 - i * 15, 106 - i * 11.5)], 2), "#b03a48", 150) if i < 4 else None
    # lanterna
    a.part(a.rect(80, 22, 32, 28, 6), "#ffe27a" if stage else "#8a86a8", shade=6)
    a.part(a.poly([(72, 24), (96, 6), (120, 24)]), "#d9534f")
    a.fill(a.line([(96, 24), (96, 48)], 3), INK)
    # porta e janelas
    a.part(a.rect(76, 150, 42, 70, 20), "#2f7fd0", shade=8)
    a.part(a.ellipse(108, 188, 4, 4), "#ffd24a", shade=2)
    for x in (44, 128):
        a.part(a.rect(x, 128, 22, 28, 9), "#ffe27a" if stage else "#8fd0e6", shade=5)
        a.fill(a.line([(x + 11, 130), (x + 11, 154)], 2.4), INK)
        a.part(a.rect(x - 3, 156, 28, 6, 2), "#b5764a", shade=2)
    # placa com carta
    a.part(a.rect(70, 106, 52, 32, 7), "#fffaf0", shade=4)
    a.fill(a.line([(75, 111), (96, 125), (117, 111)], 3.4), "#e84a5f")
    a.fill(a.line([(75, 133), (88, 121)], 2.6), "#e84a5f")
    a.fill(a.line([(117, 133), (104, 121)], 2.6), "#e84a5f")
    # caixa de correio
    a.part(a.rect(10, 168, 30, 36, 13), "#e84a5f", shade=7)
    a.part(a.rect(22, 202, 7, 18, 2), "#6a5a86")
    a.fill(a.rect(16, 180, 18, 4, 2), INK)
    a.part(a.line([(40, 178), (40, 162)], 3), "#ffd24a", ink=1.4, shade=0) if stage else None
    if stage:
        a.glow(96, 36, 70, "#fff2a0", 200)
    return a


def sign():
    a = Art(64, 72)
    a.part(a.rect(28, 36, 9, 36, 3), "#9a6a46")
    a.part(a.rect(6, 6, 52, 38, 10), "#fff3d6", shade=7)
    a.part(a.ellipse(32, 20, 6, 6), "#2f7fd0", ink=1.4, shade=2)
    a.fill(a.rect(29.5, 28, 5, 9, 2.5), "#2f7fd0")
    a.fill(a.ellipse(32, 18, 1.8, 1.8), "#ffffff")
    return a


def spring(pressed):
    a = Art(64, 48)
    top = 14 if not pressed else 28
    a.part(a.rect(8, 40, 48, 9, 3), "#6a5a86")
    for x in (18, 46):
        a.part(a.line([(x, 40), (x, top + 8)], 7), "#c8c0e0", shade=3)
    a.part(a.rect(2, top - 4, 60, 15, 7), "#ff7a3d", shade=6)
    for x in (12, 28, 44):
        a.fill(a.poly([(x, top - 2), (x + 8, top - 2), (x + 4, top + 9), (x - 4, top + 9)]), "#fff3d6")
    return a


def mover():
    a = Art(192, 96)
    for x in (34, 158):
        a.fill(a.line([(x, 50), (x, 28)], 2.4), INK)
        a.part(a.ellipse(x, 20, 17, 19), "#ff5a7a" if x < 96 else "#46c6b0", shade=7)
    a.part(a.rect(4, 40, 184, 28, 10), "#c8884e", shade=9)
    for x in range(36, 170, 34):
        a.fill(a.line([(x, 43), (x, 65)], 2.4), "#8a5634")
    for x in (14, 178):
        a.part(a.ellipse(x, 54, 4, 4), "#ffd24a", ink=1.2, shade=0)
    a.part(a.poly([(70, 68), (122, 68), (110, 88), (82, 88)]), "#6a5a86")
    return a


def rope(f):
    a = Art(64, 64)
    a.part(a.rect(27, -8, 10, 80, 4), "#d9a860", ink=2.2, shade=4)
    for y in range(-4, 72, 11):
        a.fill(a.line([(28, y + 7), (36, y)], 2), "#9a6a36")
    a.part(a.ellipse(32, 32, 8.5, 6), "#b97f46", shade=3)
    return a


def ropetop():
    a = Art(64, 64)
    a.part(a.rect(27, 34, 10, 40, 4), "#d9a860", shade=4)
    a.part(a.line([(32, 36), (32, 10)], 7), "#6a5a86")
    a.part(a.line([(32, 12), (52, 12), (56, 24)], 7), "#6a5a86")
    a.part(a.ellipse(32, 36, 9, 9), "#ffb12e", shade=3)
    return a


def hazard(f):
    a = Art(64, 40)
    for x in (12, 32, 52):
        a.part(a.poly([(x - 10, 40), (x, 8 + (f if x == 32 else 0)), (x + 10, 40)]), "#b8b4d8", shade=4)
    return a


# ---------- terreno das ilhas ----------
def tile(mask, var):
    """mask: 1=bloco em cima, 2=direita, 4=embaixo, 8=esquerda"""
    from PIL import ImageChops
    rng = random.Random(mask * 13 + var * 101)
    up, right, down, left = mask & 1, mask & 2, mask & 4, mask & 8
    a = Art(64, 64)
    r = 16
    body = a.rect(-r - 2 if left else 0, -r - 2 if up else 0, 64 + (r + 2 if left else 0) + (r + 2 if right else 0),
                  64 + (r + 2 if up else 0) + (r + 2 if down else 0), r)
    a.fill(body, "#c9785a")
    for _ in range(4):
        x, y = rng.randrange(8, 50), rng.randrange(10, 48)
        a.fill(a.rect(x, y, rng.randrange(12, 24), rng.randrange(7, 12), 5), "#b5624e", clip=body)
        a.fill(a.rect(x + 2, y + 1, 8, 2.5, 1), "#e09674", clip=body)
    if not down:
        a.fill(a.rect(0, 50, 64, 14), "#9a4e5a", clip=body)
    if not left:
        a.fill(a.rect(0, 0, 7, 64), "#e09674", clip=body)
        a.fill(a.rect(0, 0, 2.6, 64), INK, clip=body)
    if not right:
        a.fill(a.rect(54, 0, 10, 64), "#a45652", clip=body)
        a.fill(a.rect(61.4, 0, 2.6, 64), INK, clip=body)
    if not down:
        a.fill(a.rect(0, 61, 64, 3), INK, clip=body)
    # cantos
    edge = ImageChops.subtract(body, body.filter(ImageFilter.GaussianBlur(5)).point(lambda v: 255 if v > 190 else 0))
    if (not up and (not left or not right)) or (not down and (not left or not right)):
        corner = a.union(*[a.rect(x, y, r, r) for x, y, c in ((0, 0, not up and not left), (48, 0, not up and not right),
                           (0, 48, not down and not left), (48, 48, not down and not right)) if c])
        a.fill(edge, INK, clip=corner)
    if not up:
        # calçamento claro com grama na beira
        top = a.rect(-20 if left else 0, 0, 64 + (20 if left else 0) + (20 if right else 0), 20, 9)
        for x in range(4, 64, 14):
            top = a.union(top, a.ellipse(x + rng.randrange(-2, 3), 19, 7, 5 + rng.randrange(0, 5)))
        a.fill(ImageChops.offset(top, 0, 5 * S).crop((0, 0) + top.size), "#7a3a52", 90, clip=body)
        a.fill(top, "#5ec27a")
        a.fill(a.rect(0, 15, 64, 4), "#3f9a74", clip=top)
        a.fill(a.rect(0, 0, 64, 11), "#a8e07a", clip=top)
        a.fill(a.rect(0, 0, 64, 3), INK)
        for x in (3, 25, 46):
            a.fill(a.rect(x, 4.5, 16, 5, 2.5), "#d8f59a")
    return a


def under(v):
    """rocha pendurada sob as ilhas"""
    a = Art(64, 80)
    rng = random.Random(v + 40)
    depth = [58, 74, 40][v]
    a.part(a.poly([(0, -6), (64, -6), (54, depth * .4), (40 + rng.randrange(-6, 6), depth * .62), (30, depth), (18, depth * .5), (8, depth * .35)]),
           "#9a4e5a", shade=8)
    a.fill(a.rect(0, 0, 64, 3), "#9a4e5a")
    if v == 1:
        a.fill(a.line([(46, 18), (50, 40), (44, 56)], 2.4), "#3f9a74")
        a.part(a.ellipse(44, 57, 4, 5), "#5ec27a", ink=1.2, shade=0)
    return a


def awning(kind):
    a = Art(64, 40)
    x0, x1 = (3 if kind == "l" else -8), (61 if kind == "r" else 72)
    stripes = a.rect(x0, 4, x1 - x0, 17, 6)
    a.part(stripes, "#ff7a3d", shade=0, light=False)
    for x in range(0, 64, 22):
        a.fill(a.rect(x, 4, 11, 17), "#fff3d6", clip=stripes)
    a.fill(a.rect(x0, 16, x1 - x0, 5), "#2b2350", 55, clip=stripes)
    for x in range(0, 70, 16):
        if (kind == "l" and x < 8) or (kind == "r" and x > 54):
            continue
        a.part(a.ellipse(x, 21, 7, 6), "#ff7a3d" if (x // 16) % 2 == 0 else "#fff3d6", ink=1.6, shade=0)
    a.fill(a.rect(max(0, x0), 5, min(64, x1) - max(0, x0), 7), "#ffffff", 70, clip=stripes)
    if kind != "m":
        x = 10 if kind == "l" else 54
        a.part(a.line([(x, 22), (x, 36)], 4), "#9a6a46", ink=1.4, shade=0)
    return a


def deco(name):
    a = Art(128, 160)
    if name == "lamp":
        a.part(a.line([(64, 160), (64, 50)], 7), "#43406e")
        a.part(a.rect(52, 144, 24, 16, 6), "#43406e")
        a.glow(64, 36, 40, "#ffe27a", 120)
        a.part(a.rect(51, 22, 26, 30, 9), "#ffe27a", shade=5)
        a.part(a.poly([(44, 24), (64, 8), (84, 24)]), "#43406e")
    elif name in ("house0", "house1"):
        wall, roof = ("#ffd9a0", "#2f9ab0") if name == "house0" else ("#e6c8f2", "#e8685a")
        a.part(a.rect(20, 70, 88, 94, 8), wall, shade=12)
        a.part(a.poly([(8, 76), (64, 28), (120, 76)]), roof, shade=10)
        a.part(a.rect(86, 34, 16, 30, 3), "#b5624e")
        for x in (34, 72):
            a.part(a.rect(x, 90, 22, 26, 10), "#7ac8e0", shade=5)
            a.fill(a.line([(x + 11, 92), (x + 11, 114)], 2.4), INK)
        a.part(a.rect(50, 126, 28, 38, 13), "#9a6a46", shade=6)
    elif name == "bush":
        for x, y, r in ((34, 144, 24), (66, 130, 32), (96, 146, 22)):
            a.part(a.ellipse(x, y, r, r), "#4fb07a", shade=9)
        for x, y in ((40, 134), (70, 118), (90, 140), (62, 142)):
            a.part(a.ellipse(x, y, 5, 5), "#ff8fb0", ink=1.2, shade=2)
    elif name == "crate":
        a.part(a.rect(36, 108, 56, 52, 6), "#c8884e", shade=8)
        for p in ([(40, 112), (88, 156)], [(88, 112), (40, 156)]):
            a.fill(a.line(p, 5), "#9a5f36")
        a.part(a.rect(52, 94, 30, 16, 3), "#fff3d6", shade=3)
        a.fill(a.line([(54, 97), (67, 104), (80, 97)], 2), "#e84a5f")
    elif name == "fence":
        for x in (22, 52, 82, 112):
            a.part(a.rect(x - 6, 122, 12, 40, 6), "#fff3d6", shade=3)
        a.part(a.rect(8, 132, 116, 8, 3), "#fff3d6", shade=2)
    elif name == "flags":
        a.fill(a.line([(2, 40), (40, 62), (88, 62), (126, 40)], 2.4), INK)
        for i, (x, y) in enumerate(((18, 49), (40, 61), (64, 63), (88, 61), (110, 50))):
            a.part(a.poly([(x - 8, y), (x + 8, y), (x, y + 20)]), ["#ff7a3d", "#ffd24a", "#46c6b0"][i % 3], ink=1.4, shade=3)
    return a


# ---------- fundos (1280x720, repetem na horizontal) ----------
BW, BH = 1280, 720


class Wrap:
    def __init__(self, base=None):
        self.im = base or Image.new("RGBA", (BW * 2, BH * 2), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im, "RGBA" if base else None)

    def ell(self, x, y, rx, ry, c, a=255):
        for o in (-BW, 0, BW):
            self.d.ellipse([(x - rx + o) * 2, (y - ry) * 2, (x + rx + o) * 2, (y + ry) * 2], fill=col(c, a))

    def poly(self, pts, c, a=255):
        for o in (-BW, 0, BW):
            self.d.polygon([((x + o) * 2, y * 2) for x, y in pts], fill=col(c, a))

    def rect(self, x, y, w, h, c, r=0, a=255):
        for o in (-BW, 0, BW):
            self.d.rounded_rectangle([(x + o) * 2, y * 2, (x + w + o) * 2, (y + h) * 2], radius=r * 2, fill=col(c, a))

    def out(self, name):
        self.im.convert("RGBa").resize((BW, BH), Image.LANCZOS).convert("RGBA").save(os.path.join(OUT, name + ".png"))


def cloud(w, x, y, s, c, shadow, a=255):
    parts = ((0, 0, 46, 30), (44, -18, 40, 36), (86, -2, 44, 28), (40, 8, 74, 24), (-34, 10, 36, 18), (122, 10, 32, 18))
    for dx, dy, rx, ry in parts:
        w.ell(x + dx * s, y + (dy + 7) * s, rx * s, ry * s, shadow, a)
    for dx, dy, rx, ry in parts:
        w.ell(x + dx * s, y + dy * s, rx * s, ry * s, c, a)


def backgrounds():
    sky = Image.new("RGBA", (BW * 2, BH * 2))
    d = ImageDraw.Draw(sky)
    stops = [(0, "#4a8fe0"), (.4, "#7cc4f2"), (.72, "#c4e8f6"), (1, "#ffe0c0")]
    for y in range(BH * 2):
        t = y / (BH * 2 - 1)
        for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
            if t <= p1:
                d.line([(0, y), (BW * 2, y)], fill=col(mix(c0, c1, (t - p0) / (p1 - p0))))
                break
    w = Wrap(sky)
    for r, a in ((110, 35), (80, 60), (52, 255)):
        w.ell(980, 130, r, r, "#fff4c0", a)
    rng = random.Random(3)
    for i in range(7):
        cloud(w, i * 190 + rng.randrange(60), rng.randrange(60, 300), rng.uniform(.45, .8), "#ffffff", "#d6eefc", 120)
    w.out("bg_0")

    w = Wrap()   # ilhas distantes e dirigíveis
    for x, y, s in ((140, 380, 1.0), (520, 300, .7), (860, 430, 1.15), (1150, 330, .55)):
        c = "#8fb0e0"
        w.poly([(x - 100 * s, y), (x + 100 * s, y), (x + 50 * s, y + 55 * s), (x + 10 * s, y + 115 * s), (x - 40 * s, y + 50 * s)], c)
        w.ell(x, y, 102 * s, 20 * s, "#a8d4d0")
        for dx, hh in ((-50, 50), (-8, 80), (38, 42)):
            w.rect(x + (dx - 16) * s, y - hh * s, 32 * s, hh * s, "#a6c0ea", 3)
            w.poly([(x + (dx - 22) * s, y - hh * s), (x + dx * s, y - (hh + 24) * s), (x + (dx + 22) * s, y - hh * s)], "#9a9ad8")
    for x, y, s in ((360, 140, 1.0), (1010, 220, .6)):
        w.ell(x, y, 90 * s, 36 * s, "#b8a8e6")
        w.ell(x - 6 * s, y - 8 * s, 70 * s, 20 * s, "#d4c8f4")
        w.poly([(x - 80 * s, y), (x - 118 * s, y - 28 * s), (x - 110 * s, y + 26 * s)], "#9a8ad0")
        w.rect(x - 26 * s, y + 36 * s, 52 * s, 18 * s, "#8a7ac0", 7 * s)
    w.out("bg_1")

    w = Wrap()
    rng = random.Random(8)
    for i in range(10):
        cloud(w, i * 130 + rng.randrange(-20, 30), 560 + rng.randrange(-40, 40), rng.uniform(.9, 1.4), "#eaf6ff", "#b8d8f4")
    w.rect(-10, 600, 1300, 130, "#eaf6ff")
    w.out("bg_2")

    w = Wrap()
    rng = random.Random(17)
    for i in range(9):
        cloud(w, i * 145 + rng.randrange(-20, 30), 676 + rng.randrange(-24, 24), rng.uniform(1.0, 1.5), "#ffffff", "#cde4fa")
    w.rect(-10, 690, 1300, 40, "#ffffff")
    w.out("bg_3")


# ---------- partículas e interface ----------
def fx():
    a = Art(16, 16); a.fill(a.ellipse(8, 8, 6, 6), "#ffffff"); a.save("fx_dot")
    a = Art(64, 10)
    for i in range(16):
        a.fill(a.rect(i * 4, 3.5, 4.3, 3), "#ffffff", int(255 * math.sin((i + .5) / 16 * math.pi)))
    a.save("fx_streak")
    a = Art(32, 32)
    pts = [(16 + math.cos(i * TAU / 10 - TAU / 4) * (15 if i % 2 == 0 else 6), 16 + math.sin(i * TAU / 10 - TAU / 4) * (15 if i % 2 == 0 else 6)) for i in range(10)]
    a.fill(a.poly(pts), "#ffffff"); a.save("fx_spark")
    a = Art(32, 24); a.part(a.rect(3, 4, 26, 16, 2), "#fffaf0", ink=1.6, shade=0); a.fill(a.line([(5, 6), (16, 13), (27, 6)], 1.6), "#e84a5f"); a.save("fx_paper")
    a = Art(48, 48); a.fill(a.ellipse(24, 24, 20, 20), "#ffffff"); a.fill(a.ellipse(24, 24, 16, 16), "#000000", 0)
    ring = Image.new("L", a.im.size, 0); d = ImageDraw.Draw(ring); d.ellipse([4 * S, 4 * S, 44 * S, 44 * S], outline=255, width=3 * S)
    a.im = Image.new("RGBA", a.im.size, (0, 0, 0, 0)); a.fill(ring, "#ffffff"); a.save("fx_ring")


def panel(name, paper, edge, stamp=False):
    a = Art(96, 96)
    a.fill(a.rect(4, 8, 90, 88, 20), "#2b2350", 90)
    a.part(a.rect(4, 4, 88, 86, 20), paper, ink=3, shade=0, light=False)
    m = Image.new("L", a.im.size, 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([10 * S, 10 * S, 86 * S, 84 * S], radius=14 * S, outline=255, width=int(2.6 * S))
    # tracejado de envelope aéreo
    for i, x in enumerate(range(0, 96, 12)):
        c = "#e84a5f" if i % 2 == 0 else "#2f7fd0"
        a.fill(m, c, clip=a.poly([(x, 0), (x + 12, 0), (x - 84, 96), (x - 96, 96)]))
        a.fill(m, c, clip=a.poly([(x + 96, 0), (x + 108, 0), (x + 12, 96), (x, 96)]))
    a.save(name)


def logo():
    W, H = 760, 300
    base = Art(W, H)
    cloud_parts = [(380, 175, 300, 92), (200, 140, 110, 80), (400, 100, 150, 82), (580, 150, 120, 74), (120, 200, 90, 60), (650, 200, 90, 58)]
    base.part(base.union(*[base.ellipse(*p) for p in cloud_parts]), "#ffffff", ink=5, shade=16)
    for pts in ([(30, 90), (140, 120)], [(50, 120), (130, 142)], [(630, 90), (740, 60)], [(640, 118), (720, 100)]):
        base.part(base.line(pts, 9), "#8fd6f2", ink=3, shade=0)
    out = base.image()

    def word(text, size, y, color, outline):
        f = ImageFont.truetype(FONT, size)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        w = d.textlength(text, font=f)
        x = (W - w) / 2
        d.text((x, y + 7), text, font=f, fill=col("#2b2350"), stroke_width=9, stroke_fill=col("#2b2350"))
        d.text((x, y), text, font=f, fill=col(color), stroke_width=7, stroke_fill=col(outline))
        out.alpha_composite(layer)

    word("CORREIO", 104, 62, "#ff7a3d", "#2b2350")
    word("das Nuvens", 66, 178, "#2f9ae0", "#2b2350")
    st = Art(W, H)
    st.part(st.poly([(596, 40), (700, 20), (714, 92), (610, 112)]), "#fff6e0", ink=4, shade=6)
    st.fill(st.line([(600, 44), (660, 66), (698, 24)], 5), "#c9a27a")
    st.part(st.ellipse(658, 68, 15, 15), "#e84a5f", ink=2.6)
    out.alpha_composite(st.image())
    out.save(os.path.join(OUT, "ui_logo.png"))


def hud_icons():
    for name, c in (("ui_life", "#ff4f6e"), ("ui_lifeempty", "#8a86a8")):
        a = Art(56, 56); heart_shape(a, 28, 28, 22, c); a.save(name)
    a = Art(56, 56)
    a.part(a.poly([(8, 28), (30, 8), (30, 19), (50, 19), (50, 37), (30, 37), (30, 48)]), "#7fe0f2", shade=5)
    a.save("ui_arrowleft")
    a.im = a.im.transpose(Image.FLIP_LEFT_RIGHT); a.save("ui_arrowright")


def sheet(path, names, bg=(120, 170, 220)):
    ims = [Image.open(os.path.join(OUT, f)).convert("RGBA") for f in sorted(os.listdir(OUT))
           if f.endswith(".png") and any(f.startswith(n) for n in names)]
    x = y = rh = 0
    pos = []
    for im in ims:
        if x + im.width > 1400:
            x, y, rh = 0, y + rh + 6, 0
        pos.append((x, y)); x += im.width + 6; rh = max(rh, im.height)
    s = Image.new("RGBA", (1400, y + rh), bg + (255,))
    for im, p in zip(ims, pos):
        s.alpha_composite(im, p)
    s.save(path)


def main():
    os.makedirs(OUT, exist_ok=True)
    for pose, n in (("idle", 4), ("walk", 8), ("run", 8), ("jump", 1), ("fall", 1), ("wind", 2), ("climb", 4), ("hurt", 1), ("cheer", 2)):
        for f in range(n):
            nico(pose, f).save(f"hero_{pose}_{f}")
    for f in range(4):
        bird(f).save(f"bird_{f}")
        robot(f).save(f"robot_{f}")
        coin(f).save(f"coin_{f}")
        umbrella(f).save(f"umbrella_{f}")
        clock(f).save(f"clock_{f}")
        heal(f).save(f"heal_{f}")
        checkpoint(True, f).save(f"checkon_{f}")
    robot(0, True).save("robotdead_0")
    checkpoint(False, 0).save("checkoff_0")
    for f in range(6):
        letter(f).save(f"letter_{f}")
    for f in range(2):
        shieldfx(f).save(f"shieldfx_{f}")
        hazard(f).save(f"hazard_{f}")
        mailpost(f).save(f"goal_{f}")
    sign().save("sign")
    spring(False).save("spring_0"); spring(True).save("spring_1")
    mover().save("mover")
    rope(0).save("rope"); ropetop().save("ropetop")
    for m in range(16):
        for v in range(3):
            tile(m, v).save(f"tile_{m}_{v}")
    for v in range(3):
        under(v).save(f"under_{v}")
    for k in "lmr":
        awning(k).save(f"plat_{k}")
    for n in ("lamp", "house0", "house1", "bush", "crate", "fence", "flags"):
        deco(n).save("deco_" + n)
    backgrounds()
    fx()
    panel("ui_panel", "#fff3d6", "#2b2350")
    panel("ui_button", "#e4f4ff", "#2b2350")
    panel("ui_buttonsel", "#ffd24a", "#2b2350")
    hud_icons()
    logo()
    ic = Image.new("RGBA", (256, 256), col("#6fbdf0"))
    ic.alpha_composite(nico("idle", 0).image().resize((240, 260), Image.LANCZOS), (6, -4))
    ic.save(os.path.join(OUT, "icon.png"))
    if len(sys.argv) > 1:
        sheet(sys.argv[1] + "/s1.png", ["hero", "bird", "robot", "letter", "coin", "umbrella", "clock", "heal"])
        sheet(sys.argv[1] + "/s2.png", ["check", "goal", "sign", "spring", "mover", "rope", "tile_0", "tile_1", "tile_5", "tile_10", "under", "plat", "deco", "ui_", "fx", "hazard", "shield"])


if __name__ == "__main__":
    main()
