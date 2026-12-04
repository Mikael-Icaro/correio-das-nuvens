"""Desenha a fase em uma grade de texto. Coordenadas: x = coluna, y = altura (0 embaixo)."""
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "correio-das-nuvens", "Assets", "Resources", "Levels")
W, H = 166, 24
g = [["."] * W for _ in range(H)]


def put(x, y, ch):
    g[y][x] = ch


def island(x0, x1, top, thick=3):
    for x in range(x0, x1 + 1):
        d = thick - (1 if x in (x0, x1) else 0)
        for y in range(top - d + 1, top + 1):
            put(x, y, "#")


def awning(x0, x1, y):
    for x in range(x0, x1 + 1):
        put(x, y, "=")


def rope(x, y0, y1):
    for y in range(y0, y1):
        put(x, y, "H")
    put(x, y1, "T")


winds = []


def wind(x0, x1, y0, y1, d=1, ritmo=None):
    extra = " %.1f %.1f" % ritmo if ritmo else ""
    winds.append("@vento %d %d %d %d %d%s" % (x0, x1, y0, y1, d, extra))


def items(ch, *pos):
    for x, y in pos:
        put(x, y, ch)


# Praça das Nuvens
island(0, 27, 4, 4)
items("P", (3, 5))
items("1", (6, 5))
items("a", (1, 5), (17, 5))          # casas
items("b", (22, 5))
items("l", (11, 5), (26, 5))
items("f", (15, 5))
items("c", (11, 6), (12, 7), (13, 7), (14, 6))
items("o", (9, 5))
items("x", (18, 5))                  # caixote
awning(20, 23, 6)
items("c", (21, 7), (22, 7))
items("2", (25, 5))
items("c", (29, 7))

# segunda ilha com robô
island(31, 45, 4, 3)
items("u", (33, 5))
items("r", (38, 5))
awning(38, 41, 6)
items("o", (40, 7))
items("c", (35, 5), (36, 5))
items("3", (43, 5))
rope(45, 5, 11)

# platô
island(46, 60, 10, 6)
items("o", (50, 11), (55, 11))  # a fujona fica acima
items("v", (48, 11))
items("l", (53, 11))
items("C", (57, 11))
items("4", (59, 11))

# primeiro vento
wind(61, 72, 10, 15)
items("c", (63, 13), (68, 13), (70, 13))
items("o", (66, 13))

island(73, 92, 10, 3)
items("b", (89, 11))
items("u", (75, 11))
awning(77, 79, 12)
items("U", (78, 13))
items("r", (83, 11))
items("o", (80, 11))
items("B", (84, 14))
items("c", (86, 11), (87, 11))

# telhados em escada
island(96, 100, 9, 3)
items("c", (94, 12))
items("S", (99, 10))
items("c", (99, 13), (99, 14), (99, 15))
island(104, 108, 11, 3)
items("o", (106, 12))
items("+", (104, 12))
items("M", (112, 10), (113, 10), (114, 10))
items("c", (113, 13))

# ilha do relógio
island(118, 130, 10, 3)
items("C", (120, 11))
items("K", (123, 11))
rope(125, 11, 15)
awning(126, 129, 15)
items("o", (128, 16))
items("v", (122, 11))
items("5", (130, 11))

# vento final
wind(131, 143, 10, 15)
items("c", (134, 13), (140, 13))
items("o", (137, 13))
items("B", (141, 16))

island(144, 165, 11, 4)
items("r", (149, 12))
items("o", (151, 12))
items("a", (146, 12))
items("f", (156, 12))
items("l", (154, 12), (164, 12))
items("G", (160, 12))

# moradores
items("m", (14, 5), (122, 11), (156, 12))
items("y", (23, 5), (89, 11))

# atalho: do toldo, uma rajada que vai e volta leva a um nicho com bônus
wind(80, 91, 13, 17, 1, (1.8, 1.4))
awning(93, 95, 13)
items("c", (93, 14), (94, 14), (95, 14), (86, 15), (89, 15))
items("+", (95, 15))

# carta fujona no platô
items("F", (50, 13))

os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, "fase1.txt"), "w").write("\n".join("".join(r) for r in reversed(g)) + "\n" + "\n".join(winds) + "\n")
print("cartas:", sum(r.count("o") for r in g))
