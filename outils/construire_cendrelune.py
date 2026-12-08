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
    chemin(gr, [(8, 18), (8, 23)], large=2)          # vers la Clairière de la lune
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
entree clairiere 8 21 haut
sortie 8 23 cendrelune_clairiere_lune lisiere
sortie 9 23 cendrelune_clairiere_lune lisiere
sortie 29 11 cendrelune_lueurval lisiere
sortie 29 12 cendrelune_lueurval lisiere
# v0.19 : après la 2e ancre, le cercle mène à la Cité des Reflets
si ancre_2 sortie 6 14 reflets_esplanade arrivee
si ancre_2 sortie 7 14 reflets_esplanade arrivee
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
    gr[7, 8] = "O"; gr[23, 8] = "O"; gr[6, 21] = "O"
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
entree doyen 7 9 bas
entree forge 23 9 bas
entree herbes 6 22 bas
sortie 7 8 cendrelune_maison_doyen village
sortie 23 8 cendrelune_forge village
sortie 6 21 cendrelune_herboristerie village
sortie 0 14 cendrelune_lisiere village
sortie 0 15 cendrelune_lisiere village
sortie 15 0 cendrelune_sous_bois village
sortie 16 0 cendrelune_sous_bois village
sortie 31 14 cendrelune_marais village
sortie 31 15 cendrelune_marais village
si brasero_grand_feu si_pas ancre_2 si_pas veillee_cendrelune au_chargement cl_veillee_ev
si ancre_2 si_pas cendrelune_fete_vue au_chargement cl_fete
%s
%s
%s
panneau 24 21 cl_porte_tim
examiner 12 12 cl_statue_village_ev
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
    chemin(gr, [(4, 6), (0, 6)], large=2)            # vers les Ruines des Veilleurs
    chemin(gr, [(20, 4), (23, 4), (23, 0)], large=2)  # vers la Grotte aux lucioles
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
entree ruines 1 6 droite
entree grotte 23 1 bas
sortie 15 31 cendrelune_lueurval sous_bois
sortie 16 31 cendrelune_lueurval sous_bois
sortie 0 6 cendrelune_ruines sous_bois
sortie 0 7 cendrelune_ruines sous_bois
sortie 23 0 cendrelune_grotte_lucioles sous_bois
sortie 24 0 cendrelune_grotte_lucioles sous_bois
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
    for y in range(20, 24):
        gr[14, y] = "+"                             # nénuphars vers le Lac d'argent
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
entree lac 14 21 haut
sortie 14 23 cendrelune_lac marais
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
entree branches 24 2 gauche
sortie 2 18 cendrelune_arbre_racines coeur
enigme 3421 porte 13 3 ok cl_dalles_ok erreur cl_dalles_erreur
si enigme_cendrelune_arbre_coeur tuile 13 3 O
sortie 25 2 cendrelune_arbre_branches coeur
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
# Monde 2 — Forêt de Cendrelune : Donjon 4 — La Cime (fin)
# PROPOSITION de Claude. Porte : Clé de braise. Boss : la Dévoreuse de lumière.
# piece: Antichambre ; 11 ; 13
# piece: Cime (ancre d'ombre) ; 11 ; 6
lieu: Cendrelune — Arbre-Cendre : la Cime
theme cendrelune
ambiance ames
au_chargement cl_cime_arrivee
entree branches 3 16 droite
sortie 2 16 cendrelune_arbre_branches cime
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
cinematique cendrelune_aube
dialogue cl_aube
fin_cinematique
dialogue cl_leo_flamme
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
cinematique cendrelune_nuit
dialogue cl_arrivee_cine
fin_cinematique
dialogue cl_arrivee
drapeau vu_cendrelune

== cl_veillee_ev
si_pas veillee_cendrelune
drapeau veillee_cendrelune
dialogue cl_veillee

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


# ---------------------------------------------------------------------------
# v0.18 : « chaque monde doit faire au moins 12 à 15 zones/maps » (DidiKaria, 7/12)
# ---------------------------------------------------------------------------
def interieur(nom, titre, lieu, w, h, entree_village, retour, objets, contenu, pieces):
    gr = Grille(w, h, "m")
    gr[w // 2, h - 1] = "O"
    for x in (2, w - 3):
        gr[x, 1] = "j"
    gr[w // 2, 1] = "t"
    for (x, y, c) in objets:
        gr[x, y] = c
    entete = """
# Monde 2 — Forêt de Cendrelune : %s
# PROPOSITION de Claude.
%s
lieu: %s
theme cendrelune
entree village %d %d haut
sortie %d %d cendrelune_lueurval %s
%s
""" % (titre, "\n".join("# piece: %s ; %d ; %d" % p for p in pieces), lieu, w // 2, h - 2, w // 2, h - 1,
       retour, contenu)
    ecrire(nom, entete, gr, (w // 2, h - 2), [(w // 2, h - 1, "porte")])


def maisons_village():
    interieur("cendrelune_maison_doyen", "Intérieur — la maison d'Ambroise", "Cendrelune — Maison d'Ambroise",
              14, 10, None, "doyen",
              [(1, 2, "e"), (2, 2, "e"), (3, 2, "e"), (10, 4, "d"), (11, 4, "d"), (2, 6, "L"), (2, 7, "l"),
               (11, 7, "c"), (6, 4, "T"), (12, 2, "v")],
              "panneau 2 2 cl_livres_doyen\npanneau 10 4 cl_bureau_doyen\npanneau 6 4 cl_table_doyen\n"
              "coffre doyen 11 7 cl_coffre_doyen Graine de nuage",
              [("Maison d'Ambroise", 7, 8)])
    interieur("cendrelune_forge", "Intérieur — la forge de Brune", "Cendrelune — Forge",
              14, 10, None, "forge",
              [(2, 3, ">"), (3, 3, "X"), (6, 4, "X"), (7, 4, "X"), (11, 3, "o"), (12, 3, "o"), (11, 7, "c"),
               (1, 6, "e"), (1, 7, "e")],
              "panneau 2 3 cl_foyer_forge\npanneau 6 4 cl_enclume\npanneau 1 6 cl_outils_forge\n"
              "coffre forge 11 7 cl_coffre_forge Champignon doré",
              [("Forge", 7, 8)])
    interieur("cendrelune_herboristerie", "Intérieur — l'herboristerie d'Iris", "Cendrelune — Herboristerie",
              14, 10, None, "herbes",
              [(1, 2, "e"), (2, 2, "e"), (11, 2, "e"), (12, 2, "e"), (2, 5, "v"), (3, 5, "v"), (11, 6, "v"),
               (6, 4, "T"), (7, 4, "T"), (12, 7, "c"), (1, 7, ";")],
              "panneau 1 2 cl_bocaux\npanneau 6 4 cl_table_iris\npanneau 2 5 cl_plantes_iris\n"
              "coffre herbes 12 7 cl_coffre_herbes Baie de brume\n" + champignon(6, 1, 7),
              [("Herboristerie", 7, 8)])


def clairiere_lune():
    gr, rnd = foret(30, 22, 11)
    clairiere(gr, 15, 11, 10, 7)
    chemin(gr, [(8, 0), (8, 5), (15, 5)], large=2)
    for (x, y) in ((14, 10), (15, 10), (14, 11), (15, 11)):
        gr[x, y] = "R"                              # l'autel de la lune
    for (x, y) in ((10, 8), (20, 8), (10, 14), (20, 14)):
        gr[x, y] = "s"                              # quatre pierres levées
    gr[24, 11] = "c"
    for (x, y) in ((7, 11), (22, 15), (18, 6)):
        gr[x, y] = ";"
    gr[11, 16] = "|"
    entete = """
# Monde 2 — Forêt de Cendrelune : 8. La Clairière de la lune
# PROPOSITION de Claude. L'ermite Sélène, l'autel de la lune (devinette f6).
# piece: Clairière de la lune ; 15 ; 16
# piece: Autel ; 15 ; 9
lieu: Cendrelune — Clairière de la lune
theme cendrelune
exterieur
ambiance lucioles
entree lisiere 8 1 bas
sortie 8 0 cendrelune_lisiere clairiere
sortie 9 0 cendrelune_lisiere clairiere
pnj selene P_HABITANT 17 12 gauche evenement cl_selene_ev
examiner 10 8 cl_pierre_levee
examiner 20 8 cl_pierre_levee
examiner 10 14 cl_pierre_levee
examiner 20 14 cl_pierre_levee
coffre lune 24 11 cl_coffre_lune Plume de vent
panneau 11 16 cl_lanterne_lune
rencontre 13 15 loups
rencontre 22 9 follets
"""
    ecrire("cendrelune_clairiere_lune", entete, gr, (8, 1), [(24, 11, "coffre"), (17, 12, "ermite")])


def ruines():
    gr, rnd = foret(30, 24, 12)
    clairiere(gr, 14, 12, 11, 8)
    chemin(gr, [(29, 6), (20, 6), (20, 12)], large=2)
    # la vieille tour de guet : murs de pierre en ruine
    gr.mur(8, 5, 18, 5); gr.mur(8, 5, 8, 15); gr.mur(18, 5, 18, 15); gr.mur(8, 15, 18, 15)
    gr[13, 15] = "D"                                # grille scellée (deux braseros)
    for (x, y) in ((8, 9), (18, 11), (11, 5)):
        gr[x, y] = "."                              # brèches dans les murs ? non : décor
        gr[x, y] = "#"
    gr[13, 8] = "c"                                 # la lanterne ancestrale
    gr[10, 12] = "["; gr[16, 7] = "s"
    b1 = brasero(gr, "ruines_g", 6, 17, "cl_ruines_g", (), "dialogue_selon brasero_ruines_d cl_ruines_deux cl_ruines_un\narreter_si_pas brasero_ruines_d\ntuile 13 15 O\n")
    b2 = brasero(gr, "ruines_d", 21, 17, "cl_ruines_d", (), "dialogue_selon brasero_ruines_g cl_ruines_deux cl_ruines_un\narreter_si_pas brasero_ruines_g\ntuile 13 15 O\n")
    for (x, y) in ((4, 12), (24, 13)):
        gr[x, y] = "]"
    r = ronces("ruines", [(4, 12)])
    gr[3, 13] = "c"
    entete = """
# Monde 2 — Forêt de Cendrelune : 9. Les Ruines des Veilleurs
# PROPOSITION de Claude. Deux braseros ouvrent la vieille tour ; la Lanterne
# ancestrale (quête d'Ambroise) y attend.
# piece: Ruines des Veilleurs ; 14 ; 20
# piece: Vieille tour ; 13 ; 10
lieu: Cendrelune — Ruines des Veilleurs
theme cendrelune
exterieur
ambiance lucioles
entree sous_bois 28 6 gauche
sortie 29 6 cendrelune_sous_bois ruines
sortie 29 7 cendrelune_sous_bois ruines
%s
%s
%s
si brasero_ruines_g si brasero_ruines_d tuile 13 15 O
coffre ruines_lanterne 13 8 cl_coffre_lanterne_ancestrale Lanterne ancestrale
coffre ruines_ronces 3 13 cl_coffre_ruines Graine de nuage
panneau 16 7 cl_statue_ruines
panneau 10 12 cl_souche_ruines
rencontre 14 19 meute
rencontre 22 10 sous_bois
""" % (b1, b2, r)
    ecrire("cendrelune_ruines", entete, gr, (28, 6), [(6, 17, "brasero g"), (21, 17, "brasero d")])
    verif(gr, (28, 6), [(13, 8), (3, 13)], "ruines", [(13, 15, "O"), (4, 12, ".")])


def grotte_lucioles():
    gr = Grille(28, 22, ",")
    for (x0, y0, x1, y1) in ((1, 2, 5, 6), (20, 2, 26, 5), (1, 14, 4, 20), (23, 14, 26, 20), (11, 10, 16, 12)):
        gr.rect(x0, y0, x1, y1, "#")
    gr[13, 21] = "Y"; gr[14, 21] = "Y"
    gr.mur(1, 7, 10, 7); gr.mur(17, 7, 26, 7)
    gr[6, 7] = "D"
    gr[5, 16] = "1"; gr[13, 17] = "2"; gr[21, 16] = "3"
    gr[3, 9] = "q"
    for (x, y) in ((8, 15), (18, 18), (12, 4), (16, 3), (9, 18)):
        gr[x, y] = ";"
    gr[3, 3] = "."
    gr[8, 3] = "c"; gr[22, 9] = "c"
    gr[24, 10] = "s"
    entete = """
# Monde 2 — Forêt de Cendrelune : 10. La Grotte aux lucioles
# PROPOSITION de Claude. Dalles : l'ordre des couleurs des champignons (vert,
# bleu, or) indiqué par la plaque -> 2, 3, 1. Devinette f7 (statue).
# piece: Grotte aux lucioles ; 14 ; 15
# piece: Salle haute ; 8 ; 4
lieu: Cendrelune — Grotte aux lucioles
ambiance lucioles
entree sous_bois 13 20 haut
sortie 13 21 cendrelune_sous_bois grotte
sortie 14 21 cendrelune_sous_bois grotte
enigme 231 porte 6 7 ok cl_grotte_ok erreur cl_grotte_erreur
si enigme_cendrelune_grotte_luciol tuile 6 7 O
panneau 3 9 cl_plaque_grotte_l
panneau 5 16 cl_dalle_or
panneau 13 17 cl_dalle_vert
panneau 21 16 cl_dalle_bleu
coffre grotte_l1 8 3 cl_coffre_grotte_l Champignon doré
coffre grotte_l2 22 9 cl_coffre_grotte_l2 Plume de vent
examiner 24 10 cl_statue_grotte_ev
rencontre 14 14 follets
rencontre 20 11 foret
"""
    ecrire("cendrelune_grotte_lucioles", entete, gr, (13, 20), [(5, 16, "dalle 1"), (21, 16, "dalle 3"), (22, 9, "coffre")])
    verif(gr, (13, 20), [(8, 3)], "grotte aux lucioles", [(6, 7, "O")])


def lac():
    gr = Grille(30, 24, "~")
    gr.rect(0, 0, 29, 23, "~")
    for y in range(24):
        for x in range(30):
            if ((x - 15) / 13) ** 2 + ((y - 4) / 5) ** 2 <= 1:
                gr[x, y] = "."                      # rive nord (arrivée)
            if ((x - 6) / 5) ** 2 + ((y - 18) / 4) ** 2 <= 1:
                gr[x, y] = "."                      # rive ouest
            if ((x - 23) / 5.5) ** 2 + ((y - 17) / 4.5) ** 2 <= 1:
                gr[x, y] = "."                      # îlot de l'est
    gr.rect(14, 0, 15, 1, "+")
    for (x, y) in ((8, 9), (8, 10), (8, 11), (8, 12), (8, 13), (8, 14), (17, 9), (18, 10), (18, 11), (18, 12),
                   (19, 12), (19, 13)):
        gr[x, y] = "+"
    gr[17, 10] = "+"
    for (x, y) in ((4, 4), (26, 4), (3, 18), (25, 20)):
        gr[x, y] = "a"; gr[x, y + 1] = "A"
    gr[8, 18] = "|"; gr[24, 15] = "c"; gr[3, 21] = "c"
    gr[12, 3] = "s"
    entete = """
# Monde 2 — Forêt de Cendrelune : 11. Le Lac d'argent
# PROPOSITION de Claude. Le pêcheur Odon (quête de l'écaille d'argent), devinette f8.
# piece: Rive nord ; 15 ; 7
# piece: Rive ouest ; 6 ; 22
# piece: Îlot de l'est ; 23 ; 21
lieu: Cendrelune — Lac d'argent
theme cendrelune
exterieur
ambiance lucioles
entree marais 14 1 bas
sortie 14 0 cendrelune_marais lac
sortie 15 0 cendrelune_marais lac
pnj odon P_HABITANT 9 5 bas evenement cl_odon_ev
coffre lac_ilot 24 15 cl_coffre_lac Champignon doré
coffre lac_ouest 3 21 cl_coffre_lac_ouest Graine de nuage
panneau 8 18 cl_lanterne_lac
examiner 12 3 cl_stele_lac_ev
examiner 22 19 cl_ecaille_ev
rencontre 20 4 foret
rencontre 6 18 loups
"""
    ecrire("cendrelune_lac", entete, gr, (14, 1), [(24, 15, "coffre île"), (3, 21, "coffre ouest"), (22, 19, "écaille")])


def arbre_branches():
    gr = Grille(30, 20, "~")
    gr.rect(0, 0, 29, 19, "~")
    # de grosses branches (planchers) au-dessus du vide, à l'intérieur de l'arbre
    for (x0, y0, x1, y1) in ((1, 15, 8, 17), (8, 11, 10, 17), (10, 11, 20, 12), (18, 5, 20, 12),
                             (20, 5, 27, 6), (12, 2, 22, 3), (12, 3, 13, 8), (18, 3, 19, 5), (24, 6, 26, 14), (24, 14, 28, 16)):
        gr.rect(x0, y0, x1, y1, "m")
    gr[1, 16] = "Y"; gr[28, 15] = "Y"
    gr.rect(15, 11, 16, 12, "]")
    r = ronces("branches", [(15, 11), (15, 12), (16, 11), (16, 12)])
    gr[13, 8] = "c"
    gr[22, 2] = "c"
    gr[5, 15] = "S"
    entete = """
# Monde 2 — Forêt de Cendrelune : Donjon 3 — Les Branches
# PROPOSITION de Claude. Planchers de branches au-dessus du vide, ronces, combats.
# piece: Branches basses ; 5 ; 19
# piece: Branches hautes ; 17 ; 0
lieu: Cendrelune — Arbre-Cendre : les Branches
theme cendrelune
ambiance ames
entree coeur 2 16 droite
entree cime 27 15 gauche
sortie 1 16 cendrelune_arbre_coeur branches
sortie 28 15 cendrelune_arbre_cime branches
%s
coffre branches_1 13 8 cl_coffre_branches Champignon doré
coffre branches_2 22 2 cl_coffre_branches_2 Plume de vent
rencontre 9 13 meute
rencontre 25 9 sous_bois
""" % r
    ecrire("cendrelune_arbre_branches", entete, gr, (2, 16), [(5, 15, "cristal")])
    verif(gr, (2, 16), [(28, 15), (13, 8), (22, 2)], "branches", [(15, 11, "m"), (15, 12, "m"), (16, 11, "m"), (16, 12, "m")])


def evenements_v018():
    E = EVENEMENTS
    for (ev, salut, e, bonne, reps) in (
            ("cl_selene_ev", "cl_selene", "f6", 3, "La nuit|Le soleil|Le silence|Le vent"),
            ("cl_statue_grotte_ev", "cl_statue_grotte", "f7", 3, "2|3|4|5"),
            ("cl_stele_lac_ev", "cl_stele_lac", "f8", 1, "Un trou|Un poisson|La lune|Rien")):
        E.append("""== %s
dialogue %s
arreter_si choix_%s
dialogue cl_%s_question
choix %s %d %s
dialogue_selon choix_%s cl_%s_bravo bv_enigme_rate
""" % (ev, salut, e, e, e, bonne, reps, e, e))
    E.append("""== cl_pierre_levee
dialogue cl_pierre_levee_texte

== cl_odon_ev
dialogue_selon quete_odon cl_odon_merci cl_odon
arreter_si quete_odon
arreter_si_pas_objet Écaille d'argent
retirer_objet Écaille d'argent
dialogue cl_odon_rendu
objet Champignon doré
objet Graine de nuage
drapeau quete_odon

== cl_ecaille_ev
arreter_si ecaille_prise
dialogue cl_ecaille_trouvee
objet Écaille d'argent
drapeau ecaille_prise

== cl_statue_village_ev
dialogue_selon quete_lanterne_ancestrale cl_statue_allumee cl_statue_veilleur
arreter_si quete_lanterne_ancestrale
arreter_si_pas_objet Lanterne ancestrale
retirer_objet Lanterne ancestrale
dialogue cl_statue_lanterne
objet Plume de vent
objet Champignon doré
drapeau quete_lanterne_ancestrale
""")


if __name__ == "__main__":
    lisiere(); lueurval(); sous_bois(); marais(); arbre_racines(); arbre_coeur(); arbre_cime()
    maisons_village(); clairiere_lune(); ruines(); grotte_lucioles(); lac(); arbre_branches()
    evenements_histoire(); evenements_v018()
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cartes", "evenements.txt")
    s = open(p, encoding="utf-8").read()
    debut = "# === Monde 2 : Forêt de Cendrelune (généré par outils/construire_cendrelune.py) ==="
    fin = "# === fin du monde 2 (généré) ==="
    if debut in s:
        s = s[:s.index(debut)] + s[s.index(fin) + len(fin):].lstrip("\n")
    s = s.rstrip("\n") + "\n\n" + debut + "\n" + "\n".join(EVENEMENTS) + fin + "\n"
    open(p, "w", encoding="utf-8").write(s)
    print("événements du monde 2 :", len(EVENEMENTS))
