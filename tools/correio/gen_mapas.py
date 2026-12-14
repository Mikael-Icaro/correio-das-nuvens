"""Desenha as fases 2 e 3 em grades de texto (mesmas letras da fase 1). x = coluna, y = altura (0 embaixo)."""
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "correio-das-nuvens", "Assets", "Resources", "Levels")


class Fase:
    def __init__(self, w, h=24):
        self.w, self.h = w, h
        self.g = [["."] * w for _ in range(h)]
        self.ventos = []

    def put(self, ch, *pos):
        for x, y in pos:
            assert self.g[y][x] == ".", ("lugar ocupado", ch, x, y, self.g[y][x])
            self.g[y][x] = ch

    def ilha(self, x0, x1, topo, alt=3):
        for x in range(x0, x1 + 1):
            d = alt - (1 if x in (x0, x1) and alt > 1 else 0)
            for y in range(topo - d + 1, topo + 1):
                self.g[y][x] = "#"

    def toldo(self, x0, x1, y):
        for x in range(x0, x1 + 1):
            self.g[y][x] = "="

    def galho(self, x0, x1, y):
        for x in range(x0, x1 + 1):
            self.g[y][x] = "Q"

    def corda(self, x, y0, y1):
        for y in range(y0, y1):
            self.g[y][x] = "H"
        self.g[y1][x] = "T"

    def vento(self, x0, x1, y0, y1, d=1, ritmo=None):
        extra = " %.1f %.1f" % ritmo if ritmo else ""
        self.ventos.append("@vento %d %d %d %d %d%s" % (x0, x1, y0, y1, d, extra))

    def salva(self, nome):
        with open(os.path.join(OUT, nome + ".txt"), "w") as f:
            f.write("\n".join("".join(r) for r in reversed(self.g)) + "\n" + "\n".join(self.ventos) + "\n")
        print(nome, "cartas:", sum(r.count("o") + r.count("F") for r in self.g))


def bosque():
    f = Fase(172)
    # entrada
    f.ilha(0, 18, 4, 4)
    f.put("P", (3, 5))
    f.put("a", (2, 5))
    f.put("1", (14, 5))
    f.put("f", (9, 5))
    f.put("b", (6, 5), (17, 5))
    f.put("c", (7, 6), (8, 7), (9, 7), (10, 6))
    f.put("o", (12, 5))
    # primeiro galho, com rede de segurança: cair aqui não custa vida
    f.ilha(19, 28, 1, 2)
    f.put("S", (19, 2), (28, 2))
    f.put("v", (24, 2))
    f.put("c", (22, 2), (25, 2))
    f.galho(20, 22, 4)
    f.galho(25, 26, 4)
    f.put("c", (21, 6), (26, 6))
    f.put("o", (23, 7))
    # planta e lesma
    f.ilha(29, 44, 4, 3)
    f.put("2", (31, 5))
    f.put("x", (30, 5))
    f.put("s", (35, 5))
    f.put("z", (39, 5))
    f.toldo(37, 41, 7)
    f.put("o", (39, 8))
    f.put("c", (37, 8), (41, 8))
    f.put("3", (42, 5))
    f.corda(44, 5, 11)
    # copa alta
    f.ilha(45, 58, 10, 5)
    f.put("o", (48, 11))
    f.put("b", (47, 11))
    f.put("n", (51, 13))
    f.put("o", (52, 12))
    f.put("C", (55, 11))
    f.put("l", (57, 11))
    # ponte de galhos sobre o vão
    f.galho(61, 63, 10)
    f.galho(66, 68, 11)
    f.galho(71, 73, 10)
    f.put("c", (62, 12), (72, 12))
    f.put("o", (67, 13))
    # clareira das duas plantas
    f.ilha(76, 91, 10, 3)
    f.put("f", (77, 11))
    f.put("s", (81, 11))
    f.put("z", (85, 11))
    f.put("o", (83, 14))
    f.put("S", (89, 11))
    f.toldo(91, 95, 15)          # esconderijo do cogumelo
    f.put("4", (87, 11))
    f.put("+", (94, 16))
    f.put("c", (92, 16), (93, 16))
    f.put("o", (95, 16))
    # degrau baixo
    f.ilha(94, 102, 7, 3)
    f.put("C", (96, 8))
    f.put("v", (98, 8))
    f.put("5", (101, 8))
    # vento da clareira
    f.vento(103, 115, 7, 12)
    f.put("c", (105, 10), (111, 10))
    f.put("o", (108, 10))
    f.ilha(116, 130, 8, 3)
    f.put("b", (117, 9))
    f.put("U", (119, 9))
    f.put("z", (124, 9))
    f.put("F", (121, 11))
    f.put("n", (127, 11))
    f.put("C", (129, 9))
    # última travessia: galhos e balsa
    f.galho(133, 134, 8)
    f.toldo(137, 138, 9)         # galho firme: daqui se espera a balsa
    f.put("M", (142, 9), (143, 9), (144, 9))
    f.put("c", (133, 10), (138, 11), (143, 11))
    f.put("o", (143, 13))
    # entrega
    f.ilha(150, 171, 9, 4)
    f.put("s", (155, 10))
    f.put("o", (158, 10))
    f.put("f", (152, 10))
    f.put("+", (151, 10))
    f.put("G", (165, 10))
    f.put("l", (160, 10), (170, 10))
    f.put("m", (10, 5), (100, 8), (162, 10))
    f.put("y", (33, 5))
    f.salva("fase2")


def tempestade():
    f = Fase(184)
    f.ilha(0, 16, 4, 4)
    f.put("P", (3, 5))
    f.put("a", (1, 5))
    f.put("l", (8, 5))
    f.put("1", (12, 5))
    f.put("c", (9, 6), (10, 7), (11, 6))
    # primeiros raios, chão firme e espaço para esperar
    f.ilha(19, 35, 4, 3)
    f.put("R", (23, 5), (30, 5))
    f.put("o", (23, 6))
    f.put("c", (27, 6), (33, 6))
    f.put("o", (30, 6))
    f.put("x", (35, 5))
    # gambá sob a tempestade
    f.ilha(38, 50, 5, 3)
    f.put("r", (43, 6))
    f.put("R", (47, 6))
    f.put("B", (44, 9))
    f.put("o", (44, 8))
    f.put("2", (49, 6))
    # galhos molhados
    f.galho(53, 55, 5)
    f.galho(58, 59, 6)
    f.galho(62, 63, 7)
    f.put("c", (54, 7), (58, 8))
    f.put("o", (62, 9))
    # praça dos lampiões
    f.ilha(66, 82, 8, 3)
    f.put("l", (67, 9))
    f.put("C", (69, 9))
    f.put("U", (71, 9))
    f.put("R", (73, 9), (79, 9))
    f.put("o", (73, 10))
    f.put("z", (76, 9))          # longe da beirada: o bote não joga a raposa no vão
    f.put("3", (81, 9))
    f.toldo(73, 79, 12)          # abrigo alto: sobre ele se escapa do chão
    f.put("c", (74, 13), (76, 13), (78, 13))
    # rajada
    f.vento(84, 96, 8, 13, 1, (2.4, 1.4))
    f.put("c", (87, 11), (93, 11))
    f.put("o", (90, 11))
    f.ilha(99, 112, 8, 3)
    f.put("C", (100, 9))
    f.put("R", (105, 9))
    f.put("r", (108, 9))
    f.put("o", (105, 10))
    f.put("v", (102, 9))
    f.put("4", (111, 9))
    # balsa na chuva
    f.put("M", (117, 8), (118, 8), (119, 8))
    f.put("n", (118, 11))
    f.put("o", (118, 10))
    # fileira de raios
    f.ilha(123, 137, 8, 3)
    f.put("C", (124, 9))
    f.put("R", (128, 9), (131, 9), (134, 9))
    f.put("F", (127, 11))
    f.put("b", (136, 9))
    # subida de galhos
    f.galho(140, 141, 9)
    f.galho(144, 145, 10)
    f.galho(148, 149, 11)
    f.put("o", (145, 13))
    f.put("c", (141, 11), (149, 13))
    f.put("B", (146, 15))
    # telhados e a última entrega
    f.ilha(152, 183, 11, 4)
    f.put("C", (154, 12))
    f.put("+", (156, 12))
    f.put("R", (160, 12), (167, 12))
    f.put("z", (163, 12))
    f.put("o", (170, 12))
    f.put("f", (158, 12))
    f.put("l", (173, 12), (182, 12))
    f.put("G", (178, 12))
    f.put("5", (172, 12))
    f.put("m", (6, 5), (175, 12))
    f.put("y", (101, 9))
    f.salva("fase3")


bosque()
tempestade()
