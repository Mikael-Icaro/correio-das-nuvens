"""Trilha e efeitos originais de Correio das Nuvens, sintetizados por código (cordas dedilhadas e sinos)."""
import os, wave
import numpy as np

SR = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "correio-das-nuvens", "Assets", "Resources", "Audio")
rng = np.random.default_rng(7)


def hz(n):
    return 440 * 2 ** ((n - 69) / 12)


def t_(d):
    return np.arange(int(d * SR)) / SR


def pluck(n, d, damp=.996):
    """Karplus-Strong: som de ukulele"""
    p = int(SR / hz(n))
    buf = rng.uniform(-1, 1, p)
    buf = (buf + np.roll(buf, 1)) / 2
    out = np.zeros(int(d * SR))
    for s in range(0, len(out), p):
        out[s:s + p] = buf[:len(out) - s]
        buf = damp * (buf + np.roll(buf, -1)) / 2
    return out * np.minimum(1, (d - t_(d)) * 30)


def bell(n, d):
    t = t_(d)
    f = hz(n)
    s = np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * f * 3.99 * t) * np.exp(-t * 14)
    return s * np.exp(-t * 6) * np.minimum(1, t * 400) * np.minimum(1, (d - t) * 40)


def bass(n, d):
    t = t_(d)
    return (np.sin(2 * np.pi * hz(n) * t) + .2 * np.sin(4 * np.pi * hz(n) * t)) * np.exp(-t * 4) * np.minimum(1, t * 200)


def noise(d, lo, hi):
    n = int(d * SR)
    f = np.fft.rfft(rng.uniform(-1, 1, n))
    fr = np.fft.rfftfreq(n, 1 / SR)
    f *= np.exp(-((np.log(fr + 1) - np.log((lo * hi) ** .5)) / (np.log(hi / lo) / 2)) ** 2)
    x = np.fft.irfft(f, n)
    return x / np.abs(x).max()


def sweep(f0, f1, d, shape="sine"):
    t = t_(d)
    f = f0 * (f1 / f0) ** (t / d)
    p = np.cumsum(f) * 2 * np.pi / SR
    s = np.sin(p) if shape == "sine" else 2 * np.abs((p / (2 * np.pi)) % 1 - .5) * 2 - 1
    return s * np.minimum(1, t * 300) * np.minimum(1, (d - t) * 25)


def mix(buf, at, sig, v=1.0, wrap=False):
    i = int(at * SR)
    if wrap:
        idx = (np.arange(len(sig)) + i) % len(buf)
        np.add.at(buf, idx, sig * v)
    else:
        e = min(len(buf), i + len(sig))
        buf[i:e] += sig[:e - i] * v


def save(name, x, peak=.8):
    x = x / max(1e-6, np.abs(x).max()) * peak
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def seq(total, events):
    b = np.zeros(int(total * SR))
    for at, sig, v in events:
        mix(b, at, sig, v)
    return b


CHORDS = {"C": (48, [60, 64, 67, 72]), "G": (43, [59, 62, 67, 71]), "Am": (45, [57, 60, 64, 69]),
          "F": (41, [57, 60, 65, 69]), "Dm": (38, [57, 62, 65, 69]), "Em": (40, [59, 64, 67, 71])}


def music(name, bpm, prog, melody, swing=.06, drums=True, level=1.0):
    beat = 60 / bpm
    total = len(prog) * 4 * beat
    b = np.zeros(int(total * SR))
    for bar, ch in enumerate(prog):
        root, notes = CHORDS[ch]
        t0 = bar * 4 * beat
        for k, bt in enumerate((0, 2)):
            mix(b, t0 + bt * beat, bass(root if k == 0 else root + 7, beat * 1.4), .5, True)
        # batida de ukulele: baixo, cima
        for step in (1, 2.5, 3, 3.5):
            order = notes if step in (1, 3) else notes[::-1]
            for j, n in enumerate(order):
                mix(b, t0 + step * beat + j * .012 + (swing * beat if step % 1 else 0), pluck(n, beat * .9, .994), .17 * level, True)
        if drums:
            for bt in range(4):
                mix(b, t0 + (bt + .5 + swing) * beat, noise(.05, 5000, 12000) * np.exp(-t_(.05) * 90), .10, True)
            for bt in (1, 3):
                mix(b, t0 + bt * beat, noise(.09, 900, 3000) * np.exp(-t_(.09) * 45), .16, True)
    for i, (at, n, ln) in enumerate(melody):
        mix(b, at * beat + (swing * beat if at % 1 else 0), bell(n, max(.5, ln * beat * 1.5)), .30, True)
        mix(b, at * beat + .005, pluck(n - 12, ln * beat, .995), .14, True)
    save(name, b, .62)


def motif(bars):
    out = []
    for bar, notes in enumerate(bars):
        for at, n, ln in notes:
            out.append((bar * 4 + at, n, ln))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    A = [(0, 76, 1), (1, 79, .5), (1.5, 81, .5), (2, 79, 1), (3, 76, 1)]
    B = [(0, 74, 1), (1, 71, .5), (1.5, 74, .5), (2, 79, 1.5)]
    C = [(0, 72, .5), (.5, 74, .5), (1, 76, 1), (2, 72, 1), (3, 69, 1)]
    D = [(0, 69, 1), (1, 72, 1), (2, 77, .5), (2.5, 76, .5), (3, 74, 1)]
    E = [(0, 76, .5), (.5, 79, .5), (1, 84, 1), (2.5, 81, .5), (3, 79, 1)]
    F = [(0, 79, 2), (2, 74, .5), (2.5, 76, .5), (3, 74, 1)]
    G = [(0, 77, 1), (1, 76, 1), (2, 74, 1), (3, 71, 1)]
    H = [(0, 72, 2.5)]
    music("music_level", 112, ["C", "G", "Am", "F", "C", "G", "F", "C", "F", "C", "Dm", "G", "C", "Am", "G", "C"],
          motif([A, B, C, D, A, B, D, H, D, E, G, F, E, C, G, H]))
    music("music_menu", 88, ["C", "Am", "F", "G", "C", "Em", "F", "G"],
          motif([[(0, 79, 2), (2, 76, 2)], [(0, 72, 3)], [(0, 77, 2), (2, 81, 2)], [(0, 79, 3)],
                 [(0, 84, 2), (2, 79, 2)], [(0, 76, 3)], [(0, 81, 2), (2, 77, 2)], [(0, 74, 3)]]), drums=False)

    save("jump", sweep(280, 640, .16), .5)
    save("land", noise(.09, 150, 700) * np.exp(-t_(.09) * 40), .35)
    save("step", noise(.05, 300, 1400) * np.exp(-t_(.05) * 90), .22)
    save("coin", seq(.35, [(0, bell(88, .2), 1), (.07, bell(95, .27), 1)]), .45)
    save("letter", seq(.7, [(0, noise(.12, 2000, 8000) * np.exp(-t_(.12) * 25), .4), (.03, bell(79, .35), 1),
                           (.11, bell(83, .35), 1), (.19, bell(88, .5), 1)]), .65)
    save("hurt", sweep(420, 110, .3, "tri") + .3 * noise(.3, 200, 1500) * np.exp(-t_(.3) * 14), .6)
    save("stomp", sweep(520, 140, .14) + .5 * noise(.14, 300, 2500) * np.exp(-t_(.14) * 35), .65)
    save("spring", sweep(180, 900, .26, "tri"), .55)
    wind = noise(.7, 300, 2400) * np.sin(np.pi * t_(.7) / .7) ** 1.5
    save("wind", wind + .2 * sweep(500, 1100, .7) * np.sin(np.pi * t_(.7) / .7), .5)
    save("checkpoint", seq(.9, [(i * .09, bell(n, .55), 1) for i, n in enumerate([72, 76, 79, 84])]), .6)
    save("power", seq(.8, [(i * .06, pluck(n, .5), 1) for i, n in enumerate([60, 67, 72, 76, 79])] + [(.3, bell(91, .4), .5)]), .65)
    save("shieldbreak", noise(.25, 1500, 7000) * np.exp(-t_(.25) * 16) + sweep(900, 300, .25), .55)
    save("denied", seq(.3, [(0, bass(52, .14), 1), (.14, bass(48, .16), 1)]), .5)
    save("click", bell(84, .1), .35)
    save("pause", seq(.25, [(0, bell(76, .12), 1), (.1, bell(72, .15), 1)]), .4)
    save("win", seq(2.6, [(at, bell(n, .8), 1) for at, n in ((0, 72), (.15, 76), (.3, 79), (.45, 84), (.75, 81), (.9, 84), (1.05, 88))] +
                     [(1.05 + j * .02, pluck(n, 1.5, .998), .5) for j, n in enumerate([60, 64, 67, 72])]), .7)
    save("gameover", seq(2.0, [(at, pluck(n, .8, .997), 1) for at, n in ((0, 67), (.3, 64), (.6, 60), (.95, 55))] + [(.95, bass(36, 1), .8)]), .65)
    fases()
    print("áudio ok")


def fases():
    """trilhas e efeitos das fases 2 e 3; ficam no fim para os sons da fase 1 saírem iguais"""
    # fase 2: outono, mais lenta, em lá menor
    A = [(0, 81, 1), (1, 76, .5), (1.5, 79, .5), (2, 81, 1.5)]
    B = [(0, 77, 1), (1, 81, 1), (2, 84, .5), (2.5, 81, .5), (3, 77, 1)]
    C = [(0, 79, 1.5), (1.5, 76, .5), (2, 72, 2)]
    D = [(0, 74, .5), (.5, 76, .5), (1, 79, 1), (2, 74, 1), (3, 71, 1)]
    E = [(0, 76, 1), (1, 72, 1), (2, 69, 2)]
    music("music_level2", 100, ["Am", "F", "C", "G", "Am", "F", "G", "Am", "Dm", "Am", "F", "C", "Dm", "F", "G", "Am"],
          motif([A, B, C, D, A, B, D, E, B, A, B, C, B, C, D, E]), swing=.1)
    # fase 3: tempestade, menor e mais apressada
    F = [(0, 69, .5), (.5, 72, .5), (1, 76, 1), (2.5, 74, .5), (3, 72, 1)]
    G = [(0, 74, .5), (.5, 77, .5), (1, 81, 1.5), (3, 77, 1)]
    H = [(0, 76, 1), (1, 71, 1), (2, 67, 1), (3, 71, 1)]
    I = [(0, 72, .5), (.5, 71, .5), (1, 69, 2.5)]
    music("music_level3", 126, ["Am", "Am", "Dm", "Em", "Am", "F", "Em", "Am", "Dm", "Dm", "Am", "Am", "F", "G", "Em", "Am"],
          motif([F, I, G, H, F, G, H, I, G, G, F, I, G, H, H, I]), swing=0, level=.8)

    save("crack", noise(.14, 700, 3500) * np.exp(-t_(.14) * 28) + .6 * seq(.14, [(.06, noise(.03, 1500, 5000), 1)]), .5)
    save("snap", noise(.3, 200, 2500) * np.exp(-t_(.3) * 14) + .7 * sweep(330, 90, .3, "tri") * np.exp(-t_(.3) * 9), .65)
    save("chomp", seq(.22, [(0, noise(.06, 500, 2500) * np.exp(-t_(.06) * 60), 1), (.09, noise(.08, 300, 1800) * np.exp(-t_(.08) * 40), 1),
                            (.09, sweep(220, 90, .08), .7)]), .55)
    save("zap", sweep(1200, 2400, .22, "tri") * (np.sin(2 * np.pi * 45 * t_(.22)) > 0), .3)
    trovao = np.zeros(int(2.4 * SR))
    mix(trovao, 0, noise(.35, 2000, 9000) * np.linspace(0, 1, int(.35 * SR)) ** 3 * .35)
    mix(trovao, .35, noise(.05, 1500, 9000) * np.exp(-t_(.05) * 70), 1.0)
    mix(trovao, .35, sweep(180, 45, .5) * np.exp(-t_(.5) * 5), .9)
    rolo = noise(2.0, 35, 260) * np.exp(-t_(2.0) * 2.2)
    rolo *= 1 + .6 * np.sin(2 * np.pi * 7 * t_(2.0))
    mix(trovao, .42, rolo, .9)
    save("thunder", trovao, .75)
    # chuva: ruído contínuo com pingos; o começo emenda no fim
    chuva = noise(4.0, 1500, 7000) * .35
    for at in rng.uniform(0, 4.0, 260):
        mix(chuva, at, noise(.012, 2000, 9000) * np.exp(-t_(.012) * 300), rng.uniform(.3, .9), True)
    save("rain", chuva, .3)


main()
