#!/usr/bin/env python3
"""Construit le MONDE 2 : la Forêt de Cendrelune (cartes/cendrelune_*.txt).

Idée validée par DidiKaria le 7 décembre 2026 (« tu gardes ce que tu as imaginé ») :
une forêt plongée dans une nuit sans fin, lanternes éteintes, Léo et sa magie du feu
(braseros à allumer), feux follets. Donjon de fin de zone demandé (« des donjons qui
finiraient la zone ») : l'Arbre-Cendre. Plan, noms et textes : PROPOSITION.

Caractères propres à Cendrelune (thème « cendrelune ») :
  ; champignons lumineux   < brasero éteint   > brasero allumé   ? brume noire
  | lanterne   ] ronces (Léo les brûle)   [ souche   + nénuphar   ~ marais
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from construire_prison import Grille, ecrire, BLOQUANT, atteignables  # noqa: E402
from construire_brumevent import maison  # noqa: E402

BLOQUANT.update(set("dgGAaFjJLlTnrzvuoiyQ_%@&$*^-ZIUWV{}();<>?|]["))
EVENEMENTS = []


def foret(w, h, graine):
    """Une forêt dense : de l'herbe, des arbres (2 cases) et des buissons partout."""
    gr = Grille(w, h, ".")
    gr.rect(0, 0, w - 1, h - 1, ".")
    rnd = random.Random(graine)
    for y in range(0, h - 1, 2):
        for x in range(w):
            if rnd.random() < 0.8:
                gr[x, y] = "a"; gr[x, y + 1] = "A"
    return gr, rnd


def clairiere(gr, cx, cy, rx, ry, sol="."):
    for y in range(gr.h):
        for x in range(gr.w):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                gr[x, y] = sol
    nettoyer_arbres(gr)


def chemin(gr, pts, sol=",", large=1):
    def poser(x, y):
        if 0 <= x < gr.w and 0 <= y < gr.h:
            gr[x, y] = sol
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for d in range(large):
                poser(x, y0 + d)
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for d in range(large):
                poser(x1 + d, y)
    nettoyer_arbres(gr)


def nettoyer_arbres(gr):
    """Un arbre est toujours « haut » (a) au-dessus de « bas » (A) : on enlève les moitiés."""
    for y in range(gr.h):
        for x in range(gr.w):
            if gr[x, y] == "a" and (y + 1 >= gr.h or gr[x, y + 1] != "A"):
                gr[x, y] = "b"
            if gr[x, y] == "A" and (y == 0 or gr[x, y - 1] != "a"):
                gr[x, y] = "b"


def bord_foret(gr):
    for x in range(gr.w):
        for y in (0, gr.h - 1):
            if gr[x, y] in ".,f":
                gr[x, y] = "b"
    for y in range(gr.h):
        for x in (0, gr.w - 1):
            if gr[x, y] in ".,f":
                gr[x, y] = "b"


def mur_de_brume(x0, y0, x1, y1):
    return [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]


def degager(gr, x, y):
    """Garantit qu'on peut se tenir à côté de (x, y) : ouvre la case du dessous."""
    if not any(0 <= x + dx < gr.w and 0 <= y + dy < gr.h and gr[x + dx, y + dy] in ".,f+mkMR"
               for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
        if y + 1 < gr.h:
            gr[x, y + 1] = "."
            if y + 2 < gr.h and gr[x, y + 2] == "A":
                gr[x, y + 2] = "b"
    nettoyer_arbres(gr)


def brasero(gr, nom, x, y, evenement, brume=(), autres=""):
    """Brasero que Léo allume ; il dissipe un mur de brume noire (persistant)."""
    gr[x, y] = "<"
    degager(gr, x, y)
    for (bx, by) in brume:
        gr[bx, by] = "?"
    lignes = ["brasero %s %d %d %s" % (nom, x, y, evenement), "si brasero_%s tuile %d %d >" % (nom, x, y)]
    lignes += ["si brasero_%s tuile %d %d ." % (nom, bx, by) for (bx, by) in brume]
    EVENEMENTS.append("== %s\ntuile %d %d >\n%s\n%s" % (
        evenement, x, y, "".join("tuile %d %d .\n" % b for b in brume), autres or "dialogue cl_brume_dissipee\n"))
    return "\n".join(lignes)


def ronces(nom, cases):
    """Ronces que Léo brûle (une flamme, comme un brasero)."""
    x, y = cases[0]
    EVENEMENTS.append("== cl_ronces_%s\n%sdialogue cl_ronces_brulees\n" % (
        nom, "".join("tuile %d %d .\n" % c for c in cases)))
    lignes = ["brasero ronces_%s %d %d cl_ronces_%s cl_ronces_deja" % (nom, x, y, nom)]
    lignes += ["si brasero_ronces_%s tuile %d %d ." % (nom, cx, cy) for (cx, cy) in cases]
    return "\n".join(lignes)


def champignon(n, x, y, gr=None):
    if gr is not None:
        gr[x, y] = ";"
        degager(gr, x, y)
    EVENEMENTS.append("== cl_champi_%d\narreter_si champi_%d\ntuile %d %d .\ndrapeau champi_%d\nobjet Champignon doré\ndialogue cl_champi_pris\n" % (n, n, x, y, n))
    return "examiner %d %d cl_champi_%d\nsi champi_%d tuile %d %d ." % (x, y, n, n, x, y)


def verif(gr, depart, cibles, nom, ouvrir=()):
    v = Grille(gr.w, gr.h)
    v.g = [l[:] for l in gr.g]
    for (x, y, c) in ouvrir:
        v[x, y] = c
    acc = atteignables(v, depart)
    for c in cibles:
        ok = c in acc or any((c[0] + dx, c[1] + dy) in acc for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        assert ok, (nom, c)


# ---------------------------------------------------------------------------
def lisiere():
    gr, rnd = foret(30, 24, 1)
    clairiere(gr, 7, 15, 5.5, 4.5)                  # clairière d'arrivée
    clairiere(gr, 20, 11, 6, 4)
    chemin(gr, [(10, 15), (16, 15), (16, 11), (29, 11)], large=2)
    for (x, y) in ((6, 14), (7, 14), (6, 15), (7, 15)):
        gr[x, y] = "R"
    for (x, y) in ((4, 12), (10, 18), (19, 8), (23, 13)):
        gr[x, y] = ";"
    gr[3, 17] = "["; gr[22, 8] = "|"
    b = brasero(gr, "lisiere", 13, 13, "cl_brasero_lisiere", mur_de_brume(24, 10, 25, 13))
    entete = """
# Monde 2 — Forêt de Cendrelune : 1. La Lisière (arrivée)
# PROPOSITION de Claude (idée validée le 7/12, détails à valider).
# piece: Cercle d'arrivée ; 7 ; 18
# piece: Premier brasero ; 13 ; 16
lieu: Cendrelune — La Lisière
theme cendrelune
exterieur
ambiance lucioles
au_chargement cl_arrivee
entree arrivee 7 17 haut
entree village 28 11 gauche
sortie 29 11 cendrelune_lueurval lisiere
sortie 29 12 cendrelune_lueurval lisiere
# APERÇU depuis la Zone de test uniquement
si demo_intro tuile 3 15 R
si demo_intro sortie 3 15 demo cendrelune
%s
%s
panneau 3 17 cl_souche
panneau 22 8 cl_lanterne_lisiere
rencontre 19 13 follets
""" % (b, champignon(1, 4, 12, gr))
    ecrire("cendrelune_lisiere", entete, gr, (7, 17), [(13, 13, "brasero"), (4, 12, "champignon")])
    verif(gr, (7, 17), [(29, 11)], "lisière", [(24, y, ".") for y in range(10, 14)] + [(25, y, ".") for y in range(10, 14)])


def lueurval():
    gr, rnd = foret(32, 28, 2)
    clairiere(gr, 16, 14, 13.5, 11)
    chemin(gr, [(0, 14), (31, 14)], large=2)
    chemin(gr, [(15, 0), (15, 27)], large=2)
    maison(gr, 4, 6, 6, porte=7)                    # maison du doyen
    maison(gr, 21, 6, 6, porte=23)                  # forge
    maison(gr, 4, 19, 5, porte=6)                   # herboristerie
    maison(gr, 22, 19, 5, porte=24)                 # maison de Tim
    for (x, y) in ((7, 9), (23, 9), (6, 22), (24, 22)):
        gr[x, y] = "."                              # devant les portes
    for (x, y) in ((11, 10), (20, 10), (11, 18), (20, 18), (6, 12), (26, 12), (9, 24), (23, 24)):
        gr[x, y] = "|"
    gr[18, 16] = "S"
    gr[12, 12] = "s"                                # statue du premier Veilleur
    for (x, y) in ((3, 16), (28, 9), (27, 22)):
        gr[x, y] = ";"
    b = brasero(gr, "grand_feu", 17, 12, "cl_grand_feu", (), "dialogue cl_grand_feu_allume\n")
    pnjs = [("ambroise", 9, 10, "bas", "cl_ambroise_ev"), ("brune", 25, 10, "gauche", "cl_brune_ev"),
            ("iris", 8, 17, "droite", "cl_iris_ev"), ("tim", 24, 17, "gauche", "cl_tim_ev"),
            ("gaspard", 13, 16, "droite", "cl_gaspard_ev"), ("veilleur_a", 19, 20, "haut", "cl_veilleur_a_ev"),
            ("veilleur_b", 3, 14, "droite", "cl_veilleur_b")]
    lignes = []
    for (i, x, y, d, sc) in pnjs:
        lignes.append("pnj %s P_HABITANT %d %d %s %s %s" % (i, x, y, d, "evenement" if sc.endswith("_ev") else "parler", sc))
    entete = """
# Monde 2 — Forêt de Cendrelune : 2. Lueurval (village)
# PROPOSITION de Claude.
# piece: Lueurval ; 16 ; 22
# piece: Grand Feu ; 17 ; 11
# piece: Forge ; 24 ; 5
# piece: Herboristerie ; 6 ; 18
lieu: Cendrelune — Lueurval
theme cendrelune
exterieur
ambiance lucioles
entree lisiere 1 14 droite
entree sous_bois 15 1 bas
entree marais 30 14 gauche
entree fete 15 15 bas
sortie 0 14 cendrelune_lisiere village
sortie 0 15 cendrelune_lisiere village
sortie 15 0 cendrelune_sous_bois village
sortie 16 0 cendrelune_sous_bois village
sortie 31 14 cendrelune_marais village
sortie 31 15 cendrelune_marais village
si ancre_2 si_pas cendrelune_fete_vue au_chargement cl_fete
%s
%s
%s
panneau 7 8 cl_porte_doyen
panneau 23 8 cl_porte_forge
panneau 6 21 cl_porte_herbes
panneau 24 21 cl_porte_tim
panneau 12 12 cl_statue_veilleur
panneau 11 10 cl_lanterne_village
""" % (b, "\n".join(lignes), "\n".join(champignon(n, x, y, gr) for (n, x, y) in ((2, 3, 16), (3, 28, 9))))
    ecrire("cendrelune_lueurval", entete, gr, (1, 14), [(15, 0, "nord"), (31, 14, "est"), (17, 12, "grand feu"), (18, 16, "cristal")])


def sous_bois():
    gr, rnd = foret(32, 32, 3)
    chemin(gr, [(15, 31), (15, 24), (5, 24), (5, 16), (12, 16), (12, 8), (24, 8), (24, 18), (27, 18)], large=2)
    chemin(gr, [(12, 12), (19, 12), (19, 4)], large=2)
    clairiere(gr, 26, 23, 4, 3)
    clairiere(gr, 6, 6, 3.5, 3)
    chemin(gr, [(5, 16), (5, 9)], large=2)
    chemin(gr, [(24, 18), (24, 22)], large=2)
    gr[27, 23] = "c"                                # coffre de la clairière
    gr[6, 5] = "c"
    r1 = ronces("sb1", [(5, 12), (6, 12)])
    for (x, y) in ((5, 12), (6, 12)):
        gr[x, y] = "]"
    r2 = ronces("sb2", [(24, 20), (25, 20)])
    for (x, y) in ((24, 20), (25, 20)):
        gr[x, y] = "]"
    b1 = brasero(gr, "sb_a", 7, 24, "cl_brasero_sb_a", mur_de_brume(12, 17, 13, 17))
    b2 = brasero(gr, "sb_b", 14, 8, "cl_brasero_sb_b", mur_de_brume(19, 5, 20, 6))
    gr[19, 3] = "Y"                                 # vers l'Arbre-Cendre ? non : vers le haut du bois
    gr[19, 3] = ","
    gr[18, 2] = "}"                                 # la lanterne de Tim (objet à ramasser)
    gr[18, 2] = ","
    for (x, y) in ((9, 25), (22, 9), (26, 21)):
        gr[x, y] = ";"
    gr[20, 3] = "s"                                 # stèle
    entete = """
# Monde 2 — Forêt de Cendrelune : 3. Le Sous-bois
# PROPOSITION de Claude. Ronces (Léo), braseros, brume noire, coffres.
# piece: Sous-bois ; 15 ; 27
# piece: Clairière des coffres ; 26 ; 27
# piece: Vieille clairière ; 6 ; 10
lieu: Cendrelune — Le Sous-bois
theme cendrelune
exterieur
ambiance lucioles
entree village 15 30 haut
sortie 15 31 cendrelune_lueurval sous_bois
sortie 16 31 cendrelune_lueurval sous_bois
%s
%s
%s
%s
coffre sb_clairiere 27 23 cl_coffre_sb Plume de vent
coffre sb_vieille 6 5 cl_coffre_vieille Graine de nuage
examiner 19 2 cl_lanterne_tim_ev
examiner 20 3 cl_stele_sb_ev
%s
rencontre 10 24 loups
rencontre 22 8 foret
rencontre 6 18 sous_bois
""" % (r1, r2, b1, b2, champignon(4, 9, 25, gr))
    ecrire("cendrelune_sous_bois", entete, gr, (15, 30), [(7, 24, "brasero a")])
    verif(gr, (15, 30), [(27, 23), (6, 5), (19, 2), (14, 8)], "sous-bois",
          [(x, y, ".") for (x, y) in ((5, 12), (6, 12), (24, 20), (25, 20), (12, 17), (13, 17), (19, 5), (20, 5), (19, 6), (20, 6))])


def marais():
    gr = Grille(32, 24, "~")
    gr.rect(0, 0, 31, 23, "~")
    def ile(cx, cy, rx, ry):
        for y in range(24):
            for x in range(32):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                    gr[x, y] = "."
    ile(3, 12, 3.5, 4)                              # rive ouest (arrivée)
    ile(12, 6, 4, 3)
    ile(14, 17, 4.5, 3)
    ile(24, 10, 4.5, 4)
    ile(28, 20, 3.5, 3)                             # rive de l'Arbre-Cendre
    nenuphars = [(6, 9), (7, 9), (7, 8), (8, 8), (9, 8)] + [(x, 14) for x in range(7, 12)] \
        + [(x, 7) for x in range(16, 22)] + [(x, 18) for x in range(19, 24)]
    for (x, y) in nenuphars:
        gr[x, y] = "+"                              # chemins de nénuphars
    gr[0, 12] = "."; gr[0, 13] = "."
    b1 = brasero(gr, "m_bleu", 12, 5, "cl_marais_1", (), "")
    b2 = brasero(gr, "m_vert", 15, 18, "cl_marais_2", (), "")
    b3 = brasero(gr, "m_or", 25, 8, "cl_marais_3", (), "")
    # l'ordre des lucioles : vert, or, bleu ; le passage vers l'arbre est fait de nénuphars
    passage = [(24, 18), (25, 18)]
    for c in passage:
        gr[c] = "~"
    EVENEMENTS[-3] = "== cl_marais_1\ntuile 12 5 >\ndrapeau_baisser brasero_m_bleu\ndialogue_selon brasero_m_or cl_marais_trois cl_marais_faux\narreter_si_pas brasero_m_or\ndrapeau brasero_m_bleu\n%s" % "".join("tuile %d %d +\n" % c for c in passage)
    EVENEMENTS[-2] = "== cl_marais_2\ntuile 15 18 >\ndialogue cl_marais_un\n"
    EVENEMENTS[-1] = "== cl_marais_3\ntuile 25 8 >\ndrapeau_baisser brasero_m_or\ndialogue_selon brasero_m_vert cl_marais_deux cl_marais_faux\narreter_si_pas brasero_m_vert\ndrapeau brasero_m_or\n"
    # si le joueur se trompe, le brasero s'éteint de nouveau (tuile < conservée par les lignes « si »)
    EVENEMENTS[-3] = EVENEMENTS[-3].replace("== cl_marais_1\ntuile 12 5 >\n", "== cl_marais_1\n") + "tuile 12 5 >\n"
    EVENEMENTS[-1] = EVENEMENTS[-1].replace("== cl_marais_3\ntuile 25 8 >\n", "== cl_marais_3\n") + "tuile 25 8 >\n"
    gr[31, 20] = "."; gr[31, 21] = "."
    gr[2, 9] = "s"                                  # stèle des lucioles
    for (x, y) in ((13, 7), (25, 12)):
        gr[x, y] = ";"
    entete = """
# Monde 2 — Forêt de Cendrelune : 4. Le Marais aux lucioles
# PROPOSITION de Claude. Énigme : allumer les trois braseros dans l'ordre des
# lucioles (vert, or, bleu, d'après la stèle). Le dernier fait remonter des
# nénuphars qui mènent à l'Arbre-Cendre.
# piece: Rive ouest ; 3 ; 17
# piece: Brasero bleu ; 12 ; 3
# piece: Brasero vert ; 15 ; 21
# piece: Brasero d'or ; 26 ; 5
# piece: Vers l'Arbre-Cendre ; 28 ; 23
lieu: Cendrelune — Marais aux lucioles
theme cendrelune
exterieur
ambiance lucioles
entree village 1 12 droite
entree arbre 30 20 gauche
sortie 0 12 cendrelune_lueurval marais
sortie 0 13 cendrelune_lueurval marais
sortie 31 20 cendrelune_arbre_racines marais
sortie 31 21 cendrelune_arbre_racines marais
%s
%s
%s
si brasero_m_bleu tuile 24 18 +
si brasero_m_bleu tuile 25 18 +
examiner 2 9 cl_stele_marais_ev
%s
rencontre 14 16 follets
rencontre 23 10 foret
""" % (b1, b2, b3, champignon(5, 13, 7, gr))
    ecrire("cendrelune_marais", entete, gr, (1, 12), [(12, 5, "brasero bleu"), (15, 18, "brasero vert"), (25, 8, "brasero or")])
    verif(gr, (1, 12), [(31, 20)], "marais", [(24, 18, "+"), (25, 18, "+")])


def arbre_racines():
    gr = Grille(28, 22, "m")
    gr.mur(9, 2, 9, 20); gr.mur(18, 2, 18, 20)
    gr[9, 16] = "?"; gr[9, 17] = "?"                # brume dans le passage ouest
    gr[18, 6] = "D"                                 # porte verrouillée (petite clé)
    gr[0, 18] = "m"; gr[0, 19] = "m"
    for x in (4, 13, 22):
        gr[x, 1] = "t"
    gr[14, 1] = "q"
    b = brasero(gr, "racines", 4, 10, "cl_brasero_racines", [(9, 16), (9, 17)])
    for (x, y) in ((12, 4), (13, 4)):
        gr[x, y] = "]"
    r = ronces("racines", [(12, 4), (13, 4)])
    gr[13, 3] = "c"
    gr[25, 3] = "Y"                                 # vers le cœur de l'arbre
    gr[2, 3] = "c"
    gr[3, 14] = "S"
    for (x, y) in ((6, 6), (15, 12), (22, 14)):
        gr[x, y] = "["
    entete = """
# Monde 2 — Forêt de Cendrelune : Donjon 1 — Les Racines
# DONJON (fin de zone). PROPOSITION de Claude.
# piece: Racines ouest ; 4 ; 14
# piece: Salle des ronces ; 13 ; 9
# piece: Racines est ; 22 ; 10
lieu: Cendrelune — Arbre-Cendre : les Racines
theme cendrelune
ambiance ames
au_chargement cl_racines_arrivee
entree marais 1 18 droite
entree coeur 24 3 gauche
sortie 0 18 cendrelune_marais arbre
sortie 0 19 cendrelune_marais arbre
sortie 25 3 cendrelune_arbre_coeur racines
%s
%s
coffre racines_cle 13 3 cl_coffre_cle Petite clé
coffre racines_baie 2 3 cl_coffre_baie_r Champignon doré
examiner 14 1 cl_plaque_racines_ev
%s
rencontre 13 14 sous_bois
rencontre 22 11 meute
""" % (b, r, porte_a_cle("cl_porte_racines", 18, 6, "Petite clé", "bv_porte_verrouillee", "bv_porte_deverrouillee"))
    ecrire("cendrelune_arbre_racines", entete, gr, (1, 18), [(4, 10, "brasero"), (3, 14, "cristal")])
    verif(gr, (1, 18), [(13, 3), (25, 3)], "racines",
          [(9, 16, "m"), (9, 17, "m"), (12, 4, "m"), (13, 4, "m"), (18, 6, "O")])


def porte_a_cle(nom, x, y, objet, ferme, ouvre):
    EVENEMENTS.append("== %s\narreter_si %s\ndialogue %s\narreter_si_pas_objet %s\nretirer_objet %s\ntuile %d %d O\ndrapeau %s\ndialogue %s\n" % (
        nom, nom, ferme, objet, objet, x, y, nom, ouvre))
    return "examiner %d %d %s\nsi %s tuile %d %d O" % (x, y, nom, nom, x, y)


def arbre_coeur():
    gr = Grille(28, 22, "m")
    gr.rect(10, 8, 17, 15, "k")
    for x in (5, 22):
        gr[x, 1] = "t"
    gr[2, 18] = "Y"
    gr[13, 1] = "q"
    gr[5, 5] = "1"; gr[22, 5] = "2"; gr[5, 17] = "3"; gr[22, 17] = "4"
    for (x, y) in ((4, 5), (23, 5), (4, 17), (23, 17)):
        gr[x, y] = ">"                              # quatre braseros (déjà allumés) près des dalles
    gr.mur(1, 3, 26, 3)
    gr[13, 3] = "D"                                 # porte de l'énigme
    gr[25, 2] = "Y"
    gr[25, 18] = "S"
    entete = """
# Monde 2 — Forêt de Cendrelune : Donjon 2 — Le Cœur
# PROPOSITION de Claude. Mini-boss : le Gardien d'écorce (il garde la Clé de braise).
# Dalles : l'ordre du conte de Gaspard (« la flamme naît en bas, grandit à droite,
# monte, puis s'endort à gauche ») -> 3, 4, 2, 1.
# piece: Cœur de l'arbre ; 13 ; 18
# piece: Passage du haut ; 20 ; 1
lieu: Cendrelune — Arbre-Cendre : le Cœur
theme cendrelune
ambiance ames
au_chargement cl_coeur_arrivee
entree racines 3 18 droite
entree cime 24 2 gauche
sortie 2 18 cendrelune_arbre_racines coeur
enigme 3421 porte 13 3 ok cl_dalles_ok erreur cl_dalles_erreur
si enigme_cendrelune_arbre_coeur tuile 13 3 O
sortie 25 2 cendrelune_arbre_cime coeur
examiner 13 1 cl_plaque_coeur
si_pas gardien_ecorce_vaincu rencontre 13 11 gardien_ecorce cl_gardien_ecorce_ev
"""
    EVENEMENTS.append("== cl_gardien_ecorce_ev\ndialogue cl_gardien_ecorce_vaincu\nobjet Clé de braise\ndrapeau gardien_ecorce_vaincu\n")
    EVENEMENTS.append("== cl_plaque_coeur\ndialogue cl_plaque_coeur_texte\n")
    ecrire("cendrelune_arbre_coeur", entete, gr, (3, 18), [(5, 5, "dalle 1"), (22, 17, "dalle 4")])
    verif(gr, (3, 18), [(25, 2)], "cœur", [(13, 3, "O")])


def arbre_cime():
    gr = Grille(24, 18, "m")
    gr.mur(1, 8, 22, 8)
    gr[11, 8] = "D"
    gr[11, 3] = "^"
    for (x, y) in ((5, 4), (17, 4), (5, 12), (17, 12)):
        gr[x, y] = ">"
    gr[2, 16] = "Y"
    gr[19, 14] = "S"
    gr.rect(10, 9, 12, 16, "k")
    entete = """
# Monde 2 — Forêt de Cendrelune : Donjon 3 — La Cime (fin)
# PROPOSITION de Claude. Porte : Clé de braise. Boss : la Dévoreuse de lumière.
# piece: Antichambre ; 11 ; 13
# piece: Cime (ancre d'ombre) ; 11 ; 6
lieu: Cendrelune — Arbre-Cendre : la Cime
theme cendrelune
ambiance ames
au_chargement cl_cime_arrivee
entree coeur 3 16 droite
sortie 2 16 cendrelune_arbre_coeur cime
%s
si_pas ancre_2 rencontre 11 5 devoreuse cl_devoreuse_vaincue
si ancre_2 tuile 11 3 -
panneau 11 3 cl_ancre
""" % porte_a_cle("cl_porte_cime", 11, 8, "Clé de braise", "cl_porte_braise", "cl_porte_braise_ouverte")
    EVENEMENTS.append("""== cl_devoreuse_vaincue
dialogue cl_devoreuse_battue
secousse 20
flash
tuile 11 3 -
drapeau ancre_2
dialogue cl_ancre_detruite
flash
aller cendrelune_lueurval fete
""")
    ecrire("cendrelune_arbre_cime", entete, gr, (3, 16), [(19, 14, "cristal")])
    verif(gr, (3, 16), [(11, 4)], "cime", [(11, 8, "O")])


def evenements_histoire():
    E = EVENEMENTS
    for (ev, salut, e, bonne, reps) in (
            ("cl_gaspard_ev", "cl_gaspard", "f1", 2, "Un trou|Une bougie|Un secret|Une ombre"),
            ("cl_veilleur_a_ev", "cl_veilleur_a", "f2", 3, "4|6|8|12"),
            ("cl_stele_marais_ev", "cl_stele_marais", "f3", 0, ""),
            ("cl_plaque_racines_ev", "cl_plaque_racines", "f4", 2, "10 minutes|15 minutes|20 minutes|30 minutes"),
            ("cl_stele_sb_ev", "cl_stele_sb", "f5", 1, "Ton ombre|Un loup|La lune|Une luciole")):
        if not reps:
            E.append("== %s\ndialogue %s\n" % (ev, salut))
            continue
        E.append("""== %s
dialogue %s
arreter_si choix_%s
dialogue cl_%s_question
choix %s %d %s
dialogue_selon choix_%s cl_%s_bravo bv_enigme_rate
""" % (ev, salut, e, e, e, bonne, reps, e, e))
    E.append("""== cl_arrivee
si_pas vu_cendrelune
attendre 20
dialogue cl_arrivee
drapeau vu_cendrelune

== cl_racines_arrivee
si_pas vu_racines
dialogue cl_racines_arrivee
drapeau vu_racines

== cl_coeur_arrivee
si_pas vu_coeur
dialogue cl_coeur_arrivee
drapeau vu_coeur

== cl_cime_arrivee
si_pas vu_cime
dialogue cl_cime_arrivee
drapeau vu_cime

== cl_fete
si ancre_2
si_pas cendrelune_fete_vue
dialogue cl_fete
drapeau cendrelune_fete_vue
dialogue cl_fin_partie

== cl_ambroise_ev
dialogue_selon ancre_2 cl_ambroise_apres cl_ambroise
arreter_si insigne_veilleurs
dialogue cl_ambroise_enigmes
arreter_si_moins choix_f 4
dialogue cl_ambroise_insigne
objet Insigne des Veilleurs
drapeau insigne_veilleurs

== cl_brune_ev
dialogue_selon brasero_grand_feu cl_brune_feu cl_brune
arreter_si_pas brasero_grand_feu
arreter_si cadeau_brune
dialogue cl_brune_cadeau
objet Champignon doré
objet Champignon doré
drapeau cadeau_brune

== cl_iris_ev
dialogue_selon quete_iris cl_iris_merci cl_iris
arreter_si quete_iris
arreter_si_moins champi_ 5
dialogue cl_iris_rendu
objet Graine de nuage
objet Graine de nuage
objet Plume de vent
drapeau quete_iris

== cl_tim_ev
dialogue_selon quete_tim cl_tim_merci cl_tim
arreter_si quete_tim
arreter_si_pas_objet Lanterne de Tim
retirer_objet Lanterne de Tim
dialogue cl_tim_rendu
objet Plume de vent
drapeau quete_tim

== cl_lanterne_tim_ev
arreter_si lanterne_tim_prise
dialogue cl_lanterne_tim_trouvee
objet Lanterne de Tim
drapeau lanterne_tim_prise
""")


if __name__ == "__main__":
    lisiere(); lueurval(); sous_bois(); marais(); arbre_racines(); arbre_coeur(); arbre_cime()
    evenements_histoire()
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cartes", "evenements.txt")
    s = open(p, encoding="utf-8").read()
    debut = "# === Monde 2 : Forêt de Cendrelune (généré par outils/construire_cendrelune.py) ==="
    fin = "# === fin du monde 2 (généré) ==="
    if debut in s:
        s = s[:s.index(debut)] + s[s.index(fin) + len(fin):].lstrip("\n")
    s = s.rstrip("\n") + "\n\n" + debut + "\n" + "\n".join(EVENEMENTS) + fin + "\n"
    open(p, "w", encoding="utf-8").write(s)
    print("événements du monde 2 :", len(EVENEMENTS))
