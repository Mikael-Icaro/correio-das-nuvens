"""Raposa carteira e chapéu de hélice do Correio das Nuvens, 16 px por unidade.

A raposa é a do Sunny Land (ansimuz, CC0) com o mesmo tamanho, silhueta e animação; aqui ganha só
acabamento (pelo, focinho, orelhas, ponta da cauda), quepe e bolsa de cartas. Quadro 33x32.
Rodar depois do importa_sunny.py (ele já chama main()).
"""
import os
from PIL import Image

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
OUT = os.path.join(RAIZ, "correio-das-nuvens", "Assets", "Resources", "Art")
SUN = os.path.join(RAIZ, "assets-terceiros", "sunny-land", "sprites", "player")

C = {
    "o": "#322338", "n": "#1d0f20",
    "d": "#9c3426", "F": "#d4562a", "L": "#f58a35",            # pelo
    "c": "#d99a72", "C": "#ffdfb4", "W": "#fffaf0", "s": "#d9c4c0",  # focinho, peito, ponta da cauda
    "e": "#5e2c36",                                            # ponta da orelha
    "b": "#27397a", "B": "#3f66c4", "U": "#7fabf4",            # quepe
    "y": "#c8862c", "Y": "#ffd45c",
    "m": "#6a3630", "M": "#9c5a38", "N": "#d0925a",            # couro
    "r": "#d9485c", "w": "#fff4dc",
    "R": "#e0485a", "q": "#ff8f7c", "x": "#9c2646", "G": "#45bfa0", "g": "#2a7d6e",
}


def rgb(ch):
    h = C[ch]
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


def mapa(im, linhas, x, y):
    for j, l in enumerate(linhas):
        for i, ch in enumerate(l):
            if ch != "." and 0 <= x + i < im.width and 0 <= y + j < im.height:
                im.putpixel((x + i, y + j), rgb(ch))


# cores do original -> letra
ORIG = {(50, 44, 67): "o", (181, 66, 45): "F", (240, 185, 137): "C", (163, 111, 78): "c",
        (232, 120, 56): "L", (255, 255, 255): "W"}


def ler(pose, i):
    im = Image.open(os.path.join(SUN, pose, "player-%s-%d.png" % (pose, i + 1))).convert("RGBA")
    g = {}
    for y in range(im.height):
        for x in range(im.width):
            p = im.getpixel((x, y))
            if p[3] > 128:
                g[(x, y)] = ORIG[min(ORIG, key=lambda k: sum((a - b) ** 2 for a, b in zip(k, p[:3])))]
    return g, im.size


def cauda(g, pose):
    """pixels claros da cauda, por pose"""
    claro = [p for p, ch in g.items() if ch in "Cc" and (pose == "climb" or p[1] >= 13)]
    if pose in ("idle", "run"):
        return [(x, y) for x, y in claro if x <= 10]
    if pose == "jump":
        return [(x, y) for x, y in claro if x <= 11 and y >= 21]
    if pose == "climb":
        return claro
    return []


def pelo(g, pose):
    r = dict(g)
    t = cauda(g, pose)
    for (x, y), ch in g.items():
        if ch == "F":
            if g.get((x, y + 1)) == "o" or g.get((x + 1, y)) == "o":
                r[(x, y)] = "d"
            elif g.get((x, y - 1)) == "o" and g.get((x - 1, y)) in ("o", "F"):
                r[(x, y)] = "L"
    if t:
        xs, ys = [p[0] for p in t], [p[1] for p in t]
        for x, y in t:
            sombra = g[(x, y)] == "c"
            if pose == "climb":          # de costas: cauda no meio, ponta para baixo
                ponta = y >= max(ys) - 4 + (x % 2)
            elif pose == "jump":         # esticada para trás
                ponta = x <= min(xs) + 3 + (y % 2)
            else:                        # em pé: ponta para cima
                ponta = y <= min(ys) + 3 + (x % 2)
            if ponta:
                r[(x, y)] = "s" if sombra else "W"
            else:
                r[(x, y)] = "d" if sombra else ("L" if g.get((x, y - 1)) not in ("C", "c") else "F")
    # orelhas de ponta escura: as três primeiras linhas do desenho
    topo = min(y for _, y in g)
    for (x, y), ch in g.items():
        if y <= topo + 2 and ch in "FLC" and pose != "jump":
            r[(x, y)] = "e"
    return r


def focinho(r, g, pose):
    """nariz preto e ponta do focinho 1 px à frente, para ler como raposa"""
    if pose not in ("idle", "run", "jump"):
        return
    olho = [(x, y) for (x, y), ch in g.items() if ch == "W" and 8 < x]
    if not olho:
        return
    base = max(y for _, y in olho)
    faixa = [(x, y) for (x, y), ch in g.items() if ch == "C" and base <= y <= base + 3]
    if not faixa:
        return
    tx = max(x for x, _ in faixa)
    ty = min(y for x, y in faixa if x == tx)
    mapa_pts = {(tx, ty - 1): "n", (tx + 1, ty - 1): "n", (tx, ty): "n", (tx + 1, ty): "n", (tx - 1, ty): "W",
                (tx - 2, ty): "W", (tx + 2, ty - 1): "o", (tx + 2, ty): "o", (tx, ty - 2): "o", (tx + 1, ty - 2): "o",
                (tx + 1, ty + 1): "o", (tx, ty + 1): "o", (tx - 1, ty + 1): "C"}
    r.update(mapa_pts)


QUEPE = ["..ooooo....",
         ".oUUUBbo...",
         "oUBByYBbo..",
         "obbbyybbooo",
         "obbbbbbbUUo",
         ".oooooooooo"]
QUEPE_COSTAS = [".ooooooo.", "oUUUBBBbo", "oUBBBBBbo", "oBBBBBBbo", "obbbbbbbo", ".ooooooo."]
QUEPE_FRENTE = ["..ooooo..", ".oUUBBbo.", "oUByYBBbo", "oBByyBBbo", "obbbbbbbo", ".ooooooo."]
BOLSA = ["..ooo..",
         ".owrwo.",
         "ooooooo",
         "oNNNNMo",
         "oMYYMmo",
         "oMMMmmo",
         ".ooooo."]
# por quadro: x e y do quepe (centro, topo) e canto da bolsa
POSES = {
    "idle": [(17, 10, 7, 21), (17, 11, 7, 22), (17, 12, 7, 23), (17, 11, 7, 22)],
    "run": [(17, 9, 8, 21), (17, 8, 7, 20), (17, 9, 8, 21), (17, 9, 8, 21), (17, 8, 8, 20), (17, 9, 8, 21)],
    "jump": [(18, 8, 8, 19), (18, 7, 6, 20)],
    "climb": [(16, 8, 12, 19), (16, 8, 12, 19), (16, 8, 12, 19)],
    "hurt": [(16, 8, 21, 21), (16, 8, 21, 21)],
}


def carteiro(pose, i):
    g, tam = ler(pose, i)
    cx, cy, bx, by = POSES[pose][i]
    r = pelo(g, pose)
    focinho(r, g, pose)
    im = Image.new("RGBA", (33, 32), (0, 0, 0, 0))
    for (x, y), ch in r.items():
        if x < 33 and y < 32:
            im.putpixel((x, y), rgb(ch))
    # alça fina, só sobre o corpo
    a = {"climb": [((cx - 5, cy + 8), (bx + 1, by + 3)), ((cx + 5, cy + 8), (bx + 6, by + 3))],
         "hurt": [((cx - 5, cy + 11), (bx + 3, by + 3))]}.get(pose, [((cx + 2, cy + 12), (bx + 5, by + 3))])
    for (x0, y0), (x1, y1) in a:
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for k in range(n + 1):
            p = (round(x0 + (x1 - x0) * k / n), round(y0 + (y1 - y0) * k / n))
            if p in r and r[p] not in "onW":
                im.putpixel(p, rgb("m"))
    by += 4 if pose == "climb" else 2
    mapa(im, BOLSA, bx, by)
    mapa(im, {"climb": QUEPE_COSTAS, "hurt": QUEPE_FRENTE}.get(pose, QUEPE), cx - 4, cy - 1)
    return im


SEQ = {"idle": ("idle", [0, 1, 2, 3]), "walk": ("run", [0, 1, 2, 3, 4, 5, 0, 3]), "run": ("run", [0, 1, 2, 3, 4, 5, 0, 3]),
       "jump": ("jump", [0]), "fall": ("jump", [1]), "wind": ("jump", [0, 0]), "climb": ("climb", [0, 1, 2, 1]),
       "hurt": ("hurt", [0]), "cheer": ("jump", [0, 1])}

# ---------- chapéu de hélice (substitui o quepe) ----------
GORRO = ["....ooo....",
         "..ooqYGoo..",
         ".oqRRYYGGo.",
         "oqRRRYYGGgo",
         "oUBBBBBBBbo",
         ".ooooooooo."]
# quatro fases das pás, acima do gorro
PAS = [
    ["ooooo.ooooo", "oqRRRoYYYYo", "ooooohooooo", "....oyo...."],
    ["..ooo.ooo..", "..oRRoYYo..", "..ooohooo..", "....oyo...."],
    ["....ooo....", "...oRhYo...", "....ohoo...", "....oyo...."],
    ["..ooo.ooo..", "..oYYoRRo..", "..ooohooo..", "....oyo...."],
]
C["h"] = "#fff3a8"


def chapeu(im, x, y, fase):
    """(x,y): canto do gorro (11x6)"""
    mapa(im, PAS[fase], x, y - 3)
    mapa(im, GORRO, x, y)


def main():
    for nome, (pose, ordem) in SEQ.items():
        for k, i in enumerate(ordem):
            carteiro(pose, i).save(os.path.join(OUT, "hero_%s_%d.png" % (nome, k)))
            cx, cy = POSES[pose][i][:2]
            for fase in range(4):
                # camada no mesmo quadro e pivô da raposa: acompanha a cabeça sem folga
                im = Image.new("RGBA", (33, 32), (0, 0, 0, 0))
                chapeu(im, cx - (5 if pose in ("climb", "hurt") else 4), cy - 1, fase)
                im.save(os.path.join(OUT, "helicep_hero_%s_%d_%d.png" % (nome, k, fase)))
    for fase in range(4):
        im = Image.new("RGBA", (13, 13), (0, 0, 0, 0))
        chapeu(im, 1, 5, fase)
        im.save(os.path.join(OUT, "helice_%d.png" % fase))
    icone = Image.new("RGBA", (33, 33), "#49eaff")
    icone.alpha_composite(carteiro("idle", 0), (2, 0))
    icone.resize((264, 264), Image.NEAREST).save(os.path.join(OUT, "icon.png"))


if __name__ == "__main__":
    main()
