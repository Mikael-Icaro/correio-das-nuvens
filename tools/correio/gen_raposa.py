"""Raposa carteira e chapéu de hélice do Correio das Nuvens (desenho próprio, 16 px por unidade).

Cada peça é um mapa de pixels; o contorno de 1 px sai por peça. Quadro 48x40, pés na última linha.
Rodar depois do importa_sunny.py: sobrescreve hero_*, helice_*, helicep_* e icon.
"""
import os
from PIL import Image

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
OUT = os.path.join(RAIZ, "correio-das-nuvens", "Assets", "Resources", "Art")
W, H = 48, 40
LINHA = "#2b1730"

C = {
    "o": "#a93a22", "O": "#e2682a", "L": "#ff9a3c",            # pelo
    "c": "#d9a57e", "C": "#ffe6c2", "W": "#ffffff",            # peito, focinho, ponta da cauda
    "K": "#4a2a3c", "n": "#1d0f20", "E": "#24142a",            # patas, nariz, olho
    "b": "#22356f", "B": "#3562bc", "U": "#6ba4ee",            # uniforme
    "y": "#c07f28", "Y": "#ffd24a", "h": "#fff3a8",            # dourado
    "m": "#6a3228", "M": "#a65d36", "N": "#dc9552",            # couro
    "r": "#9c2646", "R": "#e0485a", "q": "#ff8f7c",            # lenço
    "w": "#fff6e0", "s": "#d8b890",                            # papel
    "g": "#2a7d6e", "G": "#45bfa0", "H": "#9cf0cf",            # hélice
    "p": "#46356b", "P": "#6c579c",                            # calça
}

# ---------- cabeça de perfil (20x11) ----------
CABECA = [
    ".....LLLLLL............",
    "...LLLOOOOOOL..........",
    "..LOOOOOOOOOOL.........",
    ".LOOOOOOOOOOOOL........",
    ".OOOOOOOOOOOOOOL.......",
    "OOOOOOOOOOOOOOOOL......",
    "OOOCOOOOOOOOOOOOOLLLnn.",
    "oOCCCOOCCCCCCCOOOOOOnnn",
    ".oCCCCCCCCCCCCCCCCCCnn.",
    "..cCCCCCCCCCCCCCccc....",
    "....ccccccccccc........",
]
OLHOS = {  # 4x4, no canto (10,3) da cabeça
    "aberto": [".WW.", "WEWW", "WEEW", ".EE."],
    "pisca": ["....", "....", "EEEE", ".cc."],
    "feliz": ["....", ".EE.", "E..E", "E..E"],
    "dor": ["E..E", ".EE.", ".EE.", "E..E"],
}
ORELHA = [  # de trás, grande, ponta escura
    "KK......",
    "KKK.....",
    "KKKK....",
    "OKKKL...",
    "OOcCOL..",
    "OocCCOL.",
    "OocCCCOL",
    "oOocCCOO",
    "oOOocOOO",
]
ORELHA_LONGE = [
    "....KK",
    "...KKK",
    "..KKKO",
    ".LccOo",
    "LOccOo",
    "OOOOoo",
]
QUEPE = [
    "...UUUUUUU...",
    ".UUUBBBBBBBb.",
    "UBBBBBByhBBbb",
    "BBBBBByYYyBbb",
    "bbbbbbbyybbbb",
    "........bUUUUUBB",
]
LENCO = [
    "qRRRRRRRRr",
    ".rRRRRRRr.",
    "....rRRr..",
    ".....rr...",
]
TRONCO = [
    "..UBBBBBBBb..",
    ".UBBBwBBBwBb.",
    "UUBBBBwwwBBBb",
    "UBBBBBBBBBYBb",
    "UBBBBBBBBBBBb",
    "BBBBBBBBBBYBb",
    "mmmmmmmmyhymm",
    "bBBBBBBBBByBb",
    ".bbbbbbbbbbb.",
]
BOLSA = [
    ".wwwwww..",
    ".wwRwsww.",
    "NNNNNNNNm",
    "NMMMMMMMm",
    "mMMYhMMmm",
    "MMmyymmMm",
    "MMMMMMMmm",
    ".mmmmmmm.",
]
CAUDA_ALTA = [  # 15x16, base em baixo à direita
    "....WW.........",
    "...WWWW........",
    "..WWWWWW.......",
    ".WWWWWWWC......",
    ".WWCWWCCCC.....",
    "WWCOCCCOCCL....",
    "CCOOOCOOOOLL...",
    "cOOOOOOOOOOL...",
    "LOOOOOOOOOOOL..",
    "oOOOOOOOOOOOL..",
    "oOOOOOOOOOOOOL.",
    ".oOOOOOOOOOOOOL",
    "..ooOOOOOOOOOOO",
    "....oooOOOOOOOO",
    ".......oooOOOOo",
    "..........oooo.",
]
CAUDA_SOLTA = [  # esticada para trás, correndo
    ".......LLLLLLL.......",
    "...WWCLOOOOOOOLLL....",
    ".WWWWCCOOOOOOOOOOLL..",
    "WWWWWCOOOOOOOOOOOOOLL",
    "WWWWWWCCOOOOOOOOOOOOO",
    ".WWWWWCoOOOOOOOOooooo",
    "..WWWcooooOOoooo.....",
    "....cc..oooo.........",
]


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


class Q:
    def __init__(self, w=W, h=H):
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    def pontos(self, pts, contorno=True):
        """pts: {(x,y): letra}; contorna a peça por cima do que já existe"""
        w, h = self.im.size
        if contorno:
            for x, y in pts:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    p = (x + dx, y + dy)
                    if p not in pts and 0 <= p[0] < w and 0 <= p[1] < h:
                        self.im.putpixel(p, rgb(LINHA))
        for (x, y), ch in pts.items():
            if 0 <= x < w and 0 <= y < h:
                self.im.putpixel((x, y), rgb(C[ch]))

    def mapa(self, linhas, x, y, contorno=True):
        self.pontos({(x + i, y + j): ch for j, l in enumerate(linhas) for i, ch in enumerate(l) if ch != "."}, contorno)

    def traco(self, a, b, larg, cor, luz=None, sombra=None):
        n = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
        pts = {}
        for k in range(n + 1):
            x = round(a[0] + (b[0] - a[0]) * k / n)
            y = round(a[1] + (b[1] - a[1]) * k / n)
            for i in range(larg):
                for j in range(larg):
                    pts[(x + i, y + j)] = cor
        for x, y in list(pts):
            if sombra and (x + 1, y) not in pts:
                pts[(x, y)] = sombra
            elif luz and (x - 1, y) not in pts:
                pts[(x, y)] = luz
        self.pontos(pts)


def perna(q, quadril, pe, longe):
    q.traco(quadril, (pe[0], pe[1] - 1), 3, "p" if longe else "P", None, "p")
    x, y = pe
    q.mapa(["mMMM.", "mMMNN"] if longe else ["MNNN.", "mMMMN"], x, y)


def braco(q, ombro, mao, longe):
    q.traco(ombro, mao, 3, "b" if longe else "B", None, None if longe else "b")
    x, y = mao
    q.mapa(["KKK", "KK."] if longe else ["CCC", "KKK"], x, y)


def cabeca(q, hx, hy, olho, quepe=True, boca=False, orelha=0):
    """(hx,hy): canto do mapa da cabeça"""
    q.mapa(ORELHA_LONGE, hx + 13, hy - 5 + orelha)
    q.mapa(CABECA, hx, hy)
    q.mapa(OLHOS[olho], hx + 11, hy + 4, contorno=False)
    if boca:
        q.mapa(["nnnnnn.", ".RRRR..", "..nn..."], hx + 13, hy + 9, contorno=False)
    else:
        q.mapa(["n.....", ".nnnnn"], hx + 13, hy + 8, contorno=False)
    q.mapa(ORELHA, hx - 1, hy - 7 + orelha)
    if quepe:
        q.mapa(QUEPE, hx + 3, hy - 3)


def lado(p):
    """quadro de perfil, olhando para a direita"""
    q = Q()
    b = p.get("bob", 0)
    lean = p.get("lean", 0)
    tx, ty = 17 + lean // 2, 25 + b          # tronco
    hx, hy = 16 + lean, 15 + b + p.get("nod", 0)

    cauda, cx, cy = p.get("cauda", ("alta", 0, 0))
    if cauda == "alta":
        q.mapa(CAUDA_ALTA, 4 + cx, 17 + b + cy)
    else:
        q.mapa(CAUDA_SOLTA, 1 + cx, 24 + b + cy)

    (ax, ay), (bx, by) = p["pes"]
    mf, mt = p["maos"]
    braco(q, (tx + 6, ty + 2), (tx + mt[0], ty + mt[1]), True)
    perna(q, (tx + 6, ty + 8), (ax, ay), True)
    perna(q, (tx + 2, ty + 8), (bx, by), False)
    q.mapa(TRONCO, tx, ty)
    # alça atravessada, da frente do ombro até a bolsa
    for k in range(7):
        q.pontos({(tx + 9 - k, ty + 1 + k): "N", (tx + 10 - k, ty + 1 + k): "m"}, contorno=False)
    cabeca(q, hx, hy, p.get("olho", "aberto"), p.get("quepe", True), p.get("boca", False), p.get("orelha", 0))
    q.mapa(LENCO, tx + 1 + lean // 2, hy + 10)
    q.mapa(BOLSA, tx - 5 + p.get("bx", 0), ty + 4 + p.get("by", 0))
    braco(q, (tx + 6, ty + 2), (tx + mf[0], ty + mf[1]), False)
    return q.im, (hx, hy)


def costas(f):
    """subindo a corda: de costas, bolsa grande e cauda por cima"""
    q = Q()
    d = (1, 0, -1, 0)[f]
    b = (0, -1, 0, -1)[f]
    for lado_, off in ((-1, d), (1, -d)):
        x = 24 + lado_ * 5 - 2
        q.traco((24 + lado_ * 3 - 1, 31 + b), (x + 1, 35 - max(0, off) * 2), 3, "P", None, "p")
        q.mapa(["MNNM", "mMMm"], x, 37 - max(0, off) * 3)
        mx = 24 + lado_ * 9 - 1
        my = 17 - off * 2
        q.traco((24 + lado_ * 4 - 1, 26 + b), (mx, my + 2), 3, "B", "U", "b")
        q.mapa(["KKK", "KKK", "CCC"], mx, my)
    q.mapa(["..UBBBBBb..", ".UBBBBBBBb.", "UUBBBBBBBBb", "UBBBBbBBBBb", "UBBBBbBBBBb", "BBBBBbBBBBb",
            "mmmmmmmmmmm", "bBBBBBBBBBb", ".bbbbbbbbb."], 19, 24 + b)
    # nuca, orelhas e quepe
    q.mapa(["KK.......", "KKK......", "KKKK.....", "OKKKL....", "OOOOOL...", "OOOOOOL..", "OOOOOOO.."], 16, 8 + b)
    q.mapa([".......KK", "......KKK", ".....KKKK", "....LKKKO", "...LOOOOo", "..LOOOOOo", "..OOOOOoo"], 23, 8 + b)
    q.mapa(["..LLOOOOOOOOO..", ".LOOOOOOOOOOOo.", "LOOOOOOOOOOOOOo", "LOOOOOOOOOOOOOo", "CLOOOOOOOOOOOoC",
            "CCOOOOOOOOOOoCC", ".CCoOOOOOOOoCC.", "...ooooooooo..."], 17, 15 + b)
    q.mapa(["..UUUUUUU..", "UUBBBBBBBBb", "UBBBBBBBBbb", "BBBBBBBBBbb", "bbbbbbbbbbb"], 19, 13 + b)
    q.mapa(["rRRRRRRRr", "...rRr..."], 20, 24 + b)
    # bolsa nas costas e cauda caindo por cima
    q.mapa(["NNNNNNNNNNm", "NMMMMMMMMMm", "mMMMYhYMMmm", "NNmmmymmmNm", "MMMMMMMMMmm", ".mmmmmmmmm."], 15, 29 + b)
    s = d
    q.mapa(["..LOO..", ".LOOOo.", ".LOOOo.", "LOOOOOo", "LOOOOOo", "COCOOCc", "WWCWWCW", ".WWWWW.", "..WWW.."], 25 + s, 29 + b)
    return q.im, (17, 15 + b)


def pernas_ciclo(f, passo, sobe, base=37):
    """8 quadros: (pé de trás, pé da frente) em canvas"""
    seq = [(1.0, 0), (0.6, 0), (0.0, 0), (-0.6, 0), (-1.0, 0), (-0.5, 0.7), (0.1, 1.0), (0.8, 0.6)]
    ax, al = seq[(f + 4) % 8]
    bx, bl = seq[f]
    return (round(23 + ax * passo), base - round(al * sobe)), (round(20 + bx * passo), base - round(bl * sobe))


def poses():
    r = {}
    parado = ((25, 37), (18, 37))
    r["idle"] = [lado(dict(pes=parado, bob=b, maos=((9, 6 - b), (10, 5)), cauda=("alta", cx, 0), olho=o, orelha=e,
                           by=-b))
                 for b, cx, o, e in ((0, 0, "aberto", 0), (0, -1, "aberto", 0), (1, -1, "aberto", 0), (1, 0, "pisca", 1))]
    walk, run = [], []
    for f in range(8):
        sw = (-3, -2, 0, 2, 3, 2, 0, -2)[f]
        b = (0, 1, 0, -1, 0, 1, 0, -1)[f]
        walk.append(lado(dict(pes=pernas_ciclo(f, 4, 3), bob=b, lean=1, maos=((6 + sw, 6), (7 - sw, 5)),
                              cauda=("alta", (0, 0, -1, -1, 0, 0, 1, 1)[f], 0), by=(0, 0, -1, 0)[f % 4])))
        run.append(lado(dict(pes=pernas_ciclo(f, 7, 5), bob=b, lean=3, maos=((6 + sw * 2, 5 - abs(sw) // 2), (7 - sw * 2, 4)),
                             cauda=("solta", 0, (0, 1, 0, -1)[f % 4]), by=(0, -1, -2, -1)[f % 4], bx=-1)))
    r["walk"], r["run"] = walk, run
    r["jump"] = [lado(dict(pes=((27, 34), (16, 35)), bob=-1, lean=1, maos=((13, 0), (-3, 2)), cauda=("solta", 0, 3), by=1))]
    r["fall"] = [lado(dict(pes=((26, 36), (16, 35)), bob=0, lean=1, maos=((11, 1), (-3, 0)), cauda=("alta", -1, -2),
                           by=-2, boca=True))]
    r["wind"] = [lado(dict(pes=((15, 34), (10, 33 + d)), bob=-1, lean=5, maos=((13, 2 - d), (12, 0)),
                           cauda=("solta", 0, -2 + d), by=-2 - d, bx=-3, boca=True, olho="feliz")) for d in (0, 1)]
    r["climb"] = [costas(f) for f in range(4)]
    r["hurt"] = [lado(dict(pes=((28, 35), (15, 36)), bob=0, lean=-3, nod=1, maos=((12, 0), (-4, 1)), cauda=("alta", 0, -1),
                           olho="dor", boca=True, orelha=2, by=-1))]
    r["cheer"] = [lado(dict(pes=parado, bob=0, maos=((13, -1), (-5, -4)), cauda=("alta", 0, 0), olho="feliz", boca=True)),
                  lado(dict(pes=((26, 34), (17, 34)), bob=-3, maos=((14, -3), (-6, -6)), cauda=("alta", -1, 0), olho="feliz",
                            boca=True, by=1))]
    return r


# ---------- chapéu de hélice ----------
GORRO = [
    ".....qYYYG.....",
    "...qRRhYYYGGg..",
    "..qRRRYYYYGGGg.",
    ".qRRRRYYYYGGGGg",
    ".RRRRRYYYYGGGGg",
    "bUUBBBBBBBBBBBbb",
]
# quatro fases da pá vista de lado: comprida, meia, de quina, meia (cores trocam de lado)
PAS = [
    ["qRRRRRq.YYYYYYY", "rrrrrr...yyyyyy"],
    ["...qRRR.YYYY...", "....rrr..yyy..."],
    [".....hh.hh.....", ".....qR.Yy....."],
    ["...hYYY.RRRq...", "....yyy..rrr..."],
]


def chapeu(q, x, y, fase):
    """(x,y): canto do gorro"""
    q.mapa(GORRO, x, y)
    q.traco((x + 7, y - 3), (x + 7, y - 1), 1, "N")
    q.mapa(PAS[fase], x, y - 5)
    q.mapa(["h", "y"], x + 7, y - 4)


def main():
    todas = poses()
    for nome, quadros in todas.items():
        for i, (im, (hx, hy)) in enumerate(quadros):
            im.save(os.path.join(OUT, "hero_%s_%d.png" % (nome, i)))
            for fase in range(4):
                # camada do chapéu no mesmo quadro e pivô da raposa: acompanha a cabeça sem folga
                q = Q()
                chapeu(q, hx + (2 if nome != "climb" else 0), hy - (3 if nome != "climb" else 3), fase)
                q.im.save(os.path.join(OUT, "helicep_hero_%s_%d_%d.png" % (nome, i, fase)))
    for fase in range(4):
        q = Q(18, 16)
        chapeu(q, 1, (6, 6, 6, 6)[fase], fase)
        q.im.save(os.path.join(OUT, "helice_%d.png" % fase))
    icone = Image.new("RGBA", (36, 36), "#49eaff")
    icone.alpha_composite(todas["idle"][0][0].crop((6, 5, 42, 40)), (0, 1))
    icone.resize((288, 288), Image.NEAREST).save(os.path.join(OUT, "icon.png"))


if __name__ == "__main__":
    main()
