"""Acabamento do cenário do Correio das Nuvens: casas e menina separadas da raposa, fundo com menos repetição.

Lê sempre os originais do Sunny Land (pode rodar quantas vezes quiser). Rodar depois do importa_sunny.py.
"""
import glob
import math
import os
from PIL import Image

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
OUT = os.path.join(RAIZ, "correio-das-nuvens", "Assets", "Resources", "Art")
TER = os.path.join(RAIZ, "assets-terceiros")


def abre(*p):
    return Image.open(os.path.join(TER, *p)).convert("RGBA")


def mistura(c, alvo, t):
    return tuple(round(a * (1 - t) + b * t) for a, b in zip(c, alvo))


def casas():
    """casas um passo atrás: menos saturadas e puxadas para o azul do céu"""
    im = abre("sunny-land", "environment", "props", "house.png")
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            cinza = round(0.3 * r + 0.59 * g + 0.11 * b)
            c = mistura((r, g, b), (cinza,) * 3, 0.20)
            px[x, y] = mistura(c, (150, 196, 232), 0.10) + (a,)
    for n in ("deco_house0", "deco_house1"):
        im.save(os.path.join(OUT, n + ".png"))


def menina(im):
    """vestido verde e cabelo castanho, para não se confundir com a raposa laranja"""
    px = im.load()
    escuros = ((72, 26, 28), (71, 25, 27))
    troca = {(217, 103, 37): (138, 86, 74), (176, 49, 20): (96, 55, 60), (176, 48, 19): (96, 55, 60)}
    e = {(x, y) for y in range(im.height) for x in range(im.width) if px[x, y][3] and px[x, y][:3] in escuros}
    # o vestido é a mancha cheia (blocos 2x2); o contorno de 1 px fica como está
    cheio = set()
    for x, y in e:
        bloco = {(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)}
        if bloco <= e:
            cheio |= bloco
    miolo = {(x, y) for x, y in cheio
             if all(0 <= x + a < im.width and 0 <= y + b < im.height and px[x + a, y + b][3]
                    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    for y in range(im.height):
        for x in range(im.width):
            c = px[x, y]
            if c[3] and c[:3] in troca:
                px[x, y] = troca[c[:3]] + (c[3],)
    for x, y in miolo:
        luz = (x - 1, y) not in miolo or (x, y - 1) not in miolo
        sombra = (x + 1, y) not in miolo or (x, y + 1) not in miolo
        px[x, y] = ((44, 104, 76) if sombra else (116, 196, 122) if luz else (70, 154, 100)) + (255,)
    return im


def meninas():
    base = ("sunny-land-forest", "sprites", "player")
    for pasta, nome, n in (("player-idle", "menina_parada", 4), ("player-skip", "menina_anda", 6)):
        q = sorted(glob.glob(os.path.join(TER, *base, pasta, "*.png")), key=lambda f: (len(f), f))
        for i in range(n):
            menina(Image.open(q[i]).convert("RGBA")).save(os.path.join(OUT, "%s_%d.png" % (nome, i)))


def morro():
    """o morro do pacote com as beiradas descendo, para poder ser repetido em alturas diferentes"""
    im = abre("sunny-land", "environment", "layers", "middle.png")
    px = im.load()
    for x in range(im.width):
        d = min(x, im.width - 1 - x)
        # beirada em tufos de folha, não em linha reta
        folha = round(9 * abs(math.sin(d * math.pi / 13.0))) + (0, 2, 1, 3)[x % 4]
        corte = max(0, 150 - d * 3 - folha) if d < 46 else 0
        topo = None
        for y in range(im.height):
            if y < corte:
                px[x, y] = (0, 0, 0, 0)
            elif px[x, y][3] and topo is None:
                topo = y
        if d < 46 and topo is not None and topo <= corte and x % 3:
            for y in range(topo, min(topo + 2, im.height)):
                px[x, y] = (61, 112, 120, 255)
    return im


def morro_forma(m, trechos, desce=0, corta=0, espelha=False, lados=""):
    """monta um morro a partir do morro do pacote: trechos (de, ate, largura, modo) esticam, encolhem ou repetem
    partes da imagem, então a folhagem é a mesma mas a silhueta muda; desce baixa o morro e corta aplaina o cume"""
    cols = []
    for de, ate, n, modo in trechos:
        for i in range(n):
            if modo == "pp":  # vai e volta no trecho, para alargar sem esticar as folhas
                per = 2 * (ate - de)
                k = (i * 1) % per
                xs = de + (k if k < ate - de else per - k - 1)
            else:
                xs = de + min(ate - de - 1, i * (ate - de) // n)
            cols.append(xs)
    if espelha:
        cols = cols[::-1]
        lados = lados.translate(str.maketrans("ed", "de"))
    im = Image.new("RGBA", (len(cols), m.height), (0, 0, 0, 0))
    src, dst = m.load(), im.load()
    n = len(cols)
    for x, xs in enumerate(cols):
        # lado novo (corte do trecho no meio da imagem) cai em tufos de folha, como a beirada do pacote
        d = min(x if "e" in lados else 999, n - 1 - x if "d" in lados else 999)
        folha = round(9 * abs(math.sin(d * math.pi / 13.0))) + (0, 2, 1, 3)[x % 4]
        corte = max(0, 150 - d * 3 - folha) if d < 46 else 0
        for y in range(corte, m.height - desce):
            if y + desce >= 0 and src[xs, y][3]:
                dst[x, y + desce] = src[xs, y]
    if corta:
        for x in range(im.width):
            ar = (0, 1, 0, 2)[x % 4] + round(2 * abs(math.sin(x * math.pi / 5.0)))
            for y in range(0, corta - ar):
                dst[x, y] = (0, 0, 0, 0)
            for y in range(corta - ar, corta - ar + 2):
                if dst[x, y][3] and x % 3:
                    dst[x, y] = (61, 112, 120, 255)
    return im


def fundos():
    # camada do meio: morros de forma, largura e altura próprias, 960 de largura antes de repetir
    larg, alt = 960, 368
    f = Image.new("RGBA", (larg, alt), (0, 0, 0, 0))
    f.paste((50, 87, 98, 255), (0, 160, larg, alt))
    m = morro()
    # a mesma imagem sem a palmeira do cume, para os morros esticados (a palmeira esticada vira hélice)
    m2 = m.copy()
    for y in range(0, 30):
        for x in range(94, 131):
            if y < 17 or x >= 106:
                m2.putpixel((x, y), (0, 0, 0, 0))
    # (x da esquerda, trechos, desce, corta, espelha, sem palmeira)
    # só trechos 1:1, sem espelhar nem esticar: a forma vem de cortar o morro do pacote em larguras diferentes
    # (x da esquerda, trechos, desce, corta, espelha, sem palmeira, lados cortados)
    morros = ((0, ((0, 176, 176, "lin"),), 4, 0, False),
              (156, ((0, 120, 120, "lin"),), 18, 0, False, 1, "d"),
              (256, ((56, 176, 120, "lin"),), 40, 0, False, 0, "e"),
              (346, ((28, 148, 120, "lin"),), 0, 0, False, 0, "ed"),
              (430, ((0, 176, 176, "lin"),), 44, 84, True),
              (590, ((0, 176, 176, "lin"),), 76, 0, True),
              (742, ((0, 120, 120, "lin"),), 58, 0, True, 1, "d"),
              (842, ((56, 176, 120, "lin"),), 30, 0, True, 0, "e"))
    for x0, trechos, desce, corta, esp, *resto in morros:
        sem, lados = (resto + [0, ""])[:2] if resto else (0, "")
        h = morro_forma(m2 if sem else m, trechos, desce, corta, esp, lados)
        for dx in (x0 - larg, x0, x0 + larg):
            f.alpha_composite(h, (dx, 0)) if False else None
            c = Image.new("RGBA", (larg, alt), (0, 0, 0, 0))
            c.paste(h, (dx, 0))
            f.alpha_composite(c)
    f.save(os.path.join(OUT, "bg_1.png"))

    # céu: ilhas distantes no horizonte (paradas, longe)
    ceu = abre("sunny-land", "environment", "layers", "back.png")

    def desenho(linhas, x, y, cores):
        for j, l in enumerate(linhas):
            for i, ch in enumerate(l):
                if ch != ".":
                    ceu.putpixel(((x + i) % ceu.width, y + j), cores[ch])

    ilha = {"a": (92, 176, 196, 255), "b": (70, 150, 180, 255), "e": (196, 244, 246, 255)}
    grande = ["..............aaa.................",
              "............aaaabb................",
              ".........aaaaabbbbb...aa..........",
              "......aaaaaabbbbbbbbaaaabb........",
              "...aaaaaabbbbbbbbbbbbbbbbbbbb.....",
              "aaaabbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
              "..eeeeeee...eeeeeeeeee.....eeeee.."]
    pequena = ["......aab.......",
               "...aaaabbbb.....",
               ".aaabbbbbbbbbb..",
               "aabbbbbbbbbbbbbb",
               "..eeee....eeee.."]
    desenho(grande, 52, 110, ilha)
    desenho(pequena, 262, 112, ilha)
    ceu.save(os.path.join(OUT, "bg_0.png"))


def terra():
    """pedras da terra em grupos: pedra grande com filhotes, pedrinhas soltas e trechos de terra lisa.

    Luz de cima à esquerda (c claro, m meio, d sombra) e uma sombra fraca de terra no chão, embaixo à direita.
    Variantes 0 a 3: terra lisa (com manchas); 4 a 9: grupos. Mundo.cs escolhe a variante por região."""
    ts = abre("sunny-land", "environment", "layers", "tileset.png")
    pedras = {"G": ["..cccc...", ".cmmmmm..", "cmmmmmmd.", ".mmmmmdd.", "..ddddd.."],
              "B": ["...ccccc....", ".ccmmmmmmd..", "cmmmmmmmmmd.", "cmmmmmmmmmdd", ".mmmmmmmmddd", "..dddddddd.."],
              "M": [".ccc..", "cmmmd.", "cmmmdd", ".dddd."],
              "P": [".ccc.", "cmmmd", ".ddd."],
              "p": ["cm", ".d"],
              "s": ["cd"],
              "t": ["d"]}
    cores = {"c": (160, 98, 104, 255), "m": (130, 79, 94, 255), "d": (76, 46, 70, 255)}
    sombra, claro = (90, 53, 77, 255), (116, 70, 90, 255)
    liso = (105, 63, 85, 255)
    manchas = ((3, 4), (4, 4), (11, 9), (12, 9), (12, 10), (7, 13), (2, 11))
    grupos = (
        # 0 a 3: lisas
        (("t", 12, 11),),
        (("s", 4, 8), ("t", 6, 9)),
        (("p", 10, 3), ("t", 8, 5), ("t", 2, 10)),
        (),
        # 4 a 9: grupos
        (("G", 1, 1), ("M", 9, 3), ("P", 4, 7), ("p", 11, 8), ("t", 9, 7)),
        (("M", 1, 7), ("G", 6, 9), ("s", 10, 6), ("p", 12, 4), ("t", 4, 12)),
        (("P", 1, 2), ("P", 6, 3), ("P", 3, 6), ("s", 10, 4), ("s", 11, 6), ("t", 9, 9)),
        (("B", 2, 1), ("P", 1, 8), ("p", 9, 9), ("M", 9, 10), ("t", 14, 7)),
        (("M", 2, 2), ("M", 6, 5), ("P", 10, 8), ("p", 3, 8), ("s", 1, 10), ("t", 12, 3)),
        (("B", 3, 8), ("P", 9, 2), ("p", 2, 3), ("s", 13, 6), ("s", 5, 5), ("t", 3, 6)),
    )
    for m in range(16):
        col = 1 if not m & 8 else (5 if not m & 2 else 3)
        lin = 1 if not m & 1 else (5 if not m & 4 else 3)
        base = ts.crop((col * 16, lin * 16, col * 16 + 16, lin * 16 + 16))
        for v, grupo in enumerate(grupos):
            c = base.copy()
            # manchas de terra: um pouco mais escura ou clara, só sobre o roxo liso
            if v < 4:
                for k, (x, y) in enumerate(manchas):
                    if (k + v) % 2 == 0 and base.getpixel((x, y)) == liso:
                        c.putpixel((x, y), sombra if k % 3 else claro)
            for nome, ox, oy in grupo:
                pontos = [(ox + i, oy + j, ch) for j, l in enumerate(pedras[nome]) for i, ch in enumerate(l) if ch != "."]
                # só sobre o roxo liso: grama e beiradas ficam como estão
                if not all(x < 16 and y < 16 and base.getpixel((x, y)) == liso for x, y, _ in pontos):
                    continue
                if nome not in "ts":
                    ocupado = {(x, y) for x, y, _ in pontos}
                    for x, y, _ in pontos:
                        q = (x + 1, y + 1)
                        if q not in ocupado and q[0] < 16 and q[1] < 16 and c.getpixel(q) == liso:
                            c.putpixel(q, sombra)
                for x, y, ch in pontos:
                    c.putpixel((x, y), cores[ch])
            c.save(os.path.join(OUT, "tile_%d_%d.png" % (m, v)))


def rato():
    """pelo claro para o gambá não sumir nos morros escuros; contorno do pacote mantido"""
    troca = {(52, 84, 135): (196, 186, 206), (152, 202, 214): (244, 240, 248)}
    for i in range(4):
        im = abre("sunny-land", "sprites", "opossum", "opossum-%d.png" % (i + 1))
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                c = px[x, y]
                if c[3] and c[:3] in troca:
                    px[x, y] = troca[c[:3]] + (c[3],)
        im.save(os.path.join(OUT, "robot_%d.png" % i))


def main():
    rato()
    terra()
    casas()
    meninas()
    fundos()


if __name__ == "__main__":
    main()
