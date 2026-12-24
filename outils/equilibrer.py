#!/usr/bin/env python3
"""v0.42 : équilibre des combats (réécrit les chiffres de la table ENNEMIS de source/combat.c).

Avant, l'équipe arrivait au niveau 134 dans les Canyons (le jeu plafonne à 99) et ne risquait plus
rien dès le milieu du chapitre 1. Ici, chaque zone a un NIVEAU VISÉ, et les ennemis sont calculés
pour ce niveau :
  - un coup normal non esquivé enlève environ 13 % des PV d'un héros, un coup de boss 20 % ;
  - un trio d'ennemis tombe en 2 à 3 tours, un mini-boss en 3 à 5, un boss en 4 à 8.
Le caractère de chaque ennemi (fragile, costaud, rapide) est gardé.
La courbe d'expérience est xp_pour() dans source/equipe.c.
Usage : equilibrer.py [--simuler | zone...]
"""
import collections, glob, os, re, statistics, sys

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# (préfixe des cartes, premier ennemi de la zone, niveau visé au milieu de la zone)
ZONES = [("brumevent", "brume", 3), ("cendrelune", "follet", 6), ("reflets", "reflet", 9), ("sources", "goutte", 11),
         ("basalte", "braise_morte", 13), ("orages", "etincelle", 15), ("remparts", "soldat_ombre", 18),
         ("sablier", "scarabee", 21), ("chateau", "lame_ombre", 23), ("labo1", "automate", 24), ("labo2", "bulle", 25),
         ("labo3", "braise", 26), ("labo4", "etincelle_errante", 27), ("labo5", "rouage", 28), ("dim1", "plume_ombre", 29),
         ("dim2", "eclat_ombre", 31), ("dim3", "poussiere_ombre", 32), ("dim4", "miette_ombre", 33),
         ("dim5", "souvenir_ombre", 35), ("abysses", "meduse_ombre", 37), ("glacebrume", "loup_ombre", 39),
         ("rouages", "rouage_ombre", 41), ("lucioles", "crapaud_ombre", 43), ("jungle", "serpent_ombre", 45),
         ("canyons", "scorpion_ombre", 46), ("geole", "spectre", 48), ("moisson", "corneille_ombre", 50), ("masques", "masque_vide", 52), ("livres", "lettre_ombre", 54), ("mine", "pioche_ombre", 56), ("bambou", "ombrelle_ombre", 58), ("echo", "note_ombre", 60), ("ronce", "guepe_ombre", 62), ("lame", "lame_errante", 64), ("astre", "comete_ombre", 66), ("forge", "scorie_ombre", 68), ("loi", "robe_vide", 70), ("ame", "boulet_fer", 72), ("omb", "volet", 74), ("sng", "traversin", 76), ("jad", "mannequin", 78), ("mtl", "congere", 80), ("tsl", "epineux", 82), ("gtr", "dossier", 84), ("fet", "confettis", 86), ("pqt", "valise", 88), ("thc", "marionnette", 90), ("bla", "lievre", 92), ("riv", "crabe_sec", 94), ("fin", "nox", 23)]
BOSS = ("nox", "chaos_ennemi", "echo_nox", "geolier")
LIGNE = re.compile(r'^(    \{ "(\w+)", "[^"]+", )(\d+), (\d+), (\d+), (\d+), (\d+), (\d+)(.*)$')
heros = lambda n: (26 + 4 * (n - 1), 7 + n - 1, 4 + (n - 1) * 2 // 3)      # PV, attaque, défense (moyenne)  # noqa: E731
xp_pour = lambda n: 10 + 11 * n + 135 * n * n // 100                       # noqa: E731


def table():
    return open("source/combat.c", encoding="utf-8").read().split("\n")


def simuler(part):
    L = table()
    xp_de = {m[2]: int(m[7]) for m in map(LIGNE.match, L) if m}
    s = "\n".join(L)
    G = {a: re.findall(r'"(\w+)"', b) for a, b in re.findall(r'^    \{ "(\w+)", \{ (.*?) \}, (?:true|false)', s, re.M)}
    niv, xp = 1, 0
    for z, _, vise in ZONES:
        tot = 0
        for f in glob.glob("cartes/%s_*.txt" % z):
            for g in re.findall(r"rencontre \d+ \d+ (\w+)", open(f, encoding="utf-8").read()):
                tot += sum(xp_de[e] for e in G.get(g, []))
        d = niv
        xp += int(tot * part)
        while niv < 99 and xp >= xp_pour(niv): xp -= xp_pour(niv); niv += 1
        print("%-11s niveau %2d -> %2d (visé %d)" % (z, d, niv, vise))


def regler(zones=()):
    L = table()
    zone, par_zone = None, collections.OrderedDict()
    for i, l in enumerate(L):
        m = LIGNE.match(l)
        if not m: continue
        for z in ZONES:
            if z[1] == m[2]: zone = z
        par_zone.setdefault(zone, []).append((i, m[2], [int(m[k]) for k in range(3, 9)]))
    for (z, _, n), es in par_zone.items():
        if zones and z not in zones: continue
        hpv, hatt, hdef = heros(n)
        rang = ZONES.index((z, _, n))
        normaux = [e for e in es if e[2][0] < 2.2 * min(x[2][0] for x in es) or e[2][5] in (0, 1, 2, 4, 5, 7, 8, 11) and e[2][0] < 200]
        gros = sorted((e for e in es if e not in normaux), key=lambda e: e[2][0])
        med_pv = statistics.median(e[2][0] for e in normaux) if normaux else 1
        for (i, nom, v) in es:
            pv, att, de, vit, xp, forme = v
            if nom not in BOSS and any(i == e[0] for e in normaux):
                pv2 = hatt * 2.6 * min(1.45, max(0.7, (pv / med_pv) ** 0.7))
                coup, dd = 0.13, (0.05 if forme in (1, 4, 8) else 0.34 if forme in (2, 6, 14) else 0.14)
            elif nom in BOSS or i == gros[-1][0]:
                pv2 = hatt * 5.2 * min(8.0, 3.6 + 0.24 * rang)
                coup, dd = 0.19, 0.24
            else:
                pv2 = hatt * 5.2 * min(4.6, 2.2 + 0.13 * rang)
                coup, dd = 0.165, 0.26
            m = LIGNE.match(L[i])
            L[i] = m[1] + "%d, %d, %d, %d, %d, %d" % (round(pv2), round(hpv * coup + hdef / 2), round(hatt * dd), vit, xp, forme) + m[9]
    open("source/combat.c", "w", encoding="utf-8").write("\n".join(L))


if __name__ == "__main__":
    if "--simuler" in sys.argv:
        for p in (1.0, 0.7): print("part des combats faits : %d %%" % (p * 100)); simuler(p)
    else:
        regler(sys.argv[1:])        # sans argument : toutes les zones (à ne faire qu'une fois)
