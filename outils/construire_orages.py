#!/usr/bin/env python3
"""Construit le MONDE 6 : le Plateau des Orages (cartes/orages_*.txt).

Le monde de Seth. Demande de DidiKaria du 8/12 : « On continue ». Plan, noms,
personnages, quêtes et textes : PROPOSITION. Rien n'y touche aux secrets de
l'histoire ; les pouvoirs de Seth restent scellés (il n'utilise que son talent
pour agacer les gens).

L'histoire (PROPOSITION) : Haut-Tonnerre, le village des guetteurs de foudre, sur
un haut plateau de grès rouge. Depuis que l'ancre d'ombre est plantée au sommet de
la Tour des Pluies, un orage sans pluie gronde jour et nuit : la foudre tombe
partout, et il ne pleut plus. Les anciens avaient bâti trois tours qui guidaient
la foudre vers la Tour des Pluies, pour la changer en pluie.

Caractères propres au Plateau des Orages (thème « orages ») :
  ~ nuages d'orage (le bord du plateau)   / et \\ déflecteurs de cuivre (on les tourne)
  ! pylône chargé (source d'un arc)   0 tour éteinte   9 tour allumée
  " sentinelle d'orage (Seth la provoque)
Nouveau mot-clé : « provoc ID X Y EVENEMENT [SCENE] » (Seth, mini-jeu « Esquive »).
"""
import os
import sys
from itertools import product

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from construire_prison import Grille, ecrire, BLOQUANT, atteignables  # noqa: E402
from construire_brumevent import maison  # noqa: E402
from construire_reflets import rayon, SLASH, ANTI, D  # noqa: E402

BLOQUANT.update(set("dgGAaFjJLlTnrzvuoiyQ_%@&$*^-ZIUWV{}();<>?|][/\\!09'\""))
EVENEMENTS = []
D4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def verif(gr, depart, cibles, nom, ouvrir=()):
    v = Grille(gr.w, gr.h)
    v.g = [l[:] for l in gr.g]
    for (x, y, c) in ouvrir:
        v[x, y] = c
    acc = atteignables(v, depart)
    for c in cibles:
        assert c in acc or any((c[0] + dx, c[1] + dy) in acc for dx, dy in D4), (nom, c)


# ---------------------------------------------------------------------------
# Circuits de foudre : un pylône, des déflecteurs, une tour
# ---------------------------------------------------------------------------
def circuit(gr, nom, depart, coins, cible, faux=(), acces=None):
    """Pose un circuit : depart = (x, y, direction) du pylône, coins = cases où l'arc
    tourne, cible = la tour. Les déflecteurs sont posés dans le MAUVAIS sens (sauf le
    dernier), les cases du trajet sont dégagées, et on vérifie qu'une solution existe
    et que chaque déflecteur peut être tourné."""
    px, py, d = depart
    gr[px, py] = "!"
    x, y = px, py
    points = list(coins) + [cible]
    bons = {}
    for i, (cx, cy) in enumerate(points):
        dx = (cx > x) - (cx < x)
        dy = (cy > y) - (cy < y)
        assert dx == 0 or dy == 0, (nom, "coin non aligné", (x, y), (cx, cy))
        while (x + dx, y + dy) != (cx, cy):
            x += dx; y += dy
            if gr[x, y] not in ",.~=:":
                gr[x, y] = ","
        x, y = cx, cy
        if i < len(coins):
            nx, ny = points[i + 1]
            d_out = "droite" if nx > cx else "gauche" if nx < cx else "bas" if ny > cy else "haut"
            d_in = {(1, 0): "droite", (-1, 0): "gauche", (0, 1): "bas", (0, -1): "haut"}[(dx, dy)]
            bons[(cx, cy)] = "/" if SLASH[d_in] == d_out else "\\"
            assert {"/": SLASH, "\\": ANTI}[bons[(cx, cy)]][d_in] == d_out
    for k, (pos, c) in enumerate(bons.items()):
        gr[pos] = c if k == len(bons) - 1 else ("\\" if c == "/" else "/")
    gr[cible] = "0"
    for (fx, fy, c) in faux:
        gr[fx, fy] = c
    # vérifications
    assert rayon(gr, px, py, d)[0] != cible, (nom, "déjà résolu")
    miroirs = [(x, y) for y in range(gr.h) for x in range(gr.w) if gr[x, y] in "/\\"]
    acc = atteignables(gr, acces) if acces else None
    if acc is not None:
        for (mx, my) in miroirs:
            assert any((mx + a, my + b) in acc for a, b in D4), (nom, "déflecteur inaccessible", mx, my)
    sol = 0
    for combo in product("/\\", repeat=len(miroirs)):
        v = Grille(gr.w, gr.h)
        v.g = [l[:] for l in gr.g]
        for (mx, my), c in zip(miroirs, combo):
            v[mx, my] = c
        sol += rayon(v, px, py, d)[0] == cible
    assert sol, (nom, "aucune solution")
    return "prisme %d %d %s\ncible %s %d %d or_tour_%s\nsi cible_%s tuile %d %d 9" % (
        px, py, d, nom, cible[0], cible[1], nom, nom, cible[0], cible[1])


def sentinelle(nom, x, y, corps="", sol=","):
    """Une sentinelle d'orage que Seth provoque ; vaincue, elle s'en va (persistant)."""
    EVENEMENTS.append("== or_provoc_%s\ntuile %d %d %s\n%s" % (nom, x, y, sol, (corps.strip("\n") + "\n") if corps
                                                               else "dialogue or_sentinelle_partie\n"))
    return "provoc %s %d %d or_provoc_%s\nsi provoc_%s tuile %d %d %s" % (nom, x, y, nom, nom, x, y, sol)


def devinette(ev, salut, e, bonne, reps):
    EVENEMENTS.append("""== %s
dialogue %s
arreter_si choix_%s
dialogue or_%s_question
choix %s %d %s
dialogue_selon choix_%s or_%s_bravo bv_enigme_rate
""" % (ev, salut, e, e, e, bonne, reps, e, e))


def porte_a_cle(nom, x, y, objet, ferme, ouvre):
    EVENEMENTS.append("== %s\narreter_si %s\ndialogue %s\narreter_si_pas_objet %s\nretirer_objet %s\n"
                      "tuile %d %d O\ndrapeau %s\ndialogue %s\n" % (nom, nom, ferme, objet, objet, x, y, nom, ouvre))
    return "examiner %d %d %s\nsi %s tuile %d %d O" % (x, y, nom, nom, x, y)


def entete(num, titre, lieu, pieces, corps, exterieur=True, ambiance="poussiere"):
    t = "\n# Monde 6 — Plateau des Orages : %s. %s\n# PROPOSITION de Claude (détails à valider).\n" % (num, titre)
    t += "".join("# piece: %s ; %d ; %d\n" % p for p in pieces)
    t += "lieu: Orages — %s\ntheme orages\n" % lieu
    if exterieur:
        t += "exterieur\n"
    if ambiance:
        t += "ambiance %s\n" % ambiance
    return t + corps.strip("\n") + "\n"


def plateau(w, h, bord="~"):
    """Un plateau de grès, bordé de nuages d'orage (le vide)."""
    gr = Grille(w, h, ",")
    gr.rect(0, 0, w - 1, h - 1, ",")
    gr.rect(0, 0, w - 1, 0, bord); gr.rect(0, h - 1, w - 1, h - 1, bord)
    gr.rect(0, 0, 0, h - 1, bord); gr.rect(w - 1, 0, w - 1, h - 1, bord)
    return gr


# ---------------------------------------------------------------------------
# 1. Le Cercle du Plateau (arrivée)
# ---------------------------------------------------------------------------
def cercle():
    gr = plateau(26, 20)
    gr.rect(11, 0, 14, 0, ",")
    gr.rect(0, 9, 0, 10, ",")
    gr.rect(1, 15, 8, 18, "~"); gr.rect(20, 1, 24, 4, "#")
    for (x, y) in ((17, 13), (18, 13), (17, 14), (18, 14)):
        gr[x, y] = "R"
    for (x, y) in ((5, 4), (9, 7), (21, 9)):
        gr[x, y] = "."
    gr[6, 11] = "s"
    gr[22, 17] = "c"
    corps = """
au_chargement or_arrivee
entree arrivee 16 15 gauche
entree village 12 1 bas
entree paratonnerres 1 9 droite
sortie 11 0 orages_haut_tonnerre cercle
sortie 12 0 orages_haut_tonnerre cercle
sortie 13 0 orages_haut_tonnerre cercle
sortie 14 0 orages_haut_tonnerre cercle
sortie 0 9 orages_paratonnerres cercle
sortie 0 10 orages_paratonnerres cercle
si_pas ancre_6 sortie 17 13 basalte_col arrivee
si_pas ancre_6 sortie 18 13 basalte_col arrivee
si_pas ancre_6 sortie 17 14 basalte_col arrivee
si_pas ancre_6 sortie 18 14 basalte_col arrivee
si ancre_6 sortie 17 13 remparts_cercle arrivee
si ancre_6 sortie 18 13 remparts_cercle arrivee
si ancre_6 sortie 17 14 remparts_cercle arrivee
si ancre_6 sortie 18 14 remparts_cercle arrivee
panneau 6 11 or_borne_cercle
coffre cercle_o 22 17 or_coffre_cercle Bouillon de pluie
rencontre 11 8 etincelles
"""
    ecrire("orages_cercle", entete(1, "Le Cercle du Plateau (arrivée)", "Cercle du Plateau",
                                   [("Cercle du Plateau", 13, 19), ("Bord du plateau", 4, 19)], corps),
           gr, (16, 15), [(12, 0, "nord"), (0, 9, "ouest"), (22, 17, "coffre")])


# ---------------------------------------------------------------------------
# 2. Haut-Tonnerre (le village)
# ---------------------------------------------------------------------------
def village():
    gr = plateau(32, 28)
    gr.rect(13, 27, 16, 27, ","); gr.rect(0, 12, 0, 14, ","); gr.rect(31, 12, 31, 14, ",")
    gr.rect(14, 0, 17, 0, ",")
    maison(gr, 2, 3, 8, porte=6)                                  # la Maison des Guetteurs
    maison(gr, 22, 3, 7, porte=25)                                # l'atelier de Gédéon
    maison(gr, 2, 19, 7, porte=5)                                 # l'auberge du Paratonnerre
    maison(gr, 22, 19, 7, porte=25)
    maison(gr, 11, 5, 4, porte=12)
    gr[6, 5] = "O"; gr[25, 5] = "O"; gr[5, 21] = "O"
    gr.rect(13, 2, 18, 2, "#")
    gr[15, 2] = "D"; gr[16, 2] = "D"                              # la porte du chemin de la Tour
    gr[9, 10] = "!"; gr[22, 10] = "!"; gr[9, 17] = "!"; gr[22, 17] = "!"   # paratonnerres (décor)
    gr[15, 14] = "s"
    gr[28, 9] = "S"
    gr[29, 25] = "c"; gr[1, 9] = "c"
    gr[19, 24] = "$"
    pnjs = [
        "pnj zelie P_HABITANT 18 24 haut evenement or_zelie_ev",
        "pnj anouk P_HABITANT 11 13 droite parler or_anouk",
        "pnj guetteur P_HABITANT 20 13 gauche parler or_guetteur",
        "si_pas tomas_sauve pnj tomas P_HABITANT 13 17 droite parler or_tomas",
    ]
    corps = """
au_chargement or_village_ev
si tour_champs_allumee si_pas veillee_orages si_pas ancre_6 au_chargement or_veillee_ev
si ancre_6 si_pas orages_fete_vue au_chargement or_fete
entree cercle 14 26 haut
entree champs 1 13 droite
entree canyon 30 13 gauche
entree route 15 3 bas
entree guetteurs 6 6 bas
entree atelier 25 6 bas
entree auberge 5 22 bas
entree fete 15 16 haut
sortie 13 27 orages_cercle village
sortie 14 27 orages_cercle village
sortie 15 27 orages_cercle village
sortie 16 27 orages_cercle village
sortie 0 12 orages_champs village
sortie 0 13 orages_champs village
sortie 0 14 orages_champs village
sortie 31 12 orages_canyon village
sortie 31 13 orages_canyon village
sortie 31 14 orages_canyon village
sortie 15 2 orages_route village
sortie 16 2 orages_route village
sortie 6 5 orages_guetteurs village
sortie 25 5 orages_atelier village
sortie 5 21 orages_auberge village
si_pas tours_allumees examiner 15 2 or_porte_route_fermee
si tours_allumees tuile 15 2 O
si tours_allumees tuile 16 2 O
panneau 9 10 or_paratonnerre_village
examiner 15 14 or_statue_village
coffre village_1 29 25 or_coffre_village Bouillon de pluie
coffre village_2 1 9 or_coffre_village_2 Pain de forgeron
%s
rencontre 27 15 plateau
""" % "\n".join(pnjs)
    ecrire("orages_haut_tonnerre", entete(2, "Haut-Tonnerre", "Haut-Tonnerre",
                                          [("Haut-Tonnerre", 15, 27), ("Maison des Guetteurs", 6, 2), ("Atelier de Gédéon", 25, 2),
                                           ("Auberge du Paratonnerre", 5, 18), ("Chemin de la Tour", 15, 0)], corps),
           gr, (14, 26), [(0, 13, "ouest"), (31, 13, "est"), (6, 5, "guetteurs"), (25, 5, "atelier"),
                          (5, 21, "auberge"), (15, 3, "porte"), (28, 9, "cristal"), (29, 25, "coffre"), (1, 9, "coffre 2")])


# ---------------------------------------------------------------------------
# 3-5. Intérieurs
# ---------------------------------------------------------------------------
def interieur(nom, num, titre, lieu, w, h, retour_entree, objets, corps, pieces):
    gr = Grille(w, h, "m")
    gr[w // 2, h - 1] = "O"
    for x in (2, w - 3):
        gr[x, 1] = "j"
    for (x, y, c) in objets:
        gr[x, y] = c
    c = """
entree dehors %d %d haut
sortie %d %d orages_haut_tonnerre %s
%s
""" % (w // 2, h - 2, w // 2, h - 1, retour_entree, corps.strip("\n"))
    ecrire(nom, entete(num, titre, lieu, pieces, c, exterieur=False, ambiance="poussiere"), gr,
           (w // 2, h - 2), [(w // 2, h - 1, "porte")] + [(x, y, "objet") for (x, y, k) in objets if k in "cTX"])


def interieurs():
    interieur("orages_guetteurs", 3, "Intérieur — la Maison des Guetteurs", "Maison des Guetteurs", 18, 12,
              "guetteurs",
              [(1, 2, "e"), (2, 2, "e"), (15, 2, "e"), (16, 2, "e"), (6, 6, "T"), (7, 6, "T"), (10, 6, "T"),
               (11, 6, "T"), (16, 9, "c"), (9, 2, "q")],
              """
pnj ombeline P_HABITANT 9 4 bas evenement or_ombeline_ev
panneau 9 2 or_carte_tours
panneau 1 2 or_registres
panneau 6 6 or_table_guetteurs
coffre guetteurs 16 9 or_coffre_guetteurs Bouillon de pluie
""", [("Maison des Guetteurs", 9, 10)])
    interieur("orages_atelier", 4, "Intérieur — l'atelier de Gédéon", "Atelier de Gédéon", 16, 11, "atelier",
              [(2, 3, "X"), (3, 3, "X"), (7, 4, "T"), (8, 4, "T"), (12, 3, "o"), (13, 8, "c"), (1, 6, "e"),
               (1, 7, "e")],
              """
pnj gedeon P_HABITANT 10 5 gauche evenement or_gedeon_ev
si tomas_sauve pnj tomas P_HABITANT 5 7 droite parler or_tomas_atelier
panneau 2 3 or_enclume_gedeon
panneau 7 4 or_plans_gedeon
coffre atelier_o 13 8 or_coffre_atelier Bouillon de pluie
""", [("Atelier de Gédéon", 8, 9)])
    interieur("orages_auberge", 5, "Intérieur — l'auberge du Paratonnerre", "Auberge du Paratonnerre", 16, 11,
              "auberge",
              [(3, 4, "T"), (4, 4, "T"), (11, 4, "T"), (12, 4, "T"), (3, 7, "T"), (12, 7, "T"), (1, 2, "o"),
               (14, 2, "o"), (14, 8, "c")],
              """
pnj hortense P_HABITANT 8 3 bas evenement or_hortense_ev
pnj voyageuse P_HABITANT 5 7 gauche parler or_voyageuse
panneau 3 4 or_table_auberge
coffre auberge_o 14 8 or_coffre_auberge Bouillon de pluie
""", [("Auberge du Paratonnerre", 8, 9)])


# ---------------------------------------------------------------------------
# 6. Les Champs secs (1re tour, une sentinelle)
# ---------------------------------------------------------------------------
def champs():
    gr = plateau(30, 24)
    gr.rect(29, 12, 29, 14, ","); gr.rect(13, 23, 15, 23, ",")
    for y in range(3, 21, 3):                                     # rangées de blé desséché
        for x in range(3, 12):
            gr[x, y] = "."
    gr.rect(16, 3, 27, 9, "."); gr.rect(16, 15, 27, 20, ".")
    gr.mur(1, 21, 12, 21); gr.mur(16, 21, 28, 21)
    c = circuit(gr, "champs", (3, 12, "droite"), [(10, 12), (10, 5), (20, 5)], (20, 11),
                faux=[(6, 17, "/")], acces=(28, 13))
    s = sentinelle("champs", 14, 21, "dialogue or_sentinelle_champs_partie\n")
    gr[14, 21] = '"'
    gr[13, 21] = "#"; gr[15, 21] = "#"
    gr[25, 18] = "c"; gr[4, 2] = "c"
    gr[24, 3] = "S"
    corps = """
au_chargement or_champs_ev
entree village 28 13 gauche
entree puits 14 22 haut
sortie 29 12 orages_haut_tonnerre champs
sortie 29 13 orages_haut_tonnerre champs
sortie 29 14 orages_haut_tonnerre champs
sortie 13 23 orages_puits champs
sortie 14 23 orages_puits champs
sortie 15 23 orages_puits champs
%s
%s
pnj anouk_c P_HABITANT 18 16 bas parler or_fermiere_champs
panneau 3 12 or_pylone
coffre champs_1 25 18 or_coffre_champs Bouillon de pluie
coffre champs_2 4 2 or_coffre_champs_2 Plume de vent
rencontre 7 8 vautours
rencontre 23 13 plateau
""" % (c, s)
    EVENEMENTS.append("== or_tour_champs\nattendre 10\nflash\ndrapeau tour_champs_allumee\ndialogue or_tour_champs\n")
    gr[14, 22] = ","
    ecrire("orages_champs", entete(6, "Les Champs secs", "Champs secs",
                                   [("Champs secs", 14, 23), ("Tour des Champs", 20, 0)], corps),
           gr, (28, 13), [(14, 21, "sentinelle"), (25, 18, "coffre"), (24, 3, "cristal")])
    verif(gr, (28, 13), [(14, 23)], "champs", [(14, 21, ",")])


# ---------------------------------------------------------------------------
# 7. Le Canyon des Échos (2e tour)
# ---------------------------------------------------------------------------
def canyon():
    gr = plateau(30, 24, bord="#")
    gr.rect(0, 12, 0, 14, ",")
    gr.rect(12, 0, 15, 0, ",")
    for (x0, y0, x1, y1) in ((4, 2, 9, 8), (19, 3, 26, 7), (5, 16, 11, 21), (19, 16, 25, 20)):
        gr.rect(x0, y0, x1, y1, "#")                              # piliers de grès
    c = circuit(gr, "canyon", (2, 3, "bas"), [(2, 10), (17, 10), (17, 21)], (27, 21),
                faux=[(14, 14, "\\"), (27, 10, "/")], acces=(1, 13))
    gr[27, 2] = "c"; gr[13, 18] = "c"
    gr[15, 14] = "S"
    corps = """
au_chargement or_canyon_ev
entree village 1 13 droite
entree mesa 13 1 bas
sortie 0 12 orages_haut_tonnerre canyon
sortie 0 13 orages_haut_tonnerre canyon
sortie 0 14 orages_haut_tonnerre canyon
sortie 12 0 orages_mesa canyon
sortie 13 0 orages_mesa canyon
sortie 14 0 orages_mesa canyon
sortie 15 0 orages_mesa canyon
%s
examiner 11 12 or_echo_canyon
coffre canyon_1 27 2 or_coffre_canyon Champignon doré
coffre canyon_2 13 18 or_coffre_canyon_2 Bouillon de pluie
rencontre 8 12 etincelles
rencontre 22 12 vautours
rencontre 13 5 plateau
""" % c
    EVENEMENTS.append("== or_tour_canyon\nattendre 10\nflash\ndrapeau tour_canyon_allumee\ndialogue or_tour_canyon\n")
    gr[11, 12] = "s"
    ecrire("orages_canyon", entete(7, "Le Canyon des Échos", "Canyon des Échos",
                                   [("Canyon des Échos", 14, 23)], corps),
           gr, (1, 13), [(27, 2, "coffre"), (15, 14, "cristal"), (13, 1, "nord")])


# ---------------------------------------------------------------------------
# 8. La Mesa aux Vautours (3e tour, une sentinelle)
# ---------------------------------------------------------------------------
def mesa():
    gr = plateau(30, 24)
    gr.rect(12, 23, 15, 23, ",")
    gr.mur(1, 12, 28, 12)                                         # une falaise coupe la mesa
    s = sentinelle("mesa", 14, 12)
    gr[14, 12] = '"'
    c = circuit(gr, "mesa", (3, 20, "haut"), [(3, 16), (24, 16)], (24, 13), faux=[(10, 19, "\\")],
                acces=(13, 22))
    # la tour de la mesa est au-delà de la falaise : on la voit, mais le pylône est en bas
    gr[24, 12] = "#"
    gr[24, 13] = "0"
    gr[5, 4] = "c"; gr[25, 4] = "c"; gr[27, 21] = "c"
    gr[14, 5] = "S"
    corps = """
au_chargement or_mesa_ev
entree canyon 13 22 haut
sortie 12 23 orages_canyon mesa
sortie 13 23 orages_canyon mesa
sortie 14 23 orages_canyon mesa
sortie 15 23 orages_canyon mesa
%s
%s
coffre mesa_1 5 4 or_coffre_mesa Plume de vent
coffre mesa_2 25 4 or_coffre_mesa_2 Bouillon de pluie
coffre mesa_3 27 21 or_coffre_mesa_3 Champignon doré
rencontre 8 6 vautours
rencontre 20 8 sentinelles
rencontre 9 19 etincelles
""" % (s, c)
    EVENEMENTS.append("== or_tour_mesa\nattendre 10\nflash\ndrapeau tour_mesa_allumee\ndialogue or_tour_mesa\n")
    ecrire("orages_mesa", entete(8, "La Mesa aux Vautours", "Mesa aux Vautours",
                                 [("Bas de la mesa", 14, 23), ("Haut de la mesa", 14, 0)], corps),
           gr, (13, 22), [(14, 12, "sentinelle"), (27, 21, "coffre")])
    verif(gr, (13, 22), [(5, 4), (25, 4), (14, 5)], "mesa", [(14, 12, ",")])


# ---------------------------------------------------------------------------
# 9. Le Puits sec
# ---------------------------------------------------------------------------
def puits():
    gr = Grille(24, 18, ",")
    gr.mur(1, 8, 22, 8)
    gr[11, 8] = ","
    gr.rect(9, 3, 13, 5, "~")                                     # le fond du puits, sec et noir
    gr[5, 3] = "s"
    gr[3, 3] = "c"; gr[20, 3] = "c"
    gr[11, 17] = "O"
    gr[20, 14] = "S"
    corps = """
au_chargement or_puits_ev
entree champs 11 16 haut
sortie 11 17 orages_champs puits
examiner 5 3 or_stele_puits_ev
coffre puits_seau 3 3 or_coffre_seau Seau de cuivre
coffre puits_2 20 3 or_coffre_puits Champignon doré
rencontre 6 12 etincelles
rencontre 16 4 sentinelles
"""
    ecrire("orages_puits", entete(9, "Le Puits sec", "Puits sec",
                                  [("Puits sec", 11, 17), ("Fond du puits", 11, 0)], corps,
                                  exterieur=False, ambiance="poussiere"),
           gr, (11, 16), [(3, 3, "coffre"), (5, 3, "stèle"), (20, 14, "cristal")])


# ---------------------------------------------------------------------------
# 10. Le Champ des Paratonnerres (Tomas)
# ---------------------------------------------------------------------------
def paratonnerres():
    gr = plateau(28, 22)
    gr.rect(27, 9, 27, 10, ",")
    for y in range(3, 20, 4):
        for x in range(3, 24, 5):
            gr[x, y] = "!"                                        # une forêt de vieux paratonnerres
    gr.mur(10, 12, 18, 12); gr.mur(10, 12, 10, 18); gr.mur(18, 12, 18, 18); gr.mur(10, 18, 18, 18)
    gr[14, 12] = '"'                                              # la sentinelle qui coince Tomas
    for (x, y) in ((13, 12), (15, 12)):
        gr[x, y] = "#"
    gr[2, 20] = "c"; gr[25, 2] = "c"
    gr[22, 20] = "S"
    s = sentinelle("tomas", 14, 12, """dialogue or_tomas_sauve
cacher tomas_p
drapeau tomas_sauve
""")
    corps = """
au_chargement or_paratonnerres_ev
entree cercle 26 9 gauche
sortie 27 9 orages_cercle paratonnerres
sortie 27 10 orages_cercle paratonnerres
%s
si_pas tomas_sauve pnj tomas_p P_HABITANT 14 15 haut parler or_tomas_coince
si labo3_fini tuile 14 16 Y
si labo3_fini sortie 14 16 labo4_escalier champ
entree labo4 14 17 bas
panneau 3 3 or_vieux_paratonnerre
coffre para_1 2 20 or_coffre_paratonnerres Bouillon de pluie
coffre para_2 25 2 or_coffre_paratonnerres_2 Plume de vent
rencontre 6 8 etincelles
rencontre 21 15 vautours
""" % s
    ecrire("orages_paratonnerres", entete(10, "Le Champ des Paratonnerres", "Champ des Paratonnerres",
                                          [("Champ des Paratonnerres", 14, 21), ("L'enclos", 14, 19)], corps),
           gr, (26, 9), [(14, 12, "sentinelle"), (2, 20, "coffre"), (25, 2, "coffre 2"), (22, 20, "cristal")])


# ---------------------------------------------------------------------------
# 11. Le Chemin de la Tour
# ---------------------------------------------------------------------------
def route():
    gr = plateau(26, 26)
    gr.rect(12, 25, 13, 25, ",")
    gr.rect(1, 1, 9, 24, "~"); gr.rect(16, 1, 24, 24, "~")        # le chemin longe le vide
    gr.rect(10, 1, 15, 24, ",")
    gr.rect(10, 1, 15, 2, "#")
    gr[12, 2] = "D"; gr[13, 2] = "D"                              # la porte de la Tour des Pluies
    gr[12, 13] = '"'                                              # une sentinelle sur le chemin
    gr.rect(10, 13, 11, 13, "#"); gr.rect(13, 13, 15, 13, "#")
    gr[15, 20] = "c"; gr[10, 6] = "c"
    gr[15, 8] = "S"
    s = sentinelle("route", 12, 13)
    corps = """
au_chargement or_route_ev
entree village 12 24 haut
entree tour 12 3 bas
sortie 12 25 orages_haut_tonnerre route
sortie 13 25 orages_haut_tonnerre route
sortie 12 2 orages_tour_bobines route
sortie 13 2 orages_tour_bobines route
%s
coffre route_1 15 20 or_coffre_route Bouillon de pluie
coffre route_2 10 6 or_coffre_route_2 Champignon doré
rencontre 12 18 sentinelles
rencontre 13 7 vautours
""" % s
    ecrire("orages_route", entete(11, "Le Chemin de la Tour", "Chemin de la Tour",
                                  [("Chemin de la Tour", 12, 25), ("Porte de la Tour", 12, 0)], corps),
           gr, (12, 24), [(12, 13, "sentinelle"), (15, 20, "coffre")])
    verif(gr, (12, 24), [(12, 3), (10, 6), (15, 8)], "route", [(12, 13, ",")])


# ---------------------------------------------------------------------------
# 12-15. La Tour des Pluies (donjon)
# ---------------------------------------------------------------------------
def tour_bobines():
    gr = Grille(28, 22, ",")
    gr.mur(1, 6, 26, 6)
    gr[14, 6] = "D"
    gr[14, 3] = "Y"
    gr[14, 21] = "O"
    c = circuit(gr, "bobines", (3, 19, "droite"), [(9, 19), (9, 11), (21, 11), (21, 8), (17, 8)], (17, 6),
                faux=[(5, 11, "/"), (24, 15, "\\")], acces=(14, 20))
    gr[2, 8] = "S"
    gr[3, 3] = "c"; gr[24, 3] = "c"; gr[25, 19] = "c"
    corps = """
au_chargement or_tour_ev
entree route 14 20 haut
entree sentinelles 14 4 bas
sortie 14 21 orages_route tour
sortie 14 3 orages_tour_sentinelles bobines
%s
si cible_bobines tuile 14 6 O
coffre bob_1 3 3 or_coffre_bobines Plume de vent
coffre bob_2 24 3 or_coffre_bobines_2 Champignon doré
coffre bob_3 25 19 or_coffre_bobines_3 Bouillon de pluie
rencontre 5 15 tour
rencontre 24 9 etincelles
""" % c
    EVENEMENTS.append("== or_tour_bobines\nattendre 10\nflash\ntuile 14 6 O\ndialogue or_bobines_porte\n")
    ecrire("orages_tour_bobines", entete(12, "Donjon 1 — Le Hall des Bobines", "Tour : Hall des Bobines",
                                         [("Hall des Bobines", 14, 22), ("Escalier", 14, 0)], corps, exterieur=False),
           gr, (14, 20), [(2, 8, "cristal"), (25, 19, "coffre")])
    verif(gr, (14, 20), [(14, 3), (3, 3), (24, 3)], "bobines", [(14, 6, "O")])


def tour_sentinelles():
    gr = Grille(28, 20, ",")
    gr.mur(1, 9, 26, 11)
    gr[14, 10] = ","; gr[14, 9] = ","; gr[14, 11] = ","          # le goulet : le Colosse y attend
    gr.mur(19, 13, 19, 18); gr.mur(23, 13, 23, 18); gr.mur(19, 13, 23, 13)
    gr[21, 13] = '"'                                              # une sentinelle garde un réduit
    gr[21, 17] = "c"
    gr[2, 17] = "Y"; gr[14, 2] = "Y"
    gr[25, 17] = "S"
    gr[4, 4] = "c"
    s = sentinelle("reduit", 21, 13)
    corps = """
au_chargement or_sentinelles_ev
entree bobines 3 17 droite
entree engrenages 14 3 bas
sortie 2 17 orages_tour_bobines sentinelles
sortie 14 2 orages_tour_engrenages sentinelles
%s
si_pas colosse_vaincu rencontre 14 10 colosse or_colosse_vaincu
coffre sent_1 21 17 or_coffre_sentinelles Plume de vent
coffre sent_2 4 4 or_coffre_sentinelles_2 Bouillon de pluie
rencontre 8 15 tour
rencontre 18 5 sentinelles
""" % s
    EVENEMENTS.append("== or_colosse_vaincu\ndialogue or_colosse_battu\nobjet Clé de cuivre\ndrapeau colosse_vaincu\n")
    ecrire("orages_tour_sentinelles", entete(13, "Donjon 2 — La Salle des Sentinelles", "Tour : Salle des Sentinelles",
                                             [("Salle basse", 14, 19), ("Salle haute", 14, 8)], corps, exterieur=False),
           gr, (3, 17), [(14, 10, "colosse"), (25, 17, "cristal"), (21, 12, "sentinelle")])
    verif(gr, (3, 17), [(14, 2), (4, 4)], "sentinelles", [(14, 10, ",")])
    verif(gr, (3, 17), [(21, 17)], "sentinelles réduit", [(21, 13, ",")])


def tour_engrenages():
    gr = Grille(28, 22, ",")
    gr.mur(1, 6, 26, 6)
    gr[14, 6] = "D"                                               # porte de cuivre (Clé de cuivre)
    gr[14, 3] = "Y"
    gr[14, 21] = "O"
    gr.mur(9, 7, 9, 13); gr.mur(18, 7, 18, 13)
    c = circuit(gr, "engrenages", (2, 18, "droite"), [(6, 18), (6, 15), (22, 15)], (22, 8),
                faux=[(12, 18, "/")], acces=(14, 20))
    gr[13, 9] = "s"
    gr[4, 9] = "c"; gr[24, 18] = "c"
    gr[25, 10] = "S"
    # la tour allumée ouvre le passage de l'aile est
    gr[18, 10] = "D"
    corps = """
au_chargement or_engrenages_ev
entree sentinelles 14 20 haut
entree sommet 14 4 bas
sortie 14 21 orages_tour_sentinelles engrenages
sortie 14 3 orages_tour_sommet engrenages
%s
si cible_engrenages tuile 18 10 O
%s
examiner 13 9 or_plaque_engrenages_ev
coffre eng_1 4 9 or_coffre_engrenages Bouillon de pluie
coffre eng_2 24 18 or_coffre_engrenages_2 Champignon doré
rencontre 5 17 tour
rencontre 13 13 sentinelles
""" % (c, porte_a_cle("or_porte_cuivre", 14, 6, "Clé de cuivre", "or_porte_cuivre", "or_porte_cuivre_ouverte"))
    EVENEMENTS.append("== or_tour_engrenages\nattendre 10\nflash\ntuile 18 10 O\ndialogue or_engrenages_ouvert\n")
    ecrire("orages_tour_engrenages", entete(14, "Donjon 3 — La Salle des Engrenages", "Tour : Salle des Engrenages",
                                            [("Salle des Engrenages", 13, 22), ("Aile ouest", 4, 9), ("Aile est", 23, 9)],
                                            corps, exterieur=False),
           gr, (14, 20), [(14, 6, "porte"), (13, 9, "plaque"), (24, 18, "coffre")])
    verif(gr, (14, 20), [(4, 9), (14, 3)], "engrenages", [(14, 6, "O"), (18, 10, "O")])


def tour_sommet():
    gr = Grille(24, 18, ",")
    gr[11, 3] = "^"
    gr.rect(1, 2, 2, 16, "~"); gr.rect(21, 2, 22, 16, "~")        # le ciel, de chaque côté
    gr[11, 17] = "O"
    gr[18, 15] = "S"
    EVENEMENTS.append("""== or_oeil_vaincu
dialogue or_oeil_battu
secousse 20
flash
tuile 11 3 -
drapeau ancre_6
cinematique orages_pluie
dialogue or_pluie
fin_cinematique
dialogue or_ancre_detruite
flash
aller orages_haut_tonnerre fete
""")
    corps = """
au_chargement or_sommet_ev
entree engrenages 11 16 haut
sortie 11 17 orages_tour_engrenages sommet
si_pas ancre_6 rencontre 11 6 oeil_orage or_oeil_vaincu
si ancre_6 tuile 11 3 -
panneau 11 3 or_ancre
"""
    ecrire("orages_tour_sommet", entete(15, "Donjon 4 — Le Sommet de la Tour (fin)", "Tour : le Sommet",
                                        [("Sommet de la Tour (ancre d'ombre)", 11, 0)], corps, exterieur=False),
           gr, (11, 16), [(18, 15, "cristal"), (11, 4, "ancre")])


# ---------------------------------------------------------------------------
# Événements de l'histoire
# ---------------------------------------------------------------------------
def evenements_histoire():
    E = EVENEMENTS
    devinette("or_hortense_ev", "or_hortense", "j1", 2, "Le vent|Le tonnerre|La pluie|Le soleil")
    devinette("or_stele_puits_ev", "or_stele_puits", "j2", 3, "Un écho|Un nuage|Un trou|Une pierre")
    devinette("or_plaque_engrenages_ev", "or_plaque_engrenages", "j3", 4, "4|6|8|12")
    E.append("""== or_arrivee
si_pas vu_orages
attendre 20
cinematique orages_plateau
dialogue or_arrivee_cine
fin_cinematique
dialogue or_arrivee
drapeau vu_orages

== or_village_ev
si_pas vu_haut_tonnerre
dialogue or_village_arrivee
drapeau vu_haut_tonnerre

== or_veillee_ev
si_pas veillee_orages
drapeau veillee_orages
dialogue or_veillee

== or_ombeline_ev
dialogue_selon ancre_6 or_ombeline_fin or_ombeline
arreter_si ancre_6
arreter_si tours_allumees
arreter_si_moins tour_ 3
dialogue or_ombeline_trois
drapeau tours_allumees

== or_gedeon_ev
dialogue_selon tomas_sauve or_gedeon_merci or_gedeon
arreter_si seau_rendu
arreter_si_pas_objet Seau de cuivre
retirer_objet Seau de cuivre
dialogue or_gedeon_seau
objet Bouillon de pluie
objet Plume de vent
drapeau seau_rendu

== or_zelie_ev
dialogue_selon parapluie_zelie or_zelie_merci or_zelie
arreter_si parapluie_zelie
dialogue or_zelie_enigmes
arreter_si_moins choix_j 3
dialogue or_zelie_cadeau
objet Parapluie de Zélie
drapeau parapluie_zelie

== or_champs_ev
si_pas vu_champs_secs
dialogue or_champs_arrivee
drapeau vu_champs_secs

== or_canyon_ev
si_pas vu_canyon
dialogue or_canyon_arrivee
drapeau vu_canyon

== or_echo_canyon
dialogue or_echo_canyon_texte

== or_mesa_ev
si_pas vu_mesa
dialogue or_mesa_arrivee
drapeau vu_mesa

== or_puits_ev
si_pas vu_puits
dialogue or_puits_arrivee
drapeau vu_puits

== or_paratonnerres_ev
si_pas vu_paratonnerres
dialogue or_paratonnerres_arrivee
drapeau vu_paratonnerres

== or_route_ev
si_pas vu_route_tour
dialogue or_route_arrivee
drapeau vu_route_tour

== or_porte_route_fermee
dialogue or_porte_route_fermee

== or_statue_village
dialogue or_statue_village_texte

== or_tour_ev
si_pas vu_tour_pluies
dialogue or_tour_arrivee
drapeau vu_tour_pluies

== or_sentinelles_ev
si_pas vu_salle_sentinelles
dialogue or_sentinelles_arrivee
drapeau vu_salle_sentinelles

== or_engrenages_ev
si_pas vu_engrenages
dialogue or_engrenages_arrivee
drapeau vu_engrenages

== or_sommet_ev
si_pas vu_sommet_tour
dialogue or_sommet_arrivee
drapeau vu_sommet_tour

== or_fete
si ancre_6
si_pas orages_fete_vue
dialogue or_fete
drapeau orages_fete_vue
objet Pièce de cuivre de Tomas
dialogue or_fin_partie
""")


if __name__ == "__main__":
    cercle(); village(); interieurs(); champs(); canyon(); mesa(); puits(); paratonnerres(); route()
    tour_bobines(); tour_sentinelles(); tour_engrenages(); tour_sommet()
    evenements_histoire()
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cartes", "evenements.txt")
    s = open(p, encoding="utf-8").read()
    debut = "# === Monde 6 : Plateau des Orages (généré par outils/construire_orages.py) ==="
    fin = "# === fin du monde 6 (généré) ==="
    if debut in s:
        s = s[:s.index(debut)] + s[s.index(fin) + len(fin):].lstrip("\n")
    s = s.rstrip("\n") + "\n\n" + debut + "\n" + "\n".join(EVENEMENTS) + fin + "\n"
    open(p, "w", encoding="utf-8").write(s)
    print("événements du monde 6 :", len(EVENEMENTS))
