#!/usr/bin/env python3
"""Construit le MONDE 3 : la Cité des Reflets (cartes/reflets_*.txt).

Idée validée par DidiKaria le 7 décembre 2026 (« tu gardes ce que tu as imaginé ») :
le monde de Noam. Demandes du 7/12 : au moins 12 à 15 zones par monde, un donjon
qui termine la zone, et « raconte un peu d'histoire dans ce monde ».
Plan, noms, personnages et textes : PROPOSITION.

L'histoire (PROPOSITION) : Miroval, la ville aux mille miroirs. Depuis que l'ancre
d'ombre est plantée sur la coupole du Palais des Glaces, les ombres des habitants
se détachent la nuit et montent au palais. Sans ombre, on pâlit, puis on s'endort.
Noam, le seul à parler aux ombres, les ramène à leurs propriétaires.

Caractères propres à la Cité des Reflets (thème « reflets ») :
  / et \\  miroirs (on les fait pivoter avec « Agir »)   ! prisme (source d'un rayon)
  0 œil de cristal éteint   9 œil allumé   ' voile d'ombre (Noam)   " ombre perdue
  | réverbère   ~ eau des canaux   Z I U maisons de pierre blanche
"""
import os
import sys
from itertools import product

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from construire_prison import Grille, ecrire, BLOQUANT, atteignables  # noqa: E402
from construire_brumevent import maison  # noqa: E402

BLOQUANT.update(set("dgGAaFjJLlTnrzvuoiyQ_%@&$*^-ZIUWV{}();<>?|][/\\!09'\""))
EVENEMENTS = []

# ---------------------------------------------------------------------------
# Rayons de lumière : même règle que le jeu (source/exploration.c)
# ---------------------------------------------------------------------------
D = {"haut": (0, -1), "bas": (0, 1), "gauche": (-1, 0), "droite": (1, 0)}
SLASH = {"droite": "haut", "haut": "droite", "gauche": "bas", "bas": "gauche"}
ANTI = {"droite": "bas", "bas": "droite", "gauche": "haut", "haut": "gauche"}
TRAVERSE = set(",.~=:ORk+xEmMNPf")


def rayon(gr, x, y, d):
    """Renvoie la case de la cible touchée (ou None) et les cases traversées."""
    vues = []
    for _ in range(256):
        x += D[d][0]; y += D[d][1]
        if not (0 <= x < gr.w and 0 <= y < gr.h):
            return None, vues
        c = gr[x, y]
        if c == "/":
            d = SLASH[d]; continue
        if c == "\\":
            d = ANTI[d]; continue
        if c in "09":
            return (x, y), vues
        if c not in TRAVERSE:
            return None, vues
        vues.append((x, y))
    return None, vues


def verifier_rayon(gr, nom, prisme, cible):
    """L'énigme ne doit pas être résolue au départ, mais doit avoir une solution."""
    (px, py, d) = prisme
    touche, _ = rayon(gr, px, py, d)
    assert touche != cible, "%s : rayon déjà résolu" % nom
    miroirs = [(x, y) for y in range(gr.h) for x in range(gr.w) if gr[x, y] in "/\\"]
    acc = atteignables(gr, ACCES[nom])
    for (x, y) in miroirs:      # chaque miroir doit pouvoir être tourné
        assert any((x + dx, y + dy) in acc for dx, dy in D.values()), (nom, "miroir", x, y)
    solutions = 0
    for combo in product("/\\", repeat=len(miroirs)):
        v = Grille(gr.w, gr.h)
        v.g = [l[:] for l in gr.g]
        for (x, y), c in zip(miroirs, combo):
            v[x, y] = c
        if rayon(v, px, py, d)[0] == cible:
            solutions += 1
    assert solutions, "%s : aucune solution" % nom
    return solutions


ACCES = {}


def verif(gr, depart, cibles, nom, ouvrir=()):
    v = Grille(gr.w, gr.h)
    v.g = [l[:] for l in gr.g]
    for (x, y, c) in ouvrir:
        v[x, y] = c
    acc = atteignables(v, depart)
    for c in cibles:
        ok = c in acc or any((c[0] + dx, c[1] + dy) in acc for dx, dy in D.values())
        assert ok, (nom, c)


# ---------------------------------------------------------------------------
# Aides
# ---------------------------------------------------------------------------
def voile(gr, nom, cases, sol=",", texte="rf_voile_dissipe"):
    """Voile d'ombre que Noam apaise (persistant). Renvoie les lignes de l'en-tête."""
    for (x, y) in cases:
        gr[x, y] = "'"
    x, y = cases[0]
    EVENEMENTS.append("== rf_voile_%s\n%sdialogue %s\n" % (
        nom, "".join("tuile %d %d %s\n" % (cx, cy, sol) for (cx, cy) in cases), texte))
    lignes = ["ombre voile_%s %d %d rf_voile_%s rf_voile_deja" % (nom, x, y, nom)]
    lignes += ["si ombre_voile_%s tuile %d %d %s" % (nom, cx, cy, sol) for (cx, cy) in cases]
    return "\n".join(lignes)


def ombre_perdue(gr, nom, proprietaire, x, y, sol=","):
    """L'ombre d'un habitant, effrayée : Noam l'apaise et la ramène."""
    gr[x, y] = '"'
    EVENEMENTS.append("== rf_ombre_%s\ntuile %d %d %s\nobjet Ombre de %s\ndialogue rf_ombre_%s_trouvee\n" % (
        nom, x, y, sol, proprietaire, nom))
    return "ombre ombre_%s %d %d rf_ombre_%s rf_ombre_deja\nsi ombre_ombre_%s tuile %d %d %s" % (
        nom, x, y, nom, nom, x, y, sol)


def eclat(n, x, y):
    """Un éclat du Grand Miroir tombé en ville (quête de Jules)."""
    EVENEMENTS.append("== rf_eclat_%d\narreter_si eclat_%d\ndrapeau eclat_%d\nobjet Éclat du Grand Miroir\n"
                      "dialogue rf_eclat_trouve\n" % (n, n, n))
    return "examiner %d %d rf_eclat_%d" % (x, y, n)


def porte_a_cle(nom, x, y, objet, ferme, ouvre):
    EVENEMENTS.append("== %s\narreter_si %s\ndialogue %s\narreter_si_pas_objet %s\nretirer_objet %s\n"
                      "tuile %d %d O\ndrapeau %s\ndialogue %s\n" % (nom, nom, ferme, objet, objet, x, y, nom, ouvre))
    return "examiner %d %d %s\nsi %s tuile %d %d O" % (x, y, nom, nom, x, y)


def devinette(ev, salut, e, bonne, reps):
    EVENEMENTS.append("""== %s
dialogue %s
arreter_si choix_%s
dialogue rf_%s_question
choix %s %d %s
dialogue_selon choix_%s rf_%s_bravo bv_enigme_rate
""" % (ev, salut, e, e, e, bonne, reps, e, e))


def ville(w, h):
    """Une place pavée de marbre, entourée d'eau sur les bords."""
    gr = Grille(w, h, ",")
    gr.rect(0, 0, w - 1, h - 1, ",")
    return gr


def entete(num, titre, lieu, pieces, corps, theme="reflets", exterieur=True, ambiance="petales"):
    t = "\n# Monde 3 — Cité des Reflets : %s. %s\n# PROPOSITION de Claude (idée validée le 7/12, détails à valider).\n" % (num, titre)
    t += "".join("# piece: %s ; %d ; %d\n" % p for p in pieces)
    t += "lieu: Reflets — %s\ntheme %s\n" % (lieu, theme)
    if exterieur:
        t += "exterieur\n"
    if ambiance:
        t += "ambiance %s\n" % ambiance
    return t + corps.strip("\n") + "\n"


# ---------------------------------------------------------------------------
# 1. L'Esplanade du Cercle (arrivée)
# ---------------------------------------------------------------------------
def esplanade():
    gr = ville(28, 20)
    gr.rect(0, 15, 27, 19, "~")                     # le lac, au sud
    gr.rect(0, 0, 2, 19, "~"); gr.rect(25, 0, 27, 19, "~")
    gr.rect(12, 0, 15, 1, ",")
    for (x0, y0, x1, y1) in ((4, 2, 9, 5), (18, 2, 23, 5)):     # massifs fleuris
        gr.rect(x0, y0, x1, y1, ".")
        for x in range(x0, x1 + 1, 2):
            gr[x, y0] = "f"
    gr[5, 3] = "a"; gr[5, 4] = "A"; gr[22, 3] = "a"; gr[22, 4] = "A"
    for (x, y) in ((12, 11), (13, 11), (12, 12), (13, 12)):
        gr[x, y] = "R"                              # le cercle de pierres
    for (x, y) in ((10, 3), (17, 3), (6, 9), (21, 9), (10, 14), (17, 14)):
        gr[x, y] = "|"
    gr[13, 7] = "s"                                 # statue des fondateurs
    gr[4, 12] = "c"
    gr[23, 13] = "y"                                # un miroir dressé face au lac
    gr[23, 13] = "s"
    corps = """
au_chargement rf_arrivee
entree arrivee 14 12 gauche
entree place 13 1 bas
sortie 12 0 reflets_grand_place esplanade
sortie 13 0 reflets_grand_place esplanade
sortie 14 0 reflets_grand_place esplanade
sortie 15 0 reflets_grand_place esplanade
si_pas ancre_3 sortie 12 11 cendrelune_lisiere arrivee
si_pas ancre_3 sortie 13 11 cendrelune_lisiere arrivee
si ancre_3 sortie 12 11 sources_cercle arrivee
si ancre_3 sortie 13 11 sources_cercle arrivee
panneau 13 7 rf_statue_fondateurs
panneau 23 13 rf_miroir_lac
panneau 10 3 rf_reverbere
coffre esplanade 4 12 rf_coffre_esplanade Thé d'argent
%s
rencontre 20 11 reflets
""" % eclat(1, 6, 9)
    ecrire("reflets_esplanade", entete(1, "L'Esplanade du Cercle (arrivée)", "Esplanade du Cercle",
                                       [("Esplanade du Cercle", 13, 17), ("Statue des fondateurs", 13, 9)], corps),
           gr, (14, 12), [(13, 0, "nord"), (4, 12, "coffre"), (13, 7, "statue")])


# ---------------------------------------------------------------------------
# 2. La Grand-Place (le cœur de Miroval)
# ---------------------------------------------------------------------------
def grand_place():
    gr = ville(32, 28)
    # au nord : la rangée de maisons, coupée par l'avenue du Palais (voile d'ombre)
    gr.rect(0, 0, 31, 3, ".")
    for x in range(0, 32, 3):
        gr[x, 0] = "f"
    maison(gr, 1, 1, 7, porte=4)                    # atelier d'Opaline
    maison(gr, 8, 1, 6, porte=10)
    maison(gr, 18, 1, 6, porte=21)
    maison(gr, 24, 1, 7, porte=27)                  # auberge du Tain
    gr.rect(14, 0, 17, 3, ",")
    gr[4, 3] = "O"; gr[27, 3] = "O"
    gr.rect(14, 3, 14, 3, "."); gr.rect(17, 3, 17, 3, ".")
    gr[14, 3] = "b"; gr[17, 3] = "b"
    v = voile(gr, "avenue", [(15, 3), (16, 3)])
    # la fontaine-miroir au centre
    for (x, y) in ((15, 13), (16, 13), (15, 14), (16, 14)):
        gr[x, y] = "F"
    for (x, y) in ((11, 9), (20, 9), (11, 18), (20, 18), (5, 7), (26, 7), (5, 21), (26, 21)):
        gr[x, y] = "|"
    gr[9, 13] = "g"; gr[22, 13] = "g"; gr[9, 15] = "g"
    gr[20, 5] = "s"                                 # statue (devinette g2)
    gr[18, 23] = "S"
    gr.rect(0, 25, 13, 27, "~"); gr.rect(18, 25, 31, 27, "~")
    gr.rect(14, 25, 17, 27, ",")
    gr[2, 24] = "c"
    gr[29, 10] = "$"; gr[29, 16] = "$"              # étals du marché
    pnjs = [
        "pnj opaline P_HABITANT 17 21 bas evenement rf_opaline_ev",
        "pnj hector P_HABITANT 9 14 droite parler rf_hector",
        "pnj rosalie P_HABITANT 28 13 gauche evenement rf_rosalie_ev",
        "pnj passant P_HABITANT 22 20 haut parler rf_passant",
        "pnj enfant P_HABITANT 6 18 droite parler rf_enfant_place",
    ]
    corps = """
au_chargement rf_place_ev
si ancre_3 si_pas reflets_fete_vue au_chargement rf_fete
entree esplanade 15 26 haut
entree lanternes 1 13 droite
entree canaux 30 13 gauche
entree jardins 15 4 bas
entree atelier 4 4 bas
entree auberge 27 4 bas
entree fete 15 17 bas
entree voile 15 4 haut
sortie 14 27 reflets_esplanade place
sortie 15 27 reflets_esplanade place
sortie 16 27 reflets_esplanade place
sortie 17 27 reflets_esplanade place
sortie 0 13 reflets_lanternes place
sortie 0 14 reflets_lanternes place
sortie 31 13 reflets_canaux place
sortie 31 14 reflets_canaux place
sortie 15 0 reflets_jardins place
sortie 16 0 reflets_jardins place
sortie 4 3 reflets_atelier place
sortie 27 3 reflets_auberge place
si_pas ombres_rendues examiner 15 3 rf_voile_avenue_ferme
si ombres_rendues %s
%s
examiner 20 5 rf_statue_place_ev
panneau 11 9 rf_reverbere
panneau 4 2 rf_porte_atelier_panneau
coffre place 2 24 rf_coffre_place Champignon doré
%s
rencontre 24 23 ville
""" % (v.split("\n")[0], "\n".join(v.split("\n")[1:] + pnjs), eclat(2, 29, 22))
    gr[29, 22] = "s"
    ecrire("reflets_grand_place", entete(2, "La Grand-Place", "Grand-Place",
                                         [("Grand-Place", 15, 21), ("Fontaine-miroir", 15, 12), ("Avenue du Palais", 15, 0),
                                          ("Atelier d'Opaline", 4, 0), ("Auberge du Tain", 27, 0), ("Marché", 28, 18)], corps),
           gr, (15, 26), [(0, 13, "ouest"), (31, 13, "est"), (4, 3, "atelier"), (27, 3, "auberge"),
                          (15, 3, "voile"), (18, 23, "cristal"), (2, 24, "coffre"), (20, 5, "statue")])
    verif(gr, (15, 26), [(15, 0)], "place", [(15, 3, ","), (16, 3, ",")])


# ---------------------------------------------------------------------------
# 3. Le Quartier des Lanternes (Lison, la bibliothèque)
# ---------------------------------------------------------------------------
def lanternes():
    gr = ville(30, 24)
    gr.rect(0, 0, 29, 1, ".")
    maison(gr, 2, 2, 7, porte=5)                    # maison de Lison
    maison(gr, 11, 2, 8, porte=15)                  # bibliothèque
    maison(gr, 21, 2, 7, porte=24)
    maison(gr, 2, 13, 6, porte=4)
    maison(gr, 21, 13, 7, porte=24)
    gr[5, 4] = "O"; gr[15, 4] = "O"
    gr.rect(9, 13, 18, 16, ".")                     # petit jardin
    for x in range(9, 19, 2):
        gr[x, 13] = "f"
    gr[13, 14] = "a"; gr[13, 15] = "A"
    for (x, y) in ((9, 7), (19, 7), (3, 10), (26, 10), (9, 19), (19, 19), (14, 21)):
        gr[x, y] = "|"
    gr.rect(0, 22, 29, 23, "~"); gr.rect(2, 22, 4, 23, ",")
    gr[27, 20] = "c"; gr[1, 8] = "c"
    o = ombre_perdue(gr, "lison", "Lison", 26, 9)   # cachée près d'un réverbère
    pnjs = [
        "pnj clemence P_HABITANT 7 7 bas evenement rf_clemence_ev",
        "pnj anselme P_HABITANT 17 18 gauche parler rf_anselme",
        "pnj veilleur P_HABITANT 22 8 bas parler rf_allumeur",
    ]
    corps = """
au_chargement rf_lanternes_ev
entree place 28 12 gauche
entree lison 5 5 bas
entree bibliotheque 15 5 bas
entree lac 3 21 haut
sortie 29 12 reflets_grand_place lanternes
sortie 29 13 reflets_grand_place lanternes
sortie 5 4 reflets_maison_lison lanternes
sortie 15 4 reflets_bibliotheque lanternes
sortie 2 23 reflets_lac lanternes
sortie 3 23 reflets_lac lanternes
sortie 4 23 reflets_lac lanternes
%s
%s
panneau 15 3 rf_porte_biblio_panneau
panneau 9 7 rf_lanterne_rue
coffre lanternes_1 27 20 rf_coffre_lanternes Thé d'argent
coffre lanternes_2 1 8 rf_coffre_lanternes_2 Graine de nuage
%s
rencontre 12 10 ville
rencontre 24 18 reflets
""" % (o, "\n".join(pnjs), eclat(3, 13, 16))
    ecrire("reflets_lanternes", entete(3, "Le Quartier des Lanternes", "Quartier des Lanternes",
                                       [("Quartier des Lanternes", 15, 11), ("Maison de Lison", 5, 1),
                                        ("Bibliothèque", 15, 1), ("Petit jardin", 13, 17)], corps),
           gr, (28, 12), [(5, 4, "Lison"), (15, 4, "biblio"), (3, 23, "lac"), (26, 9, "ombre"),
                          (27, 20, "coffre"), (1, 8, "coffre 2"), (13, 16, "éclat")])


# ---------------------------------------------------------------------------
# 4. Les Canaux (premier rayon de lumière)
# ---------------------------------------------------------------------------
def canaux():
    gr = ville(30, 22)
    gr.rect(0, 9, 19, 13, "~")                      # canal horizontal
    gr.rect(20, 0, 22, 21, "~")                     # canal vertical : l'île de la Galerie à l'est
    gr.rect(10, 9, 11, 13, ":")                     # pont
    gr.rect(23, 0, 29, 21, ",")
    gr.rect(24, 9, 29, 12, ".")
    gr[26, 10] = "a"; gr[26, 11] = "A"
    # le rayon : prisme sur le quai sud -> (14,16) -> (14,6) -> (18,6) -> (18,3) -> l'œil sur l'île
    gr[2, 16] = "!"
    gr[14, 16] = "\\"; gr[14, 6] = "\\"; gr[18, 6] = "/"; gr[18, 3] = "/"
    gr[24, 3] = "0"
    gr[7, 4] = "/"                                  # un miroir qui ne sert à rien (fausse piste)
    for (x, y) in ((5, 7), (25, 7), (6, 18), (27, 15)):
        gr[x, y] = "|"
    gr[28, 2] = "c"; gr[3, 19] = "c"
    gr[1, 15] = "q"; gr[1, 15] = "s"
    corps = """
au_chargement rf_canaux_ev
entree place 1 4 droite
entree galerie 28 17 gauche
sortie 0 4 reflets_grand_place canaux
sortie 0 5 reflets_grand_place canaux
sortie 29 17 reflets_galerie canaux
sortie 29 18 reflets_galerie canaux
prisme 2 16 droite
cible canaux 24 3 rf_pont_galerie
si cible_canaux tuile 20 17 =
si cible_canaux tuile 21 17 =
si cible_canaux tuile 22 17 =
si cible_canaux tuile 20 18 =
si cible_canaux tuile 21 18 =
si cible_canaux tuile 22 18 =
pnj ilian P_HABITANT 12 15 haut parler rf_passeur
examiner 1 15 rf_plaque_canaux
panneau 2 16 rf_prisme
coffre canaux_ile 28 2 rf_coffre_canaux Plume de vent
coffre canaux_sud 3 19 rf_coffre_canaux_2 Thé d'argent
%s
rencontre 8 17 eclats
rencontre 16 4 ville
""" % eclat(4, 27, 15)
    EVENEMENTS.append("""== rf_pont_galerie
attendre 10
flash
tuile 20 17 =
tuile 21 17 =
tuile 22 17 =
tuile 20 18 =
tuile 21 18 =
tuile 22 18 =
dialogue rf_pont_galerie
""")
    ACCES["canaux"] = (1, 4)
    ecrire("reflets_canaux", entete(4, "Les Canaux", "Les Canaux",
                                    [("Quai nord", 8, 1), ("Quai sud", 8, 20), ("Île de la Galerie", 26, 20)], corps),
           gr, (1, 4), [(14, 16, "miroir"), (18, 3, "miroir"), (2, 16, "prisme"), (3, 19, "coffre")])
    verif(gr, (1, 4), [(29, 17), (28, 2)], "canaux", [(x, y, "=") for x in (20, 21, 22) for y in (17, 18)])
    return verifier_rayon(gr, "canaux", (2, 16, "droite"), (24, 3))


# ---------------------------------------------------------------------------
# 5-8. Intérieurs
# ---------------------------------------------------------------------------
def interieur(nom, num, titre, lieu, w, h, retour_carte, retour_entree, objets, corps, pieces):
    gr = Grille(w, h, "M")
    gr[w // 2, h - 1] = "O"
    for x in (2, w - 3):
        gr[x, 1] = "j"
    gr[w // 2, 1] = "y"
    for (x, y, c) in objets:
        gr[x, y] = c
    c = """
entree dehors %d %d haut
sortie %d %d %s %s
%s
""" % (w // 2, h - 2, w // 2, h - 1, retour_carte, retour_entree, corps.strip("\n"))
    ecrire(nom, entete(num, titre, lieu, pieces, c, exterieur=False, ambiance="poussiere"), gr,
           (w // 2, h - 2), [(w // 2, h - 1, "porte")] + [(x, y, "objet") for (x, y, _) in objets if _ in "cTe"])


def interieurs():
    interieur("reflets_atelier", 5, "Intérieur — l'atelier d'Opaline", "Atelier d'Opaline", 16, 11,
              "reflets_grand_place", "atelier",
              [(1, 2, "y"), (4, 1, "y"), (11, 1, "y"), (14, 2, "y"), (5, 5, "T"), (6, 5, "T"), (10, 5, "T"),
               (2, 8, "X"), (13, 8, "c"), (1, 5, "e"), (1, 6, "e")],
              """
pnj jules P_HABITANT 8 4 bas evenement rf_jules_ev
panneau 5 5 rf_etabli
panneau 10 5 rf_cadres
panneau 1 5 rf_outils_miroitier
coffre atelier 13 8 rf_coffre_atelier Thé d'argent
""", [("Atelier d'Opaline", 8, 9)])
    interieur("reflets_maison_lison", 6, "Intérieur — la maison de Lison", "Maison de Lison", 14, 10,
              "reflets_lanternes", "lison",
              [(2, 6, "L"), (2, 7, "l"), (6, 4, "T"), (7, 4, "T"), (11, 7, "c"), (12, 2, "v"), (1, 2, "r")],
              """
pnj lison P_HABITANT 9 6 gauche evenement rf_lison_ev
panneau 6 4 rf_table_lison
panneau 2 6 rf_lit_lison
coffre lison 11 7 rf_coffre_lison Baie de brume
""", [("Maison de Lison", 7, 8)])
    interieur("reflets_bibliotheque", 7, "Intérieur — la bibliothèque", "Bibliothèque", 20, 14,
              "reflets_lanternes", "bibliotheque",
              [(1, 2, "e"), (2, 2, "e"), (3, 2, "e"), (16, 2, "e"), (17, 2, "e"), (18, 2, "e"),
               (4, 5, "e"), (5, 5, "e"), (6, 5, "e"), (13, 5, "e"), (14, 5, "e"), (15, 5, "e"),
               (4, 8, "e"), (5, 8, "e"), (6, 8, "e"), (13, 8, "e"), (14, 8, "e"), (15, 8, "e"),
               (9, 6, "d"), (10, 6, "d"), (18, 11, "c"), (1, 10, "k"), (2, 10, "k")],
              """
si_pas rendue_corentin pnj corentin P_HABITANT 10 7 haut evenement rf_corentin_ombre_ev
si rendue_corentin pnj corentin P_HABITANT 10 7 haut evenement rf_corentin_ev
panneau 1 2 rf_livre_fondation
panneau 16 2 rf_livre_grand_miroir
panneau 4 5 rf_livre_ombres
examiner 13 5 rf_livre_devinette_ev
panneau 4 8 rf_livre_tain
panneau 13 8 rf_livre_reflets
coffre biblio 18 11 rf_coffre_biblio Graine de nuage
""", [("Bibliothèque", 10, 12)])
    interieur("reflets_auberge", 8, "Intérieur — l'auberge du Tain", "Auberge du Tain", 16, 11,
              "reflets_grand_place", "auberge",
              [(3, 4, "T"), (4, 4, "T"), (11, 4, "T"), (12, 4, "T"), (3, 7, "T"), (12, 7, "T"),
               (1, 2, "o"), (14, 2, "o"), (14, 8, "c")],
              """
pnj bastien P_HABITANT 8 3 bas evenement rf_bastien_ev
pnj cliente P_HABITANT 5 7 gauche parler rf_cliente
pnj musicien P_HABITANT 10 7 droite parler rf_musicien
panneau 3 4 rf_table_auberge
coffre auberge 14 8 rf_coffre_auberge Thé d'argent
""", [("Auberge du Tain", 8, 9)])


# ---------------------------------------------------------------------------
# 9. Les Jardins suspendus (entre la ville et le Palais)
# ---------------------------------------------------------------------------
def jardins():
    gr = ville(30, 26)
    gr.rect(0, 0, 29, 25, ".")
    gr.rect(13, 0, 16, 25, ",")                     # allée centrale
    # trois terrasses séparées par des haies et des rigoles
    for y in (8, 16):
        gr.rect(0, y, 29, y, "b")
        gr.rect(0, y + 1, 29, y + 1, "~")
    v1 = voile(gr, "jardin_bas", [(14, 16), (15, 16), (14, 17), (15, 17)])
    v2 = voile(gr, "jardin_haut", [(14, 8), (15, 8), (14, 9), (15, 9)])
    gr[16, 16] = "b"; gr[13, 16] = "b"; gr[16, 8] = "b"; gr[13, 8] = "b"
    gr[16, 17] = "~"; gr[13, 17] = "~"; gr[16, 9] = "~"; gr[13, 9] = "~"
    for (x, y) in ((3, 3), (8, 4), (22, 3), (26, 5), (4, 12), (24, 12), (6, 21), (23, 21)):
        gr[x, y] = "a"; gr[x, y + 1] = "A"
    for (x, y) in ((2, 20), (27, 20), (10, 12), (19, 12), (10, 4), (19, 4)):
        gr[x, y] = "f"
    gr[12, 22] = "|"; gr[17, 22] = "|"; gr[12, 2] = "|"; gr[17, 2] = "|"
    gr[25, 13] = "S"
    gr[2, 13] = "c"; gr[27, 2] = "c"
    gr[7, 12] = "s"                                 # stèle (devinette g4)
    corps = """
au_chargement rf_jardins_ev
entree place 14 24 haut
entree palais 14 1 bas
sortie 14 25 reflets_grand_place jardins
sortie 15 25 reflets_grand_place jardins
sortie 14 0 reflets_palais_hall jardins
sortie 15 0 reflets_palais_hall jardins
%s
%s
examiner 7 12 rf_stele_jardins_ev
panneau 12 22 rf_reverbere
coffre jardins_1 2 13 rf_coffre_jardins Champignon doré
coffre jardins_2 27 2 rf_coffre_jardins_2 Thé d'argent
pnj jardinier P_HABITANT 20 20 gauche parler rf_jardinier
rencontre 6 18 jardin
rencontre 22 11 jardin
rencontre 9 5 ombres
""" % (v1, v2)
    ecrire("reflets_jardins", entete(9, "Les Jardins suspendus", "Jardins suspendus",
                                     [("Terrasse basse", 22, 24), ("Terrasse du milieu", 22, 15),
                                      ("Terrasse haute", 22, 7)], corps),
           gr, (14, 24), [(14, 17, "voile")])
    verif(gr, (14, 24), [(14, 0), (2, 13), (27, 2), (7, 12), (25, 13)], "jardins",
          [(x, y, ",") for x in (14, 15) for y in (8, 9, 16, 17)])


# ---------------------------------------------------------------------------
# 10. Le Lac-Miroir
# ---------------------------------------------------------------------------
def lac():
    gr = Grille(30, 22, "~")
    gr.rect(0, 0, 29, 21, "~")
    for y in range(22):
        for x in range(30):
            if ((x - 6) / 7) ** 2 + ((y - 4) / 5) ** 2 <= 1:
                gr[x, y] = "."                      # rive (arrivée, au nord-ouest)
            if ((x - 23) / 4) ** 2 + ((y - 15) / 3.5) ** 2 <= 1:
                gr[x, y] = "."                      # l'îlot
    gr.rect(2, 0, 4, 2, ",")
    gr.rect(6, 6, 6, 9, ":")
    gr.rect(6, 10, 18, 10, "=")
    gr.rect(18, 10, 18, 13, ":")
    gr.rect(18, 14, 19, 14, "=")
    gr[3, 3] = "a"; gr[3, 4] = "A"; gr[10, 2] = "a"; gr[10, 3] = "A"
    gr[9, 5] = "|"
    gr[11, 4] = "s"                                 # stèle (devinette g5)
    gr[25, 13] = "c"; gr[1, 4] = "c"
    o = ombre_perdue(gr, "coralie", "Coralie", 23, 16, sol=".")
    corps = """
au_chargement rf_lac_ev
entree lanternes 3 1 bas
sortie 2 0 reflets_lanternes lac
sortie 3 0 reflets_lanternes lac
sortie 4 0 reflets_lanternes lac
pnj coralie P_HABITANT 7 4 bas evenement rf_coralie_ev
%s
examiner 11 4 rf_stele_lac_ev
examiner 14 10 rf_reflet_lac
coffre lac_ile 25 13 rf_coffre_lac Champignon doré
coffre lac_rive 1 4 rf_coffre_lac_2 Thé d'argent
si labo1_fini tuile 25 17 Y
si labo1_fini sortie 25 17 labo2_ponton lac
entree labo2 25 16 bas
rencontre 21 14 reflets
rencontre 12 10 eclats
""" % o
    ecrire("reflets_lac", entete(10, "Le Lac-Miroir", "Lac-Miroir",
                                 [("Rive", 6, 8), ("Îlot", 23, 20)], corps, ambiance="lucioles"),
           gr, (3, 1), [(23, 16, "ombre"), (25, 13, "coffre"), (1, 4, "coffre"), (11, 4, "stèle")])


# ---------------------------------------------------------------------------
# 11. La Galerie des Miroirs (le reflet de Noam)
# ---------------------------------------------------------------------------
def galerie():
    gr = Grille(28, 20, "M")
    # un couloir en lacet entre des cloisons couvertes de miroirs
    gr.mur(6, 2, 6, 14); gr.mur(13, 6, 13, 18); gr.mur(20, 2, 20, 14)
    for y in range(3, 14, 3):
        gr[6, y] = "y"; gr[20, y] = "y"
    for y in range(7, 18, 3):
        gr[13, y] = "y"
    gr[0, 9] = "O"
    gr.rect(7, 15, 12, 18, "k")
    gr[24, 4] = '"'
    gr.rect(21, 7, 26, 9, "k")
    gr.mur(21, 6, 26, 6)
    gr[23, 6] = "M"                                 # le reflet de Noam barre le passage
    gr[3, 16] = "c"; gr[17, 3] = "c"
    gr[26, 17] = "S"
    o = ombre_perdue(gr, "corentin", "Corentin", 24, 4, sol="M")
    corps = """
au_chargement rf_galerie_ev
entree canaux 1 9 droite
sortie 0 9 reflets_canaux galerie
%s
si_pas reflet_noam_vaincu rencontre 23 6 reflets rf_reflet_noam_vaincu
%s
panneau 6 3 rf_miroir_galerie
panneau 13 7 rf_miroir_galerie_2
panneau 20 3 rf_miroir_galerie_3
coffre galerie_1 3 16 rf_coffre_galerie Thé d'argent
coffre galerie_2 17 3 rf_coffre_galerie_2 Champignon doré
rencontre 9 10 eclats
rencontre 16 12 reflets
""" % (o, "\n".join("si_pas reflet_noam_vu declencheur %d 11 rf_reflet_noam" % x for x in range(21, 27)))
    EVENEMENTS.append("""== rf_reflet_noam
si_pas reflet_noam_vu
drapeau reflet_noam_vu
emotion Noam exclamation
dialogue rf_reflet_noam

== rf_reflet_noam_vaincu
drapeau reflet_noam_vaincu
dialogue rf_reflet_noam_apres
""")
    ecrire("reflets_galerie", entete(11, "La Galerie des Miroirs", "Galerie des Miroirs",
                                     [("Galerie des Miroirs", 10, 19), ("Salle du fond", 24, 11)], corps,
                                     exterieur=False, ambiance="ames"),
           gr, (1, 9), [(23, 6, "reflet"), (26, 17, "cristal"), (3, 16, "coffre"), (17, 3, "coffre")])
    verif(gr, (1, 9), [(24, 4)], "galerie", [(23, 6, "M")])


# ---------------------------------------------------------------------------
# 12-15. Le Palais des Glaces (donjon)
# ---------------------------------------------------------------------------
def palais_hall():
    gr = Grille(28, 22, "M")
    gr.mur(1, 5, 26, 5)
    gr[14, 5] = "D"                                 # porte : l'œil de cristal l'ouvre
    gr[16, 5] = "0"
    gr[14, 2] = "Y"
    gr[3, 19] = "!"
    # solution : (9,19) /  (9,12) /  (21,12) /  (21,8) \\  (16,8) \\
    gr[9, 19] = "\\"; gr[9, 12] = "/"; gr[21, 12] = "\\"; gr[21, 8] = "/"; gr[16, 8] = "/"
    gr[5, 12] = "/"; gr[24, 16] = "\\"              # fausses pistes
    gr.rect(13, 14, 14, 20, "k")
    gr[2, 7] = "S"
    gr[25, 3] = "c"; gr[2, 3] = "q"
    gr[26, 19] = "c"
    corps = """
au_chargement rf_hall_ev
entree jardins 14 20 haut
entree galerie 14 3 bas
sortie 14 21 reflets_jardins palais
sortie 14 2 reflets_palais_doubles hall
prisme 3 19 droite
cible hall 16 5 rf_hall_porte
si cible_hall tuile 14 5 O
panneau 3 19 rf_prisme
examiner 2 3 rf_plaque_hall
coffre hall_1 25 3 rf_coffre_hall Plume de vent
coffre hall_2 26 19 rf_coffre_hall_2 Thé d'argent
rencontre 5 15 palais
rencontre 24 10 reflets
"""
    gr[14, 21] = "O"
    EVENEMENTS.append("== rf_hall_porte\nattendre 10\nflash\ntuile 14 5 O\ndialogue rf_hall_porte\n")
    ACCES["hall"] = (14, 20)
    ecrire("reflets_palais_hall", entete(12, "Donjon 1 — Le Hall des Glaces", "Palais : Hall des Glaces",
                                         [("Hall des Glaces", 14, 13), ("Escalier", 14, 0)], corps,
                                         exterieur=False, ambiance="ames"),
           gr, (14, 20), [(9, 19, "miroir"), (16, 8, "miroir"), (2, 7, "cristal"), (26, 19, "coffre")])
    verif(gr, (14, 20), [(14, 2), (25, 3)], "hall", [(14, 5, "O")])
    return verifier_rayon(gr, "hall", (3, 19, "droite"), (16, 5))


def palais_doubles():
    gr = Grille(28, 20, "M")
    gr.mur(1, 9, 26, 11)
    gr.rect(13, 9, 14, 11, "k")                     # passage étroit au milieu : le Double y attend
    gr[13, 9] = "#"; gr[13, 11] = "#"; gr[14, 11] = "M"; gr[14, 9] = "M"; gr[13, 10] = "#"
    for x in range(2, 26, 3):
        gr[x, 1] = "y"
    v = voile(gr, "doubles", [(20, 14), (21, 14), (22, 14)], sol="M")
    gr.mur(19, 13, 19, 18); gr.mur(23, 13, 23, 18)
    gr[21, 17] = "c"
    gr[2, 17] = "Y"; gr[14, 2] = "Y"
    gr[4, 4] = "c"
    gr[25, 17] = "S"
    corps = """
au_chargement rf_doubles_ev
entree hall 3 17 droite
entree ombres 14 3 bas
sortie 2 17 reflets_palais_hall galerie
sortie 14 2 reflets_palais_ombres doubles
%s
si_pas double_vaincu rencontre 14 10 double rf_double_vaincu
coffre doubles_1 21 17 rf_coffre_doubles Thé d'argent
coffre doubles_2 4 4 rf_coffre_doubles_2 Plume de vent
panneau 2 1 rf_miroir_doubles
rencontre 8 15 palais
rencontre 18 5 reflets
""" % v
    EVENEMENTS.append("== rf_double_vaincu\ndialogue rf_double_battu\nobjet Clé de tain\ndrapeau double_vaincu\n")
    ecrire("reflets_palais_doubles", entete(13, "Donjon 2 — La Galerie des Doubles", "Palais : Galerie des Doubles",
                                            [("Salle basse", 8, 19), ("Salle haute", 8, 8)], corps,
                                            exterieur=False, ambiance="ames"),
           gr, (3, 17), [(14, 10, "double"), (25, 17, "cristal"), (20, 14, "voile")])
    verif(gr, (3, 17), [(14, 2), (4, 4), (21, 17)], "doubles", [(14, 10, "k"), (20, 14, "M"), (21, 14, "M"), (22, 14, "M")])


def palais_ombres():
    gr = Grille(28, 22, "M")
    gr.mur(1, 6, 26, 6)
    gr[14, 6] = "D"                                 # porte de tain (Clé de tain)
    gr.mur(9, 7, 9, 20); gr.mur(18, 7, 18, 20)
    v1 = voile(gr, "ombres_g", [(9, 12), (9, 13)], sol="M")
    v2 = voile(gr, "ombres_d", [(18, 15), (18, 16)], sol="M")
    gr[4, 9] = "c"; gr[23, 9] = "c"
    gr[13, 9] = "q"; gr[13, 9] = "s"                # plaque (devinette g6)
    gr[14, 3] = "Y"
    gr[24, 19] = "S"
    gr[13, 21] = "O"
    corps = """
au_chargement rf_ombres_ev
entree doubles 13 20 haut
entree coupole 14 4 bas
sortie 13 21 reflets_palais_doubles ombres
sortie 14 3 reflets_palais_coupole ombres
%s
%s
%s
examiner 13 9 rf_plaque_ombres_ev
coffre ombres_1 4 9 rf_coffre_ombres Champignon doré
coffre ombres_2 23 9 rf_coffre_ombres_2 Thé d'argent
rencontre 5 16 ombres
rencontre 13 14 palais
rencontre 22 12 ombres
""" % (v1, v2, porte_a_cle("rf_porte_tain", 14, 6, "Clé de tain", "rf_porte_tain", "rf_porte_tain_ouverte"))
    ecrire("reflets_palais_ombres", entete(14, "Donjon 3 — La Salle des Ombres", "Palais : Salle des Ombres",
                                           [("Salle des Ombres", 13, 21), ("Aile ouest", 4, 13), ("Aile est", 23, 13)], corps,
                                           exterieur=False, ambiance="ames"),
           gr, (13, 20), [(9, 12, "voile g"), (14, 6, "porte"), (13, 9, "plaque")])
    verif(gr, (13, 20), [(4, 9), (23, 9), (24, 19), (14, 3)], "ombres",
          [(9, 12, "M"), (9, 13, "M"), (18, 15, "M"), (18, 16, "M"), (14, 6, "O")])


def palais_coupole():
    gr = Grille(24, 18, "M")
    gr[11, 3] = "^"
    for (x, y) in ((5, 4), (17, 4), (5, 12), (17, 12)):
        gr[x, y] = "y"
    gr.rect(10, 9, 12, 16, "k")
    gr[11, 17] = "O"
    gr[20, 15] = "S"
    corps = """
au_chargement rf_coupole_ev
entree ombres 11 16 haut
sortie 11 17 reflets_palais_ombres coupole
si_pas ancre_3 rencontre 11 5 psyche rf_psyche_vaincue
si ancre_3 tuile 11 3 -
panneau 11 3 rf_ancre
"""
    EVENEMENTS.append("""== rf_psyche_vaincue
dialogue rf_psyche_battue
secousse 20
flash
cinematique reflets_retour
dialogue rf_ombres_rentrent
fin_cinematique
tuile 11 3 -
drapeau ancre_3
dialogue rf_ancre_detruite
flash
aller reflets_grand_place fete
""")
    ecrire("reflets_palais_coupole", entete(15, "Donjon 4 — La Coupole (fin)", "Palais : la Coupole",
                                            [("Coupole (ancre d'ombre)", 11, 0)], corps,
                                            exterieur=False, ambiance="ames"),
           gr, (11, 16), [(20, 15, "cristal"), (11, 4, "ancre")])


# ---------------------------------------------------------------------------
# Événements de l'histoire
# ---------------------------------------------------------------------------
def evenements_histoire():
    E = EVENEMENTS
    devinette("rf_bastien_ev", "rf_bastien", "g1", 2, "Un miroir|Une ombre|Un écho|Une fenêtre")
    devinette("rf_statue_place_ev", "rf_statue_place", "g2", 3, "Le lac|La lune|Ton reflet|Le soleil")
    devinette("rf_livre_devinette_ev", "rf_livre_devinette", "g3", 4, "8|12|14|16")
    devinette("rf_stele_jardins_ev", "rf_stele_jardins", "g4", 1, "Ton ombre|Le vent|La pluie|Un oiseau")
    devinette("rf_stele_lac_ev", "rf_stele_lac", "g5", 2, "9 h|3 h|6 h|12 h")
    devinette("rf_plaque_ombres_ev", "rf_plaque_ombres", "g6", 3, "Le jour|La lumière|La nuit|Le feu")
    E.append("""== rf_arrivee
si_pas vu_reflets
attendre 20
cinematique reflets_cite
dialogue rf_arrivee_cine
fin_cinematique
dialogue rf_arrivee
drapeau vu_reflets

== rf_place_ev
si_pas vu_place_reflets
attendre 10
emotion Noam points
dialogue rf_place_arrivee
deplacer opaline bas 2
dialogue rf_opaline_rencontre
emotion Noam points
dialogue rf_opaline_voile
drapeau vu_place_reflets

== rf_voile_avenue_ferme
dialogue rf_voile_avenue_ferme

== rf_voile_deja
dialogue rf_voile_deja

== rf_opaline_ev
dialogue_selon ancre_3 rf_opaline_apres rf_opaline
arreter_si ancre_3
arreter_si ombres_rendues
arreter_si_moins rendue_ 3
dialogue rf_opaline_trois
drapeau ombres_rendues
aller reflets_grand_place voile

== rf_lanternes_ev
si_pas vu_lanternes
dialogue rf_lanternes_arrivee
drapeau vu_lanternes

== rf_clemence_ev
dialogue_selon rendue_lison rf_clemence_merci rf_clemence

== rf_lison_ev
dialogue_selon rendue_lison rf_lison_merci rf_lison
arreter_si rendue_lison
arreter_si_pas_objet Ombre de Lison
retirer_objet Ombre de Lison
dialogue rf_lison_rendu
objet Thé d'argent
drapeau rendue_lison

== rf_coralie_ev
dialogue_selon rendue_coralie rf_coralie_merci rf_coralie
arreter_si rendue_coralie
arreter_si_pas_objet Ombre de Coralie
retirer_objet Ombre de Coralie
dialogue rf_coralie_rendu
objet Champignon doré
objet Plume de vent
drapeau rendue_coralie

== rf_corentin_ombre_ev
dialogue rf_corentin_pale
arreter_si_pas_objet Ombre de Corentin
retirer_objet Ombre de Corentin
dialogue rf_corentin_rendu
drapeau rendue_corentin

== rf_corentin_ev
dialogue_selon loupe_argent rf_corentin_merci rf_corentin
arreter_si loupe_argent
dialogue rf_corentin_enigmes
arreter_si_moins choix_g 5
dialogue rf_corentin_loupe
objet Loupe d'argent
drapeau loupe_argent

== rf_jules_ev
dialogue_selon quete_eclats rf_jules_merci rf_jules
arreter_si quete_eclats
arreter_si_moins eclat_ 4
dialogue rf_jules_rendu
objet Thé d'argent
objet Thé d'argent
objet Miroir de poche
drapeau quete_eclats

== rf_rosalie_ev
dialogue_selon cadeau_rosalie rf_rosalie_merci rf_rosalie
arreter_si cadeau_rosalie
objet Thé d'argent
drapeau cadeau_rosalie

== rf_canaux_ev
si_pas vu_canaux
dialogue rf_canaux_arrivee
drapeau vu_canaux

== rf_lac_ev
si_pas vu_lac_miroir
dialogue rf_lac_arrivee
drapeau vu_lac_miroir

== rf_reflet_lac
dialogue rf_reflet_lac_texte

== rf_galerie_ev
si_pas vu_galerie
dialogue rf_galerie_arrivee
drapeau vu_galerie

== rf_jardins_ev
si_pas vu_jardins
dialogue rf_jardins_arrivee
drapeau vu_jardins

== rf_hall_ev
si_pas vu_hall_glaces
dialogue rf_hall_arrivee
drapeau vu_hall_glaces

== rf_plaque_hall
dialogue rf_plaque_hall_texte

== rf_plaque_canaux
dialogue rf_plaque_canaux_texte

== rf_doubles_ev
si_pas vu_doubles
dialogue rf_doubles_arrivee
drapeau vu_doubles

== rf_ombres_ev
si_pas vu_salle_ombres
dialogue rf_ombres_arrivee
drapeau vu_salle_ombres

== rf_coupole_ev
si_pas vu_coupole
dialogue rf_coupole_arrivee
drapeau vu_coupole

== rf_fete
si ancre_3
si_pas reflets_fete_vue
dialogue rf_fete
drapeau reflets_fete_vue
objet Dessin de Lison
dialogue rf_fin_partie
""")


if __name__ == "__main__":
    s1 = canaux()
    esplanade(); grand_place(); lanternes(); interieurs(); jardins(); lac(); galerie()
    s2 = palais_hall(); palais_doubles(); palais_ombres(); palais_coupole()
    evenements_histoire()
    print("énigmes de lumière : canaux %d solution(s), hall %d solution(s)" % (s1, s2))
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cartes", "evenements.txt")
    s = open(p, encoding="utf-8").read()
    debut = "# === Monde 3 : Cité des Reflets (généré par outils/construire_reflets.py) ==="
    fin = "# === fin du monde 3 (généré) ==="
    if debut in s:
        s = s[:s.index(debut)] + s[s.index(fin) + len(fin):].lstrip("\n")
    s = s.rstrip("\n") + "\n\n" + debut + "\n" + "\n".join(EVENEMENTS) + fin + "\n"
    open(p, "w", encoding="utf-8").write(s)
    print("événements du monde 3 :", len(EVENEMENTS))
