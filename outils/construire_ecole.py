#!/usr/bin/env python3
"""Construit les cartes du PROLOGUE : l'École de Magie (cartes/ecole_*.txt).

Plans des salles : PROPOSITION de Claude (les fiches disent seulement que Xavier
enseigne à l'École de Magie et que les cinq élèves y étudient).
Le script vérifie que tous les points importants sont atteignables.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from construire_prison import Grille, ecrire, BLOQUANT  # noqa: E402

# objets propres à l'école (bureau, banc, grille, arbres, fontaine) : infranchissables
BLOQUANT.update(set("dgGAaFjJ"))


def classe():
    gr = Grille(18, 14, "m")
    for x in (2, 4, 13, 15):
        gr[x, 1] = "j"                    # fenêtres
    for x in (7, 8, 9, 10):
        gr[x, 1] = "J"                    # grand tableau noir
    gr[6, 1] = "t"
    gr[11, 1] = "t"
    for y in (2, 3, 4, 5):
        gr[1, y] = "e"                    # étagères le long du mur gauche
        gr[16, y] = "e"
    gr[8, 4] = "d"                        # bureau du professeur
    gr[9, 4] = "d"
    # rangées de bureaux d'élèves (les élèves sont assis juste derrière)
    for y in (7, 10):
        for x in (3, 4, 8, 9, 13, 14):
            gr[x, y] = "d"
    gr.rect(6, 6, 6, 12, "k")             # allée centrale (tapis)
    gr.rect(11, 6, 11, 12, "k")
    gr.rect(1, 13, 16, 13, "#")
    gr[9, 13] = "m"                       # porte vers le couloir
    entete = """
# École de Magie — 1. Salle de classe du professeur Xavier (PROLOGUE)
# Plan : PROPOSITION de Claude.
lieu: École de Magie — Salle de classe
theme ecole
ambiance poussiere
entree depart 9 3 bas
entree porte 9 12 haut
sortie 9 13 ecole_couloir classe
au_chargement prologue_debut
si_pas eleves_partis pnj kael P_KAEL 4 8 haut evenement parler_kael
si_pas eleves_partis pnj leo P_LEO 8 8 haut evenement parler_leo
si_pas eleves_partis pnj elina P_ELINA 13 8 haut evenement parler_elina
si_pas eleves_partis pnj noam P_NOAM 14 11 haut evenement parler_noam
si_pas eleves_partis pnj soren P_SOREN 3 11 haut evenement parler_soren
declencheur 9 12 prologue_sortie_classe
panneau 8 1 ecole_tableau_noir
panneau 9 1 ecole_tableau_noir
panneau 8 4 ecole_bureau_xavier
panneau 9 4 ecole_bureau_xavier
panneau 1 3 ecole_classe_etagere
panneau 16 3 ecole_classe_etagere_2
panneau 2 1 ecole_fenetre_classe
"""
    ecrire("ecole_classe", entete, gr, (9, 3),
           [(9, 13, "sortie"), (4, 8, "Kaël"), (8, 8, "Léo"), (13, 8, "Élina"),
            (14, 11, "Noam"), (3, 11, "Soren"), (1, 3, "étagère")])


def couloir():
    gr = Grille(26, 10, "M")
    gr.rect(1, 5, 24, 5, "k")             # long tapis central
    for x in (2, 6, 12, 19, 23):
        gr[x, 1] = "j"
    for x in (5, 9, 16, 20):
        gr[x, 1] = "t"
    for x in (8, 11, 17):
        gr[x, 1] = "q"                    # plaques et tableaux
    gr[4, 1] = "O"                        # porte de la salle de classe
    gr[14, 1] = "O"                       # porte de la bibliothèque
    gr[3, 3] = "s"
    gr[22, 3] = "s"
    gr[10, 3] = "S"                       # cristal de sauvegarde
    gr.rect(1, 9, 24, 9, "#")
    gr[13, 9] = "O"                       # vers la cour
    gr[1, 7] = "e"
    gr[24, 7] = "e"
    entete = """
# École de Magie — 2. Grand couloir (PROLOGUE)
# Plan : PROPOSITION de Claude.
lieu: École de Magie — Grand couloir
theme ecole
ambiance poussiere
entree classe 4 2 bas
entree bibliotheque 14 2 bas
entree cour 13 8 haut
sortie 4 1 ecole_classe porte
sortie 14 1 ecole_bibliotheque porte
sortie 13 9 ecole_cour ecole
au_chargement prologue_couloir
pnj eleve_c P_ELEVE 7 6 droite parler ecole_couloir_eleve_c
pnj eleve_d P_ELEVE 8 6 gauche parler ecole_couloir_eleve_d
pnj eleve_e P_ELEVE 20 3 bas parler ecole_couloir_eleve_e
panneau 8 1 ecole_plaque_promotions
panneau 11 1 ecole_affiche_sortie
panneau 17 1 ecole_reglement
panneau 3 3 ecole_statue_fondateur
panneau 22 3 ecole_statue_sage
panneau 1 7 ecole_vitrine_trophees
panneau 24 7 ecole_vitrine_objets
panneau 2 1 ecole_fenetre_couloir
"""
    ecrire("ecole_couloir", entete, gr, (13, 8),
           [(4, 1, "porte classe"), (14, 1, "porte bibliothèque"), (13, 9, "sortie cour"),
            (10, 3, "cristal"), (7, 6, "élève"), (20, 3, "élève")])


def bibliotheque():
    gr = Grille(20, 14, "m")
    for x in (3, 7, 12, 16):
        gr[x, 1] = "j"
    for x in (5, 14):
        gr[x, 1] = "t"
    gr[10, 1] = "q"
    # rayonnages (deux par deux, avec des allées)
    for y in (3, 4):
        for x in list(range(2, 7)) + list(range(13, 18)):
            gr[x, y] = "e"
    for y in (7, 8):
        for x in list(range(2, 7)) + list(range(13, 18)):
            gr[x, y] = "e"
    gr.rect(8, 3, 11, 10, "k")            # tapis de lecture au centre
    for x in (9, 10):
        gr[x, 5] = "d"
        gr[x, 8] = "d"
    gr.rect(1, 13, 18, 13, "#")
    gr[10, 13] = "m"
    gr[2, 11] = "c"                       # coffre dans le coin
    gr[17, 11] = "e"
    gr[18, 10] = "e"
    entete = """
# École de Magie — 3. Bibliothèque (PROLOGUE)
# Plan et livres : PROPOSITION de Claude. Le contenu des livres ne reprend que ce
# qui est établi dans les fiches et les règles validées.
lieu: École de Magie — Bibliothèque
theme ecole
ambiance poussiere
entree porte 10 12 haut
sortie 10 13 ecole_couloir bibliotheque
coffre bibliotheque 2 11 coffre_bibliotheque Marque-page doré
pnj eleve_f P_ELEVE 9 6 haut parler ecole_biblio_eleve_f
panneau 3 4 livre_couleurs_magie
panneau 5 4 livre_histoire_ecole
panneau 14 4 livre_prison_ames
panneau 16 4 livre_anges_demons
panneau 3 8 livre_disciplines
panneau 5 8 livre_sceaux
panneau 14 8 livre_teleportation
panneau 16 8 livre_ombres
panneau 10 1 ecole_plaque_bibliotheque
panneau 17 11 livre_recettes
"""
    ecrire("ecole_bibliotheque", entete, gr, (10, 12),
           [(10, 13, "sortie"), (2, 11, "coffre"), (3, 4, "livre"), (16, 8, "livre"),
            (9, 6, "élève")])


def cour():
    gr = Grille(26, 20, ".")
    # façade de l'école en haut
    for x in (3, 6, 9, 16, 19, 22):
        gr[x, 1] = "j"
    for x in (11, 15):
        gr[x, 1] = "t"
    gr[13, 1] = "O"                       # porte de l'école
    # allée centrale et tour de la fontaine
    gr.rect(12, 2, 14, 17, ",")
    gr.rect(9, 7, 17, 12, ",")
    gr[12, 9] = "F"; gr[13, 9] = "F"
    gr[12, 10] = "F"; gr[13, 10] = "F"
    # arbres (haut 'a', bas 'A')
    for (x, y) in ((3, 4), (7, 4), (19, 4), (23, 4), (3, 13), (22, 13), (6, 16), (19, 16)):
        gr[x, y] = "a"
        gr[x, y + 1] = "A"
    for (x, y) in ((10, 4), (16, 4), (10, 15), (16, 15)):
        gr[x, y] = "g"                    # bancs
    for (x, y) in ((2, 8), (3, 8), (4, 9), (21, 8), (22, 9), (23, 8), (8, 14), (17, 14),
                   (5, 11), (20, 11), (9, 2), (17, 2)):
        gr[x, y] = "f"
    for (x, y) in ((1, 2), (24, 2), (1, 17), (24, 17)):
        gr[x, y] = "b"
    # grande grille de l'école en bas
    for x in range(1, 25):
        gr[x, 18] = "G"
    gr.rect(12, 18, 14, 18, ",")          # le portail ouvert
    entete = """
# École de Magie — 4. Cour de l'école (PROLOGUE)
# Plan : PROPOSITION de Claude.
lieu: École de Magie — Cour
theme ecole
exterieur
entree ecole 13 2 bas
sortie 13 1 ecole_couloir cour
au_chargement prologue_cour
declencheur 12 17 prologue_portail
declencheur 13 17 prologue_portail
declencheur 14 17 prologue_portail
pnj eleve_g P_ELEVE 5 7 droite parler ecole_cour_eleve_g
pnj eleve_h P_ELEVE 20 13 gauche parler ecole_cour_eleve_h
panneau 12 9 ecole_fontaine
panneau 13 10 ecole_fontaine
panneau 10 4 ecole_banc
panneau 13 18 ecole_portail
"""
    ecrire("ecole_cour", entete, gr, (13, 2),
           [(13, 1, "porte"), (13, 17, "portail"), (12, 9, "fontaine"), (5, 7, "élève"),
            (20, 13, "élève")])


if __name__ == "__main__":
    classe()
    couloir()
    bibliotheque()
    cour()
