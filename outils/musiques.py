#!/usr/bin/env python3
"""Musiques et bruitages du jeu : les partitions sont écrites ici (aucune mélodie extérieure).
PROPOSITION de Claude.

v0.46 : les musiques sont jouées par de vrais instruments enregistrés (outils/orchestre.py) et lues en
continu par la console (nitrofs/musique/*.son). Bruitages : sons/sfx_*.wav.

Écriture d'une mélodie : une suite de mesures séparées par « | » ; chaque note = degré de la gamme (1 à 7),
« ' » pour l'octave du dessus, « , » pour celle du dessous, « # » ou « b » pour altérer, « :n » pour la
durée en doubles croches (gardée jusqu'au changement suivant), « r » pour un silence.
Usage : musiques.py [forcer]
"""
import hashlib
import json
import os
import sys
import wave

import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
SONS = os.path.join(RACINE, "sons")
MUSIQUE = os.path.join(RACINE, "nitrofs", "musique")
rng = np.random.default_rng(1)
TAU = 2 * np.pi


# ---------------------------------------------------------------------------
# De la partition aux notes
# ---------------------------------------------------------------------------
MODES = dict(majeur=(0, 2, 4, 5, 7, 9, 11), mineur=(0, 2, 3, 5, 7, 8, 10), dorien=(0, 2, 3, 5, 7, 9, 10), lydien=(0, 2, 4, 6, 7, 9, 11),
             mixolydien=(0, 2, 4, 5, 7, 9, 10), oriental=(0, 1, 4, 5, 7, 8, 10))


class Morceau:
    """Une musique : tonalité, mesures, accords, mélodie, puis des parties qui s'ajoutent canal par canal."""
    def __init__(self, nom, bpm, tonique, mode, accords, melodie, mesure=16, tours=2, souple=0, salle=(2.2, .3), niveau=.15, vibre=True):
        self.nom, self.bpm, self.t, self.g, self.m, self.tours = nom, bpm, tonique, MODES[mode], mesure, tours
        self.souple, self.salle, self.niveau, self.vibre = souple, salle, niveau, vibre
        self.acc = [self.accord(a) for a in accords.split()]
        self.nb = len(self.acc)
        self.mel = [x.strip() for x in melodie.strip().strip("|").split("|")]
        assert len(self.mel) == self.nb, (nom, len(self.mel), self.nb)
        self.parties = []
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
    def partie(self, ins, role, retard=0):
        self.parties.append(dict(ins=ins, role=role, notes=[], retard=retard))
        return self.parties[-1]["notes"]

    def par_tour(self, tours):
        return [t for t in range(self.tours) if tours is None or t in tours]

    def chant(self, ins, vol=64, octave=0, tours=None, tierce=None, vol2=36, mesures=None):
        """La mélodie ; tierce=instrument : une seconde voix, sur la note de l'accord juste en dessous."""
        c = self.partie(ins, "chant"); c2 = self.partie(tierce, "tierce") if tierce else None
        for t in self.par_tour(tours):
            for (l, d, h) in self.notes:
                k = l // self.m
                if mesures and k not in mesures: continue
                L = l + t * self.nb * self.m
                fort = 0 if l % self.m == 0 else -4 if l % 4 == 0 else -8
                c.append((L, d, h + 12 * octave, vol + fort))
                if tierce and d >= 2:
                    choix = [self.t + 12 * o + n for o in range(-1, 3) for n in self.acc[k] if 3 <= h - (self.t + 12 * o + n) <= 9]
                    if choix: c2.append((L, d, max(choix) + 12 * octave, vol2 + fort))
        return self

    def nappe(self, ins, vol=36, octave=0, tours=None, voix=3, tenue=1):
        """Des accords tenus, en gardant les voix proches d'un accord à l'autre."""
        c = self.partie(ins, "nappe")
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
                for x in h: c.append(((t * self.nb + k) * self.m, self.m, x + 12 * octave, vol))
        return self

    def arpege(self, ins, motif, pas=2, vol=40, octave=0, tours=None, accent=6):
        """motif : indices dans l'accord (0 fondamentale, 1 tierce, 2 quinte, 3 octave…) ; '.' = silence."""
        c = self.partie(ins, "arpege"); M = motif.split()
        for t in self.par_tour(tours):
            for k, a in enumerate(self.acc):
                for j in range(self.m // pas):
                    x = M[j % len(M)]
                    if x == ".": continue
                    i = int(x)
                    c.append(((t * self.nb + k) * self.m + j * pas, pas, self.t + a[i % 3] + 12 * (i // 3) + 12 * octave, vol + (accent if j == 0 else 0)))
        return self

    def basse(self, ins, motif, vol=56, octave=-1, tours=None):
        """motif : « indice:durée » sur une mesure ; indices 0, 1, 2 de l'accord, -1 = quinte du dessous."""
        c = self.partie(ins, "basse")
        for t in self.par_tour(tours):
            for k, a in enumerate(self.acc):
                p = 0
                for x in motif.split():
                    i, d = x.split(":"); d = int(d)
                    if i != "r":
                        i = int(i); h = a[2] - 12 if i == -1 else a[i % 3] + 12 * (i // 3)
                        r = a[0] % 12 - (12 if a[0] % 12 > 7 else 0) - a[0]          # fondamentale près de la tonique
                        c.append(((t * self.nb + k) * self.m + p, d, self.t + h + r + 12 * octave, vol - (0 if p == 0 else 6)))
                    p += d
        return self

    def accords_(self, ins, motif, vol=34, octave=0, tours=None):
        """Accords plaqués aux « x » du motif (une case = une double croche)."""
        c = self.partie(ins, "accords")
        for t in self.par_tour(tours):
            for k, a in enumerate(self.acc):
                h = sorted(((n + 5) % 12) - 5 for n in a[1:])
                for j, x in enumerate(motif):
                    if x == "x":
                        for n in h: c.append(((t * self.nb + k) * self.m + j, 2, self.t + n + 12 * octave, vol))
        return self

    def rythme(self, tours=None, **motifs):
        """kick="x...x...", … ; un motif de 1 mesure ou plus ; X = accentué, x = normal, o = doux.
        La timbale, le taiko et la grosse caisse suivent la fondamentale de l'accord."""
        for nom, m in motifs.items():
            c = self.partie(nom, "rythme")
            for t in self.par_tour(tours):
                for l in range(self.nb * self.m):
                    x = m[l % len(m)]
                    if x not in "xXo": continue
                    h = 0
                    if nom == "timbale": h = 36 + (self.t + self.acc[l // self.m][0] - 41) % 12 + 5
                    elif nom in ("taiko", "grossecaisse"): h = 48 if nom == "taiko" else 36
                    c.append((l + t * self.nb * self.m, 2, h, {"X": 66, "x": 50, "o": 30}[x]))
        return self

    def roulement(self, mesure, longueur=16, haut=60, ins="timbale"):
        """Un roulement qui monte, sur la fin de la mesure indiquée (comptée sur tous les tours)."""
        c = self.partie(ins, "rythme"); k = mesure % self.nb
        h = 36 + (self.t + self.acc[k][0] - 41) % 12 + 5 if ins == "timbale" else 48
        for i in range(longueur): c.append(((mesure + 1) * self.m - longueur / 2 + i / 2, 1, h, 12 + (haut - 12) * i // longueur))
        return self


# ---------------------------------------------------------------------------
# Les partitions
# ---------------------------------------------------------------------------
AUBE = """5,:4 1 2 3 | 2:8 5, | 6,:4 1 3 5 | 4:12 3:4 | 3:4 5 1' 7:2 6 | 5:8 2 | 4:4 6 5 4 | 2:12 r:4
 | 1':6 7:2 6:4 5 | 5:8 3 | 6:6 5:2 4:4 3 | 3:8 1 | 4:4 5 6 1' | 1':4 5:8 3:4 | 2:4 4 6 4 | 5:12 r:4"""
AUBE_ACC = "I V vi IV I V IV V vi iii IV I IV I ii V"


ECOLE = """1:2 3 5:4 3:2 5 1':4 | 6:4 4 6:2 5 4:4 | 5:4 3 1:2 2 3:4 | 2:12 r:4 | 1:2 3 5:4 3:2 5 1':4 | 6:4 1' 6:2 5 4:4 | 5:2 4 3 2 5:4 7, | 1:12 r:4
           | 6:3 6:1 5:4 3 1 | 2:4 4 6:8 | 5:3 5:1 4:4 2 7, | 1:4 3 5:8 | 6:4 1' 6 4 | 5:4 3 5:8 | 4:2 3 2 1 7,:4 2 | 1:12 r:4"""


def morceaux():
    M = []
    def m(*a, **k): M.append(Morceau(*a, **k)); return M[-1]
    # Le thème du jeu (« l'Aube ») : écran titre, puis ses versions tristes et victorieuses
    x = m("titre", 84, 62, "majeur", AUBE_ACC, AUBE, souple=.16, salle=(2.8, .42))
    x.chant("flute", 56, tours=[0]).chant("violoncelle", 40, -1, tours=[0]).chant("violon", 60, tours=[1]).chant("violons2", 50, -1, tours=[1]).chant("cor", 50, -1, tours=[1], tierce="cor", vol2=40)
    x.arpege("harpe", "0 1 2 3 4 3 2 1", 2, 44).arpege("harpe", "0 . . . 3 . . .", 2, 40, -1).nappe("cordes", 36, 0).nappe("violoncelle", 30, -1, voix=2)
    x.nappe("ouh", 26, 0, tours=[1]).basse("contrebasse", "0:16", 46, -1).arpege("glock", "6 . . . . . . . . . . . . . . .", 1, 22, 0, tours=[1])
    x.rythme(tours=[1], timbale="x.......o......." + "." * 16, cymbale="o" + "." * 127).roulement(15, 24, 58)
    x = m("triste", 58, 62, "majeur", "vi V vi IV vi V ii V vi iii IV vi IV I ii V", AUBE.replace("5,:4 1 2 3 |", "r:4 1 2 3 |"), souple=.3, salle=(2.6, .38))
    x.chant("piano", 58, tours=[0]).chant("violonseul", 50, tours=[1]).arpege("piano", "0 2 4 2", 4, 34, -1).arpege("piano", "0 . . .", 4, 36, -2)
    x.chant("violoncelle", 36, -1, tours=[1], mesures=range(8, 16)).nappe("cordes", 28, 0, tours=[1]).nappe("cordes", 20, 0, tours=[0], voix=2).basse("contrebasse", "0:16", 34, -1, tours=[1])
    x = m("espoir", 92, 64, "majeur", AUBE_ACC, AUBE, souple=.14, salle=(2.8, .42), niveau=.16)
    x.chant("violon", 58, tours=[0]).chant("flute", 44, tours=[0]).chant("violon", 60, tours=[1]).chant("trompette", 50, tours=[1]).chant("cor", 58, -1, tierce="trombone", vol2=40)
    x.arpege("harpe", "0 2 3 4 5 4 3 2", 2, 46).arpege("violonsvifs", "0 2 3 2 4 2 3 2", 2, 26, 0, tours=[1]).nappe("cordes", 38).nappe("choeur", 38, 0, tours=[1]).nappe("trombone", 26, -1, tours=[1], voix=2)
    x.basse("contrebasse", "0:6 0:2 2:8", 50).basse("tuba", "0:16", 34, tours=[1]).rythme(timbale="x.....o.x.......", cymbale="x" + "." * 127).rythme(tours=[1], caisse="o..oo.o.o..oo.oo").roulement(15, 24, 62).arpege("glock", "6 . 5 . 4 . . .", 2, 22, 0, tours=[1])
    # Angel (v0.47) : une seule mélodie, comme une seule personne ; trois passages, l'ange, le démon, puis les deux ensemble
    x = m("angel", 104, 62, "majeur", "I vi IV V I IV V V IV vi ii I IV I V I",
          """5,:2 1 5:6 4:2 3 2 | 3:6 1:2 5,:8 | 6,:2 1 4:6 3:2 2 1 | 2:12 r:4 | 5,:2 1 5:6 4:2 3 5 | 6:6 5:2 1':8 | 7:4 6:2 5 4:4 3 | 2:8 5,
           | 1':6 7:2 6:4 5 | 6:6 3:2 3:8 | 4:6 3:2 2:4 4 | 3:8 5, | 6,:2 1 4:6 5:2 6 1' | 1':6 7:2 5:8 | 4:4 3 2 7, | 1:12 r:4""", tours=3, souple=.1, salle=(2.6, .38), niveau=.155)
    ange, demon = x.acc, [x.accord(a) for a in "vi vi ii III+ vi IV iii V vi vi ii iii IV vi III+ vi".split()]
    x.chant("flute", 58, tours=[0]).chant("celesta", 30, tours=[0], mesures=range(8, 16)).arpege("harpe", "0 2 3 4 5 4 3 2", 2, 42, tours=[0]).nappe("cordes", 26, tours=[0]).nappe("ouh", 22, tours=[0], voix=2)
    x.basse("contrebasse", "0:16", 36, tours=[0]).accords_("piano", "x.......x.......", 28, 0, tours=[0])
    x.acc = demon
    x.chant("violoncelle", 60, -1, tours=[1]).chant("cor", 48, -1, tours=[1], tierce="trombone", vol2=34).chant("violonseul", 40, tours=[1], mesures=range(8, 16)).arpege("vives", "0 0 2 0 3 0 2 0", 2, 42, -1, tours=[1])
    x.accords_("clavecin", "..x...x...x...x.", 40, 0, tours=[1]).nappe("tremolo", 24, tours=[1]).nappe("choeur", 24, -1, tours=[1], voix=2).basse("contrebasse", "0:4 0:4 2:4 0:4", 54, tours=[1])
    x.rythme(tours=[1], timbale="x.......o...x...", taiko="x.....o.........").roulement(31, 16, 60)
    x.acc = ange[:8] + demon[8:12] + ange[12:]
    x.chant("violon", 62, tours=[2]).chant("flute", 48, tours=[2]).chant("violoncelle", 50, -1, tours=[2]).chant("cor", 48, -1, tours=[2], tierce="cor", vol2=42).arpege("harpe", "0 2 3 4 5 4 3 2", 2, 40, tours=[2]).arpege("vives", "0 0 2 0 3 0 2 0", 2, 36, -1, tours=[2])
    x.nappe("cordes", 36, tours=[2]).nappe("choeur", 34, tours=[2]).basse("contrebasse", "0:6 0:2 2:8", 52, tours=[2]).arpege("glock", "6 . . . 5 . . .", 2, 22, tours=[2])
    x.rythme(tours=[2], timbale="x.......x.......", caisse="....o..o....o.oo", cymbale="x" + "." * 127); x.acc = ange
    # Lieux
    x = m("ecole", 112, 67, "majeur", "I IV I V I IV V I vi ii V I IV I V I",
          ECOLE, salle=(1.6, .24))
    x.chant("clarinette", 56, tours=[0]).chant("flute", 56, tours=[1], tierce="clarinette", vol2=44).chant("glock", 24, tours=[1]).accords_("pizz", "....x.......x...", 48, 0).accords_("guitare", "..x...x...x...x.", 34, 0)
    x.basse("bassepizz", "0:8 -1:8", 62, -1).basse("basson", "0:3 r:5 -1:3 r:5", 40, -1, tours=[1]).nappe("cordes", 22, 0, tours=[1]).rythme(bois="....x.......x.o.").rythme(tours=[1], balai="..x...x...x...x.", triangle="x...............")
    x = m("maison", 96, 65, "majeur", "I iii IV I ii V I V vi iii IV I ii V I I",
          """3:4 5 1' | 7:8 5:4 | 6:4 4 1 | 3:12 | 4:4 2 6 | 5:6 4:2 2:4 | 3:8 1:4 | 2:12 | 6:4 1' 6 | 5:8 3:4 | 4:4 6 1' | 5:12 | 4:6 3:2 2:4 | 7,:4 2 5 | 1:12 | 1:8 r:4""", mesure=12, souple=.15, salle=(1.8, .28))
    x.chant("piano", 56, tours=[0]).chant("hautbois", 50, tours=[1], tierce="clarinette", vol2=38).chant("celesta", 26, 0, tours=[1]).accords_("harpe", "....x...x...", 42).accords_("piano", "....x...x...", 26)
    x.basse("piano", "0:12", 42, -1).basse("bassepizz", "0:12", 40, -1, tours=[1]).nappe("cordes", 30, tours=[1]).nappe("cordes", 16, tours=[0], voix=2)
    x = m("prison", 66, 57, "mineur", "i i VI VI iv iv V+ V+ i VI iv i iv VI V+ i",
          """1:8 2:4 3 | 2:4 1:12 | 6,:8 1:4 3 | 1:16 | 4:8 3:4 1 | 2:4 1 6,:8 | 7#,:8 2 | 5,:16 | 5:8 4:4 3 | 3:4 1:12 | 1:8 4:4 6 | 5:16 | 4:4 3 2 1 | 6,:8 3 | 2:4 5 7#,:8 | 1:16""", salle=(4.2, .6), niveau=.13)
    x.chant("choeur", 48, -0, tours=[0]).chant("coranglais", 48, tours=[1]).chant("violoncelle", 40, -1, tours=[1]).nappe("cordes", 26, -1).nappe("ouh", 26, 0, voix=2).nappe("tremolo", 14, 0, tours=[1], voix=2)
    x.basse("contrebasse", "0:16", 50, -1).arpege("glas", "0 . . . . . . . . . . . . . . .", 2, 44, 0).rythme(timbale="x.....o........." + "." * 16, grossecaisse="." * 48 + "o" + "." * 15)
    x = m("village", 100, 60, "majeur", "I V vi iii IV I IV V I V IV I IV I V I",
          """5:4 3:2 4 5:4 1' | 7:4 5:2 6 7:8 | 1':4 6 5:2 6 3:4 | 5:12 r:4 | 4:4 6 1' 6 | 5:6 4:2 3:4 1 | 4:4 3:2 2 4:4 6 | 5:12 r:4
           | 5:4 3:2 4 5:4 1' | 7:4 5:2 6 7:8 | 1':4 2':2 1' 6:4 4 | 5:12 r:4 | 4:4 6 2':2 1' 6:4 | 5:6 3:2 1:4 3 | 2:4 3:2 4 2:4 7, | 1:12 r:4""", salle=(1.6, .24))
    x.chant("flute", 56, tours=[0]).chant("violonseul", 50, tours=[1], tierce="flute", vol2=40).arpege("guitare", "0 2 3 2 4 2 3 2", 2, 46).accords_("guitare2", "x.....x.x.....x.", 26, 0).chant("accordeon", 34, -1, tours=[1])
    x.basse("basse", "0:6 0:2 -1:8", 58).nappe("cordes", 24, 0).nappe("violoncelle", 20, -1, tours=[1], voix=2).rythme(tours=[1], tambourin="....x.......x...", shaker="o.o.o.o.o.o.o.o.", conga="......x.......xo")
    x = m("moissons", 108, 62, "majeur", "I I IV I I IV V V I iii IV I IV V I I",
          """5,:2 1 3 5:4 3:2 | 5:2 6 5 3:4 1:2 | 4:2 6 4 1':4 6:2 | 5:6 3 | 5,:2 1 3 5:4 3:2 | 6:2 5 4 6:4 4:2 | 2:2 3 4 5:4 2:2 | 5:10 r:2
           | 1':4 5:2 3 5 1' | 7:2 6 5 3:4 5:2 | 6:2 1' 6 4:4 6:2 | 5:6 3 | 4:2 3 4 6:4 1':2 | 7:2 6 5 2':4 7:2 | 1':6 5:2 3 5 | 1':10 r:2""", mesure=12, salle=(1.6, .24))
    x.chant("violonseul", 56, tours=[0]).chant("accordeon", 52, tours=[1], tierce="violonseul", vol2=42).chant("piccolo", 26, 0, tours=[1]).accords_("guitare2", "....x.....x.", 44).arpege("guitare", "0 . 2 3 . 2", 2, 44)
    x.basse("basse", "0:6 -1:6", 58).nappe("cordes", 26, 0).nappe("violoncelle", 26, -1, voix=2).rythme(tambourin="....o.....x.").rythme(tours=[1], conga2="x.....x.....", conga="....o.....oo", castagnettes="..........o.")
    x = m("nuit", 80, 64, "mineur", "i VI III VII i iv VI V+ VI VII i i iv VI V+ i",
          """5:6 4:2 3:4 1 | 3:12 1:4 | 5:6 4:2 3:4 5 | 4:12 r:4 | 5:4 1' 7 5 | 6:4 4:12 | 3:4 4 6 3 | 2:12 r:4 | 1':8 6:4 3 | 2':4 7 4:8 | 3:4 5 1':8 | 5:12 r:4 | 6:4 5:2 4 1:4 4 | 3:8 1 | 2:4 5 7#,:8 | 1:12 r:4""", souple=.12, salle=(3.0, .46), niveau=.135)
    x.chant("flutepan", 54, tours=[0]).chant("violon", 50, tours=[1]).chant("coranglais", 40, -1, tours=[1]).arpege("harpe", "0 2 3 4 5 4 3 2", 2, 44).nappe("cordes", 28, -0).nappe("violoncelle", 24, -1, voix=2)
    x.basse("contrebasse", "0:16", 42).arpege("celesta", ". . . 5 . . . 4", 2, 28).nappe("ouh", 26, 0, tours=[1])
    x = m("eau", 72, 58, "lydien", "I II I II vi iii II V I II I II vi iii II I",
          """3:6 5:2 7:8 | 6:6 4:2 2:8 | 5:6 7:2 3':8 | 2':8 6 | 1':4 6 3:8 | 7:4 5 3:8 | 6:4 4 2 6 | 5:12 r:4 | 1':8 7:4 5 | 6:4 2':12 | 3':4 2' 7 5 | 4:12 r:4 | 3:4 6 1':8 | 7:6 5:2 3:8 | 4:4 6 2':8 | 1':12 r:4""", souple=.1, salle=(3.4, .52), niveau=.135)
    x.chant("celesta", 50, tours=[0]).chant("flute", 48, -0, tours=[0]).chant("violon", 48, tours=[1], tierce="cor", vol2=32).arpege("harpe", "0 1 2 3 4 5 4 3 2 3 4 5 4 3 2 1", 1, 34).arpege("vibraphone", "0 . 2 . 4 . 3 .", 2, 28, 0)
    x.nappe("choeur", 30, 0).nappe("cordes", 26, -1).basse("contrebasse", "0:16", 42)
    x = m("forge", 104, 60, "mineur", "i i VII VII VI VI V+ V+ i i VII VII VI iv V+ i",
          """1:6 1:2 3:4 5 | 5:6 4:2 3:8 | 4:6 4:2 2:4 7, | 2:12 r:4 | 1:4 3 6 3 | 6:6 5:2 3:4 1 | 2:4 4 5 2 | 7#,:12 r:4 | 1':6 1':2 7:4 5 | 5:4 3 5:8 | 7:6 6:2 4:4 2 | 4:12 r:4 | 6:4 5 3 1 | 4:4 6 1':8 | 7#:4 5 2 4 | 1:12 r:4""", salle=(2.2, .32), niveau=.16)
    x.chant("cor", 60, -1, tours=[0]).chant("trombone", 46, -1, tours=[0]).chant("trompette", 52, tours=[1]).chant("cor", 58, -1, tours=[1], tierce="trombone", vol2=46).arpege("vives", "0 0 2 0 3 0 2 1", 2, 50, -1).arpege("marimba", "0 0 2 0 3 0 2 1", 2, 34, 0)
    x.nappe("cordes", 30, 0).basse("contrebasse", "0:4 0:4 -1:4 0:4", 58).basse("tuba", "0:8 -1:8", 40, tours=[1]).rythme(taiko="x.....x.x.....oo", grossecaisse="x.......o.......").rythme(tours=[1], caisse="....x..o....x.oo", cymbale="o" + "." * 127).roulement(31, 16, 60)
    x = m("ciel", 92, 63, "majeur", "I IV V IV I IV ii V vi IV I V IV V I I",
          """1:4 5:8 3:4 | 6:8 4:4 6 | 5:4 2':8 7:4 | 1':8 6 | 5:4 1':8 3':4 | 2':2 1' 6:4 4:8 | 2:4 4 6 1' | 7:12 r:4 | 1':4 3':8 1':4 | 6:8 1' | 5:4 1' 3:8 | 2:4 5:12 | 4:4 6 1' 2' | 2':8 7 | 1':12 5:4 | 1':12 r:4""", salle=(2.4, .36))
    x.chant("flute", 58, tours=[0]).chant("violon", 56, tours=[1]).chant("cor", 50, -1, tours=[1]).chant("piccolo", 24, 0, tours=[1]).arpege("harpe", "0 2 3 5 4 3 2 1", 2, 44).arpege("violonsvifs", "0 2 3 2 4 2 3 2", 2, 24, 0, tours=[1]).nappe("cordes", 38)
    x.nappe("violoncelle", 28, -1, voix=2).nappe("ouh", 24, 0, tours=[1]).basse("contrebasse", "0:6 2:2 0:8", 50).rythme(tours=[1], timbale="x.......o.......", caisse="....o..o....o.o.", cymbale="o" + "." * 127, triangle="x.......x.......")
    x = m("desert", 88, 62, "oriental", "I II I I I II vii I I iv II I iv II vii I",
          """5:4 6:2 5 4 3 4:4 | 2:8 4:2 3 2:4 | 3:2 4 5:4 3:2 2 1:4 | 1:12 r:4 | 1':4 7:2 6 5:4 3 | 6:6 5:2 4:4 2 | 4:4 3:2 2 7,:4 2 | 1:12 r:4
           | 5:2 6 7:4 1':8 | 6:2 5 4:4 1':8 | 2':4 1':2 7 6:4 4 | 5:12 r:4 | 4:4 6 5:2 4 1:4 | 2:4 4 6:8 | 4:2 3 2:4 7, 2 | 1:12 r:4""", salle=(2.2, .34))
    x.chant("hautbois", 54, tours=[0]).chant("violonseul", 52, tours=[1], tierce="hautbois", vol2=34).arpege("guitare", "0 . 2 0 . 2 3 2", 2, 48, -1).nappe("cordes", 26, 0, voix=2).nappe("violoncelle", 28, -1, voix=2)
    x.basse("contrebasse", "0:16", 46).basse("bassepizz", "0:6 0:4 2:6", 46, tours=[1]).rythme(conga2="x..o..x.o..o..o.", conga="..o.o...x.o.x..o", tambourin="....o.......o.o.")
    x = m("neige", 76, 69, "majeur", "I V ii vi IV I ii V I iii IV I IV V I I",
          """3':4 2' 1' 5 | 7:8 5 | 6:4 1' 2' 6 | 1':12 r:4 | 6:4 1' 4' 1' | 3':8 5 | 4:4 6 2':8 | 7:12 r:4 | 5:4 1' 3' 5' | 5':4 3' 7:8 | 1':4 6 4 6 | 5:12 r:4 | 6:4 1' 2':2 1' 6:4 | 7:4 2' 5:8 | 1':12 5:4 | 1':12 r:4""", souple=.14, salle=(3.2, .48), niveau=.13)
    x.chant("boite", 50, -1, tours=[0]).chant("celesta", 40, -1).chant("violon", 44, -1, tours=[1]).arpege("harpe", "0 2 4 2 3 2 4 2", 2, 34, -1).nappe("cordes", 32, -1).nappe("ouh", 28, -1, tours=[1]).arpege("glock", "6 . . . 5 . . .", 4, 18, -1, tours=[1])
    x.basse("contrebasse", "0:16", 38, -2).nappe("violoncelle", 24, -2, voix=2, tours=[1])
    x = m("jungle", 108, 55, "dorien", "i IV i IV i IV VII i III VII i IV III IV VII i",
          """1:2 r 3 4 5:4 r:2 5 | 6:2 r 5 4 r 1 4:4 | 5:2 r 7 5 4 3 1:4 | 4:4 6, 1:8 | 1:2 r 3 4 5:4 r:2 5 | 6:2 r 1' 6 r 5 4:4 | 7:2 r 5 4 2 4 7,:4 | 1:12 r:4
           | 7:4 5:2 3 r 5 7:4 | 2':4 7:2 4 r 2 4:4 | 5:2 4 3 1 3:4 5 | 6:12 r:4 | 7:4 5:2 3 r 5 7:4 | 6:2 5 4 6 1':8 | 7:2 4 2 4 5 4 2:4 | 1:12 r:4""", salle=(1.5, .24), niveau=.16)
    x.chant("marimba", 62, tours=[0]).chant("flutepan", 46, tours=[0]).chant("flutepan", 56, tours=[1], tierce="marimba", vol2=48).arpege("kalimba", "0 2 . 0 3 . 2 .", 2, 40, 0).arpege("marimba", "0 . 2 . 0 3 . 2", 2, 36, 0, tours=[1])
    x.basse("basse", "0:6 0:4 -1:6", 62).nappe("cordes", 22, 0, tours=[1]).rythme(taiko="x.........x.....", conga="..x..o.x..x.o.xo", conga2="x..o..x...o..x..", shaker="o.xoo.xoo.xoo.xo", bois="....x.......x.o.")
    x = m("labo", 116, 64, "mineur", "i i VI V+ i iv V+ i VI III iv V+ VI iv V+ i",
          """1:2 3 5 3 7# 5 3 5 | 1:2 3 5 1' 7#:4 5 | 6:2 3 1 3 6:4 1' | 7#:2 5 2 5 4:4 2 | 1:2 3 5 3 7# 5 3 5 | 4:2 6 1' 6 4:4 1 | 2:2 4 5 7# 2':4 7# | 1':12 r:4
           | 3':4 1':2 6 1':8 | 7:4 5:2 3 5:8 | 1':4 6:2 4 6:8 | 7#:4 5:2 2 5:8 | 1':2 6 3 6 1' 6 3:4 | 1':2 6 4 6 1' 6 4:4 | 7#:2 5 2 5 4 2 7#,:4 | 1:12 r:4""", salle=(1.8, .28))
    x.chant("vibraphone", 54, tours=[0]).chant("pizz", 40, tours=[0]).chant("clarinette", 54, tours=[1], tierce="basson", vol2=42).chant("xylophone", 26, 0, tours=[1]).accords_("pizz", "..x..x....x..x..", 50).nappe("tremolo", 18, 0, tours=[1], voix=2).nappe("cordes", 20, 0)
    x.basse("bassepizz", "0:4 0:2 r:2 -1:4 0:4", 62, -1).basse("piano", "0:4 0:2 r:2 -1:4 0:4", 36, -1).rythme(balai="..x...x...x...xo", bois="..o...x...o...x.", triangle="x" + "." * 31)
    x = m("chateau", 92, 60, "mineur", "i VI iv V+ i bII V+ i VI III iv V+ i bII V+ i",
          """5:4 1':8 | 6:4 3:8 | 4:4 6 1' | 7#:8 5:4 | 3':4 2' 1' | 2'b:8 6:4 | 7#:4 2' 5 | 1':12 | 3':8 1':4 | 7:4 5:8 | 6:4 4 1' | 7#:12 | 5:4 3 1 | 2b:4 4 6 | 5:4 4 2 | 1:12""", mesure=12, souple=.08, salle=(3.6, .5), niveau=.16)
    x.chant("orgue", 54, tours=[0]).chant("violon", 56, tours=[1]).chant("trombone", 48, -1, tours=[1]).chant("violoncelle", 40, -1, tours=[0]).accords_("clavecin", "....x...x...", 40).accords_("vives", "....x...x...", 40, -1, tours=[1])
    x.nappe("choeur", 36, 0, tours=[1]).nappe("orgue", 26, -1, tours=[0]).nappe("cordes", 28, -1).basse("contrebasse", "0:4 0:4 2:4", 58).basse("orgue", "0:12", 30, -2 + 1, tours=[1]).rythme(timbale="x.......o...", cymbale="x" + "." * 191).rythme(tours=[1], grossecaisse="x...........").arpege("glas", "0" + " ." * 47, 1, 40, 0)
    x = m("masques", 138, 62, "mineur", "i i iv V+ i VI V+ i iv i V+ i iv i V+ i",
          """5:4 1' 3' | 2':4 1' 5 | 6:4 1' 4' | 5':4 2':8 | 1':4 5 3 | 6:4 3 1' | 7#:4 5 2' | 5:8 r:4 | 4':4 3':2 2' 1':4 | 3':4 2':2 1' 5:4 | 2':4 1':2 7# 2':4 | 1':8 5:4 | 6:4 1' 4' | 3':4 1' 5 | 7#:4 2' 5 | 1':8 r:4""", mesure=12, salle=(1.9, .3))
    x.chant("accordeon", 56, tours=[0]).chant("violonseul", 52, tours=[1], tierce="clarinette", vol2=44).chant("accordeon", 34, -1, tours=[1]).accords_("pizz", "....x...x...", 50).accords_("guitare", "....x...x...", 36)
    x.basse("bassepizz", "0:12", 64).basse("contrebasse", "0:4 r:8", 40).nappe("cordes", 26, 0, tours=[1]).nappe("violoncelle", 22, -1, voix=2).rythme(tours=[1], tambourin="....x...x.o.", castagnettes="..........oo", triangle="x...........").arpege("celesta", "3 . 4 . 5 .", 2, 26, 0, tours=[1])
    x = m("livres", 88, 57, "dorien", "i IV i VII III VII IV V i IV III VII IV i VII i",
          """5:8 1':4 | 1':4 7 6 | 5:6 4:2 3:4 | 4:12 | 3:4 5 7 | 2':8 7:4 | 6:4 1' 4 | 5:12 | 3':8 1':4 | 2':4 1' 6 | 7:6 6:2 5:4 | 4:8 2:4 | 6:4 4 6 | 5:4 3 1 | 2:4 4 7, | 1:12""", mesure=12, souple=.16, salle=(3.0, .44), niveau=.135)
    x.chant("piano", 56, tours=[0]).chant("violoncelle", 58, -1, tours=[1]).chant("flute", 40, tours=[1], tierce="clarinette", vol2=36).arpege("piano", "0 2 3 4 3 2", 2, 38, -1).arpege("harpe", ". 2 . 4 . 3", 2, 34, 0, tours=[1])
    x.basse("piano", "0:12", 40, -2).basse("contrebasse", "0:12", 38, -1, tours=[1]).nappe("cordes", 24, tours=[1]).nappe("ouh", 18, 0, tours=[0], voix=2).arpege("celesta", "6 . . . . . 5 . . . . .", 2, 24, 0)
    x = m("mine", 96, 57, "dorien", "i i IV i III VII IV i VII IV i III IV VII V i",
          """1:4 3:2 4 5:6 4:2 | 3:4 1:2 7, 1:8 | 4:4 6:2 5 6:6 1':2 | 5:12 r:4 | 5:4 7:2 6 5:4 3 | 4:6 3:2 2:8 | 4:4 3:2 2 1:4 6, | 1:12 r:4
           | 2':6 1':2 7:4 4 | 6:6 5:2 4:8 | 5:4 1':2 7 5:4 3 | 5:6 3:2 7:8 | 6:4 5:2 4 6:4 1' | 7:6 6:2 4:8 | 5:4 4 2 7, | 1:12 r:4""", salle=(3.0, .42), niveau=.145)
    x.chant("cor", 56, 0, tours=[0]).chant("violoncelle", 54, -1, tours=[1]).chant("clarinette", 48, tours=[1], tierce="violons2", vol2=34).arpege("vibraphone", "0 . 2 3 . 2 4 .", 2, 40, 0).arpege("marimba", "0 . . 0 . . 2 .", 2, 40, -1)
    x.basse("bassepizz", "0:6 0:4 -1:6", 58).basse("contrebasse", "0:16", 34, tours=[1]).nappe("cordes", 24, 0).nappe("ouh", 22, 0, tours=[1], voix=2).rythme(bois="x...o...x..o....", taiko="x.........o.....").rythme(tours=[1], triangle="....x.......x...", claves="..x...x...x.x...")
    # Xavier (v0.47) : la mélodie de l'École de Magie, celle de sa première leçon, jouée très lentement
    x = m("adieu", 63, 65, "majeur", "I IV I V vi IV V I vi iii IV V I ii V I", ECOLE, souple=.3, salle=(3.0, .45), niveau=.145)
    x.chant("piano", 58, tours=[0]).arpege("piano", "0 2 3 2", 4, 32, -1).nappe("cordes", 22, tours=[0], voix=2)
    x.chant("violon", 58, tours=[1]).chant("cor", 44, -1, tours=[1]).nappe("cordes", 34, tours=[1]).nappe("choeur", 28, tours=[1]).arpege("harpe", "0 2 3 4", 4, 36, tours=[1]).basse("contrebasse", "0:16", 42, tours=[1])
    # Les Monts des Bambous (v0.48) : cinq notes seulement (1 2 3 5 6), une flûte, une corde pincée, et la pluie
    x = m("bambous", 66, 62, "majeur", "I I vi vi IV I V V I iii vi IV I V I I",
          """5:6 6:2 5:4 3 | 2:4 3 5:8 | 6:6 1':2 6:4 5 | 3:12 r:4 | 1':6 6:2 5:4 6 | 5:4 3 2 1 | 2:6 3:2 5:4 6 | 5:12 r:4
           | 1':4 2' 3':6 2':2 | 1':4 6 5:8 | 6:4 1' 2':6 1':2 | 6:12 r:4 | 5:4 6 1':6 6:2 | 5:4 3 2:8 | 1:4 2 3:4 2 | 1:12 r:4""", souple=.18, salle=(3.0, .42), niveau=.135)
    x.chant("souffle", 54, 0, tours=[0]).chant("koto", 56, 0, tours=[1]).chant("violonseul", 34, 0, tours=[1]).arpege("koto", "0 . 2 . 3 . 2 .", 2, 40, -1, tours=[0]).arpege("harpe", "0 . 2 3 . 4 3 .", 2, 34, 0, tours=[1])
    x.nappe("cordes", 20, 0, voix=2).nappe("ouh", 22, 0, tours=[1], voix=2).basse("bassepizz", "0:12 2:4", 44).rythme(bois="....x.......x.x.", taiko="x" + "." * 31).rythme(tours=[1], triangle="........x.......", shaker="x...x...x...x...")
    # La nuit des lanternes (v0.48) : la mélodie de l'École, celle de l'adieu, mais elle marche de nouveau
    x = m("lanternes", 84, 65, "majeur", "I IV I V vi IV V I vi iii IV V I ii V I", ECOLE, souple=.14, salle=(3.0, .42), niveau=.145)
    x.chant("koto", 58, tours=[0]).chant("souffle", 40, tours=[0]).arpege("harpe", "0 2 3 4 3 2 3 2", 2, 36, 0).nappe("cordes", 26, voix=2).basse("bassepizz", "0:8 2:8", 46)
    x.chant("violon", 56, tours=[1]).chant("cor", 42, -1, tours=[1], tierce="alto", vol2=34).nappe("choeur", 28, tours=[1]).basse("contrebasse", "0:16", 40, tours=[1]).arpege("celesta", "4 . 3 . 5 . 4 .", 2, 26, 0, tours=[1]).rythme(tours=[1], triangle="x.......x.......", taiko="x...............")
    # Le Vallon des Échos (v0.49) : un appel, et sa réponse une octave plus haut
    x = m("echos", 104, 67, "lydien", "I I V V vi vi II II I I IV IV V V I I",
          """1:4 3:2 5:6 r:4 | 1':4 3':2 5':6 r:4 | 5:4 6:2 5:6 r:4 | 5':4 6':2 5':6 r:4 | 6:3 5:1 3:4 1:8 | 6':3 5':1 3':4 1':8 | 2:4 4:4 6:8 | 2':4 4':4 6:8
           | 3:2 5 1':8 r:4 | 3':2 5' 1':8 r:4 | 6:4 1':2 6:2 4:8 | 6':4 5':2 4':2 1':8 | 7:4 5 2':8 | 7:2 5 2 5 7:8 | 5:4 3:2 2:2 1:8 | 1':4 5:4 1:8""", souple=.08, salle=(4.2, .6), niveau=.145)
    x.chant("cor", 56, 0, tours=[0]).chant("flutepan", 44, 0, tours=[0]).chant("violon", 50, 0, tours=[1]).chant("clarinette", 42, tours=[1], tierce="alto", vol2=32)
    x.arpege("vibraphone", "0 . 2 . 3 . 4 .", 2, 34, 0).arpege("marimba", "0 . 2 0 . 2 3 .", 2, 40, 0, tours=[1]).nappe("cordes", 24, 0, voix=2).nappe("ouh", 24, 0, tours=[1]).basse("bassepizz", "0:6 2:2 0:4 2:4", 52)
    x.rythme(bois="x.....x...x.....", triangle="x.......x.......").rythme(tours=[1], tambourin="....x.......x...", shaker="x.x.x.x.x.x.x.x.")
    # Le Royaume des Ronces (v0.50) : une valse de boîte à musique, dans un palais où personne ne danse plus
    x = m("ronces", 112, 62, "mineur", "i i iv V+ VI III iv V+ i VI iv VII III VI V+ i",
          """5:8 4:2 3 | 2:4 1:4 5,:4 | 1:6 4:2 6:4 | 5:10 r:2 | 6:8 5:2 4 | 5:4 3 1 | 4:4 3 2 | 7#,:10 r:2
           | 1':8 7:2 5 | 6:4 3':4 1' | 4':6 3':2 1':4 | 2':10 r:2 | 3':4 2' 7 | 1':4 6 4 | 5:4 4 2 | 1:10 r:2""", mesure=12, souple=.2, salle=(3.6, .5), niveau=.135)
    x.chant("boite", 54, 0, tours=[0]).chant("violonseul", 30, -1, tours=[0]).chant("violon", 52, 0, tours=[1]).chant("clarinette", 40, tours=[1], tierce="alto", vol2=32)
    x.arpege("harpe", "0 2 3 2 4 2", 2, 36, 0).nappe("cordes", 24, 0, voix=2).nappe("choeur", 22, 0, tours=[1]).basse("bassepizz", "0:12", 52).basse("contrebasse", "0:12", 34, tours=[1])
    x.rythme(triangle="x...........", balai="....x...x...").rythme(tours=[1], timbale="x...........")
    # La Cité des Balances (v0.54) : un clavecin qui a toujours raison, et un basson qui n'est pas d'accord
    x = m("balances", 116, 60, "majeur", "I V vi iii IV I ii V I V vi iii IV V I I",
          """5:2 3 1 3 5:4 1' | 7:2 5 2 5 7:4 5 | 6:2 1' 6 3 1:4 3 | 5:2 7 5 3 7,:8 | 4:2 6 1' 6 4:4 6 | 3:2 5 1' 5 3:4 1 | 2:2 4 6 4 2:4 6 | 5:12 r:4
           | 1':4 7:2 6 5:4 3 | 2':4 1':2 7 5:8 | 6:4 5:2 3 1':4 6 | 5:2 6 7 5 3:8 | 4:4 6:2 1' 4':4 1' | 7:4 2' 5 7 | 1':4 5 3 5 | 1:12 r:4""", souple=.04, salle=(1.8, .3), niveau=.16)
    x.chant("clavecin", 62, 0, tours=[0]).chant("violon", 50, 0, tours=[1], tierce="hautbois", vol2=40).arpege("clavecin", "0 2 1 2", 2, 38, 0).nappe("cordes", 26, 0, tours=[1])
    x.basse("basson", "0:4 2:4 0:4 1:4", 48).rythme(tours=[1], triangle="x...............", bois="....x.......x...")
    # Le procès (v0.54) : on écoute, on réfléchit, et le temps passe
    x = m("proces", 104, 57, "mineur", "i i VI V+ i iv VII V+ III VII iv i VI iv V+ i",
          """r:4 1:2 3 5:4 3 | 4:2 3 2 3 1:8 | 6,:4 1 3:2 4 3:4 | 2:4 7#, 2:8 | r:4 1:2 3 5:4 1' | 7:2 6 5 6 4:8 | 7:4 5 2:2 4 5:4 | 7#,:12 r:4
           | 5:6 7:2 1':4 7 | 2':6 7:2 5:8 | 4:2 6 1' 6 4:4 6 | 5:4 3 1:8 | 6:4 1' 6:2 5 3:4 | 4:6 3:2 1:8 | 2:4 7#, 5 7# | 1:8 r""", souple=.03, salle=(1.6, .25), niveau=.16)
    x.chant("clarinette", 50, 0, tours=[0]).chant("violonsvifs", 52, 0, tours=[1]).arpege("pizz", "0 . 1 . 2 . 1 .", 2, 46, 0).basse("bassepizz", "0:8 2:8", 56).nappe("alto", 26, 0, tours=[1])
    x.rythme(claves="x...x...x...x...").rythme(tours=[1], hat="..x...x...x...x.", kick="x.......x.......")
    # La Prison des âmes (v0.55) : un célesta compte les pas, et une voix très grave répond de l'autre côté du mur
    x = m("ames", 76, 57, "dorien", "i i VII i iv i VII V III VII iv i iv III V i",
          """1:6 3:2 5:8 | 4:4 3 2 1 | 7,:6 2:2 4:8 | 3:12 r:4 | 6:6 5:2 4:4 6 | 5:4 3 1:8 | 2:4 4 3 2 | 5,:12 r:4
           | 5:6 7:2 1':8 | 7:4 6 5 4 | 6:4 1' 7 6 | 5:12 r:4 | 4:4 6 5 4 | 3:4 5 7,:8 | 2:4 3 2 7, | 1:12 r:4""", souple=.05, salle=(3.0, .45), niveau=.17)
    x.chant("celesta", 48, 0, tours=[0]).chant("violoncelle", 54, -1, tours=[1]).nappe("choeur", 26, 0).arpege("harpe", "0 . 2 . 1 . 2 .", 2, 32, 0, tours=[1]).basse("contrebasse", "0:16", 40)
    x.rythme(triangle="x...............").rythme(tours=[1], timbale="x.......x.......")
    # Le Quartier des Ombres volées (v0.56) : une guitare trop polie, un accordéon qui n'ose pas s'arrêter ; il est toujours midi
    x = m("midi", 100, 62, "mixolydien", "I I VII I IV I v I I VII IV I ii IV VII I",
          """3:2 5 5 6 5:4 3 | 1:4 3:2 1 5,:8 | 7,:2 2 2 4 2:4 7, | 1:12 r:4 | 4:2 6 6 1' 6:4 4 | 5:4 3:2 1 3:8 | 2:2 4 5 4 2:4 7, | 1:12 r:4
           | 5:6 6:2 5:4 3 | 4:6 5:2 4:4 2 | 6:4 1':2 6 4:8 | 5:12 r:4 | 2:4 4 6 5 | 4:6 3:2 1:8 | 2:4 1:2 7, 2:8 | 1:12 r:4""", souple=.05, salle=(1.2, .2), niveau=.17)
    x.chant("guitare", 60, 0, tours=[0]).chant("accordeon", 48, 0, tours=[1]).arpege("guitare", "0 2 1 2", 2, 34, 0).basse("bassepizz", "0:6 2:4 0:6", 50)
    x.rythme(castagnettes="x..x..x.....x.x.").rythme(tours=[1], tambourin="x..x..x...x..x..")
    # Les ombres (v0.56) : la même mélodie, à voix basse, et enfin le soir
    x = m("ombres", 70, 62, "lydien", "I iii vi II I iii ii V vi iii IV I ii II V I",
          """3:6 5:2 5:8 | 7:4 5 3:8 | 6:6 5:2 3:4 1 | 4:12 r:4 | 3:6 5:2 1':8 | 7:4 6 5:8 | 4:4 3 2 6, | 5,:12 r:4
           | 1':6 7:2 6:8 | 5:4 7 5:8 | 6:4 5 4 3 | 3:12 r:4 | 2:4 4 6:8 | 4:4 3 2:8 | 5:4 4 2 7, | 1:12 r:4""", souple=.07, salle=(2.8, .42), niveau=.17)
    x.chant("vibraphone", 54, 0, tours=[0]).chant("clarinette", 48, -1, tours=[1]).nappe("cordes", 26, 0).arpege("harpe", "0 2 3 4", 4, 32, 0, tours=[1]).basse("contrebasse", "0:16", 40).rythme(balai="....x.......x...")
    # La Maison des Songes (v0.57) : une berceuse que quelqu'un fredonne en faisant la vaisselle
    x = m("songes", 78, 65, "majeur", "I iii IV I vi ii V V I iii IV iv I V I I",
          """5:6 3:6 r:4 | 5:6 3:6 r:4 | 6:4 5:2 4:4 3:6 | 3:12 r:4 | 1':6 6:6 r:4 | 4:4 5:2 6:4 4:6 | 5:12 r:4 | 2:6 5:6 r:4
           | 5:4 6:2 5:10 | 7:4 1':2 7:10 | 6:4 1':2 6:4 4:6 | 4:6 3:6 r:4 | 5:4 3:2 1:10 | 2:4 3:2 2:4 7,:6 | 1:12 r:4 | 1:12 r:4""", souple=.07, salle=(2.0, .34), niveau=.17)
    x.chant("celesta", 50, 0, tours=[0]).chant("flute", 48, 0, tours=[1]).arpege("harpe", "0 2 1 2", 4, 34, 0).nappe("cordes", 24, 0, tours=[1]).basse("bassepizz", "0:8 2:8", 42)
    # Le cauchemar (v0.57) : la même berceuse, et quelqu'un d'autre qui la fredonne
    x = m("cauchemar", 66, 61, "mineur", "i i VI V+ i iv V+ V+ i iii VI iv i V+ i i",
          """5:6 3:6 r:4 | 5:6 3:6 r:4 | 6:4 5:2 4:4 3:6 | 2:12 r:4 | 1':6 6:6 r:4 | 4:4 5:2 6:4 4:6 | 7#,:12 r:4 | 2:6 5:6 r:4
           | 5:4 6:2 5:10 | 7:4 1':2 7:10 | 6:4 1':2 6:4 4:6 | 4:6 3:6 r:4 | 5:4 3:2 1:10 | 2:4 3:2 2:4 7#,:6 | 1:12 r:4 | r:16""", souple=.09, salle=(3.4, .5), niveau=.17)
    x.chant("boite", 50, 0, tours=[0]).chant("ouh", 50, -1, tours=[1]).nappe("tremolo", 24, 0).arpege("vibraphone", "0 . 2 . 1 . 2 .", 2, 28, 0, tours=[1]).basse("contrebasse", "0:16", 44).rythme(timbale="x...............")
    # L'École de Magie, autrefois (v0.58) : la chanson de Seth, du temps où elle courait dans les couloirs
    x = m("jadis", 126, 62, "majeur", "I vi IV V I iii IV V vi IV I V IV V I I",
          """5:2 5 3:4 1':2 7 6:4 | 5:4 6:2 5 3:2 2 1:4 | 4:2 4 6:4 1':2 7 6:4 | 5:4 6:2 7 5:8 | 5:2 5 1':4 3':2 2' 1':4 | 7:4 6:2 5 3:8 | 6:2 1' 6 5 4:4 2 | 5:4 2:2 4 5:8
           | 1':4 7:2 1' 6:4 3 | 4:2 5 6 7 1':8 | 3':4 2':2 3' 1':4 5 | 2':8 7:4 5 | 1':2 6 4 6 1':4 6 | 5:2 4 2 3 4:4 7 | 3:2 5 1' 5 3':4 1' | 1':4 5 1:8""", souple=.03, salle=(1.2, .2), niveau=.16)
    x.chant("clarinette", 52, 0, tours=[0]).chant("violonsvifs", 52, 0, tours=[1], tierce="flute", vol2=40).arpege("piano", "0 . 2 1 . 2 1 .", 2, 42, 0).basse("bassepizz", "0:4 2:4 0:4 2:4", 54).nappe("alto", 22, 0, tours=[1])
    x.rythme(bois="....x.......x.x.", triangle="x.......x.......").rythme(tours=[1], tambourin="..x...x...x...x.", shaker="x.x.x.x.x.x.x.x.")
    # Les quatre cents coups (v0.58) : trois amis qui marchent sur la pointe des pieds
    x = m("complices", 98, 57, "dorien", "i i IV i i VII IV V i III IV i VII IV V i",
          """1:2 r 3 r 5 r 4 3 | 1:2 r 7,:2 1 r:8 | 4:2 r 6 r 1' r 7 6 | 5:4 r:12 | 1:2 r 3 r 5 r 7 r | 6:2 5 4 2 7,:4 r | 4:2 6 5 4 2:4 r | 5,:2 7, 2 4 5:4 r
           | 1':2 r 7 r 5 r 3 r | 5:2 r 7 5 3:4 r | 6:2 r 4 r 1' r 6 r | 5:2 3 1 3 5:4 r | 7:2 r 5 r 2' r 7 r | 6:2 4 1' 6 4:4 r | 2:2 r 4 r 5 r 7 r | 1':2 r 5 r 1:4 r""", souple=.03, salle=(1.4, .24), niveau=.17)
    x.chant("basson", 54, 0, tours=[0]).chant("clarinette", 50, 0, tours=[1]).arpege("pizz", ". . 0 . . . 2 .", 2, 44, 0).basse("bassepizz", "0:4 0:4 2:4 1:4", 54).arpege("vibraphone", "0 . . 2", 4, 26, 0, tours=[1])
    x.rythme(claves="....x.......x..x", balai="..x...x...x...x.")
    # Le serment (v0.58) : la même chanson, assise sur un toit
    x = m("serment", 72, 62, "majeur", "I vi IV V I iii IV V vi IV I V IV V I I",
          """5:4 3 1' 6 | 5:6 3:2 1:8 | 4:4 6 1' 6 | 5:12 r:4 | 5:4 1' 3' 1' | 7:6 5:2 3:8 | 6:4 5 4 2 | 5:12 r:4
           | 1':6 7:2 6:4 3 | 4:4 6 1':8 | 3':6 2':2 1':4 5 | 2':12 r:4 | 1':4 6 4 6 | 5:4 2:2 3 4:8 | 3:4 r 5 r | 1:16""", souple=.14, salle=(2.6, .4), niveau=.16)
    x.chant("guitare", 58, 0, tours=[0]).chant("flute", 48, 0, tours=[1]).arpege("guitare", "0 2 1 2 3 2 1 2", 2, 34, 0).nappe("cordes", 26, 0, tours=[1]).nappe("violoncelle", 24, -1, tours=[0]).basse("contrebasse", "0:16", 36)
    # Vitae (v0.58) : quelque chose de très patient ; dessous, un cœur, qui n'est pas pressé
    x = m("vitae", 56, 54, "mineur", "i VI i V+ iv i VI V+ i VI iv i VII VI V+ i",
          """r:8 5:4 6 | 5:12 r:4 | r:8 3:4 4 | 2:12 r:4 | 4:6 5:2 6:4 1' | 5:12 r:4 | 6,:4 1 3 4 | 7#,:12 r:4
           | 1':8 7:4 5 | 6:12 r:4 | 4:4 6 5 4 | 3:12 r:4 | 7,:4 2 4 5 | 6:8 5:4 3 | 2:4 4 2 7#, | 1:12 r:4""", souple=.12, salle=(4.0, .55), niveau=.17)
    x.chant("violoncelle", 54, 0, tours=[0]).chant("ouh", 50, 0, tours=[1]).nappe("choeur", 28, 0).arpege("celesta", "0 . . . 2 . . .", 2, 26, 1, tours=[1]).basse("contrebasse", "0:16", 42).rythme(grossecaisse="x.o.....x.o.....")
    # La Montagne des Lampes (v0.59) : quelqu'un monte, une lampe à la main, et il n'est pas pressé
    x = m("lampes", 80, 64, "dorien", "i VII IV i i III IV V i VII IV i III IV V i",
          """1:6 2:2 3:4 5 | 4:6 2:2 7,:8 | 6:4 5:2 4 6:4 1' | 5:12 r:4 | 5:6 4:2 3:4 1 | 3:4 5 7:8 | 6:4 4 5 6 | 5:12 r:4
           | 1':6 7:2 5:8 | 2':4 7 4:8 | 6:4 1' 7 6 | 5:12 r:4 | 7:4 5 3:8 | 4:4 6 1':4 6 | 5:6 4:2 2:8 | 1:12 r:4""", souple=.08, salle=(3.0, .45), niveau=.17)
    x.chant("cor", 48, 0, tours=[0]).chant("violoncelle", 54, 0, tours=[1], tierce="alto", vol2=38).arpege("harpe", "0 2 3 2", 4, 34, 0).nappe("cordes", 26, 0, tours=[1]).basse("contrebasse", "0:16", 42).arpege("glock", "0 . . . 2 . . .", 2, 22, 1, tours=[1])
    # Le cœur (v0.59) : il y a un battement, et tout le monde l'attend
    x = m("coeur", 60, 57, "mineur", "i i VI VI iv iv V i VI VII III i iv V i i",
          """r:16 | 5:8 4:4 3 | 1:12 r:4 | r:8 3:4 4 | 6:8 5:4 4 | 4:12 r:4 | 2:4 4 7#,:8 | 1:12 r:4
           | 3':8 1':4 6 | 2':8 7:4 4 | 5:12 r:4 | 1':4 7 5 3 | 4:4 6 5 4 | 5:8 7#,:8 | 1:12 r:4 | r:16""", souple=.12, salle=(3.6, .5), niveau=.16)
    x.chant("piano", 46, 0, tours=[0]).chant("violonseul", 44, 0, tours=[1]).nappe("cordes", 22, 0).basse("contrebasse", "0:16", 36).rythme(grossecaisse="x.o.............")
    # Les Terres sans Loi (v0.60) : une guitare, un violon qui n'est pas d'accord, et du vent
    x = m("sansloi", 104, 57, "dorien", "i i VII IV i III VII i IV IV i VII III IV V i",
          """1:3 5 3:2 4:3 3 1:2 | 5,:4 1 5:8 | 7:3 5 4:2 5:3 4 2:2 | 4:12 r:4 | 5:3 5 7:2 1':4 7 | 5:4 3:2 5 7:8 | 7:3 5 4:2 2:4 7, | 1:12 r:4
           | 6:4 1':2 6 4:4 6 | 1':6 7:2 6:8 | 5:3 3 5:2 1':4 7 | 5:4 4:2 2 7,:8 | 3:4 5 7 5 | 6:3 5 4:2 6:8 | 5:4 4 2 7, | 1:12 r:4""", souple=.05, salle=(1.8, .3), niveau=.16)
    x.chant("guitare", 60, 0, tours=[0]).chant("violonseul", 48, 0, tours=[1]).arpege("guitare", "0 . 2 1 . 2 1 2", 2, 36, 0).basse("bassepizz", "0:6 2:2 0:4 2:4", 54).nappe("alto", 22, 0, tours=[1])
    x.rythme(claves="....x.......x...").rythme(tours=[1], shaker="x.xxx.xxx.xxx.xx", grossecaisse="x.......x.......")
    # Le Caprice (v0.60) : un menuet où tout le monde fait semblant de s'amuser
    x = m("caprice", 118, 67, "majeur", "I I V V vi IV V I IV I ii V I IV V I",
          """1':4 5 3 | 1':2 7 1':4 5 | 7:4 5 2 | 7:2 6 5:8 | 6:4 1' 6 | 4:2 5 6:4 1' | 7:4 5 7 | 1':8 r:4
           | 6:2 5 4:4 6 | 5:2 4 3:4 5 | 4:2 3 2:4 4 | 5:8 r:4 | 1':4 5 3 | 6:2 7 1':4 6 | 5:4 7 2' | 1':8 r:4""", mesure=12, souple=.03, salle=(1.8, .3), niveau=.155)
    x.chant("clavecin", 58, 0, tours=[0]).chant("violonsvifs", 48, 0, tours=[1], tierce="hautbois", vol2=38).arpege("clavecin", "0 . 1 2 1 2", 2, 34, 0).basse("basson", "0:4 1:4 2:4", 46).rythme(tours=[1], triangle="x...........", tambourin="....x...x...")
    # La valse (v0.67) : un, deux, trois ; les pieds un peu trop en dehors
    x = m("valse", 104, 62, "majeur", "I V vi iii IV I ii V I V vi iii IV V I I",
          """5:4 3 1 | 7,:8 5:4 | 6:4 5 1 | 3:12 | 4:4 6 1' | 5:8 3:4 | 4:4 3 2 | 5:8 r:4 | 1':8 5:4 | 7:4 5 2' | 1':8 6:4 | 5:8 3:4 | 6:4 4 6 | 5:4 4 2 | 1:12 | r:12""", mesure=12, souple=.2, salle=(2.8, .4), niveau=.15)
    x.chant("piano", 50, tours=[0]).chant("violonseul", 52, tours=[1], tierce="clarinette", vol2=34).accords_("piano", "....x...x...", 28).basse("contrebasse", "0:12", 40).nappe("cordes", 26, 0, tours=[1])
    # Le cache-cache (v0.67) : sur la pointe des pieds
    x = m("cachecache", 112, 65, "majeur", "I I IV V I vi ii V IV iii ii I IV V I I",
          """1:2 r 3 r 5:4 3:2 r | 1':2 r 5 r 3:4 r:4 | 4:2 r 6 r 1':4 6:2 r | 5:2 4 3 2 5:4 r | 1:2 r 3 r 5:4 1':2 r | 6:2 r 1' r 3':4 r | 2':2 1' 6 4 2:4 4 | 5:8 r:8
           | 6:4 4:2 6 1':4 r | 5:4 3:2 5 7:4 r | 4:2 3 2 4 6:4 4 | 3:2 5 1' 5 3:4 r | 6:2 r 6 r 1':4 6 | 7:2 r 5 r 2':4 r | 1':2 r 5 r 1:4 r | r:16""", souple=.06, salle=(1.6, .24), niveau=.15)
    x.chant("clarinette", 50, tours=[0]).chant("flute", 50, tours=[1], tierce="clarinette", vol2=36).arpege("harpe", "0 . 2 . 1 . 2 .", 2, 34, 0).basse("bassepizz", "0:4 2:4 0:4 2:4", 54).rythme(tours=[1], triangle="x.......x.......")
    # La porte ouverte (v0.67) : la maison, puis la mélodie d'Angel, et tout le monde la connaît ; c'est le générique
    x = m("porte", 88, 62, "majeur", "I vi IV V I IV V V IV vi ii I IV I V I",
          """5,:2 1 5:6 4:2 3 2 | 3:6 1:2 5,:8 | 6,:2 1 4:6 3:2 2 1 | 2:12 r:4 | 5,:2 1 5:6 4:2 3 5 | 6:6 5:2 1':8 | 7:4 6:2 5 4:4 3 | 2:8 5,
           | 1':6 7:2 6:4 5 | 6:6 3:2 3:8 | 4:6 3:2 2:4 4 | 3:8 5, | 6,:2 1 4:6 5:2 6 1' | 1':6 7:2 5:8 | 4:4 3 2 7, | 1:12 r:4""", tours=3, souple=.16, salle=(3.6, .46), niveau=.16)
    x.chant("piano", 50, tours=[0]).arpege("piano", "0 . 2 . 1 . 2 .", 2, 24, -1, tours=[0]).chant("violonseul", 52, tours=[1], tierce="violoncelle", vol2=40).arpege("harpe", "0 2 3 4 5 4 3 2", 2, 38, tours=[1, 2]).nappe("cordes", 26, tours=[1])
    x.chant("violon", 60, tours=[2]).chant("flute", 44, tours=[2]).chant("cor", 46, -1, tours=[2], tierce="cor", vol2=38).nappe("cordes", 36, tours=[2]).nappe("choeur", 32, tours=[2]).basse("contrebasse", "0:8 2:8", 44, tours=[1, 2]).arpege("glock", "6 . . . 5 . . .", 2, 20, tours=[2]).rythme(tours=[2], timbale="x.......o.......", cymbale="x" + "." * 127)
    # Le Rivage (v0.66) : un accordéon, des bancs, et tout le monde regarde du même côté
    x = m("rivage", 88, 65, "majeur", "I vi IV V I iii IV V vi iii IV I ii V I I",
          """5:6 6:2 5:4 3 | 1':8 6:8 | 4:6 5:2 6:4 1' | 5:12 r:4 | 5:6 6:2 5:4 3 | 7:8 5:8 | 6:4 5 4 6 | 5:12 r:4
           | 1':6 7:2 6:4 5 | 3:8 5:8 | 4:6 5:2 6:4 4 | 5:12 3:4 | 2:4 4 6 5 | 4:4 2 7,:4 2 | 1:12 r:4 | r:16""", souple=.1, salle=(2.4, .35), niveau=.16)
    x.chant("accordeon", 50, 0, tours=[0]).chant("clarinette", 50, 0, tours=[1], tierce="flute", vol2=34).basse("contrebasse", "0:4 2:4 0:4 1:4", 44).arpege("harpe", ". 1 . 2 . 1 . 2", 2, 30, 0).nappe("cordes", 16, 0, tours=[1])
    # Les marées (v0.66) : le fond de la mer, sans la mer ; une cloche répond à une autre
    x = m("maree", 70, 57, "mineur", "i VII VI VII i iv VI V i VII III VI iv V i i",
          """1:8 5:8 | 7:8 2:8 | 1':8 6:8 | 7:12 r:4 | 5:8 3:8 | 4:8 6:8 | 1':8 6:4 3 | 5:12 r:4
           | 1':6 2':2 3':8 | 2':8 7:8 | 5:6 7:2 3':8 | 1':12 r:4 | 6:8 4:8 | 5:8 7#:8 | 1':16 | r:16""", souple=.12, salle=(5.0, .55), niveau=.15)
    x.chant("violoncelle", 48, 0, tours=[0]).chant("flute", 44, 0, tours=[1], tierce="violoncelle", vol2=32).nappe("choeur", 14, 0).arpege("harpe", "0 1 2 1 0 1 2 1", 2, 28, 0).basse("contrebasse", "0:16", 34).rythme(triangle="x...............")
    # La pleine mer (v0.66) : elle est revenue
    x = m("pleinemer", 84, 62, "majeur", "I V vi IV I V IV V vi IV I V IV V I I",
          """1:4 3 5:8 | 7:6 1':2 2':8 | 3':8 1':8 | 6:12 r:4 | 5:4 1' 3':8 | 2':6 1':2 7:8 | 1':8 6:4 4 | 5:16
           | 3':6 4':2 3':8 | 1':6 2':2 1':8 | 5:4 1' 3' 5' | 4':8 2':8 | 1':6 2':2 3':4 1' | 2':8 7:8 | 1':16 | r:16""", souple=.1, salle=(3.6, .45), niveau=.17)
    x.chant("violonseul", 54, 0, tours=[0]).chant("violonseul", 58, 0, tours=[1], tierce="violoncelle", vol2=44).nappe("cordes", 30, 0).nappe("choeur", 16, 0, tours=[1]).arpege("harpe", "0 1 2 3 2 1 2 1", 2, 34, 0).basse("contrebasse", "0:8 2:8", 46).rythme(tours=[1], triangle="x.......x.......", grossecaisse="x...............")
    # La berceuse (v0.66) : un piano, la fenêtre ouverte
    x = m("berceuse", 52, 60, "majeur", "I IV I V vi IV ii V I iii IV I ii V I I",
          """3:8 5:4 3 | 4:8 6:8 | 3:8 1:8 | 2:16 | 1':8 7:4 5 | 6:8 4:8 | 4:4 3 2:8 | 5:16
           | 3:8 5:4 3 | 7:8 5:8 | 6:8 4:4 6 | 5:16 | 4:8 2:8 | 3:4 2 7,:8 | 1:16 | r:16""", souple=.22, salle=(4.6, .55), niveau=.14)
    x.chant("piano", 46, 0).chant("violoncelle", 28, -1, tours=[1]).nappe("cordes", 16, 0, tours=[1]).arpege("piano", "0 . 2 . 1 . 2 .", 2, 22, -1).basse("contrebasse", "0:16", 24, tours=[1])
    # La Forêt Blanche (v0.65) : de la neige, et rien qui bouge
    x = m("blanche", 72, 64, "majeur", "I iii IV I vi IV ii V I iii vi IV ii V I I",
          """5:4 r r 3 | 7:8 5:4 r | 6:4 r 4 r | 5:12 r:4 | 1':4 r r 6 | 4:8 6:4 r | 2:4 r 4 6 | 5:12 r:4
           | 3':4 r r 1' | 7:8 5:4 r | 6:4 1' 6 r | 4:12 r:4 | 2:4 4 6 1' | 7:8 5:4 r | 1':16 | r:16""", souple=.12, salle=(4.4, .5), niveau=.15)
    x.chant("celesta", 42, 0, tours=[0]).chant("flute", 44, 0, tours=[1], tierce="celesta", vol2=26).nappe("cordes", 18, 0).arpege("harpe", "0 . 2 . 1 . 3 .", 2, 24, 0).basse("contrebasse", "0:16", 26).rythme(tours=[1], triangle="x...............")
    # Dedans (v0.65) : il n'y a pas de haut, il n'y a pas de bruit
    x = m("dedans", 50, 57, "mineur", "i i VI VI iv iv i i VI VI iv iv i VII i i",
          """5:8 r | r:16 | 6:8 5:4 r | r:16 | 4:8 r | 3:4 1 r:8 | 5:8 r | r:16
           | 1':8 r | 7:4 5 r:8 | 6:8 r | r:8 4:4 3 | 5:8 r | 7:8 r | 1':16 | r:16""", souple=.2, salle=(7.0, .65), niveau=.13)
    x.chant("celesta", 34, 0).nappe("choeur", 20, 0).nappe("cordes", 14, -1, tours=[1]).basse("contrebasse", "0:16", 26)
    # Noam (v0.65) : une clarinette, très bas ; elle dit bonjour à tout le monde
    x = m("noam", 64, 58, "mineur", "i VI III VII iv i VI V VI VII III i iv V I I",
          """5:6 6:2 5:4 3 | 1:12 r:4 | 3:6 4:2 5:4 7 | 7:8 5:8 | 6:6 5:2 4:4 6 | 5:12 r:4 | 4:4 3 1:8 | 2:12 r:4
           | 1':8 6:4 1' | 2':8 7:8 | 3':6 2':2 1':4 7 | 5:12 r:4 | 6:4 4 1':8 | 7:8 5:8 | 3#:16 | r:16""", souple=.18, salle=(4.0, .5), niveau=.15)
    x.chant("clarinette", 46, -1, tours=[0]).chant("violoncelle", 48, 0, tours=[1], tierce="clarinette", vol2=30).nappe("cordes", 20, 0, tours=[1]).arpege("piano", "0 . . 1 . . 2 .", 2, 24, -1).basse("contrebasse", "0:16", 30)
    # Le Théâtre du Ciel (v0.64) : les trois coups, et tout le monde cherche son chapeau
    x = m("theatre", 118, 67, "mineur", "i i V V i i V i VI III iv i ii V i V",
          """1:4 r:2 1 3:4 r:2 3 | 5:6 4:2 3:4 1 | 7#:4 r:2 7# 2:4 r:2 2 | 5:12 r:4 | 1:4 r:2 1 3:4 r:2 5 | 1':6 7:2 6:4 5 | 4:4 2 7#,:4 2 | 1:12 r:4
           | 6:8 1':4 6 | 5:8 3:4 5 | 4:4 6 1':4 6 | 5:12 r:4 | 4:4 3 2:4 4 | 5:4 7# 2':4 7# | 1':12 r:4 | r:16""", souple=.04, salle=(1.8, .3), niveau=.17)
    x.chant("basson", 56, 0, tours=[0]).chant("clarinette", 54, 0, tours=[1], tierce="flute", vol2=36).basse("bassepizz", "0:4 2:4 0:4 1:4", 54).arpege("pizz", ". 1 . 2 . 1 . 2", 2, 38, 0).nappe("cordes", 16, 0, tours=[1])
    x.rythme(triangle="....x.......x...").rythme(tours=[1], tambourin="..x...x...x...x.", grossecaisse="x...............")
    # La veille (v0.64) : une lampe, une chaise, et quelqu'un qui ne dort pas pour que quelqu'un d'autre dorme
    x = m("veille", 58, 60, "mineur", "i VI iv V i III iv i VI VII i VI iv V i i",
          """5:8 r:4 3 | 6:12 5:4 | 4:8 r:4 6 | 5:16 | 5:8 r:4 7 | 1':12 7:4 | 6:8 4 | 3:16
           | 1':8 r:4 6 | 7:12 5:4 | 5:8 3 | 6:16 | 4:8 6 | 5:12 7#:4 | 1':16 | r:16""", souple=.18, salle=(4.0, .5), niveau=.14)
    x.chant("celesta", 40, 0, tours=[0]).chant("violoncelle", 44, 0, tours=[1]).nappe("cordes", 20, 0).arpege("harpe", "0 . . 2 . . 1 .", 2, 22, 0).basse("contrebasse", "0:16", 28)
    # Cinquième acte (v0.64) : il commence assis, et il finit debout
    x = m("acte5", 76, 60, "majeur", "I V vi IV I V IV I vi iii IV I ii V I I",
          """3:8 5 | 2:12 5,:4 | 1:8 3 | 4:12 3:4 | 3:8 5 | 7:8 5 | 6:8 4 | 5:16
           | 1':8 6 | 7:8 5 | 6:4 1' 6:8 | 5:12 3:4 | 4:4 6 2':8 | 7:8 2' | 1':16 | r:16""", souple=.12, salle=(3.2, .45), niveau=.16)
    x.chant("piano", 50, 0, tours=[0]).chant("violonseul", 54, 0, tours=[1], tierce="violoncelle", vol2=38).nappe("cordes", 26, 0, tours=[1]).nappe("choeur", 14, 0, tours=[1]).arpege("piano", "0 1 2 1 0 1 2 1", 2, 28, -1).basse("contrebasse", "0:8 2:8", 40)
    # Le Paquebot des Nuages (v0.63) : un petit orchestre de croisière, qui n'est jamais pressé d'arriver
    x = m("paquebot", 104, 65, "majeur", "I vi ii V I vi ii V IV IV iii vi ii V I I",
          """5:4 6 1':6 6:2 | 5:8 3:4 r | 2:4 4 6:6 4:2 | 5:12 r:4 | 5:4 6 1':4 3' | 2':6 1':2 6:8 | 4:4 6 2':4 1' | 7:12 r:4
           | 1':6 6:2 4:4 6 | 1':4 2' 1':8 | 7:6 5:2 3:4 5 | 6:12 r:4 | 4:4 3 2:4 6 | 5:6 4:2 2:4 7 | 1':12 r:4 | r:16""", souple=.08, salle=(1.8, .3), niveau=.17)
    x.chant("clarinette", 54, 0, tours=[0]).chant("violonseul", 50, 0, tours=[1], tierce="clarinette", vol2=38).basse("contrebasse", "0:4 2:4 0:4 1:4", 50).arpege("pizz", ". 2 . 1 . 2 . 1", 2, 34, 0).nappe("accordeon", 18, 0, tours=[1])
    x.rythme(triangle="....x.......x...").rythme(tours=[1], tambourin="....x..x....x...")
    # La dérive (v0.63) : le pont, la nuit ; quelqu'un s'accoude à côté de toi
    x = m("derive", 66, 57, "mineur", "i VI III VII i iv VI V VI III iv i VI VII i i",
          """1:8 5:8 | 6:12 5:4 | 3:8 5:4 7 | 7:8 2:8 | 1':8 7:4 5 | 4:12 r:4 | 6:8 1':4 6 | 5:12 r:4
           | 6:8 3':4 1' | 5:12 3:4 | 4:8 6:4 4 | 5:12 r:4 | 1':8 6:8 | 7:8 2':4 7 | 1':16 | r:16""", souple=.12, salle=(4.0, .5), niveau=.15)
    x.chant("violoncelle", 50, 0, tours=[0]).chant("clarinette", 46, 0, tours=[1], tierce="violoncelle", vol2=36).nappe("cordes", 24, 0).arpege("harpe", "0 . 1 . 2 . 1 .", 2, 26, 0).basse("contrebasse", "0:16", 34)
    # Soren (v0.63) : la valse du gala, jouée au piano, lentement, par quelqu'un qui la connaissait par cœur et ne l'avait dit à personne
    x = m("soren", 63, 62, "majeur", "I iii vi IV I V IV I vi iii IV I ii V I I",
          """5:12 3:4 | 5:16 | 6:12 5:4 | 1':8 6:8 | 5:12 6:4 | 7:12 5:4 | 6:8 4:8 | 5:16
           | 1':12 7:4 | 5:8 3:8 | 4:8 6:4 1' | 5:16 | 6:8 4:8 | 2:12 7:4 | 1':16 | r:16""", souple=.2, salle=(4.4, .55), niveau=.15)
    x.chant("piano", 50, 0).chant("violonseul", 34, 0, tours=[1]).nappe("cordes", 20, 0, tours=[1]).arpege("piano", "0 . . 1 . . 2 .", 1, 26, -1).basse("violoncelle", "0:16", 28, tours=[1])
    # Le Pays des Mille Fêtes (v0.62) : une fanfare de village, un accordéon, et tout le monde un peu en avance
    x = m("fete", 126, 60, "majeur", "I I V V V V I I IV IV I vi ii V I I",
          """1:2 3 5 3 6:4 5 | 3:2 5 1' 5 3:8 | 2:2 4 5 4 7:4 6 | 5:2 4 3 2 5:8 | 2:2 4 5 7 2':4 7 | 6:2 5 4 3 2:8 | 1:2 3 5 1' 3':4 1' | 5:4 3 1:8
           | 4:2 6 1' 6 4':4 3' | 1':2 6 4 6 1':8 | 5:2 1' 3' 1' 5:4 6 | 1':2 7 6 5 6:8 | 4:2 6 2' 6 4:4 2 | 5:2 7 2' 7 5:8 | 3':4 2' 1' 5 | 1':12 r:4""", souple=.02, salle=(1.4, .25), niveau=.17)
    x.chant("accordeon", 56, 0, tours=[0]).chant("clarinette", 52, 0, tours=[1], tierce="flute", vol2=40).basse("tuba", "0:4 2:4 0:4 2:4", 54).arpege("pizz", ". 0 . 2 . 0 . 2", 2, 40, 0).nappe("accordeon", 20, 0, tours=[1])
    x.rythme(grossecaisse="x.......x.......", triangle="....x.......x...").rythme(tours=[1], tambourin="..x...x...x...x.")
    # Le Grand Bal (v0.62) : une valse lente ; on garde la prochaine pour quelqu'un
    x = m("bal", 92, 62, "majeur", "I iii vi IV I V IV V vi iii IV I ii V I I",
          """5:8 3:4 5 | 7:8 5:4 r | 1':8 6:4 1' | 6:12 r:4 | 5:6 6:2 5:4 3 | 2:12 r:4 | 4:6 5:2 6:4 1' | 7:12 r:4
           | 3':8 1':4 6 | 7:8 5:4 3 | 6:6 7:2 1':4 6 | 5:12 r:4 | 4:4 6 2':4 1' | 7:8 2':4 4' | 3':12 2':4 | 1':12 r:4""", souple=.12, salle=(2.6, .4), niveau=.16)
    x.chant("violonseul", 52, 0, tours=[0]).chant("violoncelle", 52, 0, tours=[1], tierce="violonseul", vol2=40).nappe("cordes", 28, 0).basse("contrebasse", "0:8 2:8", 44).arpege("harpe", ". . 1 2 . . 1 2", 2, 32, 0).rythme(tours=[1], triangle="x...............")
    # Le Vide (v0.62) : une boîte à musique à qui il manque des notes
    x = m("vide", 66, 64, "mineur", "i i VI VI iv iv i i III III VI VI iv iv V V",
          """5:4 r 3 r | 1:4 r r:8 | 6:4 r 3 r | r:8 1:4 r | 4:4 r 6 r | r:16 | 5:4 r 3 r | 1:8 r:8
           | 3:4 r 5 r | r:8 7:4 r | 6:4 r 1' r | r:16 | 4:4 r 6 r | 1':4 r r:8 | 7#:4 r 5 r | r:16""", souple=.1, salle=(5.0, .6), niveau=.14)
    x.chant("celesta", 46, 1).nappe("choeur", 16, 0, tours=[1]).nappe("violoncelle", 20, -1).basse("contrebasse", "0:16", 30)
    # Le Grand Tribunal (v0.61) : un choral, dans un bâtiment beaucoup plus vieux que tout le monde
    x = m("tribunal", 72, 60, "majeur", "I V vi IV I IV V V vi iii IV I ii V I I",
          """1:6 2:2 3:8 | 2:4 5, 7,:8 | 1:6 3:2 5:8 | 4:12 r:4 | 5:4 1':4 7 5 | 6:6 5:2 4:8 | 3:4 2 1 2 | 2:12 r:4
           | 1':6 7:2 6:8 | 5:4 7 5:8 | 6:4 1' 6 4 | 5:12 r:4 | 4:4 6 2':4 1' | 7:6 5:2 2:8 | 1':16 | 1:12 r:4""", souple=.08, salle=(4.2, .5), niveau=.165)
    x.chant("cor", 50, 0, tours=[0]).chant("violoncelle", 54, 0, tours=[1], tierce="alto", vol2=38).nappe("cordes", 30, 0).arpege("harpe", "0 . 2 . 1 . 2 .", 4, 30, 0).basse("contrebasse", "0:16", 44).nappe("choeur", 20, 0, tours=[1]).rythme(grossecaisse="x...............")
    # L'audience (v0.61) : une pendule, des pas sur du bois, et quelqu'un qui pose une question
    x = m("audience", 100, 57, "mineur", "i i iv iv V V i i VI VI iv iv ii V i V",
          """r:4 1:2 3 5:8 | r:4 5:2 4 3:8 | r:4 4:2 6 1':8 | r:4 1':2 7 6:8 | 5:4 7#, 2 5 | 4:6 3:2 2:8 | 1:12 r:4 | r:16
           | 6:6 5:2 3:8 | 1':4 6 3 6 | 4:6 3:2 1:8 | 6:4 4 1 4 | 2:4 4 7:4 6 | 5:4 7# 2':8 | 1':6 7:2 5:8 | 5:4 4 2 7#,""", souple=.03, salle=(2.2, .35), niveau=.16)
    x.chant("clarinette", 50, 0, tours=[0]).chant("violonseul", 48, 0, tours=[1]).arpege("pizz", "0 . 1 . 2 . 1 .", 2, 42, 0).basse("bassepizz", "0:6 0:2 2:8", 54).nappe("violoncelle", 24, -1).rythme(bois="x.......x.......", claves="....x.......x...").rythme(tours=[1], triangle="x...............")
    # Le Dévoreur (v0.61) : le dernier combat ; le thème monte, et ne redescend plus
    x = m("devoreur", 148, 50, "mineur", "i i VI VII i i iv V VI VII i III iv VI V V",
          """1:2 1 3 1 5:4 4:2 3 | 1:2 1 3 1 6:4 5 | 6:2 6 5 3 1':4 6 | 7:4 5:2 7 2':8 | 1':2 1' 7 5 3:4 5 | 1':2 1' 7 5 3':8 | 4':4 3':2 1' 6:4 4 | 5:4 7# 2':8
           | 3':6 1':2 6:8 | 2':6 7:2 5:8 | 1':4 3' 5':4 3' | 5':6 4':2 3':8 | 4':4 1' 6 4 | 6:4 1' 3' 6 | 5:2 5 7# 7# 2':2 2' 4' 4' | 7#:4 5 2 7#,""", souple=0, salle=(2.8, .4), niveau=.18)
    x.chant("violonsvifs", 58, 0, tours=[0], tierce="alto", vol2=42).chant("trompette", 54, 0, tours=[1]).chant("violonsvifs", 44, 1, tours=[1]).arpege("cordes", "0 0 1 0 2 0 1 0", 2, 38, -1).basse("contrebasse", "0:4 0:4 0:4 2:4", 60).basse("tuba", "0:8 0:8", 50).nappe("choeur", 34, 0)
    x.rythme(grossecaisse="x..x..x.x..x..x.", hat="..x...x...x...x.").rythme(tours=[1], grossecaisse="x.x...x.x.x...x.", shaker="x.x.x.x.x.x.x.x.")
    # L'aube (v0.61) : on a gagné, et personne n'a envie de crier
    x = m("aube", 58, 55, "majeur", "I iii vi IV I V IV V vi iii IV I ii V I I",
          """r:8 5:4 3 | 7:12 r:4 | 6:6 5:2 3:8 | 4:12 r:4 | 5:4 1' 3':8 | 2':12 r:4 | 1':4 6 4 6 | 5:12 r:4
           | 1':6 7:2 6:8 | 7:4 5 3:8 | 6:4 1' 6:4 4 | 5:12 r:4 | 4:4 6 2':8 | 1':4 7 5 2 | 3:4 5 1':8 | 1:12 r:4""", souple=.3, salle=(4.0, .55), niveau=.145)
    x.chant("piano", 48, 0, tours=[0]).chant("violonseul", 44, 0, tours=[1]).nappe("cordes", 24, 0).arpege("harpe", "0 2 1 3", 4, 26, 0, tours=[1]).basse("contrebasse", "0:16", 34)
    # La Forge des Étoiles (v0.53) : un marteau qui bat la mesure, et une chanson de métier par-dessus
    x = m("enclume", 96, 50, "dorien", "i i IV i VII IV i V i III IV VII i IV V i",
          """1:4 1 5 4 | 3:6 4:2 5:8 | 6:4 6 5 4 | 5:12 r:4 | 7:4 7 1' 7 | 6:6 5:2 4:8 | 3:4 4 5 3 | 2:12 r:4
           | 1':6 7:2 5:8 | 3:4 5 7 5 | 6:6 7:2 1':8 | 7:12 r:4 | 5:4 1' 7 5 | 6:4 4 6 1' | 7:6 5:2 2:8 | 1:12 r:4""", souple=.05, salle=(2.6, .4), niveau=.16)
    x.chant("basson", 56, 0, tours=[0]).chant("cor", 56, 0, tours=[1]).chant("clarinette", 44, 1, tours=[1])
    x.nappe("violoncelle", 32, -1).arpege("pizz", "0 . 2 . 1 . 2 .", 2, 40, 0).basse("tuba", "0:8 2:8", 48)
    x.rythme(claves="x.......x.......", grossecaisse="x.......x.......", triangle="....x.......x..." ).rythme(tours=[1], bois="..x...x...x...x.")
    # Seth (v0.53) : une chanson légère, jouée très doucement
    x = m("seth", 66, 55, "majeur", "I vi IV V I iii IV V vi IV I V IV V I I",
          """5:4 3 1' 6 | 5:6 3:2 1:8 | 4:4 6 1' 6 | 5:12 r:4 | 5:4 1' 3' 1' | 7:6 5:2 3:8 | 6:4 5 4 2 | 5:12 r:4
           | 1':6 7:2 6:4 3 | 4:4 6 1':8 | 3':6 2':2 1':4 5 | 2':12 r:4 | 1':4 6 4 6 | 5:4 2:2 3 4:8 | 3:4 r 5 r | 1:16""", souple=.4, salle=(3.4, .5), niveau=.13)
    x.chant("clarinette", 46, 0, tours=[0]).chant("violonseul", 44, 0, tours=[1]).arpege("guitare", "0 2 1 2 3 2 1 2", 2, 34, 0).nappe("cordes", 24, 0, tours=[1]).basse("contrebasse", "0:16", 34)
    # Karia (v0.53) : un club de jazz, à trois heures du matin, et quelqu'un qui n'a pas fini de travailler
    x = m("karia", 92, 48, "dorien", "i IV i i IV VII i V i IV III VI ii V i V",
          """5:4 4:2 3 1:8 | r:2 3 4 5 6:4 4 | 5:6 3:2 1:8 | r:4 7, 1 3 | 4:4 6:2 5 4:8 | r:2 2 4 6 7:4 5 | 5:6 4:2 3:8 | 2:12 r:4
           | 1':6 7:2 5:4 3 | 4:4 6:2 1' 6:8 | 5:4 7 2':4 7 | 1':6 6:2 3:8 | 4:4 2 6 4 | 5:6 7:2 2':8 | 1':4 5 3 1 | r:4 7,:4 2 5,""", souple=.1, salle=(1.8, .3), niveau=.17)
    x.chant("vibraphone", 54, 1, tours=[0]).chant("trompette", 40, 0, tours=[1]).chant("piano", 40, 0, tours=[1])
    x.nappe("piano", 30, 0).basse("bassepizz", "0:4 1:4 2:4 1:4", 62).rythme(balai="x...x..xx...x..x", hat="....x.......x...", kick="x.........x.....")
    # La montée vers la Forge (v0.52) : une boîte à musique qui prend son élan, et le ciel qui répond
    x = m("etoiles", 84, 62, "lydien", "I II I V vi II V V I II iii vi II V I I",
          """5:4 1' 7 5 | 6:6 4:2 2:8 | 3:4 5 1' 7 | 2':12 r:4 | 1':4 7 6 3 | 4:6 6:2 2':8 | 7:4 6 5 2 | 5:12 r:4
           | 1':6 5:2 3:4 5 | 6:4 2' 1' 6 | 7:6 5:2 3:8 | 6:4 1' 3' 1' | 2':6 1':2 6:4 4 | 5:4 7 2' 7 | 1':16 | r:16""", souple=.12, salle=(4.0, .55), niveau=.15)
    x.chant("celesta", 50, 1, tours=[0]).chant("violon", 46, 0, tours=[1]).chant("flute", 40, 1, tours=[1])
    x.nappe("cordes", 28, 0).nappe("choeur", 30, 0, tours=[1]).arpege("harpe", "0 1 2 3 4 3 2 1", 2, 34, 0).basse("contrebasse", "0:8 2:8", 42)
    x.rythme(tours=[1], triangle="x.......x......." * 2)
    # Le Champ des Lames (v0.51) : un cor, très loin, et une marche qui a posé ses armes
    x = m("lames", 72, 57, "dorien", "i i VII i III IV VII i VI III iv V i VII IV i",
          """1:6 5,:2 1:4 3 | 4:6 3:2 1:8 | 7,:4 2 5:6 4:2 | 3:12 r:4 | 5:6 3:2 5:4 7 | 6:8 4:4 6 | 5:4 4 2 7, | 1:12 r:4
           | 1':6 6:2 3:8 | 5:6 3:2 1:8 | 4:4 6 1':6 7:2 | 5:12 r:4 | 1':4 7 5 3 | 4:6 2:2 7,:8 | 1:4 4 6:6 4:2 | 1:12 r:4""", souple=.16, salle=(4.4, .6), niveau=.14)
    x.chant("cor", 54, 0, tours=[0]).chant("violoncelle", 50, 0, tours=[1]).chant("flutepan", 38, 1, tours=[1])
    x.nappe("cordes", 28, 0).nappe("choeur", 24, 0, tours=[1]).arpege("harpe", "0 . . 2 . . 4 .", 2, 30, 0, tours=[1]).basse("contrebasse", "0:16", 44)
    x.rythme(taiko="x.......x.x....." + "." * 16, caisse="....x..x........" + "." * 16).rythme(tours=[1], triangle="x" + "." * 31)
    x = m("mystere", 70, 66, "mineur", "i i bII i VI iv V+ i i bII VII i VI iv V+ i",
          """5:12 4:4 | 3:4 1:12 | 2b:8 4:4 6 | 5:16 | 3:8 6:4 5 | 4:12 1:4 | 2:8 7#, | 1:16 | 1':8 7:4 5 | 6:12 4:4 | 4:4 7 2':8 | 1':16 | 6:8 3 | 4:4 6 1':8 | 7#:12 5:4 | 1:16""", souple=.1, salle=(4.0, .6), niveau=.12)
    x.chant("celesta", 46, tours=[0]).chant("clarinette", 38, -1, tours=[0]).chant("ouh", 48, tours=[1]).chant("violonseul", 32, tours=[1]).arpege("harpe", "0 . 2 . 4 . 5 .", 2, 38).nappe("tremolo", 18, 0).nappe("violoncelle", 26, -1, voix=2)
    x.nappe("choeur", 22, -1, tours=[1]).basse("contrebasse", "0:16", 44).rythme(grossecaisse="o" + "." * 63)
    # Combats
    x = m("combat", 152, 64, "mineur", "i VI VII i i VI VII V+ iv i iv V+ VI VII i i",
          """5:2 5 1':4 7:2 5 4 5 | 6:4 3 1':2 7 6:4 | 4:2 4 7:4 2':2 7 4:4 | 5:12 r:4 | 3':4 2':2 1' 7 5 1':4 | 1':2 7 6:4 3 6 | 7:4 2' 4':2 2' 7:4 | 7#:12 r:4
           | 1':6 6:2 4:4 6 | 5:6 3:2 1:4 5 | 6:2 5 4:4 1' 6 | 7#:4 2' 5:8 | 3':4 1' 6:2 1' 3':4 | 4':4 2' 7:2 2' 4':4 | 5':6 3':2 1':4 5 | 1':12 r:4""", salle=(1.5, .22), niveau=.18)
    x.chant("violon", 60, tours=[0]).chant("violons2", 48, -1, tours=[0]).chant("trompette", 56, tours=[1]).chant("cor", 58, -1, tierce="trombone", vol2=46, tours=[1]).chant("violon", 46, tours=[1])
    x.arpege("violonsvifs", "0 2 3 2 0 2 3 4", 2, 46, 0).arpege("vives", "0 0 2 0 0 0 2 0", 2, 50, -1).nappe("cordes", 30, 0).accords_("cuivres", "x.....x.........", 44, 0, tours=[1])
    x.basse("contrebasse", "0:2 0:2 3:2 0:2 0:2 0:2 2:2 3:2", 56).basse("basse", "0:2 0:2 3:2 0:2 0:2 0:2 2:2 3:2", 58).rythme(kick="x.....x.x.......", snare="....X.......X..o", hat="x.o.x.o.x.o.x.o.", cymbale="x" + "." * 127, taiko="x.....x.....x...", timbale="x.......o.......").roulement(15, 16, 62).roulement(31, 16, 64)
    x = m("boss", 160, 60, "mineur", "i bII i V+ VI VII i V+ iv i bII V+ VI iv V+ i",
          """1':2 1' r 1' 7 1' 3':4 | 2'b:2 2'b r 6 4 6 2'b:4 | 1':2 5 3 5 1' 3' 5':4 | 4':4 2' 7#:8 | 6:2 1' 3':4 1':2 6 3:4 | 7:2 2' 4':4 2':2 7 4:4 | 5:2 1' 3' 5' 3':4 1' | 7#:12 r:4
           | 4':6 3':2 1':4 6 | 3':6 2':2 1':4 5 | 2'b:6 1':2 6:4 4 | 2':4 7# 5:8 | 3':8 6:4 1' | 4':8 1':4 4' | 5':4 4' 2' 7# | 1':12 r:4""", salle=(2.0, .3), niveau=.19)
    x.chant("trompette", 58, tours=[0]).chant("cor", 58, -1, tours=[0]).chant("violon", 62, tours=[1]).chant("violons2", 54, -1, tours=[1]).chant("trombone", 56, -1, tours=[1], tierce="tuba", vol2=40)
    x.arpege("vives", "0 0 2 0 1 0 2 1", 2, 56, -1).arpege("violonsvifs", "0 0 2 0 1 0 2 1", 2, 46, 0).nappe("choeur", 46, 0).nappe("choeur", 40, -1, voix=2).nappe("tremolo", 26, 0).accords_("cuivres", "x..x..x.........", 50, 0)
    x.basse("contrebasse", "0:2 0:2 0:2 3:2 0:2 0:2 2:2 1:2", 60).basse("basse", "0:2 0:2 0:2 3:2 0:2 0:2 2:2 1:2", 60).basse("tuba", "0:16", 44).rythme(kick="x..x..x.x..x....", snare="....X.......X.oo", taiko="X..x..x.X..x..xx", timbale="x.......x.......", grossecaisse="X...............", hat="x.x.x.x.x.x.x.x.", cymbale="x" + "." * 63).roulement(15, 16, 66).roulement(31, 24, 68).arpege("glas", "0" + " ." * 63, 1, 40, 0)
    # Fins de combat
    x = m("victoire", 120, 60, "majeur", "I IV V I IV V I I",
          """5,:2 1 3 5:6 3:2 5 | 6:4 4 6 1' | 7:2 5 7 2':10 | 1':12 r:4 | 6:4 1':2 6 4:4 6 | 5:4 2' 7 5 | 1':6 5:2 3:4 5 | 1':12 r:4""", salle=(1.9, .28), niveau=.17)
    x.chant("trompette", 56, tours=[0], tierce="cor", vol2=52).chant("violon", 44, tours=[0]).chant("flute", 54, tours=[1], tierce="clarinette", vol2=44).chant("violon", 46, tours=[1]).arpege("harpe", "0 1 2 3", 2, 44).nappe("cordes", 36)
    x.basse("contrebasse", "0:4 0:4 -1:4 0:4", 52).basse("bassepizz", "0:4 0:4 -1:4 0:4", 52).nappe("trombone", 28, -1, voix=2, tours=[0]).rythme(timbale="x.......x.......", caisse="....o..o....o.o.", tambourin="..x...x...x...x.", cymbale="x" + "." * 127).arpege("glock", "3 . 4 . 5 . 4 .", 2, 22, 0, tours=[1])
    x = m("defaite", 60, 57, "mineur", "i VI iv V+", "5:6 4:2 3:4 1 | 3:8 1 | 4:4 3 2 1 | 7#,:16", tours=1, souple=.4, salle=(3.0, .44), niveau=.13)
    x.chant("piano", 54).chant("violoncelle", 46, -1).nappe("cordes", 32).basse("contrebasse", "0:16", 44)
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
    def vrai(ins, l, pas, fin, secours, vel=100):
        """Les mêmes notes par un vrai instrument (l : notes ou accords) ; sans FluidSynth, le son calculé."""
        import orchestre
        if not orchestre.disponible(): return secours
        from scipy.signal import resample_poly
        S = orchestre.Synthe(16); ev = []; n = int((pas * (len(l) - 1) + fin) * orchestre.FS)
        for c, i in enumerate(ins if isinstance(ins, tuple) else (ins,)):
            b, p, _, f, _ = orchestre.INSTRUMENTS[i]; S.choisir(c, b, p, 64)
            for k, h in enumerate(l):
                for q in (h if isinstance(h, tuple) else (h,)): ev.append((int(k * pas * orchestre.FS), k, "noteon", (c, q, int(vel * f))))
        x = S.jouer(ev, n).mean(1); S.fermer()
        return resample_poly(x, 1, 3) * np.minimum(1, np.linspace(1, 0, n // 3 + (n % 3 > 0)) * 3)
    def plus(*xs):
        xs = [x / np.max(np.abs(x)) if len(x) else x for x in xs[:1]] + list(xs[1:])
        n = max(map(len, xs)); return sum(np.pad(x, (0, n - len(x))) for x in xs)
    t = T(.05)
    return dict(
        curseur=(0.3, vrai("pizz", [79], .02, .09, notes([79], .02, .02, fin=.06))), valider=(0.5, vrai(("celesta", "pizz"), [76, 83], .06, .3, notes([76, 83], .05, .05, fin=.14))), retour=(0.45, vrai(("celesta", "pizz"), [76, 69], .06, .25, notes([76, 69], .05, .045, fin=.12))),
        voix=(.3, (np.sin(TAU * 440 * t) + .5 * np.sin(TAU * 880 * t) + .25 * np.sin(TAU * 1320 * t)) * np.hanning(len(t))),
        coffre=(0.7, plus(vrai(("harpe", "celesta"), [67, 71, 74, 79, 83, 86], .06, .7, notes([67, 71, 74, 79, 83], .07, .12)), souffle(.12, 200, 1500, .04) * .5)),
        objet=(0.6, vrai(("harpe", "glock"), [72, 76, 79, 84], .06, .6, notes([72, 76, 79, 84], .06, .11))), souvenir=(0.6, vrai(("boite", "harpe"), [81, 85, 88, 93, 97], .09, 1.0, notes([81, 85, 88, 93, 97], .08, .2, (1, 0, .3, .1), .6))),
        porte=(.5, plus(souffle(.35, 150, 900, .12, .05), balayage(.2, 150, 90, .07))), saut=(.45, balayage(.18, 260, 720, .09)),
        bond=(.6, plus(balayage(.16, 420, 110, .05), souffle(.08, 400, 4000, .02))), frappe=(.75, plus(souffle(.18, 500, 7000, .035), balayage(.2, 210, 55, .07, (1, .5, .3)))),
        parfait=(0.65, plus(vrai(("glock", "celesta"), [88, 95], .05, .45, notes([88, 95], .04, .08, fin=.22)), souffle(.15, 900, 7600, .04) * .5)), rate=(.45, notes([62, 58], .09, .07, (1, .5, .4, .3), .18)),
        aie=(.7, plus(balayage(.25, 330, 90, .09, (1, .6, .5, .3)), souffle(.1, 300, 3000, .03))), pare=(.6, plus(notes([90], .01, .06, (1, .4, .5, .3), .2), souffle(.05, 2000, 7800, .012))),
        sort=(.6, plus(balayage(.5, 300, 1500, .2, (1, .2, .4)), souffle(.5, 2500, 7800, .16, .1) * .4)), soin=(0.55, vrai(("harpe", "vibraphone"), [72, 76, 79, 84, 88], .07, .7, notes([72, 79, 84, 88], .09, .22, (1, .1, .15), .5))),
        ennemi_ko=(.65, plus(balayage(.55, 500, 50, .2, (1, .6, .4, .2)), souffle(.5, 200, 2500, .14) * .5)), fuite=(.45, plus(*[np.pad(souffle(.05, 300, 2500, .012), (int(k * .07 * F), 0)) for k in range(5)])),
        niveau=(0.65, vrai(("trompette", "harpe", "violonsvifs"), [67, 72, 76, (72, 76, 79, 84)], .1, .9, notes([67, 72, 76, 79, 84], .075, .16, (1, .5, .3, .15), .5))), reussi=(0.65, vrai(("harpe", "glock", "pizz"), [72, 76, 79, 84, 79, (76, 84, 88)], .08, .8, notes([72, 76, 79, 84, 79, 84], .08, .14, (1, .35, .15), .4))),
        erreur=(0.55, vrai(("bassepizz", "basson"), [55, 54], .14, .3, notes([55, 54], .12, .1, (1, .7, .6, .5, .3), .22))), alerte=(0.65, vrai(("violonsvifs", "xylophone"), [(76, 82), (75, 81), (76, 82)], .09, .3, notes([84, 78, 84], .09, .07, (1, .6, .5, .4), .2))),
        portail=(.6, plus(balayage(.8, 180, 1400, .35, (1, .3, .2)), souffle(.8, 1500, 7000, .3, .25) * .5)), pousser=(.55, souffle(.28, 80, 700, .11, .03)),
        ble=(.4, souffle(.12, 2200, 7800, .035, .015)), grondement=(.8, souffle(.9, 30, 240, .32, .05)), eclair=(.7, plus(souffle(.6, 200, 7000, .13), balayage(.5, 120, 40, .2))),
        page=(.5, plus(souffle(.22, 1200, 7600, .06, .05), np.pad(souffle(.08, 600, 5000, .02), (2300, 0)) * .7)),
        rail=(.4, plus(souffle(.05, 300, 2600, .008, .001), np.pad(souffle(.05, 260, 2200, .008, .001), (1500, 0)) * .8)),
        cloche=(.7, vrai(("vibraphone", "celesta"), [72], .1, .9, notes([72], .1, .3, (1, .1, .3, .1), .8))),       # v0.49 : un do, joué à six hauteurs
        masque=(.55, plus(notes([74, 81, 86], .05, .09, (1, 0, .4), .3), souffle(.15, 3000, 7800, .05) * .4)), clic=(.5, souffle(.03, 900, 5000, .006, .001)),
        elan=(.7, plus(balayage(.7, 200, 1200, .4, (1, .5, .4, .2)), notes([79, 84, 91], .16, .2, fin=.4))), cristal=(0.55, vrai(("celesta", "glock"), [84, 91, 96, 103], .1, .9, notes([84, 91, 96, 103], .1, .3, (1, 0, .25, .1), .7))))


# les bruitages restent tous en mémoire : 16 bits pour les instruments, 8 bits pour les souffles et les coups
FINS = "curseur valider retour coffre objet souvenir soin niveau reussi erreur cristal alerte parfait voix".split()


def ecrire_wav(nom, x, vol, taux=16000):
    x = x / np.max(np.abs(x)) * vol
    f = min(200, len(x)); x[-f:] *= np.linspace(1, 0, f)
    with wave.open(os.path.join(SONS, nom + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2 if nom[4:] in FINS else 1); w.setframerate(taux)
        if nom[4:] in FINS: w.writeframes((x * 32700).astype("<i2").tobytes())
        else: w.writeframes((np.round(x * 126) + 128).astype(np.uint8).tobytes())


def une(m):
    """Joue un morceau et écrit ses fichiers."""
    import orchestre
    y = orchestre.rendre(m, np.random.default_rng(int(hashlib.sha1(m.nom.encode()).hexdigest()[:8], 16)))
    if "ecoute" in sys.argv: orchestre.ecrire_wav("/tmp/mus_%s.wav" % m.nom, y)
    t = orchestre.ecrire_son(os.path.join(MUSIQUE, m.nom + ".son"), y)
    return "  musique : %-10s %2d parties, %5.1f s, %4d Ko" % (m.nom, len(m.parties), len(y) / orchestre.TAUX, t // 1024)


def main():
    """musiques.py [forcer] [ecoute] [NOM…] : ne rejoue que les morceaux dont la partition a changé."""
    import orchestre
    os.makedirs(SONS, exist_ok=True); os.makedirs(MUSIQUE, exist_ok=True)
    marque = os.path.join(RACINE, "source", "gen", "musiques.empreinte")
    M = morceaux(); choix = [a for a in sys.argv[1:] if a not in ("forcer", "ecoute")]
    orch = open(orchestre.__file__, "rb").read()
    h = {m.nom: hashlib.sha1(orch + repr((m.bpm, m.t, m.m, m.tours, m.souple, m.salle, m.niveau, m.vibre, m.parties)).encode()).hexdigest() for m in M}
    ici = hashlib.sha1(open(__file__, "rb").read()).hexdigest()
    try: vu = json.load(open(marque))
    except (OSError, ValueError): vu = {}
    if vu.get("fichier") != ici or not any(n.startswith("sfx_") for n in os.listdir(SONS)):
        for n, (v, x) in bruitages().items(): ecrire_wav("sfx_" + n, x, v)
    a_faire = [m for m in M if (not choix or m.nom in choix) and ("forcer" in sys.argv or choix or vu.get(m.nom) != h[m.nom] or not os.path.exists(os.path.join(MUSIQUE, m.nom + ".son")))]
    if a_faire and not orchestre.disponible():
        print("  musiques : FluidSynth ou la banque d'instruments manque (voir outils/orchestre.py), le jeu sera sans musique")
        a_faire = []
    if a_faire:
        from concurrent.futures import ProcessPoolExecutor
        import multiprocessing                                             # « spawn » : FluidSynth ne supporte pas d'être dupliqué
        with ProcessPoolExecutor(2, mp_context=multiprocessing.get_context("spawn")) as ex:
            for m, r in zip(a_faire, ex.map(une, a_faire)): print(r, flush=True); vu[m.nom] = h[m.nom]
    vu["fichier"] = ici
    os.makedirs(os.path.dirname(marque), exist_ok=True); json.dump(vu, open(marque, "w"))


if __name__ == "__main__":
    main()
