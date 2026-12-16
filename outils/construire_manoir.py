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
from construire_prison import Grille, BLOQUANT  # noqa: E402
from construire_prison import ecrire as ecrire_carte  # noqa: E402

BLOQUANT.update(set("dgGAaFjJLlTnrzvuoiyQ"))

# Cachettes : numérotées dans l'ordre de construction. Au début de chaque session, le
# jeu en tire une au hasard (1 à cachettes_total) : c'est là qu'Angel se cache.
CACHETTES = []      # (num, carte, x, y, description)
_A_ECRIRE = []
_carte_en_cours = [""]


def etiquettes(pieces, cachettes):
    """cachettes : liste de (x, y, description, scène affichée si Angel n'y est pas)."""
    l = ["# piece: %s ; %d ; %d" % p for p in pieces]
    for (x, y, desc, scene) in cachettes:
        n = len(CACHETTES) + 1
        CACHETTES.append((n, _carte_en_cours[0], x, y, desc))
        l.append("# cachette: %d ; %d ; %d ; %s" % (n, x, y, desc))
        l.append("cachette %d %d %d %s" % (n, x, y, scene))
    l.append("cachettes_total @TOTAL@")
    return "\n".join(l)


def ecrire(nom, entete, gr, depart, cibles):
    """Écriture différée : le nombre total de cachettes n'est connu qu'à la fin."""
    for (n, carte, x, y, desc) in CACHETTES:
        if carte == nom:
            assert gr[x, y] in BLOQUANT, "%s : cachette %d en (%d,%d) sur une case libre" % (nom, n, x, y)
            cibles = cibles + [(x, y, "cachette %d" % n)]
    _A_ECRIRE.append((nom, entete, gr, depart, cibles))


def carte(nom):
    _carte_en_cours[0] = nom


# ---------------------------------------------------------------------------
def domaine():
    carte("manoir_domaine")
    gr = Grille(32, 28, ".")
    for x in (3, 6, 9, 12, 19, 22, 25, 28):
        gr[x, 1] = "j"
    gr[15, 1] = "O"; gr[16, 1] = "O"                 # porte d'entrée
    gr.rect(14, 2, 17, 25, ",")                      # allée principale
    gr.rect(0, 13, 31, 14, ",")                      # allée transversale (remise / labyrinthe)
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
              ("Vers la remise", 3, 15), ("Vers le labyrinthe", 28, 15),
              ("Arrivée (téléportation)", 15, 25)]
    entete = """
# Maison d'Angel — 1. Le domaine (extérieur)
# PROPOSITION de Claude, à valider. Arrivée par la Carte de Téléportation.
%s
lieu: Maison d'Angel — Le domaine
exterieur
entree arrivee 15 22 haut
entree maison 15 2 bas
entree remise 1 13 droite
entree labyrinthe 30 13 gauche
sortie 0 13 manoir_remise domaine
sortie 0 14 manoir_remise domaine
sortie 31 13 manoir_labyrinthe domaine
sortie 31 14 manoir_labyrinthe domaine
sortie 15 1 manoir_hall domaine
sortie 16 1 manoir_hall domaine
# Arrivée du groupe (chapitre 1, scène validée par DidiKaria le 7/12)
au_chargement maison_arrivee
# APERÇU depuis la Zone de test uniquement : le cercle y ramène
si demo_intro sortie 15 24 demo manoir
si demo_intro sortie 16 24 demo manoir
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
    carte("manoir_hall")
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
    cachettes = [(28, 21, "dans l'armoire près de l'escalier de la cave", "maison_cachette_hall")]
    pieces = [("Grand hall", 15, 14), ("Grand escalier (vers l'étage)", 15, 3),
              ("Vers l'aile ouest", 2, 12), ("Vers l'aile est", 29, 12),
              ("Escalier de la cave", 29, 21)]
    entete = """
# Maison d'Angel — 2. Le grand hall (rez-de-chaussée)
# PROPOSITION de Claude, à valider.
%s
lieu: Maison d'Angel — Grand hall
theme manoir
# Départ : Elior pousse la porte d'entrée et rejoint le groupe (validé le 7/12)
si maison_salon_fini si_pas maison_depart_fini au_chargement maison_hall_elior
si maison_salon_fini si_pas maison_depart_fini pnj elior P_ELIOR 15 22 haut
si maison_salon_fini si_pas maison_depart_fini declencheur 12 21 maison_depart
si maison_salon_fini si_pas maison_depart_fini declencheur 13 21 maison_depart
si maison_salon_fini si_pas maison_depart_fini declencheur 14 21 maison_depart
si maison_salon_fini si_pas maison_depart_fini declencheur 15 21 maison_depart
si maison_salon_fini si_pas maison_depart_fini declencheur 16 21 maison_depart
si maison_salon_fini si_pas maison_depart_fini declencheur 17 21 maison_depart
si maison_salon_fini si_pas maison_depart_fini declencheur 18 21 maison_depart
si maison_salon_fini si_pas maison_depart_fini declencheur 19 21 maison_depart
entree domaine 15 22 haut
entree chapitre2 15 20 haut
entree chapitre2_fin 15 20 haut
si chapitre_2 si_pas ch2_chaos_fini au_chargement ch2_ouverture
si chapitre_2 si_pas ch2_chaos_fini pnj chaos P_CHAOS 15 16 bas
si chapitre_2_fini si_pas chapitre_3 au_chargement c3_debut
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
""" % etiquettes(pieces, cachettes)
    ecrire("manoir_hall", entete, gr, (15, 22),
           [(15, 2, "escalier"), (0, 11, "aile ouest"), (31, 11, "aile est"), (30, 21, "cave"),
            (9, 20, "cristal")])


def aile_ouest():
    carte("manoir_aile_ouest")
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
    gr[26, 23] = "O"; gr[27, 23] = "O"               # vers la bibliothèque
    pieces = [("Grand salon", 10, 6), ("Salle de musique", 10, 16), ("Galerie", 27, 12),
              ("Vers la bibliothèque", 27, 21),
              ("Vers le bureau d'Angel", 27, 2)]
    cachettes = [(6, 1, "derrière les grands rideaux du salon", "maison_cachette_rideaux"),
                 (6, 15, "derrière le piano", "maison_cachette_piano"),
                 (19, 6, "dans l'armoire du salon", "maison_cachette_armoire_salon")]
    entete = """
# Maison d'Angel — 3. Aile ouest : grand salon, salle de musique, galerie
# PROPOSITION de Claude, à valider.
%s
lieu: Maison d'Angel — Aile ouest
theme manoir
# Pendant le tête-à-tête : Xavier et les élèves attendent au salon (PROPOSITION)
si maison_teteatete_fini si_pas maison_salon_fini au_chargement maison_salon
si maison_teteatete_fini si_pas maison_salon_fini pnj kael P_KAEL 7 4 droite
si maison_teteatete_fini si_pas maison_salon_fini pnj soren P_SOREN 13 4 gauche
si maison_teteatete_fini si_pas maison_salon_fini pnj elina P_ELINA 8 7 haut
si maison_teteatete_fini si_pas maison_salon_fini pnj leo P_LEO 12 7 haut
si maison_teteatete_fini si_pas maison_salon_fini pnj noam P_NOAM 15 6 gauche
si maison_teteatete_fini si_pas maison_salon_fini pnj seth P_SETH 21 7 gauche
si maison_teteatete_fini si_pas maison_salon_fini pnj angel P_ANGEL_ANGE 22 7 gauche
entree salon 10 3 bas
entree hall 30 11 gauche
entree bureau 26 2 bas
entree bibliotheque 26 22 haut
sortie 26 23 manoir_bibliotheque galerie
sortie 27 23 manoir_bibliotheque galerie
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
panneau 1 16 maison_partitions
panneau 24 1 maison_galerie_tableau_1
panneau 29 1 maison_galerie_tableau_2
panneau 24 7 maison_galerie_statue
panneau 29 15 maison_galerie_statue_2
""" % etiquettes(pieces, cachettes)
    ecrire("manoir_aile_ouest", entete, gr, (30, 11),
           [(26, 1, "bureau"), (31, 11, "hall"), (5, 15, "piano"), (10, 1, "cheminée"),
            (1, 16, "partitions")])


def bureau():
    carte("manoir_bureau")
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
    cachettes = [(21, 12, "entre les rayonnages, au fond du bureau", "maison_cachette_bureau")]
    entete = """
# Maison d'Angel — 4. Le bureau d'Angel
# Demandé par DidiKaria : les livres liés aux pouvoirs d'Angel et l'accès au
# laboratoire (on y aura accès plus tard : porte scellée). Plan : PROPOSITION.
%s
lieu: Maison d'Angel — Bureau
theme manoir
# Tête-à-tête Seth / Angel (scène validée par DidiKaria le 7/12)
si maison_angel_trouve si_pas maison_teteatete_fini au_chargement maison_teteatete
si maison_angel_trouve si_pas maison_teteatete_fini pnj seth P_SETH 12 11 droite
si maison_angel_trouve si_pas maison_teteatete_fini pnj angel P_ANGEL_ANGE 14 11 gauche
entree teteatete 13 11 haut
ambiance poussiere
entree galerie 13 18 haut
sortie 13 19 manoir_aile_ouest bureau
sortie 14 19 manoir_aile_ouest bureau
si_pas labo_ouvert panneau 25 1 maison_porte_laboratoire
si labo_ouvert tuile 25 1 O
si labo_ouvert sortie 25 1 labo1_escalier bureau
entree labo 25 2 bas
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
    carte("manoir_aile_est")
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
    gr[3, 1] = "O"; gr[4, 1] = "O"                   # vers la salle de bal
    gr[20, 23] = "O"; gr[21, 23] = "O"               # vers l'aile de service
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
              ("Vers la salle de bal", 4, 3), ("Vers l'aile de service", 21, 21),
              ("Vers la serre", 30, 18)]
    cachettes = [(29, 14, "derrière les tonneaux de la cuisine", "maison_cachette_cuisine"),
                 (30, 8, "dans le buffet de la salle à manger", "maison_cachette_buffet")]
    entete = """
# Maison d'Angel — 5. Aile est : salle à manger, cuisine, galerie
# PROPOSITION de Claude, à valider.
%s
lieu: Maison d'Angel — Aile est
theme manoir
entree hall 1 11 droite
entree serre 30 17 gauche
entree bal 3 2 bas
entree service 20 22 haut
sortie 3 1 manoir_salle_bal galerie
sortie 4 1 manoir_salle_bal galerie
sortie 20 23 manoir_service cuisine
sortie 21 23 manoir_service cuisine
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
    carte("manoir_serre")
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
    cachettes = [(20, 6, "au milieu des grandes plantes de la serre", "maison_cachette_serre")]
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
    carte("manoir_etage")
    gr = Grille(32, 28, "m")
    # couloirs
    gr.rect(0, 13, 31, 14, "k")                      # (salle d'armes / terrasse aux bouts)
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
              ("Couloir de l'étage", 9, 14), ("← Salle d'armes", 4, 13), ("Terrasse →", 27, 13), ("Chambre d'amis", 7, 17), ("Chambre d'amis", 24, 17),
              ("Petit salon", 7, 23), ("Escalier du grenier", 28, 23), ("Vers le hall", 15, 24)]
    cachettes = [(27, 6, "dans le dressing, derrière les rangées d'armoires", "maison_cachette_dressing"),
                 (16, 4, "derrière le grand lit de la chambre", "maison_cachette_lit"),
                 (12, 16, "dans l'armoire d'une chambre d'amis", "maison_cachette_chambre_amis"),
                 (4, 4, "derrière la baignoire", "maison_cachette_baignoire")]
    entete = """
# Maison d'Angel — 7. L'étage : chambres, dressing, salle de bain, petit salon
# PROPOSITION de Claude, à valider.
%s
lieu: Maison d'Angel — Étage
theme manoir
entree hall 15 24 haut
entree grenier 27 24 gauche
entree armes 1 13 droite
entree terrasse 30 13 gauche
sortie 0 13 manoir_salle_armes etage
sortie 0 14 manoir_salle_armes etage
sortie 31 13 manoir_terrasse etage
sortie 31 14 manoir_terrasse etage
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
    carte("manoir_grenier")
    gr = Grille(32, 18, "m")
    for x in (6, 16, 26):
        gr[x, 1] = "j"
    gr.rect(1, 15, 2, 16, "Y")
    gr[31, 14] = "m"; gr[31, 15] = "m"               # escalier de la tour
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
    pieces = [("Grenier", 15, 9), ("Vers la tour", 28, 14)]
    cachettes = [(29, 12, "au fond du grenier, derrière une vieille armoire", "maison_cachette_grenier"),
                 (18, 7, "sous le drap blanc de la statue du grenier", "maison_cachette_drap")]
    entete = """
# Maison d'Angel — 8. Le grenier
# PROPOSITION de Claude, à valider.
%s
lieu: Maison d'Angel — Grenier
theme manoir
ambiance poussiere
entree etage 3 15 droite
entree observatoire 30 14 gauche
sortie 31 14 manoir_observatoire grenier
sortie 31 15 manoir_observatoire grenier
sortie 1 16 manoir_etage grenier
sortie 2 16 manoir_etage grenier
panneau 4 3 maison_caisses_grenier
panneau 8 6 maison_armoire_grenier
panneau 26 4 maison_tonneau_grenier
panneau 1 4 maison_livres_grenier
panneau 30 9 maison_cadres_grenier
panneau 16 1 maison_lucarne
""" % etiquettes(pieces, cachettes)
    ecrire("manoir_grenier", entete, gr, (3, 15),
           [(1, 16, "escalier"), (18, 6, "fond du grenier"), (29, 12, "armoire"), (27, 15, "tonneau")])


def cave():
    carte("manoir_cave")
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
    gr[29, 10] = ","; gr[29, 11] = ","               # vers la salle d'entraînement
    pieces = [("Cave", 13, 12), ("Escalier vers le hall", 26, 4), ("Vers l'entraînement", 26, 12)]
    cachettes = [(21, 10, "entre les rangées de tonneaux de la cave", "maison_cachette_cave")]
    entete = """
# Maison d'Angel — 9. La cave
# PROPOSITION de Claude, à valider.
%s
lieu: Maison d'Angel — Cave
ambiance poussiere
entree hall 25 3 gauche
entree entrainement 28 10 gauche
sortie 29 10 manoir_entrainement cave
sortie 29 11 manoir_entrainement cave
sortie 26 2 manoir_hall cave
sortie 27 2 manoir_hall cave
panneau 3 5 maison_tonneaux_cave
panneau 18 10 maison_tonneaux_cave_2
panneau 1 9 maison_bouteilles
panneau 28 9 maison_caisses_cave
panneau 13 2 maison_statue_cave
""" % etiquettes(pieces, cachettes)
    ecrire("manoir_cave", entete, gr, (25, 3), [(26, 2, "escalier"), (3, 16, "fond"), (20, 11, "tonneaux")])


# ---------------------------------------------------------------------------
# v0.12 : encore plus de pièces (demande de DidiKaria du 6 décembre 2026)
# ---------------------------------------------------------------------------
def bibliotheque():
    carte("manoir_bibliotheque")
    gr = Grille(30, 24, "m")
    for x in (3, 7, 22, 26):
        gr[x, 1] = "j"
    gr[10, 1] = "Q"; gr[19, 1] = "Q"; gr[28, 1] = "i"; gr[12, 1] = "t"; gr[17, 1] = "t"
    gr[14, 1] = "O"; gr[15, 1] = "O"
    gr.rect(13, 2, 16, 22, "k")                      # allée centrale
    for y in (5, 9, 13, 17):                         # rangées de rayonnages
        for x in list(range(3, 11)) + list(range(19, 27)):
            gr[x, y] = "e"
    for y in range(3, 20):
        gr[1, y] = "e"
        gr[28, y] = "e"
    gr.rect(5, 20, 8, 20, "T"); gr.rect(21, 20, 24, 20, "T")    # tables de lecture
    gr[3, 21] = "s"                                  # globe
    gr[26, 21] = "v"; gr[11, 21] = "v"; gr[18, 21] = "v"
    pieces = [("Grande bibliothèque", 14, 11), ("Tables de lecture", 6, 22)]
    cachettes = [(10, 13, "derrière le dernier rayonnage de la bibliothèque", "maison_cachette_biblio"),
                 (22, 20, "sous la grande table de lecture", "maison_cachette_table_lecture")]
    entete = """
# Maison d'Angel — 10. La grande bibliothèque
# PROPOSITION de Claude, à valider.
%s
lieu: Maison d'Angel — Bibliothèque
theme manoir
ambiance poussiere
entree galerie 14 2 bas
sortie 14 1 manoir_aile_ouest bibliotheque
sortie 15 1 manoir_aile_ouest bibliotheque
panneau 4 5 maison_biblio_histoire
panneau 20 9 maison_biblio_contes
panneau 25 17 maison_biblio_atlas
panneau 4 17 maison_biblio_langues
panneau 1 10 maison_biblio_registres
panneau 3 21 maison_biblio_globe
panneau 6 20 maison_biblio_table
panneau 28 1 maison_biblio_cheminee
panneau 10 1 maison_biblio_tableau
""" % etiquettes(pieces, cachettes)
    ecrire("manoir_bibliotheque", entete, gr, (14, 2),
           [(14, 1, "sortie"), (4, 5, "livres"), (25, 17, "atlas"), (3, 21, "globe")])


def salle_bal():
    carte("manoir_salle_bal")
    gr = Grille(32, 22, "M")
    for x in (2, 6, 25, 29):
        gr[x, 1] = "j"
    gr[9, 1] = "t"; gr[22, 1] = "t"; gr[15, 1] = "Q"; gr[16, 1] = "Q"
    gr.rect(9, 2, 22, 4, "m")                        # estrade
    gr[11, 3] = "z"; gr[12, 3] = "z"                 # piano de la scène
    gr[20, 3] = "s"
    for x in range(4, 28, 4):                        # colonnades
        gr[x, 7] = "p"; gr[x, 16] = "p"
    for (x, y) in ((2, 9), (2, 13), (29, 9), (29, 13)):
        gr[x, y] = "s"                               # statues dans les alcôves
    for (x, y) in ((1, 2), (30, 2), (1, 19), (30, 19)):
        gr[x, y] = "v"
    gr.rect(13, 9, 18, 14, "k")
    gr[15, 21] = "O"; gr[16, 21] = "O"
    pieces = [("Salle de bal", 15, 11), ("Estrade", 16, 2)]
    cachettes = [(12, 3, "derrière le piano de la scène", "maison_cachette_scene"),
                 (29, 13, "derrière une statue d'alcôve", "maison_cachette_alcove")]
    entete = """
# Maison d'Angel — 11. La salle de bal
# PROPOSITION de Claude, à valider.
%s
lieu: Maison d'Angel — Salle de bal
theme manoir
entree galerie 15 20 haut
sortie 15 21 manoir_aile_est bal
sortie 16 21 manoir_aile_est bal
panneau 11 3 maison_bal_piano
panneau 20 3 maison_bal_statue_scene
panneau 2 9 maison_bal_alcove
panneau 4 7 maison_bal_colonne
panneau 15 1 maison_bal_tableaux
panneau 16 1 maison_bal_tableaux
panneau 2 1 maison_bal_fenetre
""" % etiquettes(pieces, cachettes)
    ecrire("manoir_salle_bal", entete, gr, (15, 20),
           [(15, 21, "sortie"), (11, 3, "piano"), (2, 9, "alcôve")])


def service():
    carte("manoir_service")
    gr = Grille(28, 20, ",")
    gr.mur(9, 2, 9, 18); gr.mur(18, 2, 18, 18)
    gr.mur(1, 11, 8, 11); gr.mur(19, 11, 26, 11)
    gr[9, 6] = ","; gr[9, 15] = ","; gr[18, 6] = ","; gr[18, 15] = ","
    gr[13, 1] = "O"; gr[14, 1] = "O"
    gr[4, 1] = "j"; gr[23, 1] = "j"; gr[11, 1] = "t"; gr[16, 1] = "t"; gr[13, 18] = "v"
    # buanderie
    gr[2, 4] = "u"; gr[3, 4] = "u"                   # bacs à laver
    gr[2, 8] = "o"; gr[3, 8] = "o"; gr[7, 4] = "X"; gr[7, 5] = "X"
    # réserve
    for x in range(2, 8):
        gr[x, 13] = "e"
    gr[2, 17] = "X"; gr[3, 17] = "X"; gr[7, 17] = "o"
    # couloir central
    gr.rect(12, 7, 15, 7, "T")
    # lingerie
    for x in range(20, 26):
        gr[x, 4] = "r"
        gr[x, 8] = "r"
    gr[20, 4] = ","                                  # passage
    gr[25, 8] = ","
    # chambre de service
    gr[24, 13] = "L"; gr[24, 14] = "l"; gr[20, 13] = "r"; gr[26, 17] = "v"; gr[20, 17] = "X"
    pieces = [("Buanderie", 5, 6), ("Réserve", 5, 15), ("Couloir de service", 13, 13),
              ("Lingerie", 22, 6), ("Chambre de service", 22, 16)]
    cachettes = [(22, 8, "dans la lingerie, entre les armoires à linge", "maison_cachette_lingerie"),
                 (3, 8, "derrière les paniers de la buanderie", "maison_cachette_buanderie")]
    entete = """
# Maison d'Angel — 12. L'aile de service : buanderie, réserve, lingerie, chambre de service
# PROPOSITION de Claude, à valider.
%s
lieu: Maison d'Angel — Aile de service
theme manoir
entree cuisine 13 2 bas
sortie 13 1 manoir_aile_est service
sortie 14 1 manoir_aile_est service
panneau 2 4 maison_service_bacs
panneau 2 8 maison_service_paniers
panneau 4 13 maison_service_reserve
panneau 12 7 maison_service_table
panneau 21 4 maison_service_linge
panneau 24 13 maison_service_lit
panneau 7 4 maison_service_caisses
""" % etiquettes(pieces, cachettes)
    ecrire("manoir_service", entete, gr, (13, 2),
           [(13, 1, "sortie"), (2, 4, "bacs"), (4, 13, "réserve"), (21, 4, "linge"), (24, 13, "lit")])


def remise():
    carte("manoir_remise")
    gr = Grille(24, 18, ",")
    gr[4, 1] = "j"; gr[12, 1] = "t"; gr[19, 1] = "j"
    gr[23, 8] = ","; gr[23, 9] = ","
    for y in range(3, 15):
        gr[1, y] = "e"                               # outils
    for (x, y) in ((4, 4), (5, 4), (4, 5), (9, 3), (10, 3), (5, 12), (6, 12), (5, 13), (14, 14),
                   (15, 14), (19, 4), (20, 4)):
        gr[x, y] = "X"
    for (x, y) in ((8, 8), (9, 8), (14, 5), (17, 11), (18, 11), (21, 14)):
        gr[x, y] = "o"
    gr[12, 9] = "g"; gr[16, 7] = "s"
    pieces = [("Remise", 12, 12)]
    cachettes = [(6, 12, "derrière les caisses empilées de la remise", "maison_cachette_remise")]
    entete = """
# Maison d'Angel — 13. La remise (dans le jardin)
# PROPOSITION de Claude, à valider.
%s
lieu: Maison d'Angel — Remise
ambiance poussiere
entree domaine 22 8 gauche
sortie 23 8 manoir_domaine remise
sortie 23 9 manoir_domaine remise
panneau 1 8 maison_remise_outils
panneau 4 4 maison_remise_caisses
panneau 8 8 maison_remise_tonneaux
panneau 16 7 maison_remise_statue
panneau 12 9 maison_remise_etabli
""" % etiquettes(pieces, cachettes)
    ecrire("manoir_remise", entete, gr, (22, 8),
           [(23, 8, "sortie"), (1, 8, "outils"), (16, 7, "statue")])


def labyrinthe():
    """Labyrinthe de haies généré (graine fixe : toujours le même)."""
    import random
    carte("manoir_labyrinthe")
    rnd = random.Random(1717)
    W, H = 31, 31
    gr = Grille(W, H, "b")
    cellules_x = list(range(1, W - 1, 2))            # 1, 3, ..., 29
    cellules_y = list(range(2, H - 2, 2))            # 2, 4, ..., 28
    depart = (1, 16)
    vus = {depart}
    pile = [depart]
    gr[depart] = "."
    while pile:
        x, y = pile[-1]
        voisins = [(x + dx, y + dy) for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2))
                   if (x + dx) in cellules_x and (y + dy) in cellules_y and (x + dx, y + dy) not in vus]
        if not voisins:
            pile.pop()
            continue
        nx, ny = rnd.choice(voisins)
        gr[(x + nx) // 2, (y + ny) // 2] = "."
        gr[nx, ny] = "."
        vus.add((nx, ny))
        pile.append((nx, ny))
    gr.rect(12, 13, 18, 19, ".")                     # clairière centrale
    gr.rect(14, 15, 16, 17, "f")
    gr[15, 16] = "s"
    gr[13, 14] = "g"; gr[17, 18] = "g"
    gr[0, 16] = "."
    # impasse la plus lointaine : une petite statue (cachette)
    from collections import deque
    dist = {depart: 0}
    f = deque([depart])
    while f:
        x, y = f.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if 0 <= n[0] < W and 0 <= n[1] < H and n not in dist and gr[n] not in BLOQUANT:
                dist[n] = dist[(x, y)] + 1
                f.append(n)
    impasses = [c for c in dist if c[0] in cellules_x and c[1] in cellules_y
                and sum(gr[c[0] + dx, c[1] + dy] not in BLOQUANT
                        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))) == 1]
    loin = max(impasses, key=lambda c: dist[c])
    gr[loin] = "v"
    pieces = [("Labyrinthe de haies", 15, 12), ("Clairière", 15, 20)]
    cachettes = [(15, 16, "derrière la statue, au centre du labyrinthe", "maison_cachette_labyrinthe"),
                 (loin[0], loin[1], "au fond de l'impasse la plus lointaine du labyrinthe",
                  "maison_cachette_impasse")]
    entete = """
# Maison d'Angel — 14. Le labyrinthe de haies
# PROPOSITION de Claude, à valider. Généré par outils/construire_manoir.py (graine fixe).
%s
lieu: Maison d'Angel — Labyrinthe
exterieur
ambiance petales
entree domaine 1 16 droite
sortie 0 16 manoir_domaine labyrinthe
panneau 13 14 maison_laby_banc
panneau 17 18 maison_laby_banc
""" % etiquettes(pieces, cachettes)
    ecrire("manoir_labyrinthe", entete, gr, (1, 16), [(0, 16, "sortie"), (13, 14, "banc")])


def observatoire():
    carte("manoir_observatoire")
    gr = Grille(20, 18, "m")
    for x in (2, 5, 8, 11, 14, 17):
        gr[x, 1] = "j"
    gr[0, 14] = "m"; gr[0, 15] = "m"
    gr.rect(7, 4, 13, 9, "k")
    gr[10, 6] = "s"                                  # le grand télescope
    gr[3, 5] = "d"; gr[4, 5] = "d"                   # table des cartes du ciel
    for y in range(3, 12):
        gr[18, y] = "e"
    gr[16, 14] = "s"                                 # sphère armillaire
    gr[2, 10] = "v"; gr[17, 2] = "v"
    gr[12, 13] = "X"
    pieces = [("Observatoire (tour)", 10, 12)]
    cachettes = [(10, 6, "derrière le grand télescope", "maison_cachette_telescope")]
    entete = """
# Maison d'Angel — 15. L'observatoire, en haut de la tour
# PROPOSITION de Claude, à valider.
%s
lieu: Maison d'Angel — Observatoire
theme manoir
entree grenier 1 14 droite
sortie 0 14 manoir_grenier observatoire
sortie 0 15 manoir_grenier observatoire
panneau 3 5 maison_obs_cartes
panneau 4 5 maison_obs_journal
panneau 18 6 maison_obs_livres
panneau 16 14 maison_obs_sphere
panneau 8 1 maison_obs_fenetre
panneau 12 13 maison_obs_caisse
""" % etiquettes(pieces, cachettes)
    ecrire("manoir_observatoire", entete, gr, (1, 14),
           [(0, 14, "sortie"), (3, 5, "cartes"), (18, 6, "livres"), (16, 14, "sphère")])


def salle_armes():
    carte("manoir_salle_armes")
    gr = Grille(28, 20, "m")
    gr[27, 9] = "k"; gr[27, 10] = "k"
    gr.rect(3, 9, 26, 10, "k")
    for x in (5, 9, 18, 22):
        gr[x, 1] = "Q"
    gr[13, 1] = "t"; gr[14, 1] = "t"; gr[2, 1] = "j"; gr[25, 1] = "j"
    for x in range(3, 25, 3):
        gr[x, 3] = "s"                               # armures
        gr[x, 16] = "s"
    for y in range(3, 17):
        gr[1, y] = "e"                               # râteliers
    gr.rect(11, 12, 16, 13, "T")                     # table de stratégie
    gr[26, 3] = "v"; gr[26, 17] = "v"
    pieces = [("Salle d'armes", 13, 6), ("Table de stratégie", 13, 15)]
    cachettes = [(12, 16, "derrière une armure de la salle d'armes", "maison_cachette_armure")]
    entete = """
# Maison d'Angel — 16. La salle d'armes (étage, aile ouest)
# PROPOSITION de Claude, à valider.
%s
lieu: Maison d'Angel — Salle d'armes
theme manoir
entree etage 26 9 gauche
sortie 27 9 manoir_etage armes
sortie 27 10 manoir_etage armes
panneau 3 3 maison_armes_armure
panneau 21 16 maison_armes_armure_2
panneau 1 8 maison_armes_epees
panneau 1 14 maison_armes_boucliers
panneau 13 12 maison_armes_table
panneau 5 1 maison_armes_trophee
""" % etiquettes(pieces, cachettes)
    ecrire("manoir_salle_armes", entete, gr, (26, 9),
           [(27, 9, "sortie"), (3, 3, "armure"), (13, 12, "table"), (1, 14, "boucliers")])


def terrasse():
    carte("manoir_terrasse")
    gr = Grille(28, 18, ",")
    for x in range(2, 27, 4):
        gr[x, 1] = "j"
    gr[0, 8] = ","; gr[0, 9] = ","
    gr.rect(1, 16, 26, 16, "G")                      # balustrade
    for (x0, y0) in ((3, 4), (21, 4), (3, 12), (21, 12)):
        gr.rect(x0, y0, x0 + 3, y0 + 1, ".")         # jardinières
        gr[x0 + 1, y0] = "a"; gr[x0 + 1, y0 + 1] = "A"
    for (x, y) in ((13, 8), (14, 8), (13, 9), (14, 9)):
        gr[x, y] = "F"
    for (x, y) in ((9, 3), (18, 3), (9, 14), (18, 14), (26, 2)):
        gr[x, y] = "v"
    gr[11, 12] = "g"; gr[16, 12] = "g"; gr[11, 5] = "s"; gr[16, 5] = "s"
    pieces = [("Terrasse (toit de l'aile est)", 14, 12)]
    cachettes = [(18, 3, "derrière les grands pots de la terrasse", "maison_cachette_terrasse")]
    entete = """
# Maison d'Angel — 17. La terrasse, sur le toit de l'aile est
# PROPOSITION de Claude, à valider.
%s
lieu: Maison d'Angel — Terrasse
theme ecole
exterieur
entree etage 1 8 droite
sortie 0 8 manoir_etage terrasse
sortie 0 9 manoir_etage terrasse
panneau 13 8 maison_terrasse_fontaine
panneau 14 9 maison_terrasse_fontaine
panneau 8 16 maison_terrasse_vue
panneau 20 16 maison_terrasse_vue
panneau 11 12 maison_terrasse_banc
panneau 11 5 maison_terrasse_statue
""" % etiquettes(pieces, cachettes)
    ecrire("manoir_terrasse", entete, gr, (1, 8),
           [(0, 8, "sortie"), (13, 8, "fontaine"), (8, 16, "vue")])


def entrainement():
    carte("manoir_entrainement")
    gr = Grille(28, 20, ",")
    for x in (4, 10, 17, 23):
        gr[x, 1] = "t"
    gr[0, 9] = ","; gr[0, 10] = ","
    gr.rect(11, 7, 16, 12, "R")                      # cercle d'entraînement
    gr.rect(12, 8, 15, 11, ",")
    for (x, y) in ((8, 5), (19, 5), (8, 14), (19, 14)):
        gr[x, y] = "p"
    for (x, y) in ((22, 8), (22, 11), (5, 16), (24, 3)):
        gr[x, y] = "s"                               # mannequins
    for y in range(3, 8):
        gr[26, y] = "e"
    gr[24, 16] = "X"; gr[25, 16] = "X"; gr[25, 15] = "X"; gr[3, 3] = "o"; gr[4, 3] = "o"
    pieces = [("Salle d'entraînement (sous-sol)", 13, 15)]
    cachettes = [(25, 15, "derrière les caisses de la salle d'entraînement", "maison_cachette_entrainement")]
    entete = """
# Maison d'Angel — 18. La salle d'entraînement (sous-sol)
# PROPOSITION de Claude, à valider.
%s
lieu: Maison d'Angel — Salle d'entraînement
ambiance ames
entree cave 1 9 droite
sortie 0 9 manoir_cave entrainement
sortie 0 10 manoir_cave entrainement
panneau 11 7 maison_entr_cercle
panneau 16 12 maison_entr_cercle
panneau 22 8 maison_entr_mannequin
panneau 22 11 maison_entr_mannequin_2
panneau 26 5 maison_entr_armes
panneau 8 5 maison_entr_pilier
""" % etiquettes(pieces, cachettes)
    ecrire("manoir_entrainement", entete, gr, (1, 9),
           [(0, 9, "sortie"), (11, 7, "cercle"), (22, 8, "mannequin"), (26, 5, "armes")])


if __name__ == "__main__":
    for f in (domaine, hall, aile_ouest, bureau, aile_est, serre, etage, grenier, cave,
              bibliotheque, salle_bal, service, remise, labyrinthe, observatoire, salle_armes,
              terrasse, entrainement):
        f()
    for (nom, entete, gr, depart, cibles) in _A_ECRIRE:
        ecrire_carte(nom, entete.replace("@TOTAL@", str(len(CACHETTES))), gr, depart, cibles)
    print("%d cartes, %d cachettes" % (len(_A_ECRIRE), len(CACHETTES)))
