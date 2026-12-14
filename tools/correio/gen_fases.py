"""Arte das fases 2 (Bosque do Outono) e 3 (Noite de Tempestade).

Fase 2: conjunto Sunny Land Forest (ansimuz, CC0) como foi desenhado. Fase 3: cenário do Sunny Land
remapeado para a noite, com céu estrelado, lua, lampiões e os raios. Roda depois do importa_sunny.py
e não mexe em nenhuma imagem da fase 1.
"""
import os
import random
from PIL import Image, ImageDraw

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
OUT = os.path.join(RAIZ, "correio-das-nuvens", "Assets", "Resources", "Art")
TER = os.path.join(RAIZ, "assets-terceiros")
TINTA = (46, 34, 64, 255)


def abre(*p):
    return Image.open(os.path.join(TER, *p)).convert("RGBA")


def floresta(*p):
    return abre("sunny-land-forest", *p)


def arte(nome):
    return Image.open(os.path.join(OUT, nome + ".png")).convert("RGBA")


def salva(im, nome):
    im.save(os.path.join(OUT, nome + ".png"))


def novo(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def mistura(c, alvo, t):
    return tuple(round(a * (1 - t) + b * t) for a, b in zip(c, alvo))


def por_pixel(im, f):
    out = im.copy()
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a:
                px[x, y] = f((r, g, b), x, y) + (a,)
    return out


def pix(linhas, cores):
    c = novo(len(linhas[0]), len(linhas))
    for y, l in enumerate(linhas):
        for x, ch in enumerate(l):
            if ch in cores:
                c.putpixel((x, y), cores[ch])
    return c


# ---------- Fase 2: bosque ----------

def bosque():
    ts = floresta("environment", "layers", "tileset.png")

    def t(x, y):
        return ts.crop((x * 16, y * 16, x * 16 + 16, y * 16 + 16))

    def janela(x, linha):  # recorte 1:1 de 16 px a partir do pixel x: varia a folhagem sem espelhar nem esticar
        return ts.crop((x, linha * 16, x + 16, linha * 16 + 16))

    # beirada de cima e de baixo: janelas diferentes do mesmo trecho, para o desenho não virar carimbo
    cima_x = (128, 144, 131, 136, 141, 134, 128, 139, 144, 133)
    baixo_x = (112, 160, 144, 116, 164, 154, 112, 148, 160, 120)
    miolos = ((8, 5), (9, 5), (8, 6), (8, 5), (9, 6), (18, 7), (8, 4), (9, 4), (17, 6), (19, 6))
    for m in range(16):
        cima, dir_, baixo, esq = m & 1, m & 2, m & 4, m & 8
        for v in range(10):
            def peca(col):
                if not baixo and col == 8:  # a última fileira da coluna 8 é uma placa de enfeite
                    col = 9
                if not cima and baixo:
                    return t(col, 3)
                if cima and not baixo:
                    return t(col, 7)
                if not cima:  # uma fileira só: metade de cima do topo e metade de baixo do fundo
                    c = t(col, 3)
                    c.paste(t(col, 7).crop((0, 8, 16, 16)), (0, 8))
                    return c
                return t(col, (4, 5, 6)[v % 3])
            if cima and baixo and esq and dir_:
                c = t(*miolos[v])
                if c.getpixel((8, 8))[3] == 0:
                    c = t(8, 5)
            elif esq and dir_:
                if cima and not baixo:
                    c = janela(baixo_x[v], 7)
                elif not cima and baixo:
                    c = janela(cima_x[v], 3)
                elif not cima:
                    c = janela(cima_x[v], 3)
                    c.paste(janela(baixo_x[(v + 3) % 10], 7).crop((0, 8, 16, 16)), (0, 8))
                else:
                    c = peca(8 + v % 2)
            elif dir_:
                c = peca(7)
            elif esq:
                c = peca(10)
            else:
                c = peca(7)
                c.paste(peca(10).crop((8, 0, 16, 16)), (8, 0))
            salva(c, "b_tile_%d_%d" % (m, v))

    for k, col in zip("lmr", (8, 10, 12)):
        salva(t(col, 0), "b_plat_" + k)
    salva(t(3, 0), "b_ropetop")
    salva(t(3, 1), "b_rope")
    salva(t(1, 0), "b_hazard_0")
    salva(t(1, 0), "b_hazard_1")

    # galho seco: o galho com musgo do pacote, sem o verde vivo e rachado (avisa que quebra)
    def seco(c, x, y):
        r, g, b = c
        if g > r * 0.9 and g > b * 1.5:  # musgo vira folha seca, palha
            return (min(255, r + 62), min(255, int(g * 0.92) + 14), b + 34)
        return (min(255, r + 26), min(255, g + 14), b + 8)

    fenda, lasca = (52, 30, 18, 255), (246, 214, 150, 255)
    for k, col in zip("lmr", (4, 5, 6)):
        g = por_pixel(t(col, 0), seco)
        if k == "m":
            g = por_pixel(t(4, 0), seco)
        for x0 in {"l": (10,), "m": (4, 12), "r": (5,)}[k]:
            for y in range(16):
                x = x0 + (0, 1, 1, 0, -1, -1)[y % 6]
                if g.getpixel((x, y))[3]:
                    g.putpixel((x, y), fenda)
                    if x + 1 < 16 and g.getpixel((x + 1, y))[3]:
                        g.putpixel((x + 1, y), lasca)
        salva(g, "galho_" + k)

    cipo = floresta("environment", "props", "vine.png")
    raiz = floresta("environment", "props", "plant.png").transpose(Image.FLIP_TOP_BOTTOM)
    # o que pende embaixo das ilhas: cipó curto, ponta de cipó e raízes
    salva(cipo.crop((0, 0, 41, 40)), "b_under_0")
    salva(cipo.crop((18, 6, 41, 53)), "b_under_1")
    salva(por_pixel(raiz, lambda c, x, y: mistura(c, (62, 40, 16), 0.35)), "b_under_2")

    for nome, arq in (("deco_b_arvore", "tree"), ("deco_b_folhas", "plant"),
                      ("deco_b_cogu0", "mushroom-red"), ("deco_b_cogu1", "mushroom-brown")):
        salva(floresta("environment", "props", arq + ".png"), nome)

    casa = floresta("environment", "props", "house.png")
    salva(casa, "deco_b_casa")
    for e in range(2):
        c = casa.copy()
        d = ImageDraw.Draw(c)
        d.rectangle([34, 106, 66, 121], fill=TINTA)
        d.rectangle([35, 107, 65, 120], fill="#fff4dc" if e else "#d9a877")
        d.line([(35, 107), (50, 115), (65, 107)], fill="#d9485c", width=2)
        salva(c, "goal_b_%d" % e)

    for i in range(4):
        salva(floresta("sprites", "enemies", "slug", "slug-%d.png" % (i + 1)), "slug_%d" % i)
    for i in range(8):
        salva(floresta("sprites", "enemies", "bee", "bee-%d.png" % (i + 1)), "bee_%d" % i)
    for i in range(5):
        salva(floresta("sprites", "enemies", "piranha-plant", "piranha-plant-%d.png" % (i + 1)), "plant_%d" % i)
    for i in range(4):
        salva(floresta("sprites", "enemies", "piranha-plant-attack", "piranha-plant-attack-%d.png" % (i + 1)), "plantbite_%d" % i)

    # fundo como no pacote, um pouco mais pálido para o carteiro e o chão se destacarem
    ceu = floresta("environment", "layers", "background.png")
    salva(por_pixel(ceu, lambda c, x, y: mistura(c, (250, 232, 168), 0.30)), "b_bg_0")
    meio = floresta("environment", "layers", "middleground.png")
    # o alto do pacote é uma faixa lisa; sai tudo o que é liso e ligado à borda de cima, ficam as folhas
    liso = meio.getpixel((0, 0))
    px = meio.load()
    for x in range(meio.width):
        for y in range(meio.height):
            if px[x, y] != liso:
                break
            px[x, y] = (0, 0, 0, 0)
    salva(por_pixel(meio, lambda c, x, y: mistura(c, (214, 178, 70), 0.42)), "b_bg_1")


# ---------- Fase 3: noite ----------

def anoitece(c):
    r, g, b = c
    return (min(255, round(r * 0.36 + 10)), min(255, round(g * 0.46 + 16)), min(255, round(b * 0.62 + 46)))


def chao_noite(c):
    r, g, b = c
    if g > r + 15:  # grama ao luar
        return (min(255, round(r * 0.55 + 26)), min(255, round(g * 0.78 + 30)), min(255, round(b * 0.7 + 74)))
    return (min(255, round(r * 0.62 + 16)), min(255, round(g * 0.52 + 16)), min(255, round(b * 0.62 + 40)))


def noite():
    for m in range(16):
        for v in range(10):
            salva(por_pixel(arte("tile_%d_%d" % (m, v)), lambda c, x, y: chao_noite(c)), "n_tile_%d_%d" % (m, v))
    for k in "lmr":
        # toldo continua mais claro que a parede: é onde se pisa
        salva(por_pixel(arte("plat_" + k), lambda c, x, y: mistura(anoitece(c), c, 0.35)), "n_plat_" + k)
    for i in range(3):
        salva(por_pixel(arte("under_%d" % i), lambda c, x, y: anoitece(c)), "n_under_%d" % i)
    for n in ("deco_bush", "deco_crate", "deco_fence", "deco_flags", "deco_lamp"):
        salva(por_pixel(arte(n), lambda c, x, y: mistura(anoitece(c), c, 0.15)), n.replace("deco_", "deco_n_"))

    # casas com a janela acesa
    casa = abre("sunny-land", "environment", "props", "house.png")

    def acesa(c, x, y):
        r, g, b = c
        if b > r + 8 and b > 110:  # vidro
            return (255, 214, 110) if (r + g + b) > 360 else (232, 150, 70)
        return mistura(anoitece(c), c, 0.12)

    casinha = por_pixel(casa, acesa)
    salva(casinha, "deco_n_casa")
    d0 = arte("goal_0")
    for e in range(2):
        c = casinha.copy()
        placa = arte("goal_%d" % e).crop((22, 54, 55, 69))
        c.paste(placa, (22, 54))
        salva(c, "goal_n_%d" % e)
    del d0

    # lampião: poste de ferro com vidro aceso e um halo quente em dois degraus
    k, f, h, a, o = TINTA, (112, 96, 140, 255), (255, 244, 190, 255), (255, 200, 84, 255), (224, 132, 52, 255)
    linhas = ["....kk....", "...kffk...", ".kkkkkkkk.", ".kfffffffk", "..khhaak..", "..khhaak..", "..khaaok..", "..khaaok..",
              "..kaaook..", ".kkkkkkkk.", "...kffk..."] + ["....kf...."] * 22 + ["...kffk...", "..kffffk..", ".kkkkkkkk."]
    linhas = [l[:10] for l in linhas]
    salva(pix(linhas, {"k": k, "f": f, "h": h, "a": a, "o": o}), "deco_n_lampiao")
    halo = novo(64, 64)
    px = halo.load()
    for y in range(64):
        for x in range(64):
            d = ((x - 31.5) ** 2 + (y - 31.5) ** 2) ** 0.5
            if d < 14:
                px[x, y] = (255, 200, 110, 60)
            elif d < 22:
                px[x, y] = (255, 190, 100, 34)
            elif d < 30 and (x + y) % 2 == 0:
                px[x, y] = (255, 180, 90, 30)
    salva(halo, "halo")

    # céu: o mar de nuvens do pacote remapeado para a noite, com estrelas e lua
    ceu = abre("sunny-land", "environment", "layers", "back.png")
    base = arte("bg_0")  # já com as ilhas distantes
    cores = sorted({p[:3] for p in ceu.getdata()}, key=lambda c: c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11)

    def tom(c, x, y):
        r, g, b = c
        lum = r * 0.3 + g * 0.59 + b * 0.11
        # rampa fria: fundo azul-violeta, nuvens lilás
        rampa = ((22, 24, 62), (34, 38, 90), (50, 54, 112), (76, 74, 138), (108, 100, 160), (140, 128, 182))
        paradas = (60, 140, 175, 200, 225, 246)
        i = sum(1 for p in paradas[1:] if lum >= p)
        return rampa[i]

    del cores
    n = por_pixel(base, tom)
    ceu_alto = ceu.getpixel((0, 0))[:3]
    rnd = random.Random(31)
    px = n.load()
    bpx = base.load()
    for _ in range(230):
        x, y = rnd.randrange(2, n.width - 2), rnd.randrange(44, 112)
        if bpx[x, y][:3] != ceu_alto:
            continue
        cor = rnd.choice(((255, 244, 214, 255), (190, 206, 255, 255), (150, 160, 220, 255)))
        px[x, y] = cor
        if rnd.random() < 0.08:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                px[x + dx, y + dy] = (120, 128, 190, 255)
    # escurece o alto do céu em degraus com pontilhado na passagem
    for y in range(0, 76):
        for x in range(n.width):
            if bpx[x, y][:3] == ceu_alto and px[x, y][:3] == tom(ceu_alto, x, y) and (y < 62 or (x + y) % 2 == 0):
                px[x, y] = (26, 26, 70, 255)
    # lua: disco com borda suave, crateras e luz de cima à esquerda
    cx, cy, raio = 214, 74, 13
    for y in range(cy - raio - 5, cy + raio + 6):
        for x in range(cx - raio - 5, cx + raio + 6):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if d <= raio:
                luz = (x - cx) + (y - cy)
                c = (255, 250, 222) if luz < -6 else (240, 232, 204) if luz < 10 else (206, 200, 196)
                px[x, y] = c + (255,)
            elif d <= raio + 4 and (x + y) % 2 == 0:
                px[x, y] = (84, 86, 150, 255)
    for ox, oy, r in ((-5, -3, 3), (4, 4, 4), (6, -6, 2), (-4, 7, 2)):
        for y in range(cy + oy - r, cy + oy + r + 1):
            for x in range(cx + ox - r, cx + ox + r + 1):
                if (x - cx - ox) ** 2 + (y - cy - oy) ** 2 <= r * r and (x - cx) ** 2 + (y - cy) ** 2 < raio * raio:
                    px[x, y] = (196, 190, 190, 255)
    salva(n, "n_bg_0")
    salva(por_pixel(arte("bg_1"), lambda c, x, y: (round(c[0] * 0.30 + 8), round(c[1] * 0.32 + 10), round(c[2] * 0.52 + 26))), "n_bg_1")


def raios():
    # nuvem carregada: bolas sobrepostas em três tons, barriga escura e contorno
    w, h = 56, 24
    c = novo(w, h)
    d = ImageDraw.Draw(c)
    bolas = ((12, 15, 8), (22, 10, 9), (33, 12, 10), (43, 15, 8), (27, 16, 8))
    for x, y, r in bolas:
        d.ellipse([x - r - 1, y - r - 1, x + r + 1, y + r + 1], fill=TINTA)
    for x, y, r in bolas:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(112, 108, 154, 255))
    for x, y, r in bolas:
        d.ellipse([x - r + 1, y - r + 1, x + r - 3, y + r - 4], fill=(146, 142, 188, 255))
    for x, y, r in bolas[1:3]:
        d.arc([x - r + 2, y - r + 2, x + r - 2, y + r - 2], 190, 280, fill=(198, 196, 228, 255))
    px = c.load()
    for y in range(17, h):
        for x in range(w):
            if px[x, y][3] and px[x, y] != TINTA:
                px[x, y] = (76, 72, 116, 255)
    salva(c, "nuvem_raio")

    # trecho do raio (repete na vertical): miolo branco, borda amarela, contorno violeta
    b = novo(14, 32)
    px = b.load()
    centro = [7, 7, 6, 6, 5, 5, 4, 4, 5, 6, 7, 8, 9, 9, 8, 8, 7, 7, 6, 6, 5, 5, 4, 5, 6, 7, 8, 9, 9, 8, 8, 7]
    for y, x in enumerate(centro):
        for dx, cor in ((-3, (120, 92, 190, 255)), (-2, (255, 214, 84, 255)), (-1, (255, 246, 190, 255)), (0, (255, 255, 255, 255)),
                        (1, (255, 214, 84, 255)), (2, (120, 92, 190, 255))):
            if 0 <= x + dx < 14:
                px[x + dx, y] = cor
    salva(b, "raio")

    # aviso no chão: faíscas que piscam alternando
    y_, w_ = (255, 214, 84, 255), (255, 255, 255, 255)
    q0 = ["....y.........y.....", "...ywy.......ywy....", "....y....y....y.....", ".y......ywy.......y.",
          "ywy..y...y...y...ywy", "yyyyyywyyyyyywyyyyyy"]
    q1 = [".........y..........", ".y......ywy......y..", "ywy......y......ywy.", ".y...y.......y...y..",
          "....ywy..y..ywy.....", "yyyyyyyywyyyyyyyyyyy"]
    salva(pix(q0, {"y": y_, "w": w_}), "raio_aviso_0")
    salva(pix(q1, {"y": y_, "w": w_}), "raio_aviso_1")

    salva(pix(["w", "w", "w", "w", "w", "w"], {"w": (176, 200, 255, 255)}), "fx_chuva")
    salva(pix([".ff.", "ffff", ".fg.", "..g."], {"f": (214, 140, 34, 255), "g": (120, 100, 20, 255)}), "fx_folha")


def main():
    bosque()
    noite()
    raios()


if __name__ == "__main__":
    main()
