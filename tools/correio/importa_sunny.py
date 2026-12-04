"""Monta a arte do Correio das Nuvens a partir do Sunny Land (ansimuz, CC0), 16 px por unidade."""
import os, glob, shutil
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
SUN = os.path.join(RAIZ, "assets-terceiros", "sunny-land")
JOGO = os.path.join(RAIZ, "correio-das-nuvens", "Assets", "Resources")
OUT = os.path.join(JOGO, "Art")
FONTE = os.path.join(JOGO, "Fonts", "texto.otf")
TINTA, CREME, MADEIRA, ESCURO = "#2e2240", "#f6dcae", "#c47a4e", "#6e3f55"


def L(p):
    return Image.open(os.path.join(SUN, p)).convert("RGBA")


def save(im, n):
    im.save(os.path.join(OUT, n + ".png"))


def novo(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def anim(prefixo, pasta, ordem):
    for i, k in enumerate(ordem):
        save(L("sprites/%s-%d.png" % (pasta, k)), "%s_%d" % (prefixo, i))


def seq_flutua(n, base, nome, desloc):
    for i in range(n):
        c = novo(base.width + 2, base.height + 4)
        c.alpha_composite(base, (1, 2 + desloc[i % len(desloc)]))
        save(c, "%s_%d" % (nome, i))


def pix(linhas, cores):
    c = novo(len(linhas[0]), len(linhas))
    for y, l in enumerate(linhas):
        for x, ch in enumerate(l):
            if ch in cores:
                c.putpixel((x, y), Image.new("RGBA", (1, 1), cores[ch]).getpixel((0, 0)))
    return c


# roupa de carteiro: o = contorno do pacote, três tons por peça
ROUPA = {"o": "#332b40", "b": "#3f66c4", "B": "#7fa8f2", "d": "#2b4189", "y": "#ffd45c",
         "m": "#8a5238", "M": "#c4855a", "e": "#5e3436", "w": "#fff4dc", "r": "#d9485c"}
BONE = ["..ooooo....",
        ".oBBBbbo...",
        "oBBbbybbo..",
        "obbbbbbbooo",
        "oddddddddBo",
        ".oooooooooo"]
BONE_COSTAS = [".ooooooo.", "oBBBbbbbo", "oBbbbbbbo", "obbbbbbdo", "oddddddddo"[:9], ".ooooooo."]
BONE_FRENTE = ["..ooooo..", ".oBBbbbo.", "oBbbybbbo", "obbbbbbdo", "odddddddo", ".ooooooo."]
BOLSA = ["..owwo..",
         ".owrrwo.",
         "oooooooo",
         "oMMMMmmo",
         "oMmyymeo",
         "ommmmeeo",
         ".oooooo."]
# por quadro: centro x e topo y do boné, canto x e y da bolsa
POSES = {
    "idle": [(17, 10, 7, 21), (17, 11, 7, 22), (17, 12, 7, 23), (17, 11, 7, 22)],
    "run": [(17, 9, 8, 21), (17, 8, 7, 20), (17, 9, 8, 21), (17, 9, 8, 21), (17, 8, 8, 20), (17, 9, 8, 21)],
    "jump": [(18, 8, 8, 19), (18, 7, 6, 20)],
    "climb": [(16, 8, 12, 19), (16, 8, 12, 19), (16, 8, 12, 19)],
    "hurt": [(16, 8, 21, 21), (16, 8, 21, 21)],
}


def carteiro(pose, i):
    im = L("sprites/player/%s/player-%s-%d.png" % (pose, pose, i + 1))
    cx, cy, bx, by = POSES[pose][i]
    c = novo(33, 32)
    c.alpha_composite(im)
    d = ImageDraw.Draw(c)
    if pose == "climb":
        d.line([(cx - 5, cy + 8), (bx + 1, by + 2)], fill=ROUPA["e"])
        d.line([(cx + 5, cy + 8), (bx + 6, by + 2)], fill=ROUPA["e"])
        chapeu = pix(BONE_COSTAS, ROUPA)
    else:
        alca = (cx + 3, cy + 11) if pose != "hurt" else (cx - 5, cy + 11)
        d.line([alca, (bx + 4, by + 2)], fill=ROUPA["e"], width=2)
        d.line([alca, (bx + 4, by + 1)], fill=ROUPA["M"])
        chapeu = pix(BONE_FRENTE if pose == "hurt" else BONE, ROUPA)
    c.alpha_composite(pix(BOLSA, ROUPA), (bx, by))
    c.alpha_composite(chapeu, (cx - 4, cy))
    return c


def heroi():
    def seq(nome, pose, ordem):
        for k, i in enumerate(ordem):
            save(carteiro(pose, i), "hero_%s_%d" % (nome, k))

    seq("idle", "idle", [0, 1, 2, 3])
    seq("walk", "run", [0, 1, 2, 3, 4, 5, 0, 3])
    seq("run", "run", [0, 1, 2, 3, 4, 5, 0, 3])
    seq("jump", "jump", [0])
    seq("fall", "jump", [1])
    seq("wind", "jump", [0, 0])
    seq("climb", "climb", [0, 1, 2, 1])
    seq("hurt", "hurt", [0])
    seq("cheer", "jump", [0, 1])


def folha_roupa(destino):
    """prancha antes/depois para o dono"""
    quadros = [(p, i) for p in POSES for i in range(len(POSES[p]))]
    k, col = 6, 6
    lin = (len(quadros) + col - 1) // col
    f = Image.new("RGBA", (col * 33 * k, lin * (32 * k + 24)), "#5aa9c8")
    d = ImageDraw.Draw(f)
    fonte = ImageFont.truetype(FONTE, 16)
    for n, (p, i) in enumerate(quadros):
        x, y = (n % col) * 33 * k, (n // col) * (32 * k + 24)
        f.alpha_composite(carteiro(p, i).resize((33 * k, 32 * k), Image.NEAREST), (x, y))
        d.text((x + 70, y + 32 * k), "%s %d" % (p, i + 1), font=fonte, fill="#10202a")
    f.save(destino)


def bichos_e_itens():
    anim("bird", "eagle/eagle-attack", [1, 2, 3, 4])
    anim("robot", "opossum/opossum", [1, 2, 3, 4])
    save(L("sprites/enemy-death/enemy-death-2.png").crop((0, 0, 40, 38)), "robotdead_0")
    anim("coin", "gem/gem", [1, 2, 3, 4])
    anim("heal", "cherry/cherry", [1, 2, 3, 4])

    carta = pix(["kkkkkkkkkkkkkkkk", "kwwwwwwwwwwwwwwk", "kswwwwwwwwwwwwsk", "kwsswwwwwwwwsswk", "kwwwsswrrwsswwwk",
                 "kwwwwwrrrrwwwwwk", "kwwwwwwrrwwwwwwk", "kwwwwwwwwwwwwwwk", "kwwwwwwwwwwwwwwk", "kssssssssssssssk", "kkkkkkkkkkkkkkkk"],
                {"k": TINTA, "w": "#fff4dc", "s": "#d9a877", "r": "#d9485c"})
    seq_flutua(6, carta, "letter", [0, -1, -2, -2, -1, 0])
    guarda = pix([".......kk.......", "....kkkrrkkk....", "..kkrwwrrwwrkk..", ".krrwwrrrrwwrrk.", ".krwwrrrrrrwwrk.", "krrwwrrrrrrwwrrk",
                  "kkkkkkkkkkkkkkkk", ".......km.......", ".......km.......", ".......km.......", ".......km.......", "....km.km.......", ".....kmk........"],
                 {"k": TINTA, "w": "#fff4dc", "r": "#d9485c", "m": MADEIRA})
    seq_flutua(4, guarda, "umbrella", [0, -1, -1, 0])
    for i in range(2):
        c = novo(32, 26)
        c.alpha_composite(guarda.resize((32, 26), Image.NEAREST))
        save(c, "shieldfx_%d" % i)
    rel = pix([".kk......kk.", "kyykkkkkkyyk", ".kkwwwwwwkk.", ".kwwwkwwwwk.", "kwwwwkwwwwwk", "kwwwwkkkwwwk", "kwwwwwwwwwwk", ".kwwwwwwwwk.",
               ".kkwwwwwwkk.", "..kkkkkkkk..", ".kk......kk."], {"k": TINTA, "w": "#bff4ee", "y": "#ffc94a"})
    seq_flutua(4, rel, "clock", [0, -1, -1, 0])


def moradores():
    base = os.path.join(RAIZ, "assets-terceiros")

    def A(pasta, arq):
        return Image.open(os.path.join(base, pasta, arq)).convert("RGBA")

    flo = "sunny-land-forest/sprites/player/"
    quadros = sorted(glob.glob(os.path.join(base, flo, "player-idle", "*.png")), key=lambda f: (len(f), f))
    anda = sorted(glob.glob(os.path.join(base, flo, "player-skip", "*.png")), key=lambda f: (len(f), f))
    for i in range(4):
        save(Image.open(quadros[i]).convert("RGBA"), "menina_parada_%d" % i)
    for i in range(6):
        save(Image.open(anda[i]).convert("RGBA"), "menina_anda_%d" % i)
    for i in range(4):
        save(A("sunny-land", "sprites/frog/idle/frog-idle-%d.png" % (i + 1)), "sapo_parada_%d" % i)
    for i, k in enumerate((1, 1, 1, 2, 2, 2)):
        save(A("sunny-land", "sprites/frog/jump/frog-jump-%d.png" % k), "sapo_anda_%d" % i)


def cenario():
    ts = L("environment/layers/tileset.png")

    def t(x, y):
        return ts.crop((x * 16, y * 16, x * 16 + 16, y * 16 + 16))

    for m in range(16):
        cima, dir_, baixo, esq = m & 1, m & 2, m & 4, m & 8
        col = 1 if not esq else (5 if not dir_ else 3)
        lin = 1 if not cima else (5 if not baixo else 3)
        for v in range(3):
            c = t(col, lin)
            if col == 3 and lin == 5 and v == 1:
                c = t(3, 5)
            save(c, "tile_%d_%d" % (m, v))
    for i, (x, y) in enumerate(((7, 13), (11, 14), (13, 13))):
        save(t(x, y), "under_%d" % i)
    for k, x in zip("lmr", (9, 10, 11)):
        tab = t(x, 1)
        if k == "r":
            tab = t(9, 1).transpose(Image.FLIP_LEFT_RIGHT)
        save(tab, "plat_" + k)
    save(t(7, 10), "rope")
    topo = t(7, 10).copy()
    save(topo, "ropetop")

    props = "environment/props/"
    for nome, arq in (("house0", "house"), ("house1", "house"), ("bush", "bush"), ("crate", "big-crate"),
                      ("fence", "rock"), ("flags", "tree"), ("lamp", "shrooms")):
        save(L(props + arq + ".png"), "deco_" + nome)
    save(L(props + "sign.png"), "sign")
    for i in range(2):
        save(L(props + "spikes.png"), "hazard_%d" % i)
    casa = L(props + "house.png")
    for e in range(2):
        c = casa.copy()
        d = ImageDraw.Draw(c)
        # placa de correio sobre a porta
        d.rectangle([22, 54, 54, 68], fill=TINTA)
        d.rectangle([23, 55, 53, 67], fill="#fff4dc" if e else "#d9a877")
        d.line([(23, 55), (38, 63), (53, 55)], fill="#d9485c", width=2)
        save(c, "goal_%d" % e)

    cog = L(props + "shrooms.png")
    base = novo(20, 15)
    base.alpha_composite(cog, (2, 0))
    save(base, "spring_0")
    baixo = novo(20, 15)
    baixo.alpha_composite(cog.resize((18, 9), Image.NEAREST), (1, 6))
    save(baixo, "spring_1")

    alavanca = [L(props + "crank-down.png"), L(props + "crank-up.png")]
    save(alavanca[0], "checkoff_0")
    for i in range(4):
        save(ImageEnhance.Brightness(alavanca[1]).enhance(1.0 + 0.12 * (i % 2)), "checkon_%d" % i)

    balsa = L(props + "platform-long.png")
    c = novo(48, 16)
    for x in (0, 16, 32):
        c.alpha_composite(balsa.crop((0, 0, 16, 16)), (x, 0))
    save(c, "mover")

    # fundos
    save(L("environment/layers/back.png"), "bg_0")
    save(L("environment/layers/middle.png"), "bg_1")


def efeitos():
    save(pix([".ww.", "wwww", "wwww", ".ww."], {"w": "#ffffff"}), "fx_dot")
    c = novo(20, 3)
    for x in range(20):
        a = int(255 * (1 - abs(x - 9.5) / 10))
        c.putpixel((x, 1), (255, 255, 255, a))
    save(c, "fx_streak")
    save(pix(["...w...", "...w...", "..www..", "wwwwwww", "..www..", "...w...", "...w..."], {"w": "#ffffff"}), "fx_spark")
    save(pix(["wwwwwwww", "wrwwwwrw", "wwrwwrww", "wwwrrwww", "wwwwwwww"], {"w": "#fff4dc", "r": "#d9485c"}), "fx_paper")
    c = novo(16, 16)
    ImageDraw.Draw(c).ellipse([1, 1, 14, 14], outline=(255, 255, 255, 255))
    save(c, "fx_ring")


def interface():
    def painel(nome, miolo, luz):
        c = novo(24, 24)
        d = ImageDraw.Draw(c)
        d.rounded_rectangle([0, 0, 23, 23], 4, fill=TINTA)
        d.rounded_rectangle([1, 1, 22, 22], 3, fill=MADEIRA)
        d.rectangle([3, 3, 20, 20], fill=ESCURO)
        d.rectangle([4, 4, 19, 19], fill=miolo)
        d.line([(4, 4), (19, 4)], fill=luz)
        save(c, nome)

    painel("ui_panel", CREME, "#fff4dc")
    painel("ui_button", "#e9c28e", "#fff0d0")
    painel("ui_buttonsel", "#ffd45c", "#fff6b0")
    cer = L("sprites/cherry/cherry-1.png").crop((0, 0, 19, 19))
    save(cer, "ui_life")
    cinza = ImageEnhance.Color(cer).enhance(0.0)
    save(ImageEnhance.Brightness(cinza).enhance(0.6), "ui_lifeempty")
    seta = pix(["......k...", "......kk..", "kkkkkkkyk.", "kyyyyyyyyk", "kkkkkkkyk.", "......kk..", "......k..."], {"k": TINTA, "y": "#ffd45c"})
    save(seta, "ui_arrowright")
    save(seta.transpose(Image.FLIP_LEFT_RIGHT), "ui_arrowleft")

    logo = novo(190, 66)
    d = ImageDraw.Draw(logo)
    d.fontmode = "1"
    for texto, tam, y, cor in (("CORREIO", 32, 0, "#ffd45c"), ("das Nuvens", 22, 36, "#ffffff")):
        f = ImageFont.truetype(FONTE, tam)
        x = (190 - d.textlength(texto, font=f)) / 2
        d.text((x, y + 2), texto, font=f, fill=TINTA, stroke_width=2, stroke_fill=TINTA)
        d.text((x, y), texto, font=f, fill=cor, stroke_width=2, stroke_fill=TINTA)
    save(logo, "ui_logo")

    icone = Image.new("RGBA", (33, 33), "#49eaff")
    icone.alpha_composite(carteiro("idle", 0), (2, 0))
    save(icone.resize((264, 264), Image.NEAREST), "icon")


shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
heroi()
bichos_e_itens()
moradores()
cenario()
efeitos()
interface()
folha_roupa(os.path.join(RAIZ, "entrega", "raposa-carteiro.png"))
print(len(glob.glob(os.path.join(OUT, "*.png"))), "imagens")
