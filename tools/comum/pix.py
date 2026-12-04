"""Desenho em camadas para sprites: cada peça vira máscara, ganha luz, sombra e contorno."""
import os, random
import numpy as np
from PIL import Image, ImageDraw


def rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def ramp(base, light=None, dark=None, line=None):
    b = rgb(base)
    return {
        "base": b,
        "light": rgb(light) if light else np.clip(b * 1.22 + 14, 0, 255),
        "dark": rgb(dark) if dark else b * np.array([0.70, 0.68, 0.80]),
        "line": rgb(line) if line else b * np.array([0.36, 0.32, 0.46]),
    }


def shift(m, dx, dy):
    """máscara deslocada sem dar a volta"""
    out = np.zeros_like(m)
    h, w = m.shape
    xs0, xs1 = max(0, -dx), min(w, w - dx)
    ys0, ys1 = max(0, -dy), min(h, h - dy)
    if xs1 > xs0 and ys1 > ys0:
        out[ys0 + dy:ys1 + dy, xs0 + dx:xs1 + dx] = m[ys0:ys1, xs0:xs1]
    return out


def grow(m):
    return m | shift(m, 1, 0) | shift(m, -1, 0) | shift(m, 0, 1) | shift(m, 0, -1)


class Canvas:
    """s = fator de supersampling. s=1 é pixel art; s=4 gera traço liso (cartoon)."""

    def __init__(self, w, h, s=1):
        self.w, self.h, self.s = w, h, s
        self.px = np.zeros((h * s, w * s, 4), float)

    # ---------- máscaras (coordenadas lógicas, y para baixo) ----------
    def _mask(self, fn):
        im = Image.new("L", (self.w * self.s, self.h * self.s), 0)
        fn(ImageDraw.Draw(im), self.s)
        return np.array(im) > 127

    def ellipse(self, cx, cy, rx, ry):
        s = self.s
        yy, xx = np.mgrid[0:self.h * s, 0:self.w * s]
        return (((xx + .5) / s - cx) / max(rx, .01)) ** 2 + (((yy + .5) / s - cy) / max(ry, .01)) ** 2 <= 1.0

    def poly(self, pts):
        return self._mask(lambda d, s: d.polygon([(x * s, y * s) for x, y in pts], fill=255))

    def rect(self, x, y, w, h, r=0):
        s = self.s
        return self._mask(lambda d, _: d.rounded_rectangle(
            [x * s, y * s, (x + w) * s - 1, (y + h) * s - 1], radius=r * s, fill=255))

    def line(self, pts, width):
        def f(d, s):
            q = [(x * s, y * s) for x, y in pts]
            d.line(q, fill=255, width=max(1, int(round(width * s))), joint="curve")
            r = width * s / 2
            if width > 1:
                for x, y in (q[0], q[-1]):
                    d.ellipse([x - r, y - r, x + r, y + r], fill=255)
        return self._mask(f)

    def leaf(self, x, y, ang, length, width):
        """folha em forma de amêndoa partindo de (x,y)"""
        c, sn = np.cos(ang), np.sin(ang)
        a, b = [], []
        for i in range(13):
            t = i / 12
            half = np.sin(np.pi * t ** 0.8) * width / 2
            px, py = x + c * length * t, y + sn * length * t
            a.append((px - sn * half, py + c * half))
            b.append((px + sn * half, py - c * half))
        return self.poly(a + b[::-1])

    # ---------- pintura ----------
    def paint(self, mask, color, alpha=1.0):
        col = rgb(color) if isinstance(color, str) else np.array(color, float)
        a = mask.astype(float) * alpha
        dst_a = self.px[..., 3]
        out_a = a + dst_a * (1 - a)
        nz = out_a > 0
        for i in range(3):
            c = self.px[..., i]
            c[nz] = (col[i] * a[nz] + c[nz] * dst_a[nz] * (1 - a[nz])) / out_a[nz]
        self.px[..., 3] = out_a

    def part(self, mask, r, outline=True, depth=2, light=True, shade=True):
        """peça com volume: contorno próprio, sombra embaixo/direita, luz em cima/esquerda"""
        s = self.s
        if outline:
            g = mask
            for _ in range(max(1, int(s * (1 if s == 1 else 1.3)))):
                g = grow(g)
            self.paint(g & ~mask, r["line"])
        self.paint(mask, r["base"])
        d = depth * s
        if shade:
            self.paint(mask & ~shift(mask, -d, -d), r["dark"])
        if light:
            e = max(1, (depth - 1) * s)
            self.paint(mask & ~shift(mask, e, e) & shift(mask, -e, -e) if s == 1 else
                       mask & ~shift(mask, e, e), r["light"])

    def dot(self, x, y, color, w=1, h=1, alpha=1.0):
        self.paint(self.rect(x, y, w, h), color, alpha)

    def outline(self, color, thick=1, alpha=1.0):
        solid = self.px[..., 3] > 0.5
        g = solid
        for _ in range(thick * self.s):
            g = grow(g)
        self.paint(g & ~solid, color, alpha)

    def glow(self, cx, cy, radius, color, strength=0.8):
        s = self.s
        yy, xx = np.mgrid[0:self.h * s, 0:self.w * s]
        d = np.sqrt(((xx + .5) / s - cx) ** 2 + ((yy + .5) / s - cy) ** 2)
        a = np.clip(1 - d / radius, 0, 1) ** 1.6 * strength
        # fica atrás do que já foi pintado
        top = self.px.copy()
        self.px = np.zeros_like(top)
        self.px[..., :3] = rgb(color)
        self.px[..., 3] = a
        self.over(top)

    def over(self, top):
        a = top[..., 3:4]
        da = self.px[..., 3:4]
        oa = a + da * (1 - a)
        self.px[..., :3] = np.where(oa > 0, (top[..., :3] * a + self.px[..., :3] * da * (1 - a)) / np.maximum(oa, 1e-6), 0)
        self.px[..., 3:4] = oa

    def image(self):
        im = Image.fromarray(np.dstack([np.clip(self.px[..., :3], 0, 255),
                                        np.clip(self.px[..., 3] * 255, 0, 255)]).astype(np.uint8), "RGBA")
        if self.s > 1:
            # reduz com alfa pré-multiplicado para não criar halo escuro
            im = im.convert("RGBa").resize((self.w, self.h), Image.LANCZOS).convert("RGBA")
        return im

    def save(self, folder, name):
        os.makedirs(folder, exist_ok=True)
        self.image().save(os.path.join(folder, name + ".png"))


def sheet(folder, out, names=None, scale=3, bg=(90, 110, 130), cols_w=1200):
    """folha de revisão com todos os sprites"""
    files = sorted(f for f in os.listdir(folder) if f.endswith(".png"))
    if names:
        files = [f for f in files if any(f.startswith(n) for n in names)]
    ims = []
    for f in files:
        im = Image.open(os.path.join(folder, f)).convert("RGBA")
        k = scale if max(im.size) <= 200 else 1
        ims.append(im.resize((im.width * k, im.height * k), Image.NEAREST))
    x = y = rowh = 0
    pos = []
    for im in ims:
        if x + im.width > cols_w:
            x, y, rowh = 0, y + rowh + 8, 0
        pos.append((x, y))
        x += im.width + 8
        rowh = max(rowh, im.height)
    S = Image.new("RGBA", (cols_w, y + rowh), bg + (255,))
    for im, p in zip(ims, pos):
        S.alpha_composite(im, p)
    S.save(out)
