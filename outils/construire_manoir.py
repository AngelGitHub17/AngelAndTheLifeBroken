#!/usr/bin/env python3
"""Construit la MAISON D'ANGEL (cartes/manoir_*.txt) — chapitre 1.

PROPOSITION de Claude, à valider par DidiKaria (demande du 6 décembre 2026) :
une maison très, très grande, pour qu'Angel puisse s'y cacher.

Imposé par DidiKaria : un bureau avec les livres liés aux pouvoirs d'Angel, et un
accès au laboratoire (porte scellée : on y aura accès plus tard).
Tout le reste (pièces, plan, mobilier, cachettes possibles) est proposé.

Lignes spéciales (commentaires lus par outils/cartographie.py, ignorées par le jeu) :
  # piece: Nom de la pièce ; x ; y          étiquette sur le plan
  # cachette: N ; x ; y ; description       cachette possible pour Angel
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from construire_prison import Grille, ecrire, BLOQUANT  # noqa: E402

BLOQUANT.update(set("dgGAaFjJLlTnrzvuoiyQ"))


def etiquettes(pieces, cachettes):
    l = ["# piece: %s ; %d ; %d" % p for p in pieces]
    l += ["# cachette: %d ; %d ; %d ; %s" % c for c in cachettes]
    return "\n".join(l)


# ---------------------------------------------------------------------------
def domaine():
    gr = Grille(32, 28, ".")
    for x in (3, 6, 9, 12, 19, 22, 25, 28):
        gr[x, 1] = "j"
    gr[15, 1] = "O"; gr[16, 1] = "O"                 # porte d'entrée
    gr.rect(14, 2, 17, 25, ",")                      # allée principale
    gr.rect(3, 13, 28, 14, ",")                      # allée transversale
    gr.rect(11, 5, 20, 10, ",")                      # place de la fontaine
    for (x, y) in ((15, 7), (16, 7), (15, 8), (16, 8)):
        gr[x, y] = "F"
    for (x, y) in ((12, 6), (19, 6), (12, 9), (19, 9)):
        gr[x, y] = "s"
    for x in list(range(2, 12)) + list(range(20, 30)):   # haies le long de la façade
        gr[x, 3] = "b"
    for (x, y) in ((3, 6), (7, 6), (24, 6), (28, 6), (3, 18), (8, 20), (23, 20), (28, 18),
                   (5, 23), (26, 23)):
        gr[x, y] = "a"; gr[x, y + 1] = "A"
    for (x0, y0) in ((4, 9), (22, 9), (4, 16), (22, 16)):     # parterres de fleurs
        gr.rect(x0, y0, x0 + 5, y0 + 1, "f")
    for (x, y) in ((12, 12), (19, 12), (12, 15), (19, 15)):
        gr[x, y] = "g"
    for (x, y) in ((15, 23), (16, 23), (15, 24), (16, 24)):
        gr[x, y] = "R"                               # cercle d'arrivée (téléportation)
    for x in range(1, 31):
        gr[x, 26] = "G"
    pieces = [("Domaine — allée et jardins", 15, 18), ("Fontaine", 15, 6),
              ("Arrivée (téléportation)", 15, 25)]
    entete = """
# Maison d'Angel — 1. Le domaine (extérieur)
# PROPOSITION de Claude, à valider. Arrivée par la Carte de Téléportation.
%s
lieu: Maison d'Angel — Le domaine
exterieur
entree arrivee 15 22 haut
entree maison 15 2 bas
sortie 15 1 manoir_hall domaine
sortie 16 1 manoir_hall domaine
# APERÇU (à retirer quand l'histoire y mènera) : le cercle ramène à la Zone de test
sortie 15 24 demo manoir
sortie 16 24 demo manoir
panneau 15 7 maison_fontaine
panneau 16 8 maison_fontaine
panneau 12 6 maison_statue_jardin
panneau 19 9 maison_statue_jardin_2
panneau 15 23 maison_cercle_arrivee
panneau 10 26 maison_grille
panneau 3 1 maison_facade
panneau 12 12 maison_banc
""" % etiquettes(pieces, [])
    ecrire("manoir_domaine", entete, gr, (15, 22),
           [(15, 1, "porte"), (15, 7, "fontaine"), (3, 18, "arbre")])


def hall():
    gr = Grille(32, 24, "M")
    for x in (2, 5, 26, 29):
        gr[x, 1] = "j"
    for x in (7, 24):
        gr[x, 1] = "t"
    gr[9, 1] = "Q"; gr[22, 1] = "Q"; gr[11, 1] = "h"; gr[20, 1] = "y"
    gr.rect(13, 2, 18, 4, "Y")                       # grand escalier vers l'étage
    gr[12, 4] = "s"; gr[19, 4] = "s"
    gr.rect(15, 5, 16, 22, "k")                      # tapis royal
    gr.rect(1, 11, 30, 12, "k")
    gr[0, 11] = "k"; gr[0, 12] = "k"; gr[31, 11] = "k"; gr[31, 12] = "k"
    for (x, y) in ((10, 8), (21, 8), (10, 16), (21, 16)):
        gr[x, y] = "p"
    for (x, y) in ((6, 7), (25, 7), (6, 17), (25, 17)):
        gr[x, y] = "s"
    for (x, y) in ((2, 3), (29, 3), (2, 21), (2, 15), (29, 15)):
        gr[x, y] = "v"
    gr[9, 20] = "S"                                  # cristal de sauvegarde
    gr.rect(29, 20, 30, 21, "Y")                     # escalier vers la cave
    gr[28, 19] = "r"; gr[28, 21] = "r"
    gr[15, 23] = "O"; gr[16, 23] = "O"
    pieces = [("Grand hall", 15, 14), ("Grand escalier (vers l'étage)", 15, 3),
              ("Vers l'aile ouest", 2, 12), ("Vers l'aile est", 29, 12),
              ("Escalier de la cave", 29, 21)]
    entete = """
# Maison d'Angel — 2. Le grand hall (rez-de-chaussée)
# PROPOSITION de Claude, à valider.
%s
lieu: Maison d'Angel — Grand hall
theme manoir
entree domaine 15 22 haut
entree escalier 15 5 bas
entree ouest 1 11 droite
entree est 30 11 gauche
entree cave 27 20 gauche
sortie 15 23 manoir_domaine maison
sortie 16 23 manoir_domaine maison
sortie 15 2 manoir_etage hall
sortie 16 2 manoir_etage hall
sortie 0 11 manoir_aile_ouest hall
sortie 31 11 manoir_aile_est hall
sortie 30 21 manoir_cave hall
panneau 9 1 maison_tableau_hall
panneau 22 1 maison_tableau_hall_2
panneau 11 1 maison_horloge
panneau 20 1 maison_miroir_hall
panneau 6 7 maison_statue_hall
panneau 25 17 maison_statue_hall_2
panneau 2 3 maison_plante
panneau 12 4 maison_rampe
panneau 28 19 maison_armoire_hall
""" % etiquettes(pieces, [])
    ecrire("manoir_hall", entete, gr, (15, 22),
           [(15, 2, "escalier"), (0, 11, "aile ouest"), (31, 11, "aile est"), (30, 21, "cave"),
            (9, 20, "cristal")])


def aile_ouest():
    gr = Grille(32, 24, "m")
    gr.mur(22, 2, 22, 22)                            # mur entre les pièces et la galerie
    gr.mur(1, 12, 21, 12)                            # mur entre salon et salle de musique
    for y in (6, 7, 17, 18):
        gr[22, y] = "m"                              # portes
    # Grand salon
    gr[10, 1] = "i"
    for x in (3, 6, 15, 18):
        gr[x, 1] = "j"
    gr[13, 1] = "Q"
    gr.rect(7, 4, 13, 9, "k")
    gr.rect(9, 5, 11, 5, "T")                        # table basse devant la cheminée
    gr.rect(8, 8, 12, 8, "n")                        # canapés
    gr[7, 6] = "n"; gr[13, 6] = "n"
    for (x, y) in ((2, 2), (20, 2), (2, 10), (20, 10)):
        gr[x, y] = "v"
    gr[19, 6] = "r"
    # Salle de musique
    gr[5, 12] = "Q"; gr[16, 12] = "j"
    gr[5, 15] = "z"; gr[6, 15] = "z"                 # piano
    gr.rect(10, 19, 13, 19, "n")
    for y in range(14, 20):
        gr[1, y] = "e"                               # partitions
    gr[20, 14] = "v"; gr[20, 21] = "v"; gr[17, 21] = "s"
    # Galerie
    gr.rect(26, 2, 27, 22, "k")
    gr[31, 11] = "k"; gr[31, 12] = "k"
    for x in (24, 29):
        gr[x, 1] = "Q"
    gr[26, 1] = "O"; gr[27, 1] = "O"                 # porte du bureau d'Angel
    for (x, y) in ((24, 7), (29, 7), (24, 15), (29, 15)):
        gr[x, y] = "s"
    gr[23, 21] = "v"; gr[30, 21] = "v"
    pieces = [("Grand salon", 10, 6), ("Salle de musique", 10, 16), ("Galerie", 27, 12),
              ("Vers le bureau d'Angel", 27, 2)]
    cachettes = [(6, 2, 2, "derrière les grands rideaux du salon"),
                 (7, 4, 15, "derrière le piano")]
    entete = """
# Maison d'Angel — 3. Aile ouest : grand salon, salle de musique, galerie
# PROPOSITION de Claude, à valider.
%s
lieu: Maison d'Angel — Aile ouest
theme manoir
entree hall 30 11 gauche
entree bureau 26 2 bas
sortie 31 11 manoir_hall ouest
sortie 31 12 manoir_hall ouest
sortie 26 1 manoir_bureau galerie
sortie 27 1 manoir_bureau galerie
panneau 10 1 maison_cheminee_salon
panneau 13 1 maison_tableau_salon
panneau 3 1 maison_rideaux
panneau 10 5 maison_table_basse
panneau 10 8 maison_canape
panneau 5 15 maison_piano
panneau 6 15 maison_piano
panneau 1 16 maison_partitions
panneau 24 1 maison_galerie_tableau_1
panneau 29 1 maison_galerie_tableau_2
panneau 24 7 maison_galerie_statue
panneau 29 15 maison_galerie_statue_2
panneau 19 6 maison_armoire_salon
""" % etiquettes(pieces, cachettes)
    ecrire("manoir_aile_ouest", entete, gr, (30, 11),
           [(26, 1, "bureau"), (31, 11, "hall"), (5, 15, "piano"), (10, 1, "cheminée"),
            (1, 16, "partitions")])


def bureau():
    gr = Grille(28, 20, "m")
    gr[5, 1] = "j"; gr[22, 1] = "j"; gr[13, 1] = "i"; gr[9, 1] = "Q"; gr[18, 1] = "t"
    gr[25, 1] = "H"                                  # accès au laboratoire (scellé)
    for y in range(3, 18):
        gr[1, y] = "e"
        gr[26, y] = "e"
    for x in list(range(4, 10)) + list(range(18, 24)):
        gr[x, 6] = "e"
        gr[x, 12] = "e"
    gr.rect(10, 7, 17, 12, "k")
    gr.rect(12, 9, 14, 9, "d")                       # grand bureau
    gr[13, 8] = "n"                                  # fauteuil
    gr[16, 9] = "s"                                  # globe / instrument
    for (x, y) in ((2, 2), (24, 2), (3, 17), (24, 17)):
        gr[x, y] = "v"
    gr[13, 19] = "O"; gr[14, 19] = "O"
    pieces = [("Bureau d'Angel (livres sur ses pouvoirs)", 13, 14),
              ("Accès au laboratoire (scellé)", 25, 2)]
    cachettes = [(5, 21, 13, "entre les rayonnages, au fond du bureau")]
    entete = """
# Maison d'Angel — 4. Le bureau d'Angel
# Demandé par DidiKaria : les livres liés aux pouvoirs d'Angel et l'accès au
# laboratoire (on y aura accès plus tard : porte scellée). Plan : PROPOSITION.
%s
lieu: Maison d'Angel — Bureau
theme manoir
ambiance poussiere
entree galerie 13 18 haut
sortie 13 19 manoir_aile_ouest bureau
sortie 14 19 manoir_aile_ouest bureau
panneau 25 1 maison_porte_laboratoire
panneau 13 1 maison_cheminee_bureau
panneau 9 1 maison_tableau_bureau
panneau 12 9 maison_bureau_papiers
panneau 14 9 maison_bureau_plume
panneau 16 9 maison_instrument
panneau 4 6 livre_angel_temps
panneau 7 6 livre_angel_paradoxes
panneau 20 6 livre_angel_quatre_magies
panneau 23 6 livre_angel_angelique
panneau 4 12 livre_angel_demoniaque
panneau 7 12 livre_angel_soin
panneau 20 12 livre_angel_doser
panneau 23 12 livre_angel_interdits
panneau 1 9 livre_angel_lignes
panneau 26 9 livre_angel_voyageurs
panneau 1 15 livre_angel_carnets
panneau 26 15 livre_angel_ouvrages
""" % etiquettes(pieces, cachettes)
    ecrire("manoir_bureau", entete, gr, (13, 18),
           [(25, 1, "porte du laboratoire"), (13, 19, "sortie"), (12, 9, "bureau"),
            (4, 6, "livres"), (23, 12, "livres"), (1, 9, "livres"), (26, 15, "livres")])


def aile_est():
    gr = Grille(32, 24, "m")
    gr.mur(9, 2, 9, 22)
    gr.mur(10, 12, 30, 12)
    for y in (6, 7, 17, 18):
        gr[9, y] = "m"
    # galerie (côté hall)
    gr.rect(3, 2, 4, 22, "k")
    gr[0, 11] = "k"; gr[0, 12] = "k"
    gr[2, 1] = "Q"; gr[6, 1] = "Q"
    for (x, y) in ((1, 8), (7, 8), (1, 16), (7, 16)):
        gr[x, y] = "s"
    gr[1, 21] = "v"; gr[7, 21] = "v"
    # salle à manger
    for x in (12, 16, 24, 28):
        gr[x, 1] = "j"
    gr[20, 1] = "i"; gr[14, 1] = "Q"; gr[26, 1] = "Q"
    gr.rect(13, 6, 27, 7, "T")                       # très longue table
    for (x, y) in ((10, 2), (30, 2), (10, 10), (30, 10)):
        gr[x, y] = "v"
    gr[30, 5] = "r"; gr[30, 8] = "r"                 # buffets
    # cuisine
    gr.rect(10, 13, 30, 22, ",")
    gr[22, 12] = "i"                                 # grand four
    gr.rect(11, 14, 19, 14, "X")                     # plans de travail
    gr[27, 14] = "o"; gr[28, 14] = "o"; gr[29, 14] = "o"
    gr.rect(15, 18, 18, 18, "T")
    for y in range(16, 22):
        gr[30, y] = "e"
    gr[30, 17] = ","; gr[30, 18] = ","
    gr[31, 17] = ","; gr[31, 18] = ","               # vers la serre
    pieces = [("Galerie", 4, 12), ("Salle à manger", 20, 4), ("Cuisine", 20, 20),
              ("Vers la serre", 30, 18)]
    cachettes = [(8, 28, 15, "derrière les tonneaux de la cuisine")]
    entete = """
# Maison d'Angel — 5. Aile est : salle à manger, cuisine, galerie
# PROPOSITION de Claude, à valider.
%s
lieu: Maison d'Angel — Aile est
theme manoir
entree hall 1 11 droite
entree serre 30 17 gauche
sortie 0 11 manoir_hall est
sortie 0 12 manoir_hall est
sortie 31 17 manoir_serre maison
sortie 31 18 manoir_serre maison
panneau 20 1 maison_cheminee_salle
panneau 14 6 maison_table_longue
panneau 26 7 maison_table_longue
panneau 30 5 maison_buffet
panneau 22 12 maison_four
panneau 12 14 maison_plan_travail
panneau 28 14 maison_tonneaux_cuisine
panneau 30 20 maison_epices
panneau 16 18 maison_table_cuisine
panneau 2 1 maison_galerie_est_tableau
panneau 7 16 maison_galerie_est_statue
""" % etiquettes(pieces, cachettes)
    ecrire("manoir_aile_est", entete, gr, (1, 11),
           [(31, 17, "serre"), (0, 11, "hall"), (20, 1, "cheminée"), (12, 14, "cuisine")])


def serre():
    gr = Grille(26, 20, ".")
    for x in range(2, 24, 3):
        gr[x, 1] = "j"
    gr.rect(1, 9, 24, 10, ",")
    gr.rect(11, 2, 14, 18, ",")
    gr[0, 9] = ","; gr[0, 10] = ","
    for (x, y) in ((12, 4), (13, 4), (12, 5), (13, 5)):
        gr[x, y] = "F"
    for (x, y) in ((3, 3), (7, 3), (18, 3), (22, 3), (3, 13), (8, 15), (18, 13), (22, 15)):
        gr[x, y] = "a"; gr[x, y + 1] = "A"
    for (x, y) in ((5, 6), (6, 6), (19, 6), (20, 6), (5, 16), (19, 17), (16, 7), (9, 7), (9, 12),
                   (16, 12), (2, 17), (23, 17)):
        gr[x, y] = "v"
    for (x0, y0) in ((2, 6), (21, 12), (5, 12), (16, 15)):
        gr.rect(x0, y0, x0 + 1, y0 + 1, "f")
    gr[10, 9] = "g"; gr[15, 10] = "g"
    pieces = [("Serre (jardin d'hiver)", 12, 13)]
    cachettes = [(4, 20, 6, "au milieu des grandes plantes de la serre")]
    entete = """
# Maison d'Angel — 6. La serre (jardin d'hiver)
# PROPOSITION de Claude, à valider.
%s
lieu: Maison d'Angel — Serre
theme ecole
exterieur
entree maison 1 9 droite
sortie 0 9 manoir_aile_est serre
sortie 0 10 manoir_aile_est serre
panneau 12 4 maison_fontaine_serre
panneau 13 5 maison_fontaine_serre
panneau 5 6 maison_plantes_rares
panneau 19 17 maison_plantes_rares_2
panneau 10 9 maison_banc_serre
panneau 8 1 maison_verriere
""" % etiquettes(pieces, cachettes)
    ecrire("manoir_serre", entete, gr, (1, 9), [(0, 9, "sortie"), (12, 4, "fontaine"), (5, 6, "plantes")])


def etage():
    gr = Grille(32, 28, "m")
    # couloirs
    gr.rect(1, 13, 30, 14, "k")
    gr.rect(15, 15, 16, 24, "k")
    gr.mur(1, 12, 30, 12)
    for x in (5, 15, 16, 26):
        gr[x, 12] = "m"                              # portes des chambres du haut
    gr.mur(10, 2, 10, 11)
    gr.mur(22, 2, 22, 11)
    # salle de bain
    gr[5, 1] = "y"; gr[2, 1] = "j"; gr[8, 1] = "t"
    gr[3, 4] = "u"; gr[4, 4] = "u"
    gr[8, 3] = "v"; gr[2, 9] = "r"
    # chambre principale
    for x in (12, 20):
        gr[x, 1] = "j"
    gr[16, 1] = "i"; gr[14, 1] = "Q"; gr[18, 1] = "t"
    gr[15, 4] = "L"; gr[16, 4] = "L"
    gr[15, 5] = "l"; gr[16, 5] = "l"
    gr[11, 2] = "r"; gr[21, 2] = "r"
    gr.rect(13, 7, 18, 9, "k")
    gr[11, 10] = "v"; gr[21, 10] = "v"; gr[13, 4] = "X"; gr[18, 4] = "X"
    # dressing
    gr[26, 1] = "j"
    for y in (3, 6, 9):
        for x in range(24, 30):
            gr[x, y] = "r"
    # chambres d'amis et petit salon (bas)
    gr.mur(1, 15, 13, 15); gr.mur(18, 15, 30, 15)
    gr.mur(14, 15, 14, 26); gr.mur(17, 15, 17, 26)
    gr.mur(1, 20, 13, 20); gr.mur(18, 20, 30, 20)
    gr[6, 15] = "m"; gr[24, 15] = "m"                # portes depuis le couloir
    gr[14, 23] = "m"; gr[17, 23] = "m"               # portes depuis le couloir central
    gr[3, 16] = "L"; gr[3, 17] = "l"; gr[12, 16] = "r"; gr[9, 18] = "v"
    gr[28, 16] = "L"; gr[28, 17] = "l"; gr[19, 16] = "r"; gr[22, 18] = "v"
    for y in range(21, 27):
        gr[1, y] = "e"
    gr.rect(5, 24, 8, 24, "n"); gr[11, 22] = "z"; gr[12, 22] = "z"
    gr.rect(28, 24, 29, 25, "Y")                     # escalier vers le grenier
    gr[19, 21] = "X"; gr[20, 21] = "X"; gr[23, 25] = "v"
    gr.rect(15, 25, 16, 26, "Y")                     # escalier vers le hall
    pieces = [("Salle de bain", 5, 7), ("Chambre principale", 16, 8), ("Dressing", 26, 7),
              ("Couloir de l'étage", 9, 14), ("Chambre d'amis", 7, 17), ("Chambre d'amis", 24, 17),
              ("Petit salon", 7, 23), ("Escalier du grenier", 28, 23), ("Vers le hall", 15, 24)]
    cachettes = [(1, 27, 7, "dans le dressing, derrière les rangées d'armoires"),
                 (3, 17, 6, "derrière le grand lit de la chambre")]
    entete = """
# Maison d'Angel — 7. L'étage : chambres, dressing, salle de bain, petit salon
# PROPOSITION de Claude, à valider.
%s
lieu: Maison d'Angel — Étage
theme manoir
entree hall 15 24 haut
entree grenier 27 24 gauche
sortie 15 26 manoir_hall escalier
sortie 16 26 manoir_hall escalier
sortie 29 25 manoir_grenier etage
panneau 3 4 maison_baignoire
panneau 5 1 maison_miroir_sdb
panneau 15 4 maison_grand_lit
panneau 16 5 maison_grand_lit
panneau 16 1 maison_cheminee_chambre
panneau 14 1 maison_tableau_chambre
panneau 11 2 maison_armoire_chambre
panneau 25 3 maison_dressing
panneau 28 6 maison_dressing_2
panneau 3 16 maison_lit_amis
panneau 28 17 maison_lit_amis_2
panneau 1 23 maison_petit_salon_livres
panneau 11 22 maison_piano_etage
panneau 6 24 maison_petit_salon_canape
""" % etiquettes(pieces, cachettes)
    ecrire("manoir_etage", entete, gr, (15, 24),
           [(15, 26, "escalier hall"), (29, 25, "escalier grenier"), (3, 4, "salle de bain"),
            (15, 4, "chambre"), (25, 3, "dressing"), (3, 16, "chambre d'amis"),
            (28, 16, "chambre d'amis 2"), (1, 23, "petit salon")])


def grenier():
    gr = Grille(32, 18, "m")
    for x in (6, 16, 26):
        gr[x, 1] = "j"
    gr.rect(1, 15, 2, 16, "Y")
    # un vrai bric-à-brac : on se faufile entre les objets
    obj = {
        "X": [(4, 3), (5, 3), (4, 4), (9, 2), (10, 2), (13, 5), (14, 5), (20, 3), (21, 3), (21, 4),
              (27, 7), (28, 7), (6, 11), (7, 11), (18, 13), (19, 13), (24, 12), (25, 12), (11, 15)],
        "r": [(8, 6), (9, 6), (16, 2), (17, 2), (24, 2), (29, 3), (3, 8), (12, 9), (22, 9), (29, 12)],
        "o": [(12, 3), (26, 4), (15, 12), (4, 13), (27, 15)],
        "e": [(1, 3), (1, 4), (1, 5), (30, 8), (30, 9), (30, 10)],
        "s": [(18, 7), (8, 14)],
        "v": [(23, 15)],
    }
    for c, pts in obj.items():
        for (x, y) in pts:
            gr[x, y] = c
    pieces = [("Grenier", 15, 9)]
    cachettes = [(2, 18, 6, "au fond du grenier, derrière les vieilles armoires")]
    entete = """
# Maison d'Angel — 8. Le grenier
# PROPOSITION de Claude, à valider.
%s
lieu: Maison d'Angel — Grenier
theme manoir
ambiance poussiere
entree etage 3 15 droite
sortie 1 16 manoir_etage grenier
sortie 2 16 manoir_etage grenier
panneau 4 3 maison_caisses_grenier
panneau 8 6 maison_armoire_grenier
panneau 18 7 maison_statue_grenier
panneau 26 4 maison_tonneau_grenier
panneau 1 4 maison_livres_grenier
panneau 30 9 maison_cadres_grenier
panneau 16 1 maison_lucarne
""" % etiquettes(pieces, cachettes)
    ecrire("manoir_grenier", entete, gr, (3, 15),
           [(1, 16, "escalier"), (18, 6, "fond du grenier"), (29, 12, "armoire"), (27, 15, "tonneau")])


def cave():
    gr = Grille(30, 20, ",")
    for x in (4, 12, 18, 25):
        gr[x, 1] = "t"
    gr.rect(26, 2, 27, 3, "Y")
    for y0 in (5, 10, 15):
        for x in list(range(3, 11)) + list(range(15, 23)):
            gr[x, y0] = "o"
    for y in range(3, 18):
        gr[1, y] = "e"
    gr[28, 8] = "X"; gr[28, 9] = "X"; gr[28, 13] = "X"; gr[27, 16] = "X"
    gr[13, 2] = "s"
    pieces = [("Cave", 13, 12), ("Escalier vers le hall", 26, 4)]
    cachettes = [(9, 20, 11, "entre les rangées de tonneaux de la cave")]
    entete = """
# Maison d'Angel — 9. La cave
# PROPOSITION de Claude, à valider.
%s
lieu: Maison d'Angel — Cave
ambiance poussiere
entree hall 25 3 gauche
sortie 26 2 manoir_hall cave
sortie 27 2 manoir_hall cave
panneau 3 5 maison_tonneaux_cave
panneau 18 10 maison_tonneaux_cave_2
panneau 1 9 maison_bouteilles
panneau 28 9 maison_caisses_cave
panneau 13 2 maison_statue_cave
""" % etiquettes(pieces, cachettes)
    ecrire("manoir_cave", entete, gr, (25, 3), [(26, 2, "escalier"), (3, 16, "fond"), (20, 11, "tonneaux")])


if __name__ == "__main__":
    domaine(); hall(); aile_ouest(); bureau(); aile_est(); serre(); etage(); grenier(); cave()
