#!/usr/bin/env python3
"""v0.45 : musiques et bruitages du jeu, entièrement composés et synthétisés ici (aucun enregistrement,
aucune mélodie extérieure). PROPOSITION de Claude.

Musiques : sons/mus_*.xm (partitions + petits instruments calculés). Maxmod les joue sur la console.
Bruitages : sons/sfx_*.wav.

Écriture d'une mélodie : une suite de mesures séparées par « | » ; chaque note = degré de la gamme (1 à 7),
« ' » pour l'octave du dessus, « , » pour celle du dessous, « # » ou « b » pour altérer, « :n » pour la
durée en doubles croches (gardée jusqu'au changement suivant), « r » pour un silence.
Usage : musiques.py [forcer]
"""
import hashlib
import os
import struct
import sys
import wave

import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
SONS = os.path.join(RACINE, "sons")
R0 = 16744.04                          # 64 échantillons par période de do central (261,63 Hz)
rng = np.random.default_rng(1)
TAU = 2 * np.pi


# ---------------------------------------------------------------------------
# Instruments : une attaque, puis une boucle courte ; le volume suit une enveloppe
# ---------------------------------------------------------------------------
class Ins:
    def __init__(self, nom, ech, boucle=None, midi=60, taux=R0, env=((0, 64), (400, 64)), sustain=None, fade=400, vol=64):
        self.nom, self.boucle, self.midi, self.taux, self.env, self.sustain, self.fade, self.vol = nom, boucle, midi, taux, env, sustain, fade, vol
        m = np.max(np.abs(ech))
        self.ech = np.clip(np.round(ech / m * 30000), -32767, 32767).astype(np.int16)


def periodique(n, spectre, periodes=1):
    """n échantillons bouclables ; spectre : {cycles dans la boucle: amplitude}."""
    t = np.arange(n) / n
    return sum(a * np.sin(TAU * k * t + (k * 1.7 % 6.28)) for k, a in spectre.items())


def additif(harm, n_att=4096, n_boucle=256, bruit=0.0, chute=()):
    """harm : amplitudes au départ ; chute : vitesse de baisse de chaque harmonique (boucle = ce qu'il reste)."""
    N = n_att + n_boucle
    t = np.arange(N) / 64.0
    x = np.zeros(N)
    for k, a in enumerate(harm, 1):
        if k > 28: break
        d = chute[min(k - 1, len(chute) - 1)] if chute else 0
        e = np.exp(-d * np.minimum(np.arange(N), n_att) / n_att)
        x += a * e * np.sin(TAU * k * t)
    if bruit: x[:900] += bruit * rng.standard_normal(900) * np.exp(-np.arange(900) / 160)
    x[:24] *= np.linspace(0, 1, 24)
    return x, (n_att, n_boucle)


def corde(duree=0.45, amorti=0.996, brillance=0.5):
    """Karplus-Strong : corde pincée (guitare, harpe), puis une période tenue."""
    P, N = 64, int(duree * R0) // 64 * 64
    buf = rng.uniform(-1, 1, P)
    for _ in range(int((1 - brillance) * 6)): buf = (buf + np.roll(buf, 1)) / 2
    out = np.empty(N + P)
    for i in range(0, N + P, P):
        out[i:i + P] = buf
        buf = amorti * (0.5 * buf + 0.5 * np.roll(buf, 1))
    out[-P:] = out[-2 * P:-P]
    m = np.maximum(1e-3, np.abs(out[:N]).reshape(-1, P).max(1))          # le niveau est laissé à l'enveloppe
    g = np.interp(np.arange(N + P), np.arange(len(m)) * P + P / 2, 1 / np.maximum(m, .12))
    return out * g * .7, (N, P)


def ensemble(harm, periodes=128, ecarts=(-1, 0, 1), att=2000, finesse=64):
    """Plusieurs voix légèrement désaccordées (cordes, chœur, accordéon) : un écart de 1 vaut 13 centièmes
    de demi-ton sur 128 périodes. finesse : échantillons par période (32 pour les nappes, deux fois plus légères)."""
    n = periodes * finesse
    s = {}
    for e in ecarts:
        for k, a in enumerate(harm, 1):
            if k > finesse * .42: break
            c = k * periodes + e * (1 + (k > 6))
            s[c] = s.get(c, 0) + a
    b = periodique(n, s)
    x = np.concatenate([b[-att:], b])
    x[:att] *= np.linspace(0, 1, att) ** 1.2
    return x, (att, n)


scie = lambda n, p=1.0: [1 / k ** p for k in range(1, n + 1)]                              # noqa: E731
impair = lambda n, p=1.0: [(1 / k ** p if k % 2 else 0.04 / k) for k in range(1, n + 1)]   # noqa: E731


def formants(liste, n=24):
    """Amplitudes d'une voix « ah » ou « ou » autour du do central."""
    f = np.arange(1, n + 1) * 261.63
    return list(sum(g * np.exp(-((f - c) / l) ** 2) for c, l, g in liste) + 0.02)


def cloche_(ratios, n=6000):
    t = np.arange(n + 64) / R0 * 261.63
    x = sum(a * np.exp(-np.arange(n + 64) / R0 / v) * np.sin(TAU * r * t) for r, a, v in ratios)
    x[-64:] = np.sin(TAU * np.arange(64) / 64) * np.max(np.abs(x[-400:-64]))
    g = np.interp(np.arange(n + 64), [0, n], [1, 1])
    return x * g, (n, 64)


def bruit_filtre(n, bas, haut, vie):
    X = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / R0)
    X[(f < bas) | (f > haut)] = 0
    x = np.fft.irfft(X, n)
    return x / np.max(np.abs(x)) * np.exp(-np.arange(n) / R0 / vie)


def percussions():
    t = np.arange(4200) / R0
    kick = np.sin(TAU * (48 * t + 130 * .035 * (1 - np.exp(-t / .035)))) * np.exp(-t / .09); kick[:60] += .3 * rng.standard_normal(60)
    t = np.arange(3400) / R0
    snare = .55 * np.sin(TAU * (185 * t + 60 * .02 * (1 - np.exp(-t / .02)))) * np.exp(-t / .05) + .8 * bruit_filtre(3400, 900, 7800, .07)
    timb = np.sin(TAU * 98 * np.arange(9000) / R0) * np.exp(-np.arange(9000) / R0 / .3) + .45 * np.sin(TAU * 98 * 1.5 * np.arange(9000) / R0) * np.exp(-np.arange(9000) / R0 / .16)
    t = np.arange(2200) / R0
    tom = np.sin(TAU * (120 * t + 60 * .03 * (1 - np.exp(-t / .03)))) * np.exp(-t / .055)
    bois = np.sin(TAU * 880 * t) * np.exp(-t / .018) + .5 * np.sin(TAU * 1410 * t) * np.exp(-t / .01)
    enclume = sum(a * np.sin(TAU * f * np.arange(5000) / R0) * np.exp(-np.arange(5000) / R0 / v) for f, a, v in ((1230, 1, .11), (2110, .7, .08), (3350, .5, .05), (4720, .35, .03)))
    return dict(kick=kick, snare=snare, hat=bruit_filtre(1100, 5200, 8300, .016), ouvert=bruit_filtre(3600, 4600, 8300, .07),
                shaker=bruit_filtre(1500, 3500, 7500, .03) * np.minimum(1, np.arange(1500) / 350), timbale=timb, tom=tom, bois=bois,
                enclume=enclume, cymbale=bruit_filtre(11000, 2800, 8300, .3), tambourin=bruit_filtre(2200, 4000, 8300, .045) + .5 * tom * np.hanning(4400)[2200:])


def instruments():
    I = {}
    def ajoute(nom, xb, **k): I[nom] = Ins(nom, xb[0], xb[1], **k)
    dec = lambda *p: tuple(p)                                                              # noqa: E731
    ajoute("piano", additif([1, .55, .38, .22, .16, .1, .07, .05, .03, .02], 5120, 64, .05, (.6, 1.4, 2, 2.6, 3.2)),
           env=dec((0, 64), (12, 46), (60, 26), (160, 10), (320, 0)), fade=2600, vol=58)
    ajoute("boite", cloche_([(1, 1, 9), (3.01, .28, .10), (5.2, .16, .05), (8.1, .07, .02)], 4096), env=dec((0, 64), (18, 40), (70, 16), (180, 0)), fade=500, vol=50)
    ajoute("celesta", cloche_([(1, 1, 9), (2, .16, .3), (4.02, .3, .08), (7, .08, .03)], 4096), env=dec((0, 64), (20, 36), (90, 12), (200, 0)), fade=600, vol=50)
    ajoute("glas", cloche_([(.5, .5, 9), (1, .8, 9), (1.19, .4, .4), (1.5, .25, .3), (2, .5, .4), (2.66, .2, .2), (4.07, .12, .1)], 9000), env=dec((0, 64), (60, 34), (200, 10), (320, 0)), fade=200, vol=54)
    ajoute("harpe", corde(.4, .997, .4), env=dec((0, 64), (16, 40), (60, 18), (170, 0)), fade=700, vol=54)
    ajoute("guitare", corde(.45, .994, .75), env=dec((0, 64), (10, 44), (40, 24), (120, 0)), fade=1400, vol=50)
    ajoute("pizz", corde(.18, .97, .3), env=dec((0, 64), (6, 34), (18, 10), (34, 0)), fade=3000, vol=60)
    ajoute("marimba", cloche_([(1, 1, 9), (3.93, .35, .03), (9.2, .1, .01)], 2048), env=dec((0, 64), (8, 34), (26, 10), (50, 0)), fade=2000, vol=62)
    ajoute("flute", ensemble([1, .32, .16, .05, .03], 32, (0,), att=900), env=dec((0, 20), (4, 60), (10, 64), (14, 58)), sustain=3, fade=2800, vol=50)
    ajoute("clarinette", ensemble(impair(13, 1.1), 16, (0,), att=500), env=dec((0, 30), (3, 64), (9, 56)), sustain=2, fade=3600, vol=40)
    ajoute("hautbois", ensemble([.55, .8, 1, .7, .45, .3, .22, .14, .1, .06], 32, (0,), att=600), env=dec((0, 24), (4, 64), (10, 56)), sustain=2, fade=3400, vol=36)
    ajoute("violon", ensemble(scie(16, 1.05), 128, (-1, 1), att=1500), env=dec((0, 24), (6, 58), (16, 64), (22, 58)), sustain=3, fade=2600, vol=40)
    ajoute("cordes", ensemble(scie(13, 1.25), 128, (-1, 0, 1), att=1300, finesse=32), taux=R0 / 2, env=dec((0, 8), (14, 50), (30, 64)), sustain=2, fade=900, vol=40)
    ajoute("choeur", ensemble(formants([(330, 220, 1), (700, 160, .5), (1100, 200, .28), (2600, 400, .06)]), 128, (-1, 0, 1), att=1500, finesse=32), taux=R0 / 2, env=dec((0, 0), (20, 48), (40, 64)), sustain=2, fade=620, vol=46)
    ajoute("orgue", ensemble([1, .8, .3, .6, .1, .25, .05, .35, 0, .08, 0, .12, 0, 0, 0, .1], 96, (0, 1), att=500), env=dec((0, 40), (4, 64), (20, 62)), sustain=2, fade=3000, vol=36)
    ajoute("accordeon", ensemble([1, .5, .7, .35, .4, .2, .22, .1, .1, .06], 128, (-1, 1), att=900), env=dec((0, 34), (5, 64), (12, 58)), sustain=2, fade=3600, vol=36)
    ajoute("cor", ensemble([1, .7, .5, .3, .16, .1, .06, .03], 32, (0,), att=1300), env=dec((0, 20), (6, 64), (16, 54)), sustain=2, fade=2400, vol=48)
    ajoute("trompette", ensemble([.7, .85, 1, .8, .6, .45, .3, .2, .14, .1, .07, .05], 32, (0,), att=500), env=dec((0, 34), (3, 64), (9, 50)), sustain=2, fade=3600, vol=36)
    ajoute("carre", ensemble(impair(21, 1), 8, (0,), att=128), env=dec((0, 64), (8, 44), (24, 34)), sustain=2, fade=5000, vol=26)
    ajoute("basse", additif([1, .5, .25, .1, .06], 3072, 64, .02, (.1, 1.2, 2.2)), env=dec((0, 64), (10, 52), (60, 34), (140, 0)), fade=3000, vol=64)
    ajoute("contrebasse", ensemble(scie(9, 1.5), 96, (0, 1), att=350, finesse=32), taux=R0 / 2, env=dec((0, 40), (5, 64), (20, 54)), sustain=2, fade=2400, vol=54)
    for n, x in percussions().items():
        I[n] = Ins(n, x, None, env=((0, 64), (400, 64)), fade=0, vol=dict(kick=64, snare=44, hat=22, ouvert=20, shaker=26, timbale=62, tom=54, bois=34, enclume=26, cymbale=26, tambourin=30)[n])
    return I


# ---------------------------------------------------------------------------
# Écriture d'un fichier XM
# ---------------------------------------------------------------------------
def ecrire_xm(chemin, nom, bpm, vitesse, lignes, nb_canaux, grille, noms, I, boucle_motif=0):
    """grille : liste de motifs ; un motif = {(ligne, canal): (note, instrument, volume)}."""
    vide = b"\x80"
    o = b"Extended Module: " + nom.encode("ascii", "replace")[:20].ljust(20) + b"\x1a" + b"NounoursCorp".ljust(20) + struct.pack("<H", 0x104)
    ordre = bytes(range(len(grille))).ljust(256, b"\0")
    o += struct.pack("<IHHHHHHHH", 276, len(grille), boucle_motif, nb_canaux, len(grille), len(noms), 1, vitesse, bpm) + ordre
    for m in grille:
        d = b""
        for l in range(lignes):
            for c in range(nb_canaux):
                e = m.get((l, c))
                if not e: d += vide; continue
                n, i, v = e
                if n == 97: d += bytes([0x81, 97])
                else: d += bytes([0x87, n, i, 0x10 + max(0, min(64, v))])
        o += struct.pack("<IBHH", 9, 0, lignes, len(d)) + d
    for k in noms:
        s = I[k]
        o += struct.pack("<I22sBH", 263, k.encode()[:22], 0, 1)
        env = list(s.env)[:12]
        pts = b"".join(struct.pack("<HH", x, y) for x, y in env).ljust(48, b"\0")
        o += struct.pack("<I", 40) + bytes(96) + pts + bytes(48)
        typ = 1 | (2 if s.sustain is not None else 0)
        o += bytes([len(env), 0, s.sustain or 0, 0, 0, 0, 0, 0, typ, 0, 0, 0, 0, 0]) + struct.pack("<H", s.fade) + bytes(22)
        demi = 12 * np.log2(s.taux / 8363) + 60 - s.midi
        rel = int(round(demi)); fin = int(round((demi - rel) * 128))
        a, b = s.boucle or (0, 0)
        d = s.ech.astype(np.int64)
        delta = np.diff(np.concatenate([[0], d])).astype(np.int16).tobytes()
        o += struct.pack("<IIIBbBBbB22s", len(d) * 2, a * 2, b * 2, 64, max(-128, min(127, fin)), 0x10 | (1 if b else 0), 128, rel, 0, k.encode()) + delta
    open(chemin, "wb").write(o)


# ---------------------------------------------------------------------------
# De la partition aux notes
# ---------------------------------------------------------------------------
MODES = dict(majeur=(0, 2, 4, 5, 7, 9, 11), mineur=(0, 2, 3, 5, 7, 8, 10), dorien=(0, 2, 3, 5, 7, 9, 10), lydien=(0, 2, 4, 6, 7, 9, 11),
             mixolydien=(0, 2, 4, 5, 7, 9, 10), oriental=(0, 1, 4, 5, 7, 8, 10))


class Morceau:
    """Une musique : tonalité, mesures, accords, mélodie, puis des parties qui s'ajoutent canal par canal."""
    def __init__(self, nom, bpm, tonique, mode, accords, melodie, mesure=16, vitesse=6, tours=2):
        self.nom, self.bpm, self.t, self.g, self.m, self.vit, self.tours = nom, bpm, tonique, MODES[mode], mesure, vitesse, tours
        self.acc = [self.accord(a) for a in accords.split()]
        self.nb = len(self.acc)
        self.mel = [x.strip() for x in melodie.strip().strip("|").split("|")]
        assert len(self.mel) == self.nb, (nom, len(self.mel), self.nb)
        self.canaux, self.n = [], {}
        self.notes = self.lire()

    def hauteur(self, d, alt=0):
        """d : degré (1 = tonique au milieu), peut dépasser 7."""
        return self.t + 12 * ((d - 1) // 7) + self.g[(d - 1) % 7] + alt

    def accord(self, a):
        alt = 0
        if a[0] in "b#": alt = -1 if a[0] == "b" else 1; a = a[1:]
        maj = a.endswith("+"); a = a.rstrip("+")
        d = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7}[a.upper()]
        q = [self.hauteur(d), self.hauteur(d + 2), self.hauteur(d + 4)]
        if alt: q = [q[0] + alt, q[0] + alt + 4, q[0] + alt + 7]
        if maj: q[1] = q[0] + 4
        return [x - self.t for x in q]

    def lire(self):
        """[(ligne, durée, hauteur)] pour un tour de mélodie, une octave au-dessus de la tonique."""
        out, dur = [], 4
        for k, mes in enumerate(self.mel):
            p = k * self.m
            for x in mes.split():
                if ":" in x: x, d = x.split(":"); dur = int(d)
                if x != "r":
                    alt = x.count("#") - x.count("b")
                    out.append((p, dur, self.hauteur(int(x.strip("',#b")) + 7 * (x.count("'") - x.count(",")), alt) + 12))
                p += dur
            assert p == (k + 1) * self.m, "%s mesure %d : %d au lieu de %d" % (self.nom, k + 1, p - k * self.m, self.m)
        return out

    # --- parties ---------------------------------------------------------------------------------------
    def poser(self, canal, l, dur, midi, ins, vol):
        n = midi - 11
        if not 1 <= n <= 96: return
        self.n[l, canal] = (n, ins, vol)
        self.fin = getattr(self, "fin", [])
        self.fin.append((l + dur, canal))

    def canal(self): self.canaux.append(len(self.canaux)); return len(self.canaux) - 1

    def par_tour(self, tours):
        return [t for t in range(self.tours) if tours is None or t in tours]

    def chant(self, ins, vol=64, octave=0, tours=None, tierce=None, vol2=36, retard=0, mesures=None):
        """La mélodie ; tierce=instrument : une seconde voix, sur la note de l'accord juste en dessous."""
        c = self.canal(); c2 = self.canal() if tierce else None
        for t in self.par_tour(tours):
            for (l, d, h) in self.notes:
                k = l // self.m
                if mesures and k not in mesures: continue
                L = l + t * self.nb * self.m + retard
                if L >= self.tours * self.nb * self.m: continue
                fort = 0 if l % self.m == 0 else -4 if l % 4 == 0 else -8
                self.poser(c, L, d, h + 12 * octave, ins, vol + fort)
                if tierce and d >= 2:
                    choix = [self.t + 12 * o + n for o in range(-1, 3) for n in self.acc[k] if 3 <= h - (self.t + 12 * o + n) <= 9]
                    if choix: self.poser(c2, L, d, max(choix) + 12 * octave, tierce, vol2 + fort)
        return self

    def nappe(self, ins, vol=36, octave=0, tours=None, voix=3, tenue=1):
        """Des accords tenus, en gardant les voix proches d'un accord à l'autre."""
        cs = [self.canal() for _ in range(voix)]
        prec = None
        for t in self.par_tour(tours):
            for k, a in enumerate(self.acc):
                if k % tenue and self.acc[k] == self.acc[k - 1]: continue
                h = sorted(self.t + n for n in a)
                if voix == 2: h = [h[0], h[1]] if abs(h[2] - h[0]) != 7 else [h[1], h[2]]
                if prec:
                    cand = []
                    for r in range(3):
                        for o in (-12, 0, 12):
                            q = sorted([x + (12 if i < r else 0) + o for i, x in enumerate(h)])
                            cand.append((sum(abs(x - y) for x, y in zip(q, prec)) + abs(sum(q) / len(q) - self.t - 5) * .6, q))
                    h = min(cand)[1]
                prec = h
                for c, x in zip(cs, h): self.poser(c, (t * self.nb + k) * self.m, self.m, x + 12 * octave, ins, vol)
        return self

    def arpege(self, ins, motif, pas=2, vol=40, octave=0, tours=None, accent=6):
        """motif : indices dans l'accord (0 fondamentale, 1 tierce, 2 quinte, 3 octave…) ; '.' = silence."""
        c = self.canal(); M = motif.split()
        for t in self.par_tour(tours):
            for k, a in enumerate(self.acc):
                for j in range(self.m // pas):
                    x = M[j % len(M)]
                    if x == ".": continue
                    i = int(x)
                    self.poser(c, (t * self.nb + k) * self.m + j * pas, pas, self.t + a[i % 3] + 12 * (i // 3) + 12 * octave, ins, vol + (accent if j == 0 else 0))
        return self

    def basse(self, ins, motif, vol=56, octave=-1, tours=None):
        """motif : « indice:durée » sur une mesure ; indices 0, 1, 2 de l'accord, -1 = quinte du dessous."""
        c = self.canal()
        for t in self.par_tour(tours):
            for k, a in enumerate(self.acc):
                p = 0
                for x in motif.split():
                    i, d = x.split(":"); d = int(d)
                    if i != "r":
                        i = int(i); h = a[2] - 12 if i == -1 else a[i % 3] + 12 * (i // 3)
                        r = a[0] % 12 - (12 if a[0] % 12 > 7 else 0) - a[0]          # fondamentale près de la tonique
                        self.poser(c, (t * self.nb + k) * self.m + p, d, self.t + h + r + 12 * octave, ins, vol - (0 if p == 0 else 6))
                    p += d
        return self

    def accords_(self, ins, motif, vol=34, octave=0, tours=None):
        """Accords plaqués aux « x » du motif (une case = une double croche)."""
        cs = [self.canal() for _ in range(2)]
        for t in self.par_tour(tours):
            for k, a in enumerate(self.acc):
                h = sorted(((n + 5) % 12) - 5 for n in a[1:])
                for j, x in enumerate(motif):
                    if x == "x":
                        for c, n in zip(cs, h): self.poser(c, (t * self.nb + k) * self.m + j, 2, self.t + n + 12 * octave, ins, vol)
        return self

    def rythme(self, tours=None, dernier=None, **motifs):
        """kick="x...x...", … ; un motif de 1 mesure ou plus ; X = accentué, x = normal, o = doux."""
        paires = {}
        for nom, m in motifs.items():
            c = self.canal()
            for t in self.par_tour(tours):
                for l in range(self.nb * self.m):
                    x = m[l % len(m)]
                    if x in "xXo": self.n[l + t * self.nb * self.m, c] = (49, nom, {"X": 64, "x": 48, "o": 28}[x])
        return self

    def ecrire(self, I):
        total = self.tours * self.nb * self.m
        lig = self.m * (4 if self.m == 16 else 4)
        for (l, c) in getattr(self, "fin", []):                      # fin de chaque note, si rien ne la suit
            if l < total and (l, c) not in self.n: self.n[l, c] = (97, None, 0)
        noms = []
        for (_, i, _) in self.n.values():
            if i and i not in noms: noms.append(i)
        grille = [{} for _ in range(total // lig)]
        for (l, c), (n, i, v) in self.n.items():
            grille[l // lig][l % lig, c] = (n, noms.index(i) + 1 if i else 0, v * I[i].vol // 64 if i else 0)
        assert len(self.canaux) <= 14, (self.nom, len(self.canaux))
        p = os.path.join(SONS, "mus_%s.xm" % self.nom)
        ecrire_xm(p, self.nom, self.bpm, self.vit, lig, max(2, (len(self.canaux) + 1) // 2 * 2), grille, noms, I)
        return p


# ---------------------------------------------------------------------------
# Les partitions
# ---------------------------------------------------------------------------
AUBE = """5,:4 1 2 3 | 2:8 5, | 6,:4 1 3 5 | 4:12 3:4 | 3:4 5 1' 7:2 6 | 5:8 2 | 4:4 6 5 4 | 2:12 r:4
 | 1':6 7:2 6:4 5 | 5:8 3 | 6:6 5:2 4:4 3 | 3:8 1 | 4:4 5 6 1' | 1':4 5:8 3:4 | 2:4 4 6 4 | 5:12 r:4"""
AUBE_ACC = "I V vi IV I V IV V vi iii IV I IV I ii V"


def morceaux():
    M = []
    def m(*a, **k): M.append(Morceau(*a, **k)); return M[-1]
    # Le thème du jeu (« l'Aube ») : écran titre, puis ses versions tristes et victorieuses
    x = m("titre", 84, 62, "majeur", AUBE_ACC, AUBE)
    x.chant("flute", 58, tours=[0]).chant("violon", 60, tours=[1], tierce="cor", vol2=40).arpege("harpe", "0 1 2 3 4 3 2 1", 2, 38, -0)
    x.nappe("cordes", 26, -1).basse("contrebasse", "0:8 2:8", 46, -1).rythme(tours=[1], timbale="x.......o.......")
    x = m("triste", 58, 62, "majeur", "vi V vi IV vi V ii V vi iii IV vi IV I ii V", AUBE.replace("5,:4 1 2 3 |", "r:4 1 2 3 |"))
    x.chant("piano", 60, tours=[0]).chant("violon", 50, tours=[1]).arpege("piano", "0 2 4 2", 4, 34, -1).nappe("cordes", 22, 0, tours=[1])
    x.basse("contrebasse", "0:16", 36, -1, tours=[1])
    x = m("espoir", 92, 64, "majeur", AUBE_ACC, AUBE)
    x.chant("violon", 58, tours=[0], tierce="flute", vol2=36).chant("cor", 60, tours=[1], tierce="violon", vol2=44).arpege("harpe", "0 2 3 4 5 4 3 2", 2, 40)
    x.nappe("cordes", 32).nappe("choeur", 26, tours=[1], voix=2).basse("contrebasse", "0:6 0:2 2:8", 48).rythme(timbale="x.....o.x.......", cymbale="x" + "." * 127)
    # Lieux
    x = m("ecole", 112, 67, "majeur", "I IV I V I IV V I vi ii V I IV I V I",
          """1:2 3 5:4 3:2 5 1':4 | 6:4 4 6:2 5 4:4 | 5:4 3 1:2 2 3:4 | 2:12 r:4 | 1:2 3 5:4 3:2 5 1':4 | 6:4 1' 6:2 5 4:4 | 5:2 4 3 2 5:4 7, | 1:12 r:4
           | 6:3 6:1 5:4 3 1 | 2:4 4 6:8 | 5:3 5:1 4:4 2 7, | 1:4 3 5:8 | 6:4 1' 6 4 | 5:4 3 5:8 | 4:2 3 2 1 7,:4 2 | 1:12 r:4""")
    x.chant("clarinette", 58, tours=[0]).chant("flute", 56, tours=[1], tierce="clarinette", vol2=38).accords_("pizz", "..x...x...x...x.", 40, 0)
    x.basse("pizz", "0:4 r:4 -1:4 r:4", 58, -1).rythme(tours=[1], bois="x...o...x...o.o.", shaker="..o...o...o...o.")
    x = m("maison", 96, 65, "majeur", "I iii IV I ii V I V vi iii IV I ii V I I",
          """3:4 5 1' | 7:8 5:4 | 6:4 4 1 | 3:12 | 4:4 2 6 | 5:6 4:2 2:4 | 3:8 1:4 | 2:12 | 6:4 1' 6 | 5:8 3:4 | 4:4 6 1' | 5:12 | 4:6 3:2 2:4 | 7,:4 2 5 | 1:12 | 1:8 r:4""", mesure=12)
    x.chant("celesta", 60, tours=[0]).chant("hautbois", 52, tours=[1], tierce="celesta", vol2=40).accords_("harpe", "....x...x...", 34)
    x.basse("pizz", "0:4 r:8", 56, -1).nappe("cordes", 18, tours=[1], voix=2)
    x = m("prison", 66, 57, "mineur", "i i VI VI iv iv V+ V+ i VI iv i iv VI V+ i",
          """1:8 2:4 3 | 2:4 1:12 | 6,:8 1:4 3 | 1:16 | 4:8 3:4 1 | 2:4 1 6,:8 | 7#,:8 2 | 5,:16 | 5:8 4:4 3 | 3:4 1:12 | 1:8 4:4 6 | 5:16 | 4:4 3 2 1 | 6,:8 3 | 2:4 5 7#,:8 | 1:16""")
    x.chant("choeur", 52, tours=[0]).chant("hautbois", 46, tours=[1]).nappe("choeur", 24, -1, voix=2).basse("contrebasse", "0:16", 48, -1)
    x.arpege("glas", "0 . . . . . . .", 2, 34, 0).rythme(timbale="x.....o........." + "." * 16)
    x = m("village", 100, 60, "majeur", "I V vi iii IV I IV V I V IV I IV I V I",
          """5:4 3:2 4 5:4 1' | 7:4 5:2 6 7:8 | 1':4 6 5:2 6 3:4 | 5:12 r:4 | 4:4 6 1' 6 | 5:6 4:2 3:4 1 | 4:4 3:2 2 4:4 6 | 5:12 r:4
           | 5:4 3:2 4 5:4 1' | 7:4 5:2 6 7:8 | 1':4 2':2 1' 6:4 4 | 5:12 r:4 | 4:4 6 2':2 1' 6:4 | 5:6 3:2 1:4 3 | 2:4 3:2 4 2:4 7, | 1:12 r:4""")
    x.chant("flute", 58, tours=[0]).chant("violon", 52, tours=[1], tierce="flute", vol2=36).arpege("guitare", "0 2 3 2 4 2 3 2", 2, 42, 0)
    x.basse("basse", "0:6 0:2 -1:8", 54).rythme(tours=[1], tambourin="....x.......x...", shaker="o.o.o.o.o.o.o.o.")
    x = m("moissons", 108, 62, "majeur", "I I IV I I IV V V I iii IV I IV V I I",
          """5,:2 1 3 5:4 3:2 | 5:2 6 5 3:4 1:2 | 4:2 6 4 1':4 6:2 | 5:6 3 | 5,:2 1 3 5:4 3:2 | 6:2 5 4 6:4 4:2 | 2:2 3 4 5:4 2:2 | 5:10 r:2
           | 1':4 5:2 3 5 1' | 7:2 6 5 3:4 5:2 | 6:2 1' 6 4:4 6:2 | 5:6 3 | 4:2 3 4 6:4 1':2 | 7:2 6 5 2':4 7:2 | 1':6 5:2 3 5 | 1':10 r:2""", mesure=12)
    x.chant("violon", 56, tours=[0]).chant("accordeon", 54, tours=[1], tierce="violon", vol2=36).accords_("guitare", "....x.....x.", 42).arpege("guitare", "0 . . 2 . .", 2, 44, -0)
    x.basse("basse", "0:6 -1:6", 56).rythme(tambourin="....o.....x.", kick="x.....x.....", tours=[1])
    x = m("nuit", 80, 64, "mineur", "i VI III VII i iv VI V+ VI VII i i iv VI V+ i",
          """5:6 4:2 3:4 1 | 3:12 1:4 | 5:6 4:2 3:4 5 | 4:12 r:4 | 5:4 1' 7 5 | 6:4 4:12 | 3:4 4 6 3 | 2:12 r:4 | 1':8 6:4 3 | 2':4 7 4:8 | 3:4 5 1':8 | 5:12 r:4 | 6:4 5:2 4 1:4 4 | 3:8 1 | 2:4 5 7#,:8 | 1:12 r:4""")
    x.chant("flute", 54, tours=[0]).chant("violon", 46, tours=[1], tierce="flute", vol2=32).arpege("harpe", "0 2 3 4 5 4 3 2", 2, 38).nappe("cordes", 22, -1)
    x.basse("contrebasse", "0:16", 40).arpege("celesta", ". . . 5 . . . 4", 2, 24, 0)
    x = m("eau", 72, 58, "lydien", "I II I II vi iii II V I II I II vi iii II I",
          """3:6 5:2 7:8 | 6:6 4:2 2:8 | 5:6 7:2 3':8 | 2':8 6 | 1':4 6 3:8 | 7:4 5 3:8 | 6:4 4 2 6 | 5:12 r:4 | 1':8 7:4 5 | 6:4 2':12 | 3':4 2' 7 5 | 4:12 r:4 | 3:4 6 1':8 | 7:6 5:2 3:8 | 4:4 6 2':8 | 1':12 r:4""")
    x.chant("celesta", 56, tours=[0]).chant("flute", 50, tours=[1], tierce="celesta", vol2=34).arpege("harpe", "0 1 2 3 4 5 4 3 2 3 4 5 4 3 2 1", 1, 30)
    x.nappe("choeur", 24, 0, voix=2).nappe("cordes", 20, -1, voix=2).basse("basse", "0:16", 44)
    x = m("forge", 104, 60, "mineur", "i i VII VII VI VI V+ V+ i i VII VII VI iv V+ i",
          """1:6 1:2 3:4 5 | 5:6 4:2 3:8 | 4:6 4:2 2:4 7, | 2:12 r:4 | 1:4 3 6 3 | 6:6 5:2 3:4 1 | 2:4 4 5 2 | 7#,:12 r:4 | 1':6 1':2 7:4 5 | 5:4 3 5:8 | 7:6 6:2 4:4 2 | 4:12 r:4 | 6:4 5 3 1 | 4:4 6 1':8 | 7#:4 5 2 4 | 1:12 r:4""")
    x.chant("cor", 60, tours=[0]).chant("trompette", 50, tours=[1], tierce="cor", vol2=42).arpege("marimba", "0 0 2 0 3 0 2 1", 2, 44)
    x.nappe("cordes", 20, 0, tours=[1]).basse("contrebasse", "0:4 0:4 -1:4 0:4", 56).rythme(enclume="....x.......x.o.", kick="x.....x.x.......", tom="..o.....o...o...")
    x = m("ciel", 92, 63, "majeur", "I IV V IV I IV ii V vi IV I V IV V I I",
          """1:4 5:8 3:4 | 6:8 4:4 6 | 5:4 2':8 7:4 | 1':8 6 | 5:4 1':8 3':4 | 2':2 1' 6:4 4:8 | 2:4 4 6 1' | 7:12 r:4 | 1':4 3':8 1':4 | 6:8 1' | 5:4 1' 3:8 | 2:4 5:12 | 4:4 6 1' 2' | 2':8 7 | 1':12 5:4 | 1':12 r:4""")
    x.chant("flute", 58, tours=[0]).chant("violon", 54, tours=[1], tierce="flute", vol2=38).arpege("harpe", "0 2 3 5 4 3 2 1", 2, 36).nappe("cordes", 28)
    x.basse("basse", "0:6 2:2 0:8", 50).rythme(tours=[1], shaker="o.oxo.oxo.oxo.ox", kick="x.......x.......")
    x = m("desert", 88, 62, "oriental", "I II I I I II vii I I iv II I iv II vii I",
          """5:4 6:2 5 4 3 4:4 | 2:8 4:2 3 2:4 | 3:2 4 5:4 3:2 2 1:4 | 1:12 r:4 | 1':4 7:2 6 5:4 3 | 6:6 5:2 4:4 2 | 4:4 3:2 2 7,:4 2 | 1:12 r:4
           | 5:2 6 7:4 1':8 | 6:2 5 4:4 1':8 | 2':4 1':2 7 6:4 4 | 5:12 r:4 | 4:4 6 5:2 4 1:4 | 2:4 4 6:8 | 4:2 3 2:4 7, 2 | 1:12 r:4""")
    x.chant("hautbois", 56, tours=[0]).chant("clarinette", 54, tours=[1], tierce="hautbois", vol2=32).arpege("guitare", "0 . 2 0 . 2 3 2", 2, 40, -1)
    x.nappe("cordes", 20, -1, voix=2).basse("contrebasse", "0:16", 44).rythme(tom="x..o..x.o..o..o.", tambourin="....o.......o.o.", bois="..............o.", tours=None)
    x = m("neige", 76, 69, "majeur", "I V ii vi IV I ii V I iii IV I IV V I I",
          """3':4 2' 1' 5 | 7:8 5 | 6:4 1' 2' 6 | 1':12 r:4 | 6:4 1' 4' 1' | 3':8 5 | 4:4 6 2':8 | 7:12 r:4 | 5:4 1' 3' 5' | 5':4 3' 7:8 | 1':4 6 4 6 | 5:12 r:4 | 6:4 1' 2':2 1' 6:4 | 7:4 2' 5:8 | 1':12 5:4 | 1':12 r:4""")
    x.chant("boite", 58, -1, tours=[0]).chant("violon", 40, -1, tours=[1], tierce="boite", vol2=44).arpege("celesta", "0 2 4 2 3 2 4 2", 2, 26, -1).nappe("cordes", 26, -1)
    x.basse("contrebasse", "0:16", 36, -2)
    x = m("jungle", 108, 55, "dorien", "i IV i IV i IV VII i III VII i IV III IV VII i",
          """1:2 r 3 4 5:4 r:2 5 | 6:2 r 5 4 r 1 4:4 | 5:2 r 7 5 4 3 1:4 | 4:4 6, 1:8 | 1:2 r 3 4 5:4 r:2 5 | 6:2 r 1' 6 r 5 4:4 | 7:2 r 5 4 2 4 7,:4 | 1:12 r:4
           | 7:4 5:2 3 r 5 7:4 | 2':4 7:2 4 r 2 4:4 | 5:2 4 3 1 3:4 5 | 6:12 r:4 | 7:4 5:2 3 r 5 7:4 | 6:2 5 4 6 1':8 | 7:2 4 2 4 5 4 2:4 | 1:12 r:4""")
    x.chant("marimba", 62, tours=[0]).chant("clarinette", 52, tours=[1], tierce="marimba", vol2=46).arpege("marimba", "0 2 . 0 3 . 2 .", 2, 34, 0)
    x.basse("basse", "0:6 0:4 -1:6", 60).rythme(tom="x..o..o.x..o.o..", shaker="o.xoo.xoo.xoo.xo", bois="....x.......x.o.", kick="x.........x.....")
    x = m("labo", 116, 64, "mineur", "i i VI V+ i iv V+ i VI III iv V+ VI iv V+ i",
          """1:2 3 5 3 7# 5 3 5 | 1:2 3 5 1' 7#:4 5 | 6:2 3 1 3 6:4 1' | 7#:2 5 2 5 4:4 2 | 1:2 3 5 3 7# 5 3 5 | 4:2 6 1' 6 4:4 1 | 2:2 4 5 7# 2':4 7# | 1':12 r:4
           | 3':4 1':2 6 1':8 | 7:4 5:2 3 5:8 | 1':4 6:2 4 6:8 | 7#:4 5:2 2 5:8 | 1':2 6 3 6 1' 6 3:4 | 1':2 6 4 6 1' 6 4:4 | 7#:2 5 2 5 4 2 7#,:4 | 1:12 r:4""")
    x.chant("carre", 56, tours=[0]).chant("clarinette", 54, tours=[1], tierce="carre", vol2=40).accords_("pizz", "..x..x....x..x..", 40).nappe("choeur", 14, 0, tours=[1], voix=2)
    x.basse("pizz", "0:4 0:2 r:2 -1:4 0:4", 60, -1).rythme(hat="x.o.x.o.x.o.x.oo", bois="..o...x...o...x.", kick="x.......x.......")
    x = m("chateau", 92, 60, "mineur", "i VI iv V+ i bII V+ i VI III iv V+ i bII V+ i",
          """5:4 1':8 | 6:4 3:8 | 4:4 6 1' | 7#:8 5:4 | 3':4 2' 1' | 2'b:8 6:4 | 7#:4 2' 5 | 1':12 | 3':8 1':4 | 7:4 5:8 | 6:4 4 1' | 7#:12 | 5:4 3 1 | 2b:4 4 6 | 5:4 4 2 | 1:12""", mesure=12)
    x.chant("orgue", 54, tours=[0]).chant("violon", 46, tours=[1], tierce="orgue", vol2=38).accords_("orgue", "....x...x...", 28, -1).nappe("choeur", 26, -1, tours=[1], voix=2)
    x.basse("contrebasse", "0:4 0:4 2:4", 56).rythme(timbale="x.......o...", cymbale="x" + "." * 191)
    x = m("masques", 138, 62, "mineur", "i i iv V+ i VI V+ i iv i V+ i iv i V+ i",
          """5:4 1' 3' | 2':4 1' 5 | 6:4 1' 4' | 5':4 2':8 | 1':4 5 3 | 6:4 3 1' | 7#:4 5 2' | 5:8 r:4 | 4':4 3':2 2' 1':4 | 3':4 2':2 1' 5:4 | 2':4 1':2 7# 2':4 | 1':8 5:4 | 6:4 1' 4' | 3':4 1' 5 | 7#:4 2' 5 | 1':8 r:4""", mesure=12)
    x.chant("accordeon", 58, tours=[0]).chant("clarinette", 54, tours=[1], tierce="accordeon", vol2=42).accords_("accordeon", "....x...x...", 26, 0).accords_("pizz", "....x...x...", 34, 0)
    x.basse("contrebasse", "0:4 r:8", 60).rythme(tours=[1], tambourin="....x...x.o.", kick="x...........").arpege("boite", "3 . 4 . 5 .", 2, 20, 1, tours=[1])
    x = m("mystere", 70, 66, "mineur", "i i bII i VI iv V+ i i bII VII i VI iv V+ i",
          """5:12 4:4 | 3:4 1:12 | 2b:8 4:4 6 | 5:16 | 3:8 6:4 5 | 4:12 1:4 | 2:8 7#, | 1:16 | 1':8 7:4 5 | 6:12 4:4 | 4:4 7 2':8 | 1':16 | 6:8 3 | 4:4 6 1':8 | 7#:12 5:4 | 1:16""")
    x.chant("celesta", 50, tours=[0]).chant("choeur", 46, tours=[1]).arpege("harpe", "0 . 2 . 4 . 5 .", 2, 34).nappe("cordes", 24, -1).basse("contrebasse", "0:16", 42)
    # Combats
    x = m("combat", 152, 64, "mineur", "i VI VII i i VI VII V+ iv i iv V+ VI VII i i",
          """5:2 5 1':4 7:2 5 4 5 | 6:4 3 1':2 7 6:4 | 4:2 4 7:4 2':2 7 4:4 | 5:12 r:4 | 3':4 2':2 1' 7 5 1':4 | 1':2 7 6:4 3 6 | 7:4 2' 4':2 2' 7:4 | 7#:12 r:4
           | 1':6 6:2 4:4 6 | 5:6 3:2 1:4 5 | 6:2 5 4:4 1' 6 | 7#:4 2' 5:8 | 3':4 1' 6:2 1' 3':4 | 4':4 2' 7:2 2' 4':4 | 5':6 3':2 1':4 5 | 1':12 r:4""")
    x.chant("violon", 58, tours=[0]).chant("trompette", 54, tours=[1], tierce="violon", vol2=44).arpege("carre", "0 2 3 2 0 2 3 4", 2, 30).nappe("cordes", 24, 0, tours=[1], voix=2)
    x.basse("basse", "0:2 0:2 3:2 0:2 0:2 0:2 2:2 3:2", 60).rythme(kick="x.....x.x.......", snare="....X.......X..o", hat="x.o.x.o.x.o.x.o.", cymbale="x" + "." * 127)
    x = m("boss", 160, 60, "mineur", "i bII i V+ VI VII i V+ iv i bII V+ VI iv V+ i",
          """1':2 1' r 1' 7 1' 3':4 | 2'b:2 2'b r 6 4 6 2'b:4 | 1':2 5 3 5 1' 3' 5':4 | 4':4 2' 7#:8 | 6:2 1' 3':4 1':2 6 3:4 | 7:2 2' 4':4 2':2 7 4:4 | 5:2 1' 3' 5' 3':4 1' | 7#:12 r:4
           | 4':6 3':2 1':4 6 | 3':6 2':2 1':4 5 | 2'b:6 1':2 6:4 4 | 2':4 7# 5:8 | 3':8 6:4 1' | 4':8 1':4 4' | 5':4 4' 2' 7# | 1':12 r:4""")
    x.chant("trompette", 58, tours=[0]).chant("violon", 60, tours=[1], tierce="trompette", vol2=44).arpege("cordes", "0 0 2 0 1 0 2 1", 2, 36, 0).nappe("choeur", 30, 0, voix=2)
    x.basse("basse", "0:2 0:2 0:2 3:2 0:2 0:2 2:2 1:2", 64).rythme(kick="x..x..x.x..x....", snare="....X.......X.oo", timbale="x...............", hat="x.x.x.x.x.x.x.x.", cymbale="x" + "." * 63)
    # Fins de combat
    x = m("victoire", 120, 60, "majeur", "I IV V I IV V I I",
          """5,:2 1 3 5:6 3:2 5 | 6:4 4 6 1' | 7:2 5 7 2':10 | 1':12 r:4 | 6:4 1':2 6 4:4 6 | 5:4 2' 7 5 | 1':6 5:2 3:4 5 | 1':12 r:4""")
    x.chant("trompette", 52, tours=[0], tierce="cor", vol2=46).chant("flute", 54, tours=[1], tierce="clarinette", vol2=38).arpege("harpe", "0 1 2 3", 2, 36).nappe("cordes", 26, voix=2)
    x.basse("basse", "0:4 0:4 -1:4 0:4", 56).rythme(kick="x.......x.......", snare="....o..o....o.o.", tambourin="..x...x...x...x.")
    x = m("defaite", 60, 57, "mineur", "i VI iv V+", "5:6 4:2 3:4 1 | 3:8 1 | 4:4 3 2 1 | 7#,:16", tours=1)
    x.chant("piano", 56).chant("violon", 34).nappe("cordes", 26).basse("contrebasse", "0:16", 44)
    return M


# ---------------------------------------------------------------------------
# Bruitages
# ---------------------------------------------------------------------------
def bruitages():
    F = 16000
    T = lambda d: np.arange(int(d * F)) / F                                                # noqa: E731
    env = lambda t, v, a=.004: np.minimum(1, t / a) * np.exp(-t / v)                       # noqa: E731
    def balayage(d, f0, f1, v, h=(1, .3, .1)):
        t = T(d); f = f0 * (f1 / f0) ** (t / d); p = TAU * np.cumsum(f) / F
        return sum(a * np.sin(k * p) for k, a in enumerate(h, 1)) * env(t, v)
    def souffle(d, bas, haut, v, a=.01):
        n = int(d * F); X = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / F); X[(f < bas) | (f > haut)] = 0
        x = np.fft.irfft(X, n); return x / np.max(np.abs(x)) * env(T(d), v, a)
    def notes(l, pas, v, h=(1, .25, .12), fin=.35):
        x = np.zeros(int((pas * len(l) + fin) * F))
        for i, n in enumerate(l):
            t = T(fin); o = int(i * pas * F); y = sum(a * np.sin(TAU * k * 440 * 2 ** ((n - 69) / 12) * t) for k, a in enumerate(h, 1)) * env(t, v)
            x[o:o + len(y)] += y
        return x
    def plus(*xs):
        n = max(map(len, xs)); return sum(np.pad(x, (0, n - len(x))) for x in xs)
    t = T(.05)
    return dict(
        curseur=(.35, notes([79], .02, .02, fin=.06)), valider=(.5, notes([76, 83], .05, .05, fin=.14)), retour=(.45, notes([76, 69], .05, .045, fin=.12)),
        voix=(.3, (np.sin(TAU * 440 * t) + .5 * np.sin(TAU * 880 * t) + .25 * np.sin(TAU * 1320 * t)) * np.hanning(len(t))),
        coffre=(.7, plus(souffle(.12, 200, 1500, .04), np.pad(notes([67, 71, 74, 79, 83], .07, .12), (1600, 0)))),
        objet=(.6, notes([72, 76, 79, 84], .06, .11)), souvenir=(.6, notes([81, 85, 88, 93, 97], .08, .2, (1, 0, .3, .1), .6)),
        porte=(.5, plus(souffle(.35, 150, 900, .12, .05), balayage(.2, 150, 90, .07))), saut=(.45, balayage(.18, 260, 720, .09)),
        bond=(.6, plus(balayage(.16, 420, 110, .05), souffle(.08, 400, 4000, .02))), frappe=(.75, plus(souffle(.18, 500, 7000, .035), balayage(.2, 210, 55, .07, (1, .5, .3)))),
        parfait=(.65, plus(souffle(.15, 900, 7600, .04), notes([88, 95], .04, .08, fin=.22))), rate=(.45, notes([62, 58], .09, .07, (1, .5, .4, .3), .18)),
        aie=(.7, plus(balayage(.25, 330, 90, .09, (1, .6, .5, .3)), souffle(.1, 300, 3000, .03))), pare=(.6, plus(notes([90], .01, .06, (1, .4, .5, .3), .2), souffle(.05, 2000, 7800, .012))),
        sort=(.6, plus(balayage(.5, 300, 1500, .2, (1, .2, .4)), souffle(.5, 2500, 7800, .16, .1) * .4)), soin=(.55, notes([72, 79, 84, 88], .09, .22, (1, .1, .15), .5)),
        ennemi_ko=(.65, plus(balayage(.55, 500, 50, .2, (1, .6, .4, .2)), souffle(.5, 200, 2500, .14) * .5)), fuite=(.45, plus(*[np.pad(souffle(.05, 300, 2500, .012), (int(k * .07 * F), 0)) for k in range(5)])),
        niveau=(.65, notes([67, 72, 76, 79, 84], .075, .16, (1, .5, .3, .15), .5)), reussi=(.65, notes([72, 76, 79, 84, 79, 84], .08, .14, (1, .35, .15), .4)),
        erreur=(.5, notes([55, 54], .12, .1, (1, .7, .6, .5, .3), .22)), alerte=(.65, notes([84, 78, 84], .09, .07, (1, .6, .5, .4), .2)),
        portail=(.6, plus(balayage(.8, 180, 1400, .35, (1, .3, .2)), souffle(.8, 1500, 7000, .3, .25) * .5)), pousser=(.55, souffle(.28, 80, 700, .11, .03)),
        ble=(.4, souffle(.12, 2200, 7800, .035, .015)), grondement=(.8, souffle(.9, 30, 240, .32, .05)), eclair=(.7, plus(souffle(.6, 200, 7000, .13), balayage(.5, 120, 40, .2))),
        masque=(.55, plus(notes([74, 81, 86], .05, .09, (1, 0, .4), .3), souffle(.15, 3000, 7800, .05) * .4)), clic=(.5, souffle(.03, 900, 5000, .006, .001)),
        elan=(.7, plus(balayage(.7, 200, 1200, .4, (1, .5, .4, .2)), notes([79, 84, 91], .16, .2, fin=.4))), cristal=(.55, notes([84, 91, 96, 103], .1, .3, (1, 0, .25, .1), .7)))


def ecrire_wav(nom, x, vol, taux=16000):
    x = x / np.max(np.abs(x)) * vol
    f = min(200, len(x)); x[-f:] *= np.linspace(1, 0, f)
    with wave.open(os.path.join(SONS, nom + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(1); w.setframerate(taux)          # 8 bits : ils restent tous en mémoire
        w.writeframes((np.round(x * 126) + 128).astype(np.uint8).tobytes())


def main():
    os.makedirs(SONS, exist_ok=True)
    marque = os.path.join(RACINE, "source", "gen", "musiques.empreinte")
    h = hashlib.sha1(open(__file__, "rb").read()).hexdigest()
    noms = os.listdir(SONS)
    if "forcer" not in sys.argv and os.path.exists(marque) and open(marque).read() == h and any(n.startswith("mus_") for n in noms) and any(n.startswith("sfx_") for n in noms): return
    I = instruments()
    for m in morceaux():
        p = m.ecrire(I)
        print("  musique : %-10s %2d canaux, %3d Ko" % (m.nom, len(m.canaux), os.path.getsize(p) // 1024))
    for n, (v, x) in bruitages().items(): ecrire_wav("sfx_" + n, x, v)
    open(marque, "w").write(h)


if __name__ == "__main__":
    main()
