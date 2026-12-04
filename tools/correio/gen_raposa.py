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
    "c": "#d99a72", "C": "#ffdfb4", "W": "#fffaf0", "T": "#fff0d6", "s": "#d9c4c0",  # focinho, peito, ponta da cauda
    "e": "#5e2c36",                                            # ponta da orelha
    "b": "#27397a", "B": "#3f66c4", "U": "#7fabf4",            # quepe
    "y": "#c8862c", "Y": "#ffd45c",
    "m": "#6a3630", "M": "#9c5a38", "N": "#d0925a",            # couro
    "r": "#d9485c", "w": "#fff4dc",
    "R": "#bc5249", "q": "#dd7f65", "x": "#873440", "G": "#4f9680", "g": "#35695f",
    "j": "#d6a652", "J": "#a06f38", "h": "#f1dc9a",
    # chapéu na cabeça (amarelo e verde-água vivos) e pás claras
    "1": "#ffd21f", "2": "#fff6a8", "3": "#e59a0c", "4": "#14cdb6", "5": "#9af7e4", "6": "#0b8c85",
    "7": "#ffb49c", "8": "#ff735c", "9": "#ffffff", "0": "#a9e4ff",
    "k": "#f3e8d2", "K": "#c4ad8c",                           # poeira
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
    if pose == "jump" and any(x <= 9 and y <= 18 for x, y in cauda(g, "idle")):
        pose, t = "idle", cauda(g, "idle")      # na queda a cauda sobe, como em pé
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
            # borda lisa (sem dentes, que pareciam dedos) e creme claro em vez de branco puro
            if pose == "climb":          # de costas: cauda no meio, ponta para baixo
                ponta = y >= max(ys) - 2
            elif pose == "jump":         # esticada para trás
                ponta = x <= min(xs) + 2
            else:                        # em pé: ponta para cima
                ponta = y <= min(ys) + 2
            if ponta:
                r[(x, y)] = "C" if sombra else "T"
            else:
                r[(x, y)] = "d" if sombra else ("L" if g.get((x, y - 1)) not in ("C", "c") else "F")
    # orelhas de ponta escura: as três primeiras linhas do desenho
    topo = min(y for _, y in g)
    for (x, y), ch in g.items():
        if y <= topo + 2 and ch in "FLC" and pose != "jump":
            r[(x, y)] = "e"
    return r


def focinho(r, g, pose):
    """nariz delicado na ponta do focinho"""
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
    r[(tx, ty)] = "n"      # um ponto só, dentro da silhueta original


QUEPE = ["..ooooo....",
         ".oUUUBbo...",
         "oUBByYBbo..",
         "obbbyybbooo",
         "obbbbbbbUUo",
         ".oooooooooo"]
QUEPE_COSTAS = [".ooooooo.", "oUUUBBBbo", "oUBBBBBbo", "oBBBBBBbo", "obbbbbbbo", ".ooooooo."]
# sem carta branca na aba: no peito ela lia como dentes
BOLSA = ["..ooo..",
         ".om.mo.",
         "ooooooo",
         "oNNNNMo",
         "ommYmmo",
         "oMMMMmo",
         ".ooooo."]
# por quadro: x e y do quepe (centro, topo) e canto da bolsa
POSES = {
    "idle": [(17, 10, 7, 21), (17, 11, 7, 22), (17, 12, 7, 23), (17, 11, 7, 22)],
    "run": [(17, 9, 8, 21), (17, 8, 7, 20), (17, 9, 8, 21), (17, 9, 8, 21), (17, 8, 8, 20), (17, 9, 8, 21)],
    "jump": [(18, 8, 8, 19), (18, 7, 6, 20)],
    "climb": [(16, 8, 12, 19), (16, 8, 12, 19), (16, 8, 12, 19)],
    "hurt": [(17, 8, 6, 20)],
}


def olho_de_tras(r, g):
    """o branco do olho de trás encostava no contorno e lia como buraco: vira pelo"""
    for (x, y), ch in g.items():
        if ch == "W" and g.get((x + 1, y)) == "o" and g.get((x - 1, y)) == "o":
            r[(x, y)] = "F"


def machucada(r):
    """dano: a mesma raposa de lado, na queda, com o olho apertado (>)"""
    olhos = [p for p, ch in r.items() if ch in "Wo" and 15 <= p[0] <= 23 and 15 <= p[1] <= 17
             and any(r.get((p[0] + a, p[1] + b)) == "W" for a in (-2, -1, 0, 1, 2) for b in (-1, 0, 1))]
    for p in olhos:
        r[p] = "F"
    for p in ((17, 14), (18, 15), (19, 15), (18, 16), (17, 17)):
        r[p] = "o"


# orelha de trás: a ponta passa 3 px acima do quepe
ORELHA = [".o....",
          "oeo...",
          "oeFo..",
          "oFCLo.",
          "oFCLFo"]
# cauda em cunha, ponta creme para cima; vai atrás do corpo
CAUDA = [".ooooo......",
         "oTTTTTo.....",
         "oTWTTTTo....",
         "oTTTTTLLo...",
         "oCCTFLLLFo..",
         ".oCdFLLLLFo.",
         ".oddFFLLFFFo",
         "..oddFFFFFFF",
         "...odddFFFFF",
         "....oodddFFF",
         "......ooodFF",
         ".........ooo"]
# pernas da corrida: passada aberta e troca de pé
PERNAS = {
    "aberta": ["......oFFFFFFo......",
               "....ooFFFooFFFoo....",
               "..ooFFdoo..ooFFdoo..",
               ".ooooo........ooooo.",
               ".oooo.........oooooo"],
    "troca": [".......oFFFFo.......",
              "......oFFooFFo......",
              "....ooFdo..oFFoo....",
              "...ooooo....ooooo...",
              "...oooo.....oooooo.."],
}
POEIRA = [[".kk....", "kkkk.k.", "KkkKkk.", ".KK.KK."],
          ["k...k..", ".kk....", "kkKk.kk", ".KK..K."]]


def corta_cauda(r, limite, base):
    """tira a cauda pequena do original e fecha o contorno do corpo"""
    fora = [p for p in r if p[0] <= limite and p[1] < base]
    for p in fora:
        del r[p]
    for x, y in fora:
        if any(r.get((x + a, y + b), "o") != "o" for a, b in ((1, 0), (0, 1), (0, -1))):
            r[(x, y)] = "o"


def inclina(x, y):
    """correr: tronco e cabeça jogados para a frente; os pés ficam"""
    return x + (3 if y <= 19 else 2 if y <= 22 else 1 if y <= 25 else 0), y


def carteiro(pose, i, correndo=False, k=0):
    g, tam = ler("jump", 1) if pose == "hurt" else ler(pose, i)
    cx, cy, bx, by = POSES[pose][i]
    desenho = "jump" if pose == "hurt" else pose
    r = pelo(g, desenho)
    focinho(r, g, desenho)
    if desenho != "climb":
        olho_de_tras(r, g)
    if pose == "hurt":
        machucada(r)
    if correndo:
        r = {inclina(*p): ch for p, ch in r.items()}
        cx, bx, by = cx + 3, bx - 1, by - 2      # a bolsa voa para trás
    im = Image.new("RGBA", (33, 32), (0, 0, 0, 0))
    de_lado = pose in ("idle", "run", "hurt") or (pose == "jump" and i == 1)
    if de_lado:
        corta_cauda(r, 11 if correndo else 10, by + 2)
        mapa(im, CAUDA, bx - 5, by - 9)
    if correndo:
        r = {p: ch for p, ch in r.items() if p[1] < 28}
        mapa(im, PERNAS["aberta" if k % 4 < 2 else "troca"], 8, 27)
    for (x, y), ch in r.items():
        if x < 33 and y < 32:
            im.putpixel((x, y), rgb(ch))
    # alça fina, só sobre o corpo
    a = {"climb": [((cx - 5, cy + 8), (bx + 1, by + 3)), ((cx + 5, cy + 8), (bx + 6, by + 3))]}.get(pose, [])      # de lado, a alça sob o focinho lia como boca
    for (x0, y0), (x1, y1) in a:
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for k in range(n + 1):
            p = (round(x0 + (x1 - x0) * k / n), round(y0 + (y1 - y0) * k / n))
            if p in r and r[p] not in "onW":
                im.putpixel(p, rgb("m"))
    by += 4 if pose == "climb" else 2
    mapa(im, BOLSA, bx, by)
    if correndo:
        mapa(im, POEIRA[k % 2], 1, 28)
    mapa(im, ORELHA, cx - 5, cy - 4)
    mapa(im, {"climb": QUEPE_COSTAS}.get(pose, QUEPE), cx - 4, cy - 1)
    return im


SEQ = {"idle": ("idle", [0, 1, 2, 3]), "walk": ("run", [0, 1, 2, 3, 4, 5, 0, 3]), "run": ("run", [0, 1, 2, 3, 4, 5, 0, 3]),
       "jump": ("jump", [0]), "fall": ("jump", [1]), "wind": ("jump", [0, 0]), "climb": ("climb", [0, 1, 2, 1]),
       "hurt": ("hurt", [0]), "cheer": ("jump", [0, 1])}

# ---------- chapéu de hélice (substitui o quepe) ----------
GORRO = ["....ooo....",
         "..oo254oo..",
         ".o2211554o.",
         ".o21114454o",
         "o2111144466",
         "o3111344466",
         "oUBBBBBBBbo",
         ".ooooooooo."]
# quatro fases das pás, acima do gorro: duas cores claras de cada lado
PAS = [
    ["ooooo.ooooo", "o777oko999o", "o888oko000o", "ooooojooooo", "....oJo...."],
    ["..ooo.ooo..", "..o7oko9o..", "..o8oko0o..", "..ooojooo..", "....oJo...."],
    ["....ooo....", "...o7k9o...", "...o8k0o...", "....ohoo...", "....oJo...."],
    ["..ooo.ooo..", "..o9oko7o..", "..o0oko8o..", "..ooojooo..", "....oJo...."],
]

# chapéu do mapa: bem maior que a carta (27 px de largura), no mesmo pixel
def chapeu_chao(fase):
    im = Image.new("RGBA", (27, 30), (0, 0, 0, 0))
    p = {}
    cx = 13
    for j in range(11):                                   # cúpula em 4 gomos, luz de cima à esquerda
        meia = round(11 * (1 - ((10 - j) / 11.0) ** 2) ** 0.5)
        for x in range(cx - meia, cx + meia + 1):
            u = (x - cx) / float(meia or 1)
            tons = "782" if u < -0.5 else "213" if u < 0.02 else "546" if u < 0.55 else "466"
            p[(x, 7 + j)] = tons[0] if j < 2 else tons[2] if (j > 8 or x == cx + meia) else tons[1]
    for p0 in ((8, 10), (9, 9), (10, 9), (8, 11)):         # brilho
        p[p0] = "9"
    for x in range(1, 26):                                 # aba azul
        p[(x, 18)] = "U" if x < 15 else "B"
        p[(x, 19)] = "b"
    meia = (10, 7, 2, 7)[fase]                             # pás: abrem e fecham ao girar
    for lado in (-1, 1):
        claro = (lado < 0) == (fase != 3)
        for d in range(1, meia + 1):
            x = cx + lado * d
            gordo = 1 < d < meia
            for y in ((1, 2, 3) if gordo else (2,)):
                p[(x, y)] = ("7" if y == 1 else "8") if claro else ("9" if y == 1 else "0")
    for y in range(2, 7):
        p[(cx, y)] = "h" if y < 4 else "J"
    borda = {(x + a, y + b) for x, y in p for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))} - set(p)
    for q in borda:
        p[q] = "o"
    for (x, y), ch in p.items():
        if 0 <= x < 27 and 0 <= y < 30:
            im.putpixel((x, y), rgb(ch))
    return im


# ponta da orelha de trás, de fora da cúpula: o gorro cobre a base e sobram 2 px ou mais
ORELHA_FORA = ["oo.....",
               "oeo....",
               "oFeo...",
               "oFCeo..",
               ".oCCo..",
               ".oFCeo.",
               "..oFCeo",
               "..oFLFo"]


def chapeu(im, x, y, fase, orelha=True):
    """(x,y): canto da aba; a cúpula sobe 2 linhas (11x8) e as pás ficam por cima"""
    if orelha:      # só na cabeça: o chapéu solto não leva orelha
        mapa(im, ORELHA_FORA, x - 5, y - 4)
    mapa(im, PAS[fase], x, y - 6)
    mapa(im, GORRO, x, y - 2)


def main():
    for nome, (pose, ordem) in SEQ.items():
        for k, i in enumerate(ordem):
            corre = nome == "run"
            carteiro(pose, i, corre, k).save(os.path.join(OUT, "hero_%s_%d.png" % (nome, k)))
            cx, cy = POSES[pose][i][:2]
            cx += 3 if corre else 0
            for fase in range(4):
                # camada no mesmo quadro e pivô da raposa: acompanha a cabeça sem folga
                im = Image.new("RGBA", (33, 32), (0, 0, 0, 0))
                chapeu(im, cx - (5 if pose == "climb" else 4), cy - 1, fase)
                im.save(os.path.join(OUT, "helicep_hero_%s_%d_%d.png" % (nome, k, fase)))
    for fase in range(4):
        im = Image.new("RGBA", (13, 14), (0, 0, 0, 0))
        chapeu(im, 1, 6, fase, orelha=False)
        im.save(os.path.join(OUT, "helice_%d.png" % fase))
        chapeu_chao(fase).save(os.path.join(OUT, "helicechao_%d.png" % fase))
    # halo em degraus, atrás do chapéu do mapa (centro 4 px acima, no meio do chapéu)
    halo = Image.new("RGBA", (39, 39), (0, 0, 0, 0))
    for y in range(39):
        for x in range(39):
            d = ((x - 19) ** 2 + (y - 15) ** 2) ** 0.5
            if d <= 17.5:
                halo.putpixel((x, y), (255, 238, 150, 200 if d <= 11 else 120 if d <= 14 else 60))
    halo.save(os.path.join(OUT, "brilho_helice.png"))
    icone = Image.new("RGBA", (33, 33), "#49eaff")
    icone.alpha_composite(carteiro("idle", 0), (2, 0))
    icone.resize((264, 264), Image.NEAREST).save(os.path.join(OUT, "icon.png"))


if __name__ == "__main__":
    main()
