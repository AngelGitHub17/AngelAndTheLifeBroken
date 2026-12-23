#!/usr/bin/env python3
"""Chapitre 4 — MONDE 5 : les Monts des Bambous (cartes/bambou_*.txt), 30 cartes.

Validé par DidiKaria : le monde, sa place dans le chapitre, ses lanternes, « un temps pour le deuil » ; Kaël en tête.
PROPOSITION (le reste) : le village de Douce-Pluie, ses habitants, la brume qui prend la voix des absents, les cinq
grandes lanternes (une par élève), les combats et toutes les paroles.

Nouveau : porter une flamme sous la pluie, de lanterne en lanterne (outils/flamme.py, source/exploration.c).
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flamme  # noqa: E402
import monde  # noqa: E402
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire, BLOQUANT  # noqa: E402
from dimension_commun import terrain, orner, pont_cond  # noqa: E402

M = {"prefixe": "bambou_", "titre": "Chapitre 4 — Monde 5", "lieu": "Monts des Bambous",
     "outil": "construire_bambou.py", "ambiance": "pluie"}
CARTES, PORTES, PLUIES = [], [], {}


def C(court, num, titre, w=26, h=18, iles=None, decor="AAaar.", genre="foret"):
    """genre : « foret » (bambous serrés autour), « vallee » (la mer de brume autour), « maison » (plancher)."""
    c = Carte(M, court, num, titre, titre, w, h, "bambou", fond=",", bord=None)
    c.iles = iles or [(w // 2, h // 2, w // 2 - 2, h // 2 - 2, True)]
    c.village, c.ponts_cond, c.genre, c.choix_decor = False, [], genre, decor
    if genre == "maison": c.ambiance = "poussiere"
    CARTES.append(c)
    return c


def gate(c, cote, pos, drapeau, larg=2):
    cases = [{"E": (c.w - 1 - p, pos + k), "O": (p, pos + k), "N": (pos + k, p), "S": (pos + k, c.h - 1 - p)}[cote] for k in range(larg) for p in (1, 2)]
    c.ponts_cond.append((cases, drapeau, ":", False))


def epreuve(c, genre, ident, x, y, tuile, devant, enleve=False):
    d = "%s_%s" % (genre, ident)
    c[x, y] = tuile
    c.l("%s %s %d %d bb_%s_ev bb_%s_fini" % (genre, ident, x, y, ident, ident))
    if enleve:
        c.l("si %s tuile %d %d ," % (d, x, y)); c.ouvrir.append((x, y, ","))
    c.voir(devant[0], devant[1], ident)
    PORTES.append(("bb_%s_ev" % ident, d, c, "bb_%s_ok" % ident))


porte = C("porte", 1, "Le Sentier de pluie", 26, 18, genre="vallee")
village = C("village", 2, "Douce-Pluie", 32, 24, genre="vallee", decor="alrW.")
lanternier = C("lanternier", 3, "L'Atelier du lanternier", 24, 16, genre="maison", decor="lWp")
the = C("maison_the", 4, "La Maison de thé", 26, 16, genre="maison", decor="}Wp")
bains = C("bains", 5, "Les Bains fumants", 26, 18, decor="rrlA")
mousse = C("jardin_mousse", 6, "Le Jardin de mousse", 26, 18, decor="rra.n")
sentier = C("grand_sentier", 7, "Le Grand Sentier", 30, 22, decor="AAAal")
source = C("pavillon_source", 8, "Le Pavillon de la Source", 26, 18)
dormeur = C("pont_dormeur", 9, "Le Pont du dormeur", 30, 18, [(7, 9, 5, 6, True), (22, 9, 5, 6, True)], genre="vallee")
terrasses = C("terrasses", 10, "Les Terrasses d'eau", 30, 20, genre="vallee", decor="aar.")
rizieres = C("rizieres_hautes", 11, "Les Terrasses hautes", 28, 20, genre="vallee", decor="aar.")
moulin = C("moulin_papier", 12, "Le Moulin à papier", 24, 16, genre="maison", decor="Wp}")
roche = C("pavillon_roche", 13, "Le Pavillon de la Roche", 28, 20)
foret = C("foret_noire", 14, "La Bambouseraie noire", 30, 22, decor="AAAAAa")
jours = C("clairiere_jours", 15, "La Clairière des trente jours", 26, 18, decor="Aa.n")
marches = C("mille_marches", 16, "Les Mille Marches", 26, 24, genre="vallee", decor="rrl.")
cascade = C("cascade", 17, "La Cascade blanche", 28, 20, decor="rrA.")
ombre = C("pavillon_ombre", 18, "Le Pavillon de l'Ombre", 28, 20)
grotte = C("grotte_seche", 19, "La Grotte sèche", 26, 18, decor="rrrn")
nuages = C("observatoire", 20, "L'Observatoire des nuages", 30, 22, genre="vallee", decor="nlr.")
suspendu = C("pont_suspendu", 21, "Le Pont coupé", 30, 20, [(7, 10, 5, 7, True), (22, 10, 5, 7, False)], genre="vallee")
feu = C("pavillon_feu", 22, "Le Pavillon du Feu", 30, 20)
noms = C("jardin_noms", 23, "Le Jardin des noms", 28, 20, decor="nnnl.")
kiosque = C("kiosque", 24, "Le Kiosque de papier", 26, 18, genre="maison", decor="ppl")
seuil = C("pavillon_seuil", 25, "Le Pavillon du Seuil", 30, 22)
pagode = C("pagode", 26, "La Grande Pagode", 26, 20, genre="maison", decor="GGlW")
mer = C("mer_brume", 27, "La Mer de brume", 30, 22, genre="vallee", decor="r.")
veille = C("veille", 28, "Douce-Pluie, la nuit des lanternes", 32, 24, genre="vallee", decor="ll")
belvedere = C("belvedere", 29, "Le Belvédère", 26, 18, genre="vallee", decor="l.")
matin = C("porte_matin", 30, "Le Col du matin", 24, 16, genre="vallee", decor="a.l")
for c in (veille, belvedere, matin): c.ambiance = "lucioles"
LANTERNES = (source, roche, ombre, feu, seuil)

relier(porte, "N", 12, village, "S", 15)
relier(village, "O", 11, lanternier, "E", 7)
relier(lanternier, "N", 11, mousse, "S", 12)
relier(village, "E", 11, the, "O", 7)
relier(the, "N", 12, bains, "S", 12)
relier(village, "N", 15, sentier, "S", 14)
relier(sentier, "O", 10, source, "E", 8)
relier(sentier, "E", 10, dormeur, "O", 9)
relier(dormeur, "E", 9, terrasses, "O", 9)
relier(terrasses, "E", 9, moulin, "O", 7)
relier(terrasses, "N", 14, rizieres, "S", 13)
relier(rizieres, "N", 13, roche, "S", 13)
relier(sentier, "N", 14, foret, "S", 14)
relier(foret, "O", 10, jours, "E", 8)
relier(foret, "N", 14, marches, "S", 12)
relier(marches, "O", 11, cascade, "E", 9)
relier(cascade, "N", 13, ombre, "S", 13)
relier(marches, "N", 12, nuages, "S", 14)
relier(nuages, "O", 10, noms, "E", 9)
relier(nuages, "E", 10, grotte, "O", 8)
relier(grotte, "N", 12, suspendu, "S", 7)
relier(suspendu, "N", 21, feu, "S", 14)
relier(nuages, "N", 14, kiosque, "S", 12)
relier(kiosque, "N", 12, seuil, "S", 14)
relier(seuil, "N", 14, pagode, "S", 12)

gate(village, "N", 15, "bb_papier")
gate(rizieres, "N", 13, "roc_bbroc")
gate(sentier, "N", 14, "bb_deux")
gate(foret, "N", 14, "choix_bbjour")
gate(cascade, "N", 13, "ombre_bbom")
gate(marches, "N", 12, "bb_lanterne_3")
gate(nuages, "N", 14, "bb_lanterne_4")
gate(kiosque, "N", 12, "bb_tigre_vaincu")
gate(seuil, "N", 14, "bb_lanterne_5")
gate(grotte, "N", 12, "provoc_bbpv")
pont_cond(suspendu, (13, 10), (14, 10), "jamais_bb", "=")

for c in CARTES:
    c.exterieur = False
    if c in LANTERNES: continue
    terrain(c)
    if c.genre != "vallee":
        portes = {(x, y) for cases in c.ponts_resolus.values() for (x, y, _) in cases}
        for y in range(c.h):
            for x in range(c.w):
                if c[x, y] == "~" and (x, y) not in portes: c[x, y] = "#"
                elif (x, y) in portes: c[x, y] = "#"
                elif c.genre == "maison" and c[x, y] in "=:,": c[x, y] = "m"
                elif c[x, y] == "=": c[x, y] = ":"
        if c.genre == "maison":
            c.sol_orne = "m"
            c.taillages = [t[:5] + ("m",) if t[0] == "passage" else t for t in c.taillages]


# ---------------------------------------------------------------------------
# Outils de placement
# ---------------------------------------------------------------------------
def une_fois(c, nom, avant="", apres=""):
    c.debut.append("au_chargement bb_%s_ev" % nom)
    ev("== bb_%s_ev\nsi_pas vu_bb_%s\nattendre 10\n%sdialogue bb_%s\n%sdrapeau vu_bb_%s" % (nom, nom, avant, nom, apres, nom))


def coffre(c, ident, x, y):
    c[x, y] = "c"; c.l("coffre bb_c_%s %d %d bb_coffre Gâteau de riz" % (ident, x, y)); c.voir(x, y, "coffre")


def panneau(c, x, y, tuile, sc):
    c[x, y] = tuile; c.l("panneau %d %d %s" % (x, y, sc)); c.voir(x, y, sc)


def examiner(c, x, y, tuile, e):
    if tuile: c[x, y] = tuile
    c.l("examiner %d %d %s" % (x, y, e)); c.voir(x, y, e)


def pnj(c, ident, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s P_HABITANT %d %d %s %s %s" % (cond, ident, x, y, d, genre, sc))


def eau(c, x0, y0, x1, y1):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if c[x, y] in ",.:m": c[x, y] = "T"


# ---------------------------------------------------------------------------
# Les pavillons : foyer, lanternes, toits, brume (cherchés au hasard, gardés si le chemin est intéressant)
# ---------------------------------------------------------------------------
def pavillon(c, n, pas, nb, graine):
    bords = [(x, y) for t in c.taillages if t[0] == "passage" for (x, y) in [(t[1], t[2])]]
    portes = {(x, y) for (cases, d, ch, _) in c.ponts_cond for (x, y) in cases}
    e0 = c.depart; mieux = None; W, H = c.w, c.h
    for essai in range(1500):
        r = random.Random(graine * 10000 + essai); g = [["#"] * W for _ in range(H)]
        for y in range(2, H - 2):
            for x in range(2, W - 2): g[y][x] = ","
        for (x, y) in bords:                                                   # l'entrée et la sortie
            dx, dy = (1 if x == 0 else -1 if x == W - 1 else 0), (1 if y == 0 else -1 if y == H - 1 else 0)
            for k in range(4): g[y + dy * k][x + dx * k] = ","
        for (x, y) in portes: g[y][x] = "#"
        garde = {(x + a, y + b) for (x, y) in bords for a in range(-3, 4) for b in range(-3, 4)}
        for _ in range(r.randint(8, 12)):                                      # des haies de bambous
            x, y = r.randrange(3, W - 3), r.randrange(3, H - 3); d = r.choice(((1, 0), (0, 1)))
            for k in range(r.randint(4, 8)):
                q = (x + d[0] * k, y + d[1] * k)
                if 2 <= q[0] < W - 2 and 2 <= q[1] < H - 2 and q not in garde: g[q[1]][q[0]] = "A"
        for _ in range(r.randint(2, 3)):                                       # des bassins
            x, y, w, h = r.randrange(4, W - 8), r.randrange(4, H - 6), r.randint(2, 4), r.randint(2, 3)
            for b in range(y, y + h):
                for a in range(x, x + w):
                    if (a, b) not in garde: g[b][a] = "T"
        for _ in range(r.randint(2, 4)):                                       # des galeries couvertes
            x, y = r.randrange(3, W - 9), r.randrange(3, H - 5); w, h = r.choice(((5, 2), (6, 2), (2, 5), (3, 3)))
            for b in range(y, min(H - 3, y + h)):
                for a in range(x, x + w):
                    if (a, b) not in garde and g[b][a] in ",A": g[b][a] = "m"
        libres = [(x, y) for y in range(3, H - 3) for x in range(3, W - 3) if g[y][x] == "," and (x, y) not in garde and sum(g[y + b][x + a] in ",m" for a, b in flamme.D4) >= 2]
        pres = [q for q in libres if 3 <= abs(q[0] - e0[0]) + abs(q[1] - e0[1]) <= 8]
        if not pres: continue
        foyer = r.choice(pres); L = {}
        for q in r.sample(libres, len(libres)):
            if len(L) == nb: break
            if all(abs(q[0] - p[0]) + abs(q[1] - p[1]) >= 7 for p in list(L) + [foyer]): L[q] = r.choice((3, 4, 4))
        if len(L) < nb: continue
        g[foyer[1]][foyer[0]] = "{"
        for q in L: g[q[1]][q[0]] = "u"
        for q, ray in L.items():                                               # la brume, autour de certaines lanternes : elle en cache l'accès
            if r.random() < .3: continue
            a0 = r.uniform(0, 6.28)
            for y in range(H):
                for x in range(W):
                    d2 = (x - q[0]) ** 2 + (y - q[1]) ** 2
                    if 1 < d2 <= ray * ray and g[y][x] == "," and (x, y) not in garde and (abs(d2 ** .5 - ray) < 1.2) and max(abs(x - foyer[0]), abs(y - foyer[1])) > 1: g[y][x] = "%"
        base = [l[:] for l in g]
        etapes, tout = flamme.allumer([l[:] for l in g], [foyer], L, pas, e0)
        if not tout: continue
        # tout reste accessible à la fin, et l'on ne marche dans aucun cul-de-sac inutile
        serres = sum(max(0, p - pas * .5) for _, _, p, _ in etapes); chaine = sum(s != foyer for _, s, _, _ in etapes); seuls = sum(v <= 2 for _, _, _, v in etapes)
        brume = sum(l.count("%") for l in base)
        note = serres * 1.2 + chaine * 4 + seuls * 2 + min(brume, 30) * .25
        if mieux is None or note > mieux[0]: mieux = (note, base, foyer, L, etapes)
    _, base, foyer, L, etapes = mieux
    for y in range(H):
        for x in range(W): c[x, y] = base[y][x]
    r = random.Random(graine * 77); cles = [(l, s, p) for l, s, p, _ in etapes]            # le décor, tant qu'il ne change rien à la solution
    for _ in range(420):
        x, y = r.randrange(2, W - 2), r.randrange(2, H - 2); d = r.choice("....aarlA")
        if c[x, y] != "," or any(c[x + a, y + b] in "u{%" for a in (-1, 0, 1) for b in (-1, 0, 1)) or any(abs(x - a) + abs(y - b) < 4 for a, b in bords): continue
        if d != "." and sum(base[y + b][x + a] in "#A" for a, b in flamme.D4) == 0 and r.random() < .75: continue
        c[x, y] = base[y][x] = d
        if d != "." and [(l, s, p) for l, s, p, _ in flamme.allumer([l[:] for l in base], [foyer], L, pas, e0)[0]] != cles: c[x, y] = base[y][x] = ","
    c.l("flamme bbf%d %d bb_flamme_%d_ev" % (n, pas + 3, n), "foyer %d %d" % foyer, *("lanterne %d %d %d" % (*q, r) for q, r in L.items()))
    for q in [foyer] + list(L): c.voir(q[0], q[1], "lanterne")
    for y in range(H):
        for x in range(W):
            if base[y][x] == "%": c.ouvrir.append((x, y, ","))
    c.ponts_resolus = {}
    for (cases, d, ch, _) in c.ponts_cond:
        for (x, y) in cases: c.ouvrir.append((x, y, ch)); c.l("si %s tuile %d %d %s" % (d, x, y, ch))
        c.ponts_resolus.setdefault(d, []).extend((x, y, ch) for (x, y) in cases)
    PLUIES[c.nom] = (c, pas + 3, foyer, etapes)        # trois pas de marge : on n'allume pas toujours du meilleur côté
    ev("== bb_flamme_%d_ev\nattendre 30\nflash\ndrapeau bb_lanterne_%d\n%sdialogue bb_lanterne_%d\nsauvegarder\n@@SUITE%d@@" % (
        n, n, "".join("tuile %d %d %s\n" % q for q in c.ponts_resolus.get("bb_lanterne_%d" % n, [])), n, n))


# (carte, numéro, pas que tient la flamme, nombre de lanternes, graine)
pavillon(source, 1, 14, 3, 1)
pavillon(roche, 2, 13, 4, 2)
pavillon(ombre, 3, 12, 4, 3)
pavillon(feu, 4, 12, 5, 4)
pavillon(seuil, 5, 11, 6, 5)
for c, nom in ((source, "source"), (roche, "roche"), (ombre, "ombre"), (feu, "feu"), (seuil, "seuil")): une_fois(c, nom)

# =============================================================================
# Placements
# =============================================================================
porte.entree("porte", 13, 11, "haut"); porte.depart = (13, 11)
porte.debut.append("au_chargement bb_arrivee_ev")
panneau(porte, 17, 8, "<", "bb_bienvenue"); panneau(porte, 9, 9, "o", "bb_premiere_lanterne")

une_fois(village, "village"); examiner(village, 25, 15, "<", "bb_borne_ev"); village.entree("borne", 24, 15, "gauche")
pnj(village, "osier", 15, 9, "bas", "bb_osier"); pnj(village, "ondee", 11, 14, "droite", "bb_ondee"); pnj(village, "planteur", 21, 10, "gauche", "bb_planteur")
panneau(village, 13, 7, "u", "bb_lanterne_village"); panneau(village, 9, 9, "z", "bb_carillon"); eau(village, 19, 14, 22, 16)

MAISONS = [(8, 6), (10, 6), (19, 6), (21, 6), (24, 8), (6, 14), (8, 17), (11, 18), (20, 19), (23, 18), (26, 13)]
for c in (village, veille):
    for (x, y) in MAISONS:
        if c[x, y] in ",.:": c[x, y] = "I"; c.voir(x, y + 1, "maison")
for (x, y) in ((7, 6), (19, 6)): porte[x, y] = "I" if porte[x, y] in ",." else porte[x, y]
pnj(lanternier, "filigrane", 12, 6, "bas", "bb_filigrane_ev", genre="evenement"); une_fois(lanternier, "lanternier")
panneau(lanternier, 8, 6, "p", "bb_papiers"); panneau(lanternier, 16, 6, "}", "bb_etabli")
pnj(the, "theiere", 13, 6, "bas", "bb_theiere_ev", genre="evenement"); une_fois(the, "the"); pnj(the, "pecheur", 8, 9, "droite", "bb_pecheur"); panneau(the, 18, 7, "}", "bb_menu")
une_fois(bains, "bains"); eau(bains, 9, 7, 13, 10); pnj(bains, "baigneur", 16, 9, "gauche", "bb_baigneur"); examiner(bains, 18, 12, "}", "bb_rubans_ev"); coffre(bains, "bains", 6, 9)
une_fois(mousse, "mousse"); panneau(mousse, 13, 8, "r", "bb_rocher"); coffre(mousse, "mousse", 18, 10); pnj(mousse, "bambin", 8, 9, "droite", "bb_bambin")

une_fois(sentier, "sentier"); sentier.l("rencontre 21 14 bb_ombrelles"); panneau(sentier, 17, 9, "<", "bb_carrefour"); sentier[15, 8] = "S"; sentier.voir(15, 9, "cristal")
une_fois(dormeur, "dormeur"); PANDA = ((14, 9, "Z"), (15, 9, "V"))
for x in range(12, 18): dormeur[x, 9] = "="
for (x, y, t) in PANDA:
    dormeur[x, y] = t; dormeur.ouvrir.append((x, y, "=")); dormeur.l("examiner %d %d bb_panda_ev" % (x, y), "si bb_panda tuile %d %d =" % (x, y))
dormeur.voir(13, 9, "panda"); dormeur.l("si bb_panda tuile 21 6 Z", "si bb_panda tuile 22 6 V", "si bb_panda panneau 21 6 bb_panda_apres"); dormeur.l("rencontre 24 11 bb_carpes")
dormeur.voir(21, 7, "panda"); dormeur.voir(22, 7, "panda")
une_fois(terrasses, "terrasses"); terrasses.l("rencontre 21 13 bb_bambous"); pnj(terrasses, "planteuse", 10, 8, "bas", "bb_planteuse"); eau(terrasses, 6, 12, 11, 14); eau(terrasses, 18, 5, 24, 7)
une_fois(rizieres, "rizieres"); epreuve(rizieres, "roc", "bbroc", 14, 6, "v", (14, 7), True); eau(rizieres, 5, 11, 10, 13); eau(rizieres, 18, 11, 23, 13); rizieres.l("rencontre 19 8 bb_ombrelles"); pnj(rizieres, "porteur", 9, 8, "droite", "bb_porteur")
une_fois(moulin, "moulin"); pnj(moulin, "papetiere", 9, 7, "droite", "bb_papetiere_ev", genre="evenement"); panneau(moulin, 13, 5, "p", "bb_feuilles"); examiner(moulin, 16, 7, "}", "bb_registre_ev")
une_fois(foret, "foret", "cinematique bambou_voix\n", "fin_cinematique\n"); foret.l("rencontre 8 14 bb_mix", "rencontre 21 8 bb_bambous"); pnj(foret, "dormeuse", 21, 15, "bas", "bb_dormeuse"); panneau(foret, 10, 7, "n", "bb_stele_foret")
une_fois(jours, "jours"); examiner(jours, 12, 7, "A", "bb_jour_ev"); panneau(jours, 15, 7, "n", "bb_stele_jours")
une_fois(marches, "marches"); marches.l("rencontre 17 15 bb_ombrelles"); panneau(marches, 9, 17, "<", "bb_marche_un"); panneau(marches, 16, 7, "<", "bb_marche_mille"); marches[9, 8] = "S"; marches.voir(9, 9, "cristal")
une_fois(cascade, "cascade"); eau(cascade, 5, 4, 9, 9); epreuve(cascade, "ombre", "bbom", 17, 8, "v", (17, 9), True); cascade.l("rencontre 19 13 bb_carpes"); coffre(cascade, "cascade", 7, 13)
une_fois(nuages, "nuages"); panneau(nuages, 18, 8, "n", "bb_lunette"); nuages.l("rencontre 21 14 bb_mix"); pnj(nuages, "guetteur", 11, 9, "bas", "bb_guetteur")
une_fois(noms, "noms"); panneau(noms, 10, 8, "n", "bb_nom_1"); panneau(noms, 14, 7, "n", "bb_nom_2"); panneau(noms, 18, 9, "n", "bb_nom_3"); examiner(noms, 14, 12, "u", "bb_nom_ev"); coffre(noms, "noms", 7, 12)
une_fois(grotte, "grotte"); epreuve(grotte, "provoc", "bbpv", 12, 6, "v", (12, 7), True); grotte.l("rencontre 18 11 bb_bambous"); coffre(grotte, "grotte", 20, 7)
suspendu[8, 10] = "@"; suspendu[21, 10] = "@"
suspendu.l("portail bbp 8 10", "portail bbp 21 10", "si portail_bbp tuile 8 10 &", "si portail_bbp tuile 21 10 &", "rencontre 23 13 bb_carpes")
suspendu.voir(8, 11, "portail"); suspendu.voir(21, 11, "portail"); une_fois(suspendu, "suspendu")
une_fois(kiosque, "kiosque"); kiosque.l("si_pas bb_tigre_vaincu rencontre 13 8 bb_tigre bb_apres_tigre"); panneau(kiosque, 18, 8, "p", "bb_paravent")
une_fois(pagode, "pagode"); panneau(pagode, 9, 9, "n", "bb_registre_pagode"); examiner(pagode, 13, 5, "{", "bb_sommet_ev"); pagode[17, 11] = "S"; pagode.voir(17, 12, "cristal")
# --- la mer de brume ---
mer.entree("pagode", 15, 17, "haut"); mer.depart = (15, 17)
for y in range(8, 18): mer[15, y] = ","; mer[14, y] = ","
une_fois(mer, "mer"); mer.l("si_pas bb_brume_vaincue rencontre 15 9 bb_grande_brume bb_apres_brume"); mer.voir(15, 10, "boss"); mer.l("examiner 14 8 bb_mer_stele_ev"); mer[14, 8] = "n"; mer.voir(14, 9, "stèle")
# --- la nuit des lanternes ---
veille.entree("mer", 16, 15, "haut"); veille.depart = (16, 15); veille.debut.append("au_chargement bb_veille_ev")
for (i, x, y, d, sc) in (("osier", 15, 9, "bas", "bb_v_osier"), ("filigrane", 10, 11, "droite", "bb_v_filigrane"), ("theiere", 21, 10, "gauche", "bb_v_theiere"), ("ondee", 12, 15, "droite", "bb_v_ondee"), ("dormeuse", 20, 15, "gauche", "bb_v_dormeuse")): pnj(veille, i, x, y, d, sc)
panneau(veille, 24, 12, "Z", "bb_v_panda"); veille[25, 12] = "V"
veille.ouverture("N", 15, 2, belvedere.nom, "veille", "belvedere"); belvedere.ouverture("S", 12, 2, veille.nom, "belvedere", "veille")
belvedere.debut.append("au_chargement bb_belvedere_ev"); belvedere.ouverture("N", 12, 2, matin.nom, "belvedere", "matin"); matin.ouverture("S", 11, 2, belvedere.nom, "matin", "belvedere")
examiner(belvedere, 13, 7, "o", "bb_lanterne_nom_ev")
for (c, cotes) in ((veille, (("N", 15),)), (belvedere, (("S", 12), ("N", 12))), (matin, (("S", 11),))):
    for cote, p in cotes:
        for k in (p, p + 1):
            y, d = (0, 1) if cote == "N" else (c.h - 1, -1)
            while c[k, y] == "~": c[k, y] = "="; y += d
SORTIE_B = [(12, 1), (13, 1), (12, 2), (13, 2)]
for q in SORTIE_B: belvedere[q] = "~"; belvedere.ouvrir.append((*q, "=")); belvedere.l("si bb_fini tuile %d %d =" % q)
une_fois(matin, "matin"); matin[12, 5] = "Y"; matin.voir(12, 6, "porte de lumière"); matin.l("examiner 12 5 bb_porte_suivante_ev")

# =============================================================================
# Événements
# =============================================================================
ev("== bb_arrivee_ev\nsi_pas bb_arrivee_vue\nattendre 20\ncinematique bambou_vue\ndialogue bb_arrivee\nfin_cinematique\ndialogue bb_arrivee_2\ndrapeau bb_arrivee_vue\nsauvegarder")
ev("""== bb_filigrane_ev
dialogue_selon bb_papier bb_filigrane_rappel bb_filigrane
arreter_si bb_papier
drapeau bb_papier
objet Lanterne de papier
dialogue bb_filigrane_2
sauvegarder""")
ev("""== bb_theiere_ev
dialogue_selon bb_panda bb_theiere_apres bb_theiere
arreter_si bb_panda
arreter_si_pas bb_panda_vu
arreter_si bb_pousses
drapeau bb_pousses
dialogue bb_theiere_pousses
objet Pousses de bambou tièdes""")
ev("""== bb_panda_ev
arreter_si bb_panda
dialogue_selon bb_pousses bb_panda_pousses bb_panda_dort
drapeau bb_panda_vu
arreter_si_pas bb_pousses
retirer_objet Pousses de bambou tièdes
drapeau bb_panda
tuile 14 9 =
tuile 15 9 =
tuile 21 6 Z
tuile 22 6 V
dialogue bb_panda_parti
sauvegarder""")
ev("== bb_rubans_ev\narreter_si bb_rubans\ndialogue bb_rubans_0\ncinematique bambou_rubans\ndialogue bb_rubans\nfin_cinematique\ndrapeau bb_rubans\nobjet Ruban blanc et or\nsauvegarder")
ev("== bb_papetiere_ev\ndialogue_selon recit_bb_papier_recit bb_papetiere_merci bb_papetiere")
ev("""== bb_registre_ev
arreter_si recit_bb_papier_recit
dialogue bb_registre
ranger bb_papier_recit
arreter_si_pas recit_bb_papier_recit
flash
dialogue bb_papier_recit_fin
objet Gâteau de riz
objet Gâteau de riz""")
ev("""== bb_jour_ev
arreter_si choix_bbjour
dialogue bb_jour_question
choix bbjour 2 Le quinzième|Le vingtième|Le vingt-neuvième|Le trentième
dialogue_selon choix_bbjour bb_jour_ok bb_jour_non
arreter_si_pas choix_bbjour
flash
sauvegarder""")
ev("== bb_nom_ev\ndialogue_selon vu_bb_nom bb_nom_encore bb_nom\ndrapeau vu_bb_nom")
ev("== bb_apres_tigre\ndrapeau bb_tigre_vaincu\n@@TIGRE@@dialogue bb_tigre_vaincu\nsauvegarder")
ev("== bb_sommet_ev\ndialogue_selon bb_brume_vaincue bb_sommet_apres bb_sommet\narreter_si bb_brume_vaincue\nflash\nsauvegarder\naller bambou_mer_brume pagode")
ev("== bb_mer_stele_ev\narreter_si_pas bb_brume_vaincue\naller bambou_veille mer")
ev("""== bb_apres_brume
drapeau bb_brume_vaincue
dialogue bb_brume_vaincue
objet Éclat du Cœur d'Aube
drapeau eclat_aube_5
flash
dialogue bb_eclat
sauvegarder
aller bambou_veille mer""")
ev("== bb_veille_ev\nsi_pas vu_bb_veille\nattendre 30\ndialogue bb_veille\ndrapeau vu_bb_veille\nsauvegarder")
ev("""== bb_belvedere_ev
si_pas bb_fini
attendre 20
dialogue bb_belvedere
retirer_objet Lanterne de papier
cinematique bambou_lanternes
dialogue bb_belvedere_2
fin_cinematique
dialogue bb_belvedere_3
drapeau bb_fini
%ssauvegarder""" % "".join("tuile %d %d =\n" % q for q in SORTIE_B))
ev("== bb_lanterne_nom_ev\ndialogue bb_lanterne_nom")
ev("== bb_borne_ev\ndialogue bb_borne")
ev("== bb_porte_suivante_ev\ndialogue bb_porte_suivante\nchoix bbsu 1 Passer la porte|Pas encore\narreter_si_pas choix_bbsu\nflash\naller echo_porte porte")


if __name__ == "__main__":
    for (ev_id, drapeau, c, sc) in PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, sc))
    ouvre = lambda c, d: "".join("tuile %d %d %s\n" % q for q in c.ponts_resolus.get(d, []))                                    # noqa: E731
    S = {"@@TIGRE@@": ouvre(kiosque, "bb_tigre_vaincu"), "@@SUITE1@@": "arreter_si_pas bb_lanterne_2\ndrapeau bb_deux\ndialogue bb_deux\nsauvegarder", "@@SUITE2@@": "arreter_si_pas bb_lanterne_1\ndrapeau bb_deux\ndialogue bb_deux\nsauvegarder",
         "@@SUITE3@@": "", "@@SUITE4@@": "", "@@SUITE5@@": ""}
    for a, b in S.items(): monde.EVENEMENTS[:] = [e.replace(a, b) for e in monde.EVENEMENTS]
    for c in CARTES:
        if c in LANTERNES: c.tailler()
        else: orner(c)
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(44, "Chapitre 4, les Monts des Bambous", M["outil"])
    for c, pas, foyer, etapes in PLUIES.values():
        print("  %s (flamme : %d pas) : foyer (%d, %d) ; %s" % (c.lieu, pas, *foyer, " ; ".join("(%d, %d) depuis %s, %d pas" % (*l, "le foyer" if s == foyer else "(%d, %d)" % s, p) for l, s, p, _ in etapes)))
    print("bambou :", n, "cartes")
