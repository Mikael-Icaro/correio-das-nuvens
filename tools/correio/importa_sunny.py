"""Monta a arte do Correio das Nuvens a partir do Sunny Land (ansimuz, CC0), 16 px por unidade."""
import os, glob, shutil
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import gen_cenario
import gen_fases
import gen_raposa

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
    save(pix(["wwwwwwww", "wssssssw", "wwwrrwww", "wwwrrwww", "ssssssss"], {"w": "#fff4dc", "s": "#e3cfa8", "r": "#d9485c"}), "fx_paper")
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


shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
bichos_e_itens()
moradores()
cenario()
efeitos()
interface()
gen_raposa.main()  # raposa, chapéu de hélice e ícone
gen_cenario.main()  # casas, menina e fundos
gen_fases.main()  # fases 2 e 3
print(len(glob.glob(os.path.join(OUT, "*.png"))), "imagens")
