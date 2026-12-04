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


def fundos():
    # camada do meio: 5,5x mais larga antes de repetir, com morros altos, baixos e trechos de mar
    larg, alt = 960, 368
    f = Image.new("RGBA", (larg, alt), (0, 0, 0, 0))
    m = morro()
    f.paste((50, 87, 98, 255), (0, 160, larg, alt))
    for x, desce in ((96, 22), (0, 0), (338, 8), (250, 28), (470, 2), (672, 26), (584, 18), (790, 6), (884, 32)):
        for dx in (x - larg, x, x + larg):
            c = Image.new("RGBA", (larg, alt), (0, 0, 0, 0))
            c.paste(m.crop((0, 0, 176, alt - desce)), (dx, desce))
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
    """pedras em dois tons no miolo roxo da terra, luz de cima à esquerda"""
    ts = abre("sunny-land", "environment", "layers", "tileset.png")
    pedras = {"G": ["..cccc...", ".cmmmmm..", "cmmmmmmd.", ".mmmmmdd.", "..ddddd.."],
              "P": [".ccc.", "cmmmd", ".ddd."],
              "s": ["dd"]}
    cores = {"c": (160, 98, 104, 255), "m": (130, 79, 94, 255), "d": (76, 46, 70, 255)}
    lugares = ((("G", 1, 2), ("s", 12, 5), ("P", 9, 10)), (("P", 8, 1), ("G", 4, 8), ("s", 2, 3)),
               (("P", 2, 11), ("s", 6, 5), ("P", 10, 5)))
    for m in range(16):
        col = 1 if not m & 8 else (5 if not m & 2 else 3)
        lin = 1 if not m & 1 else (5 if not m & 4 else 3)
        base = ts.crop((col * 16, lin * 16, col * 16 + 16, lin * 16 + 16))
        for v in range(3):
            c = base.copy()
            for nome, ox, oy in lugares[v]:
                pontos = [(ox + i, oy + j, ch) for j, l in enumerate(pedras[nome]) for i, ch in enumerate(l) if ch != "."]
                # só sobre o roxo liso: grama e beiradas ficam como estão
                if all(x < 16 and y < 16 and base.getpixel((x, y)) == (105, 63, 85, 255) for x, y, _ in pontos):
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
