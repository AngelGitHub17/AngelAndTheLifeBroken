#!/usr/bin/env python3
"""Construit les cartes de la prison des âmes (cartes/prison_*.txt).

Ce script sert à dessiner les grandes cartes sans erreur de largeur, et vérifie
que tous les points importants sont atteignables. Les fichiers produits restent
de simples fichiers texte, modifiables ensuite à la main ou avec l'éditeur.
"""
import os
from collections import deque

ICI = os.path.dirname(os.path.abspath(__file__))
CARTES = os.path.normpath(os.path.join(ICI, "..", "cartes"))

BLOQUANT = set("#tqhbBp~cSeXsDKH")   # (D, K, H s'ouvrent pendant le jeu)


class Grille:
    def __init__(self, w, h, fond=","):
        self.w, self.h = w, h
        self.g = [["#"] * w for _ in range(h)]
        self.rect(1, 2, w - 2, h - 2, fond)

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.g[y][x] = c

    def mur(self, x0, y0, x1, y1):
        self.rect(x0, y0, x1, y1, "#")

    def __setitem__(self, xy, c):
        x, y = xy
        self.g[y][x] = c

    def __getitem__(self, xy):
        x, y = xy
        return self.g[y][x]

    def texte(self):
        return "\n".join("".join(r) for r in self.g)


def atteignables(gr, depart, ouvertes=True):
    vus = {depart}
    f = deque([depart])
    while f:
        x, y = f.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < gr.w and 0 <= ny < gr.h and (nx, ny) not in vus:
                c = gr[nx, ny]
                if c in BLOQUANT and not (ouvertes and c in "DKH"):
                    continue
                vus.add((nx, ny))
                f.append((nx, ny))
    return vus


def ecrire(nom, entete, gr, verifier_depuis, cibles):
    """cibles : cases qui doivent être atteignables (sorties) ou voisines (objets)."""
    acc = atteignables(gr, verifier_depuis)
    for (x, y, quoi) in cibles:
        ok = (x, y) in acc or any((x + dx, y + dy) in acc
                                  for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        # à travers une barrière magique
        ok = ok or any((x + 2 * dx, y + 2 * dy) in acc and gr[x + dx, y + dy] == "B"
                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                       if 0 <= x + 2 * dx < gr.w and 0 <= y + 2 * dy < gr.h)
        assert ok, "%s : %s en (%d,%d) inaccessible" % (nom, quoi, x, y)
    with open(os.path.join(CARTES, nom + ".txt"), "w") as f:
        f.write(entete.strip("\n") + "\n\n== grille\n" + gr.texte() + "\n")
    print("%-28s %2d x %2d  ok" % (nom, gr.w, gr.h))


def torches(gr, y, xs):
    for x in xs:
        gr[x, y] = "t"


# ===========================================================================
# 1. Parvis (32 x 22)
# ===========================================================================
def parvis():
    g = Grille(32, 22, ".")
    torches(g, 1, (4, 10, 22, 27))
    g[16, 1] = "O"                       # grand portail
    g[14, 1] = "q"; g[18, 1] = "q"       # plaques gravées
    g.rect(15, 2, 17, 20, ",")           # allée
    g[8, 3] = "s"; g[24, 3] = "s"
    # jardin-labyrinthe (ouest)
    g.rect(1, 6, 10, 6, "b")
    g.rect(4, 10, 12, 10, "b")
    g.rect(1, 14, 10, 14, "b")
    g.rect(13, 6, 13, 20, "b")
    g[2, 19] = "c"
    for (x, y) in ((3, 3), (11, 4), (6, 8), (9, 12), (5, 16), (11, 18)):
        g[x, y] = "f"
    # jardin est
    for (x, y) in ((20, 5), (27, 5), (20, 9), (27, 9)):
        g[x, y] = "p"
    for (x, y) in ((22, 7), (25, 11), (21, 13), (28, 4), (19, 16), (23, 18)):
        g[x, y] = "f"
    g[19, 19] = "S"                      # cristal de sauvegarde
    # recoin secret (accessible par un faux mur)
    g.mur(24, 13, 30, 18)
    g.rect(25, 14, 29, 17, ",")
    g[24, 15] = "w"
    g[28, 15] = "c"
    g[26, 16] = "f"
    entete = """
# Prison des âmes — 1. Parvis et grand portail scellé
lieu: Prison des âmes — Parvis
exterieur
entree depart 16 20 haut
entree portail 16 2 bas
sortie 16 1 prison_2_hall sud
au_chargement prison_arrivee
pnj gardien_portail P_GARDIEN 18 2 bas parler prison_garde_parvis
pnj gardien_jardin P_GARDIEN 20 12 gauche parler prison_garde_jardin
panneau 14 1 parvis_plaque_gauche
panneau 18 1 parvis_plaque_droite
panneau 8 3 parvis_statue
panneau 24 3 parvis_statue
coffre jardin 2 19 coffre_jardin Éclat d'âme
coffre recoin_parvis 28 15 coffre_recoin_parvis Éclat d'âme
"""
    ecrire("prison_1_parvis", entete, g, (16, 20),
           [(16, 1, "portail"), (2, 19, "coffre"), (28, 15, "coffre secret"),
            (19, 19, "cristal"), (18, 2, "gardien")])


# ===========================================================================
# 2. Hall des gardiens (28 x 18)
# ===========================================================================
def hall():
    g = Grille(28, 18)
    torches(g, 1, (4, 9, 18, 23))
    g[13, 1] = "O"; g[13, 17] = "O"     # nord (couloir), sud (parvis)
    g[0, 9] = "O"; g[27, 9] = "O"       # ouest (quartiers), est (archives)
    g[11, 1] = "q"; g[15, 1] = "q"
    g.rect(13, 2, 14, 16, "k")
    for (x, y) in ((4, 4), (4, 8), (4, 12), (23, 4), (23, 8)):
        g[x, y] = "p"
    g[9, 3] = "s"; g[18, 3] = "s"
    g[2, 2] = "X"; g[3, 2] = "X"; g[2, 3] = "X"
    g[25, 2] = "e"; g[26, 2] = "e"
    g[2, 15] = "S"
    # réduit secret
    g.mur(20, 12, 26, 16)
    g.rect(21, 13, 25, 15, ",")
    g[20, 14] = "w"
    g[24, 14] = "c"
    entete = """
# Prison des âmes — 2. Hall des gardiens
lieu: Prison des âmes — Hall des gardiens
entree sud 13 16 haut
entree nord 13 2 bas
entree ouest 1 9 droite
entree est 26 9 gauche
sortie 13 17 prison_1_parvis portail
sortie 13 1 prison_3_couloir sud
sortie 0 9 prison_quartiers est
sortie 27 9 prison_archives ouest
au_chargement prison_hall_arrivee
pnj gardien_hall P_GARDIEN 16 6 gauche parler prison_hall_gardien
pnj gardien_hall2 P_GARDIEN 8 12 droite parler prison_hall_gardien2
panneau 11 1 hall_plaque_reglement
panneau 15 1 hall_plaque_plan
panneau 9 3 hall_statue
panneau 18 3 hall_statue
coffre reduit_hall 24 14 coffre_reduit_hall Éclat d'âme
"""
    ecrire("prison_2_hall", entete, g, (13, 16),
           [(13, 1, "porte nord"), (0, 9, "porte ouest"), (27, 9, "porte est"),
            (24, 14, "coffre secret"), (2, 15, "cristal")])


# ===========================================================================
# Quartiers des gardiens (24 x 16) : énigme des saisons
# ===========================================================================
def quartiers():
    g = Grille(24, 16)
    torches(g, 1, (2, 22))
    g[23, 6] = "O"                       # vers le hall
    # salle d'entraînement (haut) : 4 dalles et 4 plaques des saisons
    for x, chiffre in ((4, "3"), (8, "1"), (12, "4"), (16, "2")):
        g[x, 1] = "q"
        g[x, 5] = chiffre
    g[20, 1] = "q"                       # énigme
    # séparation haut / bas
    g.mur(1, 9, 22, 9)
    g[5, 9] = "D"                        # armurerie (s'ouvre avec l'énigme)
    g[15, 9] = ","; g[16, 9] = ","
    g.mur(9, 10, 9, 14)                  # mur de l'armurerie
    # armurerie
    g[3, 12] = "c"
    g[1, 10] = "X"; g[2, 10] = "X"; g[7, 10] = "e"; g[8, 10] = "e"
    # dortoir
    for x in (11, 13, 18, 20):
        g[x, 11] = "X"
    g[22, 10] = "e"; g[22, 11] = "e"
    g[21, 13] = "c"
    entete = """
# Prison des âmes — Quartiers des gardiens (PROPOSITION)
lieu: Prison des âmes — Quartiers des gardiens
entree est 22 6 gauche
sortie 23 6 prison_2_hall ouest
au_chargement quartiers_arrivee
pnj gardien_q1 P_GARDIEN 14 12 haut parler quartiers_gardien1
pnj gardien_q2 P_GARDIEN 19 4 gauche parler quartiers_gardien2
panneau 4 1 saison_automne
panneau 8 1 saison_printemps
panneau 12 1 saison_hiver
panneau 16 1 saison_ete
panneau 20 1 quartiers_enigme
enigme 1234 porte 5 9 ok quartiers_enigme_ok erreur quartiers_enigme_erreur
si enigme_prison_quartiers tuile 5 9 O
coffre armurerie 3 12 coffre_armurerie Éclat d'âme
coffre note_gardien 21 13 coffre_note_gardien Note d'un gardien
"""
    ecrire("prison_quartiers", entete, g, (22, 6),
           [(23, 6, "sortie"), (3, 12, "coffre armurerie"), (21, 13, "note"),
            (4, 5, "dalle"), (16, 5, "dalle")])


# ===========================================================================
# Archives (24 x 18) : porte à code vers la réserve
# ===========================================================================
def archives():
    g = Grille(24, 18)
    torches(g, 1, (4, 19))
    g[0, 9] = "O"                        # vers le hall
    g[12, 1] = "K"                       # porte à code (réserve)
    g[10, 1] = "q"
    for y in (4, 7, 12, 15):
        g.rect(3, y, 9, y, "e")
        g.rect(14, y, 20, y, "e")
    g.rect(10, 9, 13, 10, "k")
    g[22, 2] = "X"; g[22, 3] = "X"
    entete = """
# Prison des âmes — Archives (PROPOSITION)
lieu: Prison des âmes — Archives
entree ouest 1 9 droite
entree reserve 12 2 bas
sortie 0 9 prison_2_hall est
si reserve_ouverte tuile 12 1 O
sortie 12 1 prison_reserve sud
au_chargement archives_arrivee
pnj archiviste P_GARDIEN 18 9 gauche parler archives_archiviste
panneau 10 1 archives_plaque
panneau 5 4 livre_registre
panneau 16 7 livre_ecole
panneau 7 12 livre_ames
panneau 18 15 livre_cloches
porte_code 12 1 1800 archives_code_faux archives_code_ok
"""
    ecrire("prison_archives", entete, g, (1, 9),
           [(0, 9, "sortie"), (12, 1, "porte à code"), (5, 4, "livre"), (18, 15, "livre")])


def reserve():
    g = Grille(16, 12)
    torches(g, 1, (3, 12))
    g[8, 11] = "O"
    g.rect(1, 2, 3, 2, "X"); g[14, 2] = "e"; g[14, 3] = "e"
    g[8, 4] = "c"
    g[12, 8] = "X"; g[13, 8] = "X"
    entete = """
# Prison des âmes — Réserve des archives (PROPOSITION)
lieu: Prison des âmes — Réserve des archives
entree sud 8 10 haut
sortie 8 11 prison_archives reserve
coffre reserve 8 4 coffre_reserve Éclat d'âme
panneau 14 2 reserve_etagere
"""
    ecrire("prison_reserve", entete, g, (8, 10), [(8, 11, "sortie"), (8, 4, "coffre")])


# ===========================================================================
# 3. Couloir des cellules (32 x 12)
# ===========================================================================
def couloir():
    g = Grille(32, 12)
    g.rect(1, 2, 30, 9, "#")
    g.rect(1, 4, 30, 6, ",")
    for x0 in (2, 5, 8, 11, 18, 21, 24, 27):
        for (y0, yb) in ((1, 3), (8, 7)):
            g.rect(x0, y0, x0 + 1, y0 + 1, "C")
            g.rect(x0, yb, x0 + 1, yb, "B")
    g.rect(1, 10, 30, 10, "#")           # pas de couloir sous les cellules
    g.rect(14, 0, 16, 3, "#")
    g.rect(14, 7, 16, 9, "#")
    g.rect(15, 1, 15, 3, ",")            # passage vers la cour
    g[15, 0] = "O"
    g.rect(15, 7, 15, 9, ",")            # passage vers le hall
    g[15, 10] = "O"
    g[0, 5] = "D"                        # quartier d'isolement (fermé)
    g[31, 5] = "O"                       # haute sécurité
    g[13, 4] = "q"
    entete = """
# Prison des âmes — 3. Couloir des cellules
lieu: Prison des âmes — Couloir des cellules
entree sud 15 9 haut
entree nord 15 1 bas
entree ouest 1 5 droite
entree est 30 5 gauche
sortie 15 10 prison_2_hall nord
sortie 15 0 prison_cour sud
sortie 31 5 prison_5_haute_securite ouest
sortie 0 5 prison_4_isolement est
si nox_evade tuile 0 5 O
au_chargement couloir_arrivee
panneau 13 4 couloir_plaque
pnj detenu1 P_DETENU 3 2 bas parler prison_couloir_detenu
pnj detenu2 P_DETENU 9 2 bas parler couloir_detenu2
pnj detenu3 P_DETENU 12 2 bas parler couloir_detenu3
pnj detenu4 P_DETENU 6 8 haut parler couloir_detenu4
pnj detenu5 P_DETENU 19 8 haut parler couloir_detenu5
pnj detenu6 P_DETENU 25 2 bas parler couloir_detenu6
pnj detenu7 P_DETENU 28 8 haut parler couloir_detenu7
"""
    ecrire("prison_3_couloir", entete, g, (15, 9),
           [(15, 10, "sud"), (15, 0, "nord"), (31, 5, "est"), (0, 5, "ouest"),
            (3, 2, "détenu"), (28, 8, "détenu"), (9, 2, "détenu")])


# ===========================================================================
# Cour intérieure et tour de l'horloge (24 x 20) : porte de 18h00
# ===========================================================================
def cour():
    g = Grille(24, 20, ".")
    g[12, 19] = "O"                      # vers le couloir
    # tour de l'horloge
    g.mur(7, 2, 17, 6)
    g[11, 6] = "h"                       # grande horloge
    g[12, 6] = "H"                       # porte scellée
    g[14, 6] = "q"                       # énigme
    torches(g, 6, (8, 16))
    g.rect(12, 7, 12, 18, ",")
    for (x, y) in ((4, 9), (19, 9), (4, 15), (19, 15)):
        g[x, y] = "s"
    for (x, y) in ((2, 4), (21, 3), (6, 12), (17, 13), (3, 17), (20, 17), (9, 16)):
        g[x, y] = "f"
    g.rect(1, 11, 2, 11, "b"); g.rect(21, 11, 22, 11, "b")
    g[21, 18] = "S"
    # recoin secret derrière la haie ouest
    g.mur(1, 2, 4, 6)
    g.rect(2, 3, 3, 5, ",")
    g[3, 6] = "w"
    g[2, 3] = "c"
    entete = """
# Prison des âmes — Cour intérieure et tour de l'horloge (PROPOSITION)
lieu: Prison des âmes — Cour de l'horloge
exterieur
entree sud 12 18 haut
entree tour 12 7 bas
sortie 12 19 prison_3_couloir nord
si horloge_ouverte tuile 12 6 O
sortie 12 6 prison_sanctuaire sud
au_chargement cour_arrivee
panneau 14 6 cour_enigme_heure
panneau 11 6 cour_horloge
panneau 4 9 cour_statue
panneau 19 9 cour_statue
panneau 4 15 cour_statue
panneau 19 15 cour_statue
porte_heure 12 6 18 00 cour_porte_scellee horloge_ouverture
coffre recoin_cour 2 3 coffre_recoin_cour Éclat d'âme
"""
    ecrire("prison_cour", entete, g, (12, 18),
           [(12, 19, "sortie"), (12, 6, "porte de l'horloge"), (2, 3, "coffre secret"),
            (21, 18, "cristal")])


def sanctuaire():
    g = Grille(16, 12)
    torches(g, 1, (3, 7, 12))
    g[8, 11] = "O"
    g.rect(6, 4, 9, 6, "R")
    g[3, 4] = "s"; g[12, 4] = "s"
    g[8, 2] = "c"
    g[5, 1] = "q"
    entete = """
# Prison des âmes — Sanctuaire des cloches (PROPOSITION, récompense de l'énigme de 18h00)
lieu: Prison des âmes — Sanctuaire des cloches
entree sud 8 10 haut
sortie 8 11 prison_cour tour
au_chargement sanctuaire_arrivee
panneau 5 1 sanctuaire_plaque
coffre sanctuaire 8 2 coffre_sanctuaire Cloche d'argent
"""
    ecrire("prison_sanctuaire", entete, g, (8, 10), [(8, 11, "sortie"), (8, 2, "coffre")])


# ===========================================================================
# 4. Quartier d'isolement (20 x 14) : Seth
# ===========================================================================
def isolement():
    g = Grille(20, 14)
    torches(g, 1, (4, 16))
    g[11, 1] = "D"                       # vers la salle des sceaux
    g[19, 6] = "O"                       # vers le couloir
    g.rect(1, 2, 8, 5, "#")
    g.rect(1, 2, 3, 4, "C"); g.rect(5, 2, 7, 4, "C")
    g[2, 5] = "B"; g[6, 5] = "B"
    g[3, 9] = "p"; g[16, 9] = "p"
    g[17, 12] = "S"
    entete = """
# Prison des âmes — 4. Quartier d'isolement (cellule de Seth)
lieu: Prison des âmes — Quartier d'isolement
entree est 18 6 gauche
entree nord 11 2 bas
sortie 19 6 prison_3_couloir ouest
sortie 11 1 prison_6_salle_des_sceaux sud
pnj seth P_SETH 2 4 bas evenement seth_rencontre
pnj gardien_escorte P_GARDIEN 18 7 gauche
cacher gardien_escorte
si seth_vu cacher seth
si seth_vu tuile 2 5 x
si seth_vu tuile 11 1 O
"""
    ecrire("prison_4_isolement", entete, g, (18, 6),
           [(19, 6, "sortie"), (11, 1, "porte nord"), (2, 4, "Seth")])


# ===========================================================================
# 5. Cellule de haute sécurité (20 x 14) : Nox
# ===========================================================================
def haute_securite():
    g = Grille(20, 14)
    torches(g, 1, (3, 16))
    g[0, 7] = "O"
    g.rect(7, 1, 12, 4, "#")
    g.rect(8, 1, 11, 3, "C")
    g[9, 4] = "B"; g[10, 4] = "B"
    g.rect(9, 7, 10, 8, "R")
    for (x, y) in ((2, 3), (17, 3), (2, 10), (17, 10)):
        g[x, y] = "p"
    lignes = "\n".join("si_pas nox_evade declencheur 6 %d nox_evasion" % y for y in range(5, 13))
    entete = """
# Prison des âmes — 5. Cellule de haute sécurité (cellule de Nox)
lieu: Prison des âmes — Haute sécurité
entree ouest 1 7 droite
sortie 0 7 prison_3_couloir est
pnj nox P_NOX 9 2 bas
si nox_evade cacher nox
si nox_evade tuile 9 4 x
si nox_evade tuile 10 4 x
""" + lignes + "\n"
    ecrire("prison_5_haute_securite", entete, g, (1, 7), [(0, 7, "sortie"), (9, 5, "devant la cellule")])


# ===========================================================================
# 6. Salle des sceaux (18 x 14)
# ===========================================================================
def sceaux():
    g = Grille(18, 14)
    torches(g, 1, (2, 7, 10, 15))
    g[8, 13] = "O"
    g.rect(7, 4, 10, 7, "R")
    for (x, y) in ((2, 3), (15, 3), (2, 9), (15, 9)):
        g[x, y] = "p"
    g[4, 1] = "q"
    lignes = "\n".join("si seth_vu si_pas seth_libere declencheur %d 10 scellement" % x
                       for x in range(5, 13))
    entete = """
# Prison des âmes — 6. Salle des sceaux
lieu: Prison des âmes — Salle des sceaux
entree sud 8 12 haut
sortie 8 13 prison_4_isolement nord
panneau 4 1 sceaux_plaque
pnj seth P_SETH 8 5 bas
pnj gardien_sceaux P_GARDIEN 11 8 gauche
si_pas seth_vu cacher seth
si_pas seth_vu cacher gardien_sceaux
si seth_libere cacher seth
si seth_libere cacher gardien_sceaux
""" + lignes + "\n"
    ecrire("prison_6_salle_des_sceaux", entete, g, (8, 12), [(8, 13, "sortie")])


if __name__ == "__main__":
    for f in (parvis, hall, quartiers, archives, reserve, couloir, cour, sanctuaire,
              isolement, haute_securite, sceaux):
        f()
