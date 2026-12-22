#!/usr/bin/env python3
"""Chapitre 4 — MONDE 1 : les Moissons d'Or (cartes/moisson_*.txt), 30 cartes, et l'ouverture du chapitre.

De DidiKaria (22/12/2026) : le groupe cherche un artefact qui permettra de créer une épée de légende
pour Angel, à travers 8 mondes de 30 cartes ; Angel voyage avec le groupe et combat ; les huit mondes,
leur ordre et les 8 éclats sont validés.
PROPOSITION (le reste) : le Cœur d'Aube et l'Épée de l'Aube ; Gerbeval et ses habitants ; la moisson
qui recommence chaque matin ; les champs à faucher d'un seul passage ; les épouvantails à replacer ;
l'Épouvantail noir et le Moulin d'ombre.

Champs (source/exploration.c, « champ ») : on entre dans le blé, chaque case coupée se referme derrière
soi, et il faut toutes les couper. Coincé, ou ressorti trop tôt : le blé repousse.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monde  # noqa: E402
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire, BLOQUANT  # noqa: E402
from dimension_commun import terrain, orner, pont_cond  # noqa: E402
from construire_sources import sokoban  # noqa: E402

M = {"prefixe": "moisson_", "titre": "Chapitre 4 — Monde 1", "lieu": "Moissons d'Or",
     "outil": "construire_moisson.py", "ambiance": "petales"}
CARTES, PORTES = [], []
D4 = ((0, -1), (0, 1), (-1, 0), (1, 0))


def C(court, num, titre, w=26, h=20, iles=None, decor="AAaarr", mur=False):
    c = Carte(M, court, num, titre, titre, w, h, "moisson", fond=",", bord=None)
    c.iles = iles or [(w // 2, h // 2, w // 2 - 2, h // 2 - 2, True)]
    c.village, c.ponts_cond, c.mur, c.choix_decor = False, [], mur, decor
    CARTES.append(c)
    return c


def gate(c, cote, pos, drapeau, larg=2):
    cases = []
    for k in range(larg):
        for p in (1, 2):
            cases.append({"E": (c.w - 1 - p, pos + k), "O": (p, pos + k), "N": (pos + k, p), "S": (pos + k, c.h - 1 - p)}[cote])
    c.ponts_cond.append((cases, drapeau, "=", False))


def epreuve(c, genre, ident, x, y, tuile, devant, enleve=False):
    """Une épreuve d'un héros ; drapeau genre_ident ; scènes mo_<ident>_ok."""
    d = "%s_%s" % (genre, ident)
    c[x, y] = tuile
    c.l("%s %s %d %d mo_%s_ev mo_%s_fini" % (genre, ident, x, y, ident, ident))
    if enleve:
        c.l("si %s tuile %d %d ," % (d, x, y)); c.ouvrir.append((x, y, ","))
    c.voir(devant[0], devant[1], ident)
    PORTES.append(("mo_%s_ev" % ident, d, c, "mo_%s_ok" % ident))


BOURG, MOULIN = "annlrA", "rln"
lisiere = C("lisiere", 1, "La Lisière dorée")
creux = C("chemin_creux", 2, "Le Chemin creux", 30, 18)
croisee = C("croisee", 3, "La Croisée des moissons", 30, 22)
bourg = C("gerbeval", 4, "Gerbeval, le bourg", 30, 22, decor=BOURG)
granges = C("granges", 5, "Les Granges pleines", 28, 18, decor="rrnp")
fete = C("place_fete", 6, "La Place de la fête", 28, 20, decor=BOURG)
gerbaude = C("maison_gerbaude", 7, "La Maison de Gerbaude", 22, 16, decor="ln", mur=True)
cidrerie = C("cidrerie", 8, "La Cidrerie", 24, 16, decor="nl", mur=True)
firmin = C("atelier_firmin", 9, "L'Atelier de Firmin", 22, 16, decor="lr", mur=True)
bles = C("grands_bles", 10, "Les Grands Blés", 30, 18)
champ1 = C("premier_champ", 11, "Le Premier Champ", 22, 16)
pantins = C("champ_pantins", 12, "Le Champ des épouvantails", 24, 18)
verger = C("verger", 13, "Le Verger rouge", 30, 20, decor="AAAAan")
ruches = C("ruches", 14, "Les Ruches endormies", 26, 18, decor="WWaA")
etang = C("etang_saules", 15, "L'Abreuvoir", 26, 18, decor="AAar")
vignes = C("vignes", 16, "Les Vignes hautes", 28, 20, decor="aaaA")
champ3 = C("champ_rond", 17, "Le Champ de la butte", 24, 18)
pont = C("pont_couvert", 18, "Le Pont des charrettes", 26, 20, [(13, 5, 9, 4, True), (13, 15, 9, 3, True)], decor="rpa")
bois = C("bois_roux", 19, "Le Bois roux", 30, 20, decor="AAAAAa")
clairiere = C("clairiere", 20, "La Clairière aux courges", 26, 18, decor="nnnA")
potager = C("potager", 21, "Le Potager géant", 28, 20, [(7, 10, 5, 7, True), (21, 10, 5, 7, False)], decor="nnna")
champ2 = C("second_champ", 22, "Le Second Champ", 24, 18)
colline = C("colline_moulins", 23, "La Colline aux moulins", 30, 22, decor="aarA")
corneilles = C("champ_corneilles", 24, "Le Champ aux corneilles", 28, 20, decor="Zaar")
pied = C("pied_moulin", 25, "Le Pied du Grand Moulin", 28, 20, decor="rrp")
g_bas = C("moulin_bas", 26, "Le Grand Moulin, les sacs", 26, 18, decor=MOULIN, mur=True)
g_pantins = C("moulin_reserve", 27, "Le Grand Moulin, la réserve", 22, 16, decor=MOULIN, mur=True)
g_haut = C("moulin_engrenages", 28, "Le Grand Moulin, les meules", 28, 20, decor=MOULIN, mur=True)
g_comble = C("moulin_comble", 29, "Le Comble du Grand Moulin", 28, 22, decor="lr", mur=True)
aube = C("butte_aube", 30, "La Butte de l'aube", 26, 20, decor="aAl")

relier(lisiere, "E", 9, creux, "O", 8)
relier(creux, "E", 8, croisee, "O", 10)
relier(croisee, "N", 14, bourg, "S", 14)            # au nord : Gerbeval
relier(bourg, "O", 10, granges, "E", 8)
relier(bourg, "E", 10, fete, "O", 9)
relier(bourg, "N", 14, gerbaude, "S", 10)
relier(fete, "N", 13, cidrerie, "S", 11)
relier(granges, "N", 12, firmin, "S", 10)
relier(croisee, "E", 10, bles, "O", 8)              # à l'est : les blés, le verger, les vignes
relier(bles, "E", 8, champ1, "O", 7)
relier(champ1, "N", 10, pantins, "S", 11)
relier(pantins, "N", 11, verger, "S", 14)
relier(verger, "O", 9, etang, "E", 8)
relier(verger, "E", 9, ruches, "O", 8)
relier(ruches, "E", 8, vignes, "O", 9)
relier(vignes, "S", 13, champ3, "N", 11)
relier(croisee, "S", 14, pont, "N", 12)             # au sud : le pont, le bois, les moulins
relier(pont, "S", 12, bois, "N", 14)
relier(bois, "O", 9, clairiere, "E", 8)
relier(bois, "E", 9, potager, "O", 9)
relier(potager, "E", 9, champ2, "O", 8)
relier(champ2, "E", 8, colline, "O", 10)
relier(colline, "N", 14, corneilles, "S", 13)
relier(corneilles, "N", 13, pied, "S", 13)
relier(pied, "N", 13, g_bas, "S", 12)
relier(g_bas, "E", 8, g_pantins, "O", 7)
relier(g_pantins, "N", 10, g_haut, "S", 13)
relier(g_haut, "N", 13, g_comble, "S", 13)

gate(pont, "S", 12, "roc_moroc")
gate(ruches, "E", 8, "ombre_moom")
gate(vignes, "S", 13, "brasero_mofeu")
gate(corneilles, "N", 13, "egide_moeg")
gate(pied, "N", 13, "mo_moulin_ouvert")
gate(g_haut, "N", 13, "sceau_mosc")
pont_cond(potager, (13, 10), (14, 10), "jamais_mo", "=")     # les deux moitiés ne communiquent que par le portail

for c in CARTES:
    terrain(c)
    if c.mur:
        portes = {(x, y) for cases in c.ponts_resolus.values() for (x, y, _) in cases}
        for y in range(c.h):
            for x in range(c.w):
                if c[x, y] == "~" and (x, y) not in portes: c[x, y] = "#"
                elif c[x, y] in "=:,": c[x, y] = "m"
        c.sol_orne = "m"
        c.ambiance = "poussiere"                     # pas de feuilles qui tombent à l'intérieur
        c.taillages = [t[:5] + ("m",) if t[0] == "passage" else t for t in c.taillages]


# ---------------------------------------------------------------------------
# Les champs à faucher d'un seul passage
# ---------------------------------------------------------------------------
def chemin_complet(cases, debut):
    """Un chemin qui passe une fois et une seule par chaque case (recherche en profondeur)."""
    cases, n, essais = set(cases), len(cases), [0]
    def suite(p, vus, ch):
        if len(ch) == n: return ch
        essais[0] += 1
        if essais[0] > 400000: return None
        vois = lambda q: [(q[0] + a, q[1] + b) for a, b in D4 if (q[0] + a, q[1] + b) in cases and (q[0] + a, q[1] + b) not in vus]   # noqa: E731
        for q in sorted(vois(p), key=lambda q: len(vois(q))):
            vus.add(q); r = suite(q, vus, ch + [q])
            if r: return r
            vus.discard(q)
        return None
    return suite(debut, {debut}, [debut])


def champ(c, ident, dessin, x0, y0, chemins, stele, apres=()):
    """dessin : B = blé, # = haie infranchissable, S = première case. Le champ n'a qu'une entrée ;
    `apres` : les cases qui s'ouvrent de l'autre côté une fois le champ fauché."""
    for y in range(c.h):
        for x in range(c.w): c[x, y] = "~"
    bl, debut = [], None
    for j, l in enumerate(dessin):
        for i, ch in enumerate(l):
            if ch in "BS":
                c[x0 + i, y0 + j] = "B"; bl.append((x0 + i, y0 + j))
                if ch == "S": debut = (x0 + i, y0 + j)
    for (xa, ya, xb, yb) in chemins:
        for x in range(xa, xb + 1):
            for y in range(ya, yb + 1):
                assert c[x, y] != "B", (c.nom, x, y)
                petit = xb - xa < 2 or yb - ya < 2        # un passage étroit : chemin ; sinon, un bout de pré
                c[x, y] = ":" if petit else "f" if (x * 7 + y * 5) % 11 == 0 else ","
    bords = {(q[0] + a, q[1] + b) for q in bl for a, b in D4 if c[q[0] + a, q[1] + b] in ":,f"}
    assert len(bords) == 1, (c.nom, "le champ doit avoir une seule entrée", bords)
    e = bords.pop()
    assert abs(e[0] - debut[0]) + abs(e[1] - debut[1]) == 1, (c.nom, "départ")
    sol = chemin_complet(bl, debut)
    assert sol, (c.nom, "champ impossible")
    c.solution = [e] + sol
    print(c.nom, ":", len(bl), "cases à faucher, solution trouvée")
    aide = "".join({(0, -1): "H", (0, 1): "B", (-1, 0): "G", (1, 0): "D"}[b[0] - a[0], b[1] - a[1]] for a, b in zip(c.solution, c.solution[1:]))[:28]
    c.l("si mo_faucille remplacer B x", "champ %s %d %d mo_champ_%s_ev %s" % (ident, e[0], e[1], ident, aide),
        "si champ_%s remplacer x k" % ident, "panneau %d %d mo_regle_champ" % stele)
    c[stele[0], stele[1]] = "<"
    c.voir(stele[0], stele[1], "stèle")
    for (x, y) in bl: c.ouvrir.append((x, y, "k"))
    for (x, y) in apres:
        assert c[x, y] == "~", (c.nom, x, y, c[x, y])
        c.ouvrir.append((x, y, ":")); c.l("si champ_%s tuile %d %d :" % (ident, x, y))
    ev("== mo_champ_%s_ev\nremplacer x k\n%sflash\nsecousse 8\ndialogue mo_champ_%s_ok\nsauvegarder" % (
        ident, "".join("tuile %d %d :\n" % q for q in apres), ident))


champ(champ1, "c1", ["BBBBB",
                     "SBB#B",
                     "B#BBB",
                     "BBBBB"], 9, 6, [(1, 7, 5, 8), (3, 5, 6, 10), (7, 7, 8, 7), (10, 1, 11, 3), (9, 2, 13, 4)], (5, 5), [(11, 5)])
champ(champ2, "c2", ["BBB#BBB",
                     "BBBBB#B",
                     "SB#BBBB",
                     "#BBBB##",
                     "BBBBBBB",
                     "BBBB#BB"], 8, 6, [(1, 8, 4, 9), (3, 6, 5, 12), (6, 8, 7, 8), (17, 8, 22, 9), (16, 5, 20, 11)], (4, 6), [(15, 8)])
champ(champ3, "c3", ["BB#S#BB",
                     "BBBBBBB",
                     "B#BBB#B",
                     "BBBBBBB",
                     "BB#B#BB",
                     "BB#B#BB"], 8, 7, [(11, 1, 12, 4), (6, 2, 17, 5), (11, 6, 11, 6)], (15, 3))


# ---------------------------------------------------------------------------
# Les épouvantails sur roulettes, à replacer sur leurs marques
# ---------------------------------------------------------------------------
# un peu de décor autour des champs, sans rien bloquer
for c, l in ((champ1, "A3 9 n6 10 l9 2 p13 3"), (champ2, "A3 11 r5 12 n4 7 A19 6 A17 11 r20 10 l16 7 p18 5"), (champ3, "A6 2 A17 2 n7 5 r16 5 l9 3 p14 5")):
    m = l.split()
    for a, b in zip(m[::2], m[1::2]):
        assert c[int(a[1:]), int(b)] in ",f", (c.nom, a, b)
        c[int(a[1:]), int(b)] = a[0]


def pantins_a_placer(c, ident, dessin, x0, y0, stele, sol):
    """dessin : 0 = épouvantail, 9 = marque, # = obstacle fixe (r), . = libre"""
    for j, l in enumerate(dessin):
        for i, ch in enumerate(l): c[x0 + i, y0 + j] = {"0": "0", "9": "9", "#": "r"}.get(ch, sol)
    for j, l in enumerate(dessin):
        for i, ch in enumerate(l):
            if ch == "9": c.voir(x0 + i, y0 + j, "marque")
    c.l("plaques %s mo_pantins_%s_ev" % (ident, ident), "sol_rocher %s" % sol,
        "si plaques_%s remplacer 9 !" % ident, "si plaques_%s remplacer 0 %s" % (ident, sol), "panneau %d %d mo_regle_pantins" % stele)
    c[stele[0], stele[1]] = "<"
    c.voir(stele[0], stele[1], "stèle")
    n = sokoban(c.gr, c.depart, c.nom)
    assert n, c.nom
    print(c.nom, ": épouvantails possibles,", n, "états")


for y in range(3, 15):                                     # une aire dégagée au milieu du champ
    for x in range(3, 21): pantins[x, y] = "," if (x, y) not in () else ","
gate_n = [(11, 1), (12, 1), (11, 2), (12, 2)]
pantins.ponts_resolus = {"plaques_mp1": []}
for (x, y) in gate_n:
    pantins[x, y] = "~"; pantins.ouvrir.append((x, y, "=")); pantins.l("si plaques_mp1 tuile %d %d =" % (x, y))
pantins_a_placer(pantins, "mp1", ["..........", ".#9....9#.", "....0.....", "...#..0...", "..0....#..", ".....9....", ".........."], 7, 4, (4, 13), ",")
ev("== mo_pantins_mp1_ev\nflash\n%sdialogue mo_pantins_mp1_ok" % "".join("tuile %d %d =\n" % q for q in gate_n))

for y in range(2, 14):
    for x in range(2, 20): g_pantins[x, y] = "m"
gate_n = [(10, 1), (11, 1), (10, 2), (11, 2)]
for (x, y) in gate_n:
    g_pantins[x, y] = "~"; g_pantins.ouvrir.append((x, y, "m")); g_pantins.l("si plaques_mp2 tuile %d %d m" % (x, y))
pantins_a_placer(g_pantins, "mp2", ["#........#", "..0.#.9...", ".....0....", ".#9....#..", "...0...9..", "#........#"], 6, 5, (3, 12), "m")
ev("== mo_pantins_mp2_ev\nflash\n%sdialogue mo_pantins_mp2_ok" % "".join("tuile %d %d m\n" % q for q in gate_n))


# ---------------------------------------------------------------------------
# Placements
# ---------------------------------------------------------------------------
def une_fois(c, nom, avant=""):
    """La scène d'arrivée d'un lieu, jouée une seule fois."""
    c.debut.append("au_chargement mo_%s_ev" % nom)
    ev("== mo_%s_ev\nsi_pas vu_mo_%s\nattendre 10\n%sdialogue mo_%s\ndrapeau vu_mo_%s" % (nom, nom, avant, nom, nom))


def maisons(c, liste):
    for (x, y) in liste: c[x, y] = "h"; c.voir(x, y + 1, "maison")


def coffre(c, ident, x, y, scene="mo_coffre"):
    c[x, y] = "c"; c.l("coffre mo_c_%s %d %d %s Tarte aux pommes" % (ident, x, y, scene)); c.voir(x, y, "coffre")


def panneau(c, x, y, tuile, scene):
    c[x, y] = tuile; c.l("panneau %d %d %s" % (x, y, scene)); c.voir(x, y, scene)


lisiere.entree("machine", 13, 10, "haut")
lisiere.depart = (13, 10)
lisiere.debut.append("au_chargement mo_arrivee_ev")
panneau(lisiere, 17, 8, "Z", "mo_basile_1")
creux.l("rencontre 15 5 mo_mulots")
une_fois(creux, "creux")
panneau(croisee, 15, 9, "Z", "mo_basile_2")
croisee.l("rencontre 22 15 mo_corneilles")
une_fois(croisee, "croisee")
maisons(bourg, ((6, 6), (10, 4), (21, 5), (24, 7), (7, 15), (21, 16)))
panneau(bourg, 15, 10, "p", "mo_charrette")
bourg.l("pnj lison P_HABITANT 12 12 droite parler mo_lison", "pnj moissonneur P_HABITANT 19 9 bas parler mo_moissonneur",
        "pnj moissonneuse P_HABITANT 9 11 droite parler mo_moissonneuse")
une_fois(bourg, "bourg")
maisons(granges, ((6, 5), (13, 4), (21, 5), (8, 13)))
panneau(granges, 17, 11, "r", "mo_grange_pleine")
granges.l("pnj batteur P_HABITANT 12 9 bas parler mo_batteur", "si_pas mo_fini rencontre 22 12 mo_mulots")
for x in (8, 12, 16, 20): fete[x, 6] = "l"
for x in (9, 13, 17): fete[x, 13] = "}"
panneau(fete, 14, 9, "n", "mo_grande_courge")
fete.l("panneau 13 13 mo_table", "si_pas mo_fini pnj violoneux P_HABITANT 10 10 droite parler mo_violoneux",
       "si mo_fini pnj violoneux P_HABITANT 14 11 bas parler mo_violoneux_fin", "si mo_fini pnj lison2 P_HABITANT 11 10 droite parler mo_lison_fin",
       "si mo_fini pnj gerbaude2 P_HABITANT 17 10 gauche parler mo_gerbaude_fin", "si mo_fini pnj firmin2 P_HABITANT 18 14 gauche parler mo_firmin_fin")
une_fois(fete, "fete")
gerbaude[7, 5] = "n"
gerbaude.l("pnj gerbaude P_HABITANT 11 6 bas evenement mo_gerbaude_parle_ev", "panneau 15 5 mo_faucilles", "panneau 7 5 mo_soupe")
gerbaude[15, 5] = "<"
gerbaude.voir(15, 6, "faucilles"); gerbaude.voir(7, 6, "soupe")
gerbaude.debut.append("au_chargement mo_gerbaude_ev")
cidrerie.l("pnj cidrier P_HABITANT 12 7 bas parler mo_cidrier")
panneau(cidrerie, 8, 5, "}", "mo_pommes")
coffre(cidrerie, "cidre", 17, 10)
firmin.l("pnj firmin P_HABITANT 11 6 bas parler mo_firmin")
panneau(firmin, 15, 6, "{", "mo_maquette")
une_fois(firmin, "firmin")

# les Grands Blés : une bande de blé barre toute la carte, avec un petit coffre caché dedans
for y in range(bles.h):
    for x in range(11, 21):
        if bles[x, y] in ",:.": bles[x, y] = "B"
for (x, y) in ((15, 4), (16, 4), (15, 5), (16, 5)): bles[x, y] = ","
coffre(bles, "bles", 15, 4)
bles.l("si mo_faucille remplacer B x", "rencontre 25 8 mo_corneilles")
for y in range(bles.h):
    for x in range(bles.w):
        if bles[x, y] == "B": bles.ouvrir.append((x, y, "x"))
panneau(bles, 7, 6, "Z", "mo_basile_3")
une_fois(bles, "bles")
champ1.debut.append("au_chargement mo_champ_ev")
ev("== mo_champ_ev\nsi_pas vu_mo_champ\nattendre 10\ndialogue mo_champ\ndrapeau vu_mo_champ")
une_fois(pantins, "pantins")
verger.l("pnj cueilleuse P_HABITANT 13 11 droite parler mo_cueilleuse", "rencontre 23 6 mo_mix")
panneau(verger, 17, 7, "p", "mo_paniers")
epreuve(ruches, "ombre", "moom", 17, 6, "v", (17, 7), True)
ruches.l("pnj apiculteur P_HABITANT 9 11 droite parler mo_apiculteur")
une_fois(ruches, "ruches")
epreuve(etang, "source", "mosrc", 12, 7, "{", (12, 8))
coffre(etang, "etang", 7, 12)
etang.l("rencontre 17 12 mo_gerbes")
epreuve(vignes, "brasero", "mofeu", 19, 7, "{", (19, 8))
vignes.l("pnj vigneronne P_HABITANT 10 7 bas parler mo_vigneronne", "rencontre 21 14 mo_mix")
une_fois(vignes, "vignes")
epreuve(pont, "roc", "moroc", 16, 5, "v", (16, 6), True)
pont.l("rencontre 9 6 mo_gerbes")
une_fois(pont, "pont")
bois.l("rencontre 9 6 mo_mulots", "rencontre 22 14 mo_mix")
une_fois(bois, "bois")
epreuve(clairiere, "provoc", "moprov", 15, 7, "Z", (15, 8), True)
coffre(clairiere, "clairiere", 7, 6)
une_fois(clairiere, "clairiere")
potager[9, 9] = "@"; potager[19, 9] = "@"
potager.l("portail mop 9 9", "portail mop 19 9", "si portail_mop tuile 9 9 &", "si portail_mop tuile 19 9 &", "rencontre 7 13 mo_gerbes")
potager.voir(9, 10, "portail"); potager.voir(19, 10, "portail")
panneau(potager, 22, 6, "n", "mo_plus_grosse")
une_fois(potager, "potager")
for k, (x, y) in enumerate(((7, 6), (15, 5), (23, 7)), 1):
    colline[x, y] = "G"
    colline.l("moulin mov%d %d %d mo_vent_%d_ev mo_moulin_tourne" % (k, x, y, k)); colline.voir(x, y + 1, "moulin")
    ev("== mo_vent_%d_ev\nflash\ndialogue mo_moulin_ok" % k)
colline.l("rencontre 10 15 mo_corneilles")
panneau(colline, 19, 13, "Z", "mo_basile_4")
une_fois(colline, "colline")
epreuve(corneilles, "egide", "moeg", 16, 8, "{", (16, 9))
corneilles.l("rencontre 8 13 mo_corneilles", "rencontre 21 6 mo_mix")
une_fois(corneilles, "corneilles")
pied[9, 7] = "<"
pied.l("examiner 9 7 mo_porte_ev", "rencontre 20 13 mo_mix")
pied.voir(9, 8, "stèle du Grand Moulin")
une_fois(pied, "pied")
une_fois(g_bas, "gmoulin")
g_bas.l("rencontre 17 6 mo_gerbes")
coffre(g_bas, "sacs", 6, 5)
epreuve(g_haut, "sceau", "mosc", 9, 8, "{", (9, 9))
g_haut.l("si_pas mo_epouv_vaincu rencontre 19 11 mo_epouvantail mo_apres_epouv")
une_fois(g_haut, "meules")
g_comble[14, 4] = "{"
g_comble.voir(14, 5, "socle")
g_comble.l("si_pas mo_moulin_vaincu rencontre 14 10 mo_moulin mo_apres_moulin", "examiner 14 4 mo_socle_ev")
une_fois(g_comble, "comble")
aube.entree("moulin", 13, 13, "haut")
aube.depart = (13, 13)
aube[13, 5] = "Y"
aube.voir(13, 6, "porte de lumière")
aube.l("examiner 13 5 mo_porte_suivante_ev", "examiner 7 12 mo_retour_ev", "pnj gerbaude P_HABITANT 17 9 gauche parler mo_gerbaude_aube",
       "pnj lison P_HABITANT 9 9 droite parler mo_lison_aube")
aube[7, 12] = "<"
aube.voir(7, 13, "borne de Gerbeval")
bourg.l("examiner 25 12 mo_borne_ev"); bourg[25, 12] = "<"; bourg.voir(24, 12, "borne de la butte")
bourg.entree("borne", 24, 12, "gauche")
aube.debut.append("au_chargement mo_aube_ev")

# =============================================================================
# Événements
# =============================================================================
ev("""== c4_ouverture_ev
si_pas chapitre_4
dialogue c4_avant
choix c4go 1 On est prêts|Pas encore
arreter_si_pas choix_c4go
chapitre 4
cacher angel
dialogue c4_table
cinematique epee_livre
dialogue c4_livre
fin_cinematique
dialogue c4_lame
dialogue c4_angel
groupe_ajouter P_ANGEL_ANGE
drapeau chapitre_4
dialogue c4_depart
sauvegarder
flash
secousse 20
aller moisson_lisiere machine""")
ev("== c4_machine_ev\nsi chapitre_4\ndialogue c4_machine\nchoix c4re 1 Retourner aux Moissons|Rester ici\narreter_si_pas choix_c4re\nflash\naller moisson_lisiere machine")
ev("""== mo_arrivee_ev
si_pas mo_arrivee_vue
attendre 20
cinematique moisson_vue
dialogue mo_arrivee
fin_cinematique
dialogue mo_arrivee_2
drapeau mo_arrivee_vue
sauvegarder""")
ev("""== mo_gerbaude_ev
si_pas mo_faucille
attendre 10
dialogue mo_gerbaude
objet Faucille de Gerbeval
drapeau mo_faucille
dialogue mo_gerbaude_2
sauvegarder""")
ev("== mo_gerbaude_parle_ev\ndialogue_selon mo_fini mo_gerbaude_repos mo_gerbaude_rappel")
ev("""== mo_porte_ev
dialogue mo_porte
arreter_si mo_moulin_ouvert
arreter_si_moins champ_c 3
arreter_si_moins moulin_mov 3
drapeau mo_moulin_ouvert
@@PIED@@flash
secousse 14
dialogue mo_porte_ouverte
sauvegarder""")
ev("== mo_apres_epouv\ndrapeau mo_epouv_vaincu\ndialogue mo_epouv_vaincu\nsauvegarder")
ev("""== mo_apres_moulin
drapeau mo_moulin_vaincu
dialogue mo_moulin_vaincu
cinematique eclat_aube
dialogue mo_eclat
fin_cinematique
objet Éclat du Cœur d'Aube
drapeau eclat_aube_1
drapeau mo_fini
dialogue mo_matin
flash
sauvegarder
aller moisson_butte_aube moulin""")
ev("== mo_socle_ev\ndialogue_selon mo_fini mo_socle_apres mo_socle")
ev("== mo_aube_ev\nsi_pas vu_mo_aube\nattendre 20\ndialogue mo_aube\ndrapeau vu_mo_aube\nsauvegarder")
ev("== mo_retour_ev\ndialogue mo_retour\nchoix more 1 Descendre à Gerbeval|Rester ici\narreter_si_pas choix_more\nflash\naller moisson_gerbeval borne")
ev("== mo_borne_ev\ndialogue_selon mo_fini mo_borne mo_borne_avant\narreter_si_pas mo_fini\nchoix mobo 1 Monter à la butte|Rester ici\narreter_si_pas choix_mobo\nflash\naller moisson_butte_aube moulin")
ev("== mo_porte_suivante_ev\ndialogue mo_porte_suivante\nchoix mosu 1 Entrer dans la Cité des Masques|Pas encore\narreter_si_pas choix_mosu\nflash\nsecousse 12\naller masques_ruelle_lampions porte")


def preparer_labo():
    """Le Cœur du laboratoire : la machine ouvre maintenant le chapitre 4 (lignes « # c4 »)."""
    p = os.path.join(monde.CARTES, "labo1_coeur.txt")
    s = "\n".join(l for l in open(p, encoding="utf-8").read().split("\n") if not l.endswith("# c4"))
    s = s.replace("si c3_fini examiner 12 5 ge_apres_machine_ev # c3\n", "")
    ajout = ["si c3_fini si_pas chapitre_4 examiner 12 5 c4_ouverture_ev # c4", "si chapitre_4 examiner 12 5 c4_machine_ev # c4", "si chapitre_4 cacher angel # c4"]
    i = s.index("\n\n== grille")
    open(p, "w", encoding="utf-8").write(s[:i] + "\n" + "\n".join(ajout) + s[i:])


if __name__ == "__main__":
    for (ev_id, drapeau, c, scene) in PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, scene))
    monde.EVENEMENTS[:] = [e.replace("@@PIED@@", "".join("tuile %d %d %s\n" % q for q in pied.ponts_resolus["mo_moulin_ouvert"])) for e in monde.EVENEMENTS]
    for c in CARTES:
        if c in (champ1, champ2, champ3, pantins, g_pantins): c.tailler()
        else: orner(c)
    n = tout_ecrire(M["prefixe"])
    preparer_labo()
    ecrire_evenements(40, "Chapitre 4, Moissons d'Or", M["outil"])
    print("moisson :", n, "cartes")
