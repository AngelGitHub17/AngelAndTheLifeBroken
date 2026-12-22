#!/usr/bin/env python3
"""Construit le MONDE 5 : les Forges de Basalte (cartes/basalte_*.txt).

Le monde de Soren. Demande de DidiKaria du 8/12 : « On continue » (après le monde 4,
« avec une histoire aussi »). Plan, noms, personnages, quêtes et textes : PROPOSITION.

L'histoire (PROPOSITION) : Hautefonte, la ville des fondeurs, accrochée aux flancs
d'un volcan. Depuis que l'ancre d'ombre est plantée au Cœur de la Montagne, la
montagne a froid : les forges s'éteignent, la lave se fige, la pierre se fend.
Soren, le plus costaud du groupe, apprend du vieux forgeron Tobias que « le bon
forgeron ne frappe pas fort : il frappe juste ».

Caractères propres aux Forges de Basalte (thème « basalte ») :
  ~ lave   ; lave figée   ' coulée de lave   " roc fêlé (Soren le brise)
  [ minerai   < foyer froid (Léo)   > foyer allumé   @ & portails (Kaël)
  0 rocher   9 plaque   ! rocher sur plaque
Nouveau mot-clé : « roc ID X Y EVENEMENT [SCENE] » (Soren, mini-jeu « Frappe »).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from construire_prison import Grille, ecrire, BLOQUANT  # noqa: E402
from construire_brumevent import maison  # noqa: E402
from construire_sources import sokoban, verif  # noqa: E402

BLOQUANT.update(set("dgGAaFjJLlTnrzvuoiyQ_%@&$*^-ZIUWV{}();<>?|][/\\!0'\""))
BLOQUANT.discard("9")
EVENEMENTS = []


# ---------------------------------------------------------------------------
# Aides
# ---------------------------------------------------------------------------
def roc(nom, x, y, corps="", sol=","):
    """Un roc fêlé que Soren brise (persistant)."""
    EVENEMENTS.append("== fb_roc_%s\ntuile %d %d %s\n%s" % (nom, x, y, sol, (corps.strip("\n") + "\n") if corps
                                                           else "dialogue fb_roc_brise\n"))
    return "roc %s %d %d fb_roc_%s\nsi roc_%s tuile %d %d %s" % (nom, x, y, nom, nom, x, y, sol)


def foyer(nom, x, y, corps):
    """Un foyer froid que Léo rallume (mécanique des braseros)."""
    EVENEMENTS.append("== fb_foyer_%s\ntuile %d %d >\n%s" % (nom, x, y, corps.strip("\n") + "\n"))
    return "brasero %s %d %d fb_foyer_%s fb_foyer_deja\nsi brasero_%s tuile %d %d >" % (nom, x, y, nom, nom, x, y)


def portail(nom, a, b):
    return "\n".join(["portail %s %d %d" % (nom, a[0], a[1]), "portail %s %d %d" % (nom, b[0], b[1]),
                      "si portail_%s tuile %d %d &" % (nom, a[0], a[1]),
                      "si portail_%s tuile %d %d &" % (nom, b[0], b[1])])


def plaques(nom, gr, corps, sol=","):
    rs = [(x, y) for y in range(gr.h) for x in range(gr.w) if gr[x, y] == "0"]
    ps = [(x, y) for y in range(gr.h) for x in range(gr.w) if gr[x, y] == "9"]
    EVENEMENTS.append("== fb_plaques_%s\nattendre 10\nflash\n%s" % (nom, corps.strip("\n") + "\n"))
    lignes = ["plaques %s fb_plaques_%s" % (nom, nom), "sol_rocher %s" % sol]
    lignes += ["si plaques_%s tuile %d %d %s" % (nom, x, y, sol) for (x, y) in rs]
    lignes += ["si plaques_%s tuile %d %d !" % (nom, x, y) for (x, y) in ps]
    return "\n".join(lignes)


def devinette(ev, salut, e, bonne, reps):
    EVENEMENTS.append("""== %s
dialogue %s
arreter_si choix_%s
dialogue fb_%s_question
choix %s %d %s
dialogue_selon choix_%s fb_%s_bravo bv_enigme_rate
""" % (ev, salut, e, e, e, bonne, reps, e, e))


def porte_a_cle(nom, x, y, objet, ferme, ouvre):
    EVENEMENTS.append("== %s\narreter_si %s\ndialogue %s\narreter_si_pas_objet %s\nretirer_objet %s\n"
                      "tuile %d %d O\ndrapeau %s\ndialogue %s\n" % (nom, nom, ferme, objet, objet, x, y, nom, ouvre))
    return "examiner %d %d %s\nsi %s tuile %d %d O" % (x, y, nom, nom, x, y)


def entete(num, titre, lieu, pieces, corps, exterieur=True, ambiance="cendres"):
    t = "\n# Monde 5 — Forges de Basalte : %s. %s\n# PROPOSITION de Claude (détails à valider).\n" % (num, titre)
    t += "".join("# piece: %s ; %d ; %d\n" % p for p in pieces)
    t += "lieu: Basalte — %s\ntheme basalte\n" % lieu
    if exterieur:
        t += "exterieur\n"
    if ambiance:
        t += "ambiance %s\n" % ambiance
    return t + corps.strip("\n") + "\n"


def montagne(w, h):
    """Un terrain de basalte entouré de falaises (orgues)."""
    gr = Grille(w, h, ",")
    gr.rect(0, 0, w - 1, h - 1, ",")
    gr.rect(0, 0, w - 1, 1, "#")
    gr.rect(0, 0, 0, h - 1, "#"); gr.rect(w - 1, 0, w - 1, h - 1, "#")
    gr.rect(0, h - 1, w - 1, h - 1, "#")
    return gr


# ---------------------------------------------------------------------------
# 1. Le Col du Cercle (arrivée)
# ---------------------------------------------------------------------------
def col():
    gr = montagne(26, 20)
    gr.rect(12, 0, 14, 1, ",")
    gr.rect(9, 6, 17, 6, "#"); gr.rect(9, 6, 9, 9, "#"); gr.rect(17, 6, 17, 9, "#")
    gr[13, 6] = '"'                                               # le premier roc fêlé, en travers du col
    gr.rect(12, 6, 12, 6, "#"); gr.rect(14, 6, 14, 6, "#")
    for (x, y) in ((17, 13), (18, 13), (17, 14), (18, 14)):
        gr[x, y] = "R"                                           # le cercle, à côté du chemin
    gr.rect(1, 13, 4, 18, ";")                                    # une coulée figée
    gr.rect(1, 10, 1, 11, ","); gr[0, 10] = ","; gr[0, 11] = ","  # vers le Lac de lave
    gr[3, 4] = "["; gr[22, 4] = "["
    gr[21, 17] = "c"
    gr[6, 10] = "s"
    r = roc("col", 13, 6, "dialogue fb_roc_col\n")
    corps = """
au_chargement fb_arrivee
entree arrivee 16 15 gauche
entree ville 13 2 bas
entree lac 1 10 droite
sortie 12 0 basalte_hautefonte col
sortie 13 0 basalte_hautefonte col
sortie 14 0 basalte_hautefonte col
sortie 0 10 basalte_lac_lave col
sortie 0 11 basalte_lac_lave col
si_pas ancre_5 sortie 17 13 sources_cercle arrivee
si_pas ancre_5 sortie 18 13 sources_cercle arrivee
si_pas ancre_5 sortie 17 14 sources_cercle arrivee
si_pas ancre_5 sortie 18 14 sources_cercle arrivee
si ancre_5 sortie 17 13 orages_cercle arrivee
si ancre_5 sortie 18 13 orages_cercle arrivee
si ancre_5 sortie 17 14 orages_cercle arrivee
si ancre_5 sortie 18 14 orages_cercle arrivee
%s
panneau 6 10 fb_borne_col
coffre col 21 17 fb_coffre_col Pain de forgeron
rencontre 6 15 braises
""" % r
    ecrire("basalte_col", entete(1, "Le Col du Cercle (arrivée)", "Col du Cercle",
                                 [("Col du Cercle", 13, 19), ("Coulée figée", 2, 19)], corps),
           gr, (16, 15), [(13, 6, "roc"), (21, 17, "coffre"), (0, 10, "ouest")])
    verif(gr, (16, 15), [(13, 0)], "col", [(13, 6, ",")])


# ---------------------------------------------------------------------------
# 2. Hautefonte (la ville des fondeurs)
# ---------------------------------------------------------------------------
def hautefonte():
    gr = montagne(32, 28)
    gr.rect(14, 0, 17, 1, ",")
    gr.rect(0, 12, 0, 14, ","); gr.rect(31, 12, 31, 14, ",")
    gr.rect(12, 27, 14, 27, ",")
    maison(gr, 2, 3, 8, porte=6)                                  # la Halle des Fondeurs
    maison(gr, 22, 3, 7, porte=25)                                # la forge de Tobias
    maison(gr, 2, 19, 7, porte=5)                                 # l'auberge de l'Enclume Joyeuse
    maison(gr, 22, 19, 6, porte=24)
    maison(gr, 11, 5, 4, porte=12)
    gr[6, 5] = "O"; gr[25, 5] = "O"; gr[5, 21] = "O"
    # la Porte de la Bouche, au nord : fermée tant que la montagne a froid
    gr[15, 2] = "D"; gr[16, 2] = "D"
    gr.rect(13, 2, 14, 2, "#"); gr.rect(17, 2, 18, 2, "#")
    gr[15, 13] = "<"                                              # le Grand Foyer, au centre de la place
    gr.rect(14, 12, 17, 12, ";"); gr.rect(14, 14, 17, 14, ";")
    gr[14, 13] = ";"; gr[17, 13] = ";"
    gr[16, 13] = ";"
    for (x, y) in ((9, 9), (22, 9), (9, 17), (22, 17)):
        gr[x, y] = "X"                                            # enclumes de rue
    gr[28, 10] = "S"
    gr[29, 24] = "c"; gr[1, 9] = "c"
    gr[19, 24] = "$"
    pnjs = [
        "pnj barnabe P_HABITANT 20 23 haut evenement fb_barnabe_ev",
        "pnj gaspard_f P_HABITANT 11 13 droite parler fb_fondeur",
        "pnj lucie P_HABITANT 8 24 droite parler fb_lucie",
        "pnj veilleuse P_HABITANT 20 13 gauche parler fb_veilleuse",
    ]
    corps = """
au_chargement fb_ville_ev
si foyers_rallumes si_pas veillee_basalte si_pas ancre_5 au_chargement fb_veillee_ev
si ancre_5 si_pas basalte_fete_vue au_chargement fb_fete
entree col 13 26 haut
entree mines 1 13 droite
entree ponts 30 13 gauche
entree bouche 15 3 bas
entree halle 6 6 bas
entree forge 25 6 bas
entree auberge 5 22 bas
entree fete 15 16 haut
sortie 12 27 basalte_col ville
sortie 13 27 basalte_col ville
sortie 14 27 basalte_col ville
sortie 0 12 basalte_mines ville
sortie 0 13 basalte_mines ville
sortie 0 14 basalte_mines ville
sortie 31 12 basalte_ponts ville
sortie 31 13 basalte_ponts ville
sortie 31 14 basalte_ponts ville
sortie 15 2 basalte_bouche ville
sortie 16 2 basalte_bouche ville
sortie 6 5 basalte_halle dehors
sortie 25 5 basalte_forge_tobias dehors
sortie 5 21 basalte_auberge dehors
si_pas foyers_rallumes examiner 15 2 fb_porte_bouche_fermee
si foyers_rallumes tuile 15 2 O
si foyers_rallumes tuile 16 2 O
si_pas foyers_rallumes examiner 15 13 fb_grand_foyer_froid
si foyers_rallumes tuile 15 13 >
si foyers_rallumes examiner 15 13 fb_grand_foyer_allume
coffre ville_1 29 24 fb_coffre_ville Pain de forgeron
coffre ville_2 1 9 fb_coffre_ville_2 Eau de source
%s
rencontre 27 15 salamandres
""" % "\n".join(pnjs)
    ecrire("basalte_hautefonte", entete(2, "Hautefonte", "Hautefonte",
                                        [("Hautefonte", 15, 27), ("Grand Foyer", 15, 9), ("Halle des Fondeurs", 6, 2),
                                         ("Forge de Tobias", 25, 2), ("Auberge de l'Enclume Joyeuse", 5, 18),
                                         ("Porte de la Bouche", 15, 0)], corps),
           gr, (13, 26), [(0, 13, "ouest"), (31, 13, "est"), (6, 5, "halle"), (25, 5, "forge"), (5, 21, "auberge"),
                          (15, 3, "porte"), (28, 10, "cristal"), (29, 24, "coffre"), (1, 9, "coffre 2")])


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
sortie %d %d basalte_hautefonte %s
%s
""" % (w // 2, h - 2, w // 2, h - 1, retour_entree, corps.strip("\n"))
    ecrire(nom, entete(num, titre, lieu, pieces, c, exterieur=False, ambiance="poussiere"), gr,
           (w // 2, h - 2), [(w // 2, h - 1, "porte")] + [(x, y, "objet") for (x, y, k) in objets if k in "cTX"])


def interieurs():
    interieur("basalte_halle", 3, "Intérieur — la Halle des Fondeurs", "Halle des Fondeurs", 18, 12, "halle",
              [(2, 3, "X"), (5, 3, "X"), (12, 3, "X"), (15, 3, "X"), (6, 7, "T"), (7, 7, "T"), (10, 7, "T"),
               (11, 7, "T"), (1, 9, "e"), (1, 10, "e"), (16, 9, "c"), (9, 2, "q")],
              """
pnj garance P_HABITANT 9 4 bas evenement fb_garance_ev
panneau 9 2 fb_blason_fondeurs
panneau 6 7 fb_table_halle
panneau 2 3 fb_enclume_halle
coffre halle 16 9 fb_coffre_halle Pain de forgeron
""", [("Halle des Fondeurs", 9, 10)])
    interieur("basalte_forge_tobias", 4, "Intérieur — la forge de Tobias", "Forge de Tobias", 16, 11, "forge",
              [(2, 3, "<"), (3, 3, "X"), (7, 4, "X"), (11, 3, "o"), (12, 3, "o"), (13, 8, "c"), (1, 6, "e"),
               (1, 7, "e")],
              """
au_chargement fb_forge_ev
pnj tobias P_HABITANT 8 5 gauche evenement fb_tobias_ev
si pia_sauvee pnj pia P_HABITANT 5 7 droite parler fb_pia_forge
si foyers_rallumes tuile 2 3 >
panneau 2 3 fb_foyer_forge
panneau 7 4 fb_enclume_tobias
panneau 1 6 fb_outils_tobias
coffre forge_t 13 8 fb_coffre_forge Pain de forgeron
""", [("Forge de Tobias", 8, 9)])
    interieur("basalte_auberge", 5, "Intérieur — l'auberge de l'Enclume Joyeuse", "Enclume Joyeuse", 16, 11,
              "auberge",
              [(3, 4, "T"), (4, 4, "T"), (11, 4, "T"), (12, 4, "T"), (3, 7, "T"), (12, 7, "T"), (1, 2, "o"),
               (14, 2, "o"), (14, 8, "c")],
              """
pnj marcel P_HABITANT 8 3 bas evenement fb_marcel_ev
pnj mineur P_HABITANT 5 7 gauche parler fb_mineur
panneau 3 4 fb_table_auberge
coffre auberge_b 14 8 fb_coffre_auberge Pain de forgeron
""", [("Enclume Joyeuse", 8, 9)])


# ---------------------------------------------------------------------------
# 6. Les Mines de Fer (Pia, le Foyer des Mines)
# ---------------------------------------------------------------------------
def mines():
    gr = Grille(30, 24, ",")
    gr.mur(20, 2, 20, 22)                                         # l'entrée (est) | les galeries (ouest)
    gr[20, 18] = ","
    gr.mur(1, 8, 19, 8)                                           # galerie de Pia, au nord
    gr[15, 8] = '"'                                               # le roc qui retient la galerie de Pia
    gr.mur(10, 9, 10, 22)
    gr[10, 15] = '"'                                              # un roc fêlé vers la galerie ouest
    gr[12, 4] = "<"                                               # le Foyer des Mines
    gr[3, 1] = "D"                                                # sortie vers le Belvédère (énigme)
    for (x, y) in ((7, 3), (17, 4), (14, 20), (24, 4)):
        gr[x, y] = "["
    gr[4, 13] = "0"; gr[4, 18] = "9"                              # énigme : un rocher, une plaque
    gr[28, 19] = "c"; gr[2, 21] = "c"
    gr[13, 20] = "S"
    gr[29, 12] = "O"
    r1 = roc("mines_galerie", 10, 15)
    r2 = roc("pia", 15, 8, "dialogue fb_pia_liberee\ndrapeau pia_sauvee\n")
    f = foyer("mines", 12, 4, "drapeau grand_foyer_mines\ndialogue fb_foyer_mines\n")
    p = plaques("mines", gr, "tuile 3 1 O\ndialogue fb_mines_porte\n")
    corps = """
au_chargement fb_mines_ev
entree ville 28 12 gauche
entree belvedere 3 2 bas
sortie 29 12 basalte_hautefonte mines
sortie 3 1 basalte_belvedere mines
%s
%s
%s
%s
si plaques_mines tuile 3 1 O
si_pas pia_sauvee examiner 16 8 fb_pia_cris
coffre mines_1 28 19 fb_coffre_mines Pain de forgeron
coffre mines_pioche 2 21 fb_coffre_pioche Pioche d'étoile
rencontre 24 8 mines
rencontre 15 14 cendres
rencontre 6 4 salamandres
""" % (r1, r2, f, p)
    ecrire("basalte_mines", entete(6, "Les Mines de Fer", "Mines de Fer",
                                   [("Mines (entrée)", 24, 23), ("Galeries", 14, 23), ("Galerie de Pia", 10, 0)],
                                   corps, exterieur=False, ambiance="poussiere"),
           gr, (28, 12), [(15, 8, "roc Pia"), (10, 15, "roc ouest"), (13, 20, "cristal"), (28, 19, "coffre")])
    verif(gr, (28, 12), [(12, 4), (3, 1), (2, 21)], "mines", [(10, 15, ","), (15, 8, ","), (3, 1, "O")])
    v = Grille(gr.w, gr.h)
    v.g = [l[:] for l in gr.g]
    v[10, 15] = ","; v[15, 8] = ","
    return sokoban(v, (28, 12), "mines")


# ---------------------------------------------------------------------------
# 7. Les Ponts suspendus (portails de Kaël, le Foyer des Ponts)
# ---------------------------------------------------------------------------
def ponts():
    gr = montagne(30, 22)
    gr.rect(1, 2, 28, 20, "~")                                    # le gouffre de lave
    gr.rect(1, 9, 7, 14, ",")                                     # l'entrée (ouest)
    gr.rect(11, 3, 17, 7, ",")                                    # île nord
    gr.rect(12, 15, 18, 19, ",")                                  # île sud
    gr.rect(22, 8, 28, 14, ",")                                   # l'île du foyer (est)
    gr.rect(8, 11, 10, 11, "=")                                   # un pont encore debout
    gr.rect(11, 11, 11, 11, ",")
    gr.rect(11, 10, 13, 12, ",")
    gr[0, 11] = ","; gr[0, 12] = ","
    gr[25, 11] = "<"                                              # le Foyer des Ponts
    gr[25, 9] = "c"; gr[16, 4] = "c"; gr[17, 18] = "c"
    gr[4, 10] = "s"
    gr[13, 4] = "@"; gr[12, 11] = "@"                             # portail 1 : îlot du pont <-> île nord
    gr[16, 6] = "@"; gr[13, 17] = "@"                             # portail 2 : île nord <-> île sud
    gr[17, 16] = "@"; gr[23, 12] = "@"                            # portail 3 : île sud <-> île du foyer
    gr[14, 3] = "S"
    gr.rect(13, 1, 15, 2, ",")                                    # sortie nord (vers les Fumerolles)
    f = foyer("ponts", 25, 11, "drapeau grand_foyer_ponts\ndialogue fb_foyer_ponts\n")
    corps = """
au_chargement fb_ponts_ev
entree ville 1 11 droite
entree fumerolles 14 2 bas
sortie 0 11 basalte_hautefonte ponts
sortie 0 12 basalte_hautefonte ponts
sortie 13 1 basalte_fumerolles ponts
sortie 14 1 basalte_fumerolles ponts
sortie 15 1 basalte_fumerolles ponts
%s
%s
%s
%s
panneau 4 10 fb_statue_ponts
coffre ponts_1 25 9 fb_coffre_ponts Plume de vent
coffre ponts_2 16 4 fb_coffre_ponts_2 Pain de forgeron
coffre ponts_3 17 18 fb_coffre_ponts_3 Champignon doré
rencontre 4 13 cendres
rencontre 15 5 braises
rencontre 26 13 salamandres
""" % (portail("bp1", (12, 11), (13, 4)), portail("bp2", (16, 6), (13, 17)), portail("bp3", (17, 16), (23, 12)), f)
    ecrire("basalte_ponts", entete(7, "Les Ponts suspendus", "Ponts suspendus",
                                   [("Gouffre de lave", 15, 21), ("Île du foyer", 25, 7)], corps),
           gr, (1, 11), [(12, 11, "portail 1"), (4, 10, "statue")])
    verif(gr, (1, 11), [(12, 11)], "ponts")
    for a, b in (((13, 4), (16, 6)), ((13, 17), (17, 16)), ((23, 12), (25, 11))):
        verif(gr, a, [b], "ponts îles")
    verif(gr, (13, 4), [(14, 1)], "ponts nord")


# ---------------------------------------------------------------------------
# 8. Les Fumerolles (le Foyer des Fumerolles)
# ---------------------------------------------------------------------------
def fumerolles():
    gr = montagne(30, 24)
    gr.rect(13, 22, 15, 23, ",")
    for (x0, y0, x1, y1) in ((3, 4, 8, 7), (20, 3, 26, 6), (2, 15, 6, 19), (22, 16, 27, 20)):
        gr.rect(x0, y0, x1, y1, ";")                              # mares de lave figée
    gr.mur(1, 10, 28, 10)
    gr[14, 10] = "D"                                              # la grille des fumerolles
    gr[14, 5] = "<"                                               # le Foyer des Fumerolles
    # énigme : deux rochers, deux plaques
    gr[9, 15] = "0"; gr[19, 15] = "0"
    gr[8, 12] = "9"; gr[20, 12] = "9"
    gr[27, 2] = "c"; gr[2, 21] = "c"
    gr[11, 18] = "S"
    gr[5, 12] = "s"
    p = plaques("fumerolles", gr, "tuile 14 10 O\ndialogue fb_fumerolles_ouvertes\n")
    f = foyer("fumerolles", 14, 5, "drapeau grand_foyer_fumerolles\ndialogue fb_foyer_fumerolles\n")
    corps = """
au_chargement fb_fumerolles_ev
entree ponts 14 22 haut
sortie 13 23 basalte_ponts fumerolles
sortie 14 23 basalte_ponts fumerolles
sortie 15 23 basalte_ponts fumerolles
%s
si plaques_fumerolles tuile 14 10 O
%s
examiner 5 12 fb_stele_fumerolles
coffre fum_1 27 2 fb_coffre_fumerolles Pain de forgeron
coffre fum_2 2 21 fb_coffre_fumerolles_2 Eau de source
rencontre 24 13 braises
rencontre 6 13 cratere
rencontre 10 3 cendres
""" % (p, f)
    ecrire("basalte_fumerolles", entete(8, "Les Fumerolles", "Fumerolles",
                                        [("Champ de fumerolles", 14, 23), ("Foyer des Fumerolles", 14, 2)], corps),
           gr, (14, 22), [(9, 15, "rocher"), (11, 18, "cristal"), (2, 21, "coffre")])
    verif(gr, (14, 22), [(14, 5), (27, 2)], "fumerolles", [(14, 10, "O")])
    return sokoban(gr, (14, 22), "fumerolles")


# ---------------------------------------------------------------------------
# 9. Le Lac de lave figé
# ---------------------------------------------------------------------------
def lac_lave():
    gr = montagne(28, 22)
    for y in range(22):
        for x in range(28):
            if ((x - 14) / 10) ** 2 + ((y - 11) / 7) ** 2 <= 1:
                gr[x, y] = ";"
    gr.rect(14, 4, 14, 18, "~")                                   # une veine de lave encore chaude
    gr.rect(10, 11, 24, 11, ",")                                  # la croûte solide, depuis l'est
    gr[14, 11] = "="
    gr[27, 10] = ","; gr[27, 11] = ","
    gr[20, 11] = '"'                                              # un roc fêlé sur la croûte
    gr[2, 4] = "s"
    gr[3, 18] = "c"; gr[9, 11] = "c"
    gr[24, 4] = "["
    r = roc("lac", 20, 11)
    corps = """
au_chargement fb_lac_ev
entree col 26 10 gauche
sortie 27 10 basalte_col lac
sortie 27 11 basalte_col lac
%s
pnj lou P_HABITANT 23 14 haut evenement fb_lou_ev
examiner 2 4 fb_stele_lac_ev
coffre lac_bout 9 11 fb_coffre_lac Plume de vent
coffre fb_lac_rive 3 18 fb_coffre_lac_2 Pain de forgeron
rencontre 8 17 salamandres
rencontre 22 4 braises
""" % r
    gr[23, 14] = ","
    ecrire("basalte_lac_lave", entete(9, "Le Lac de lave figé", "Lac de lave figé",
                                      [("Lac de lave figé", 14, 21)], corps),
           gr, (26, 10), [(20, 11, "roc"), (2, 4, "stèle"), (3, 18, "coffre")])
    verif(gr, (26, 10), [(9, 11)], "lac", [(20, 11, ",")])


# ---------------------------------------------------------------------------
# 10. Le Belvédère
# ---------------------------------------------------------------------------
def belvedere():
    gr = montagne(26, 20)
    gr.rect(1, 2, 24, 6, ".")
    gr.rect(1, 2, 24, 2, "b")
    gr[13, 3] = "s"                                               # la statue du premier fondeur
    gr[4, 4] = "["; gr[21, 4] = "["
    gr[23, 16] = '"'
    gr[23, 17] = "c"
    for (x, y) in ((22, 16), (24, 16), (22, 17), (24, 17), (22, 18), (23, 18), (24, 18)):
        gr[x, y] = "#"
    gr[3, 15] = "S"
    gr[12, 19] = "O"
    r = roc("belvedere", 23, 16)
    corps = """
au_chargement fb_belvedere_ev
entree mines 12 18 haut
sortie 12 19 basalte_mines belvedere
%s
examiner 13 3 fb_statue_fondeur
pnj ermite_f P_HABITANT 9 8 bas parler fb_ermite
coffre belvedere 23 17 fb_coffre_belvedere Champignon doré
rencontre 18 10 cendres
"""  % r
    ecrire("basalte_belvedere", entete(10, "Le Belvédère", "Belvédère",
                                       [("Belvédère", 12, 19), ("Statue du premier fondeur", 13, 0)], corps),
           gr, (12, 18), [(13, 3, "statue"), (23, 16, "roc"), (3, 15, "cristal")])
    verif(gr, (12, 18), [(23, 17)], "belvedere", [(23, 16, ",")])


# ---------------------------------------------------------------------------
# 11. La Bouche du volcan
# ---------------------------------------------------------------------------
def bouche():
    gr = montagne(30, 24)
    for y in range(24):
        for x in range(30):
            if ((x - 15) / 9) ** 2 + ((y - 9) / 6) ** 2 <= 1:
                gr[x, y] = ";"                                     # le cratère figé
    gr.rect(14, 2, 15, 22, ",")                                   # le chemin de crête
    gr.rect(2, 9, 13, 9, ",")
    gr.rect(1, 2, 28, 2, "#")
    gr[14, 2] = "D"; gr[15, 2] = "D"                              # la porte de la Grande Forge
    gr[14, 23] = "O"; gr[15, 23] = "O"
    gr.rect(1, 2, 3, 6, "'"); gr.rect(26, 2, 28, 6, "'")         # des coulées
    gr[2, 10] = "c"; gr[26, 20] = "c"
    gr[22, 18] = "S"
    gr[8, 20] = '"'
    r = roc("bouche", 8, 20)
    gr.rect(7, 20, 7, 22, "#"); gr.rect(9, 20, 9, 22, "#")
    gr[8, 22] = "c"
    corps = """
au_chargement fb_bouche_ev
entree ville 14 22 haut
entree forge 14 3 bas
si labo2_fini tuile 26 13 Y
si labo2_fini sortie 26 13 labo3_escalier bouche
entree labo3 26 14 bas
sortie 14 23 basalte_hautefonte bouche
sortie 15 23 basalte_hautefonte bouche
sortie 14 2 basalte_forge_soufflets bouche
sortie 15 2 basalte_forge_soufflets bouche
si_pas foyers_rallumes examiner 14 2 fb_porte_forge_fermee
si foyers_rallumes tuile 14 2 O
si foyers_rallumes tuile 15 2 O
%s
coffre bouche_1 2 10 fb_coffre_bouche Pain de forgeron
coffre bouche_2 26 20 fb_coffre_bouche_2 Plume de vent
coffre bouche_3 8 22 fb_coffre_bouche_3 Champignon doré
rencontre 15 14 cratere
rencontre 6 9 braises
rencontre 22 21 salamandres
""" % r
    ecrire("basalte_bouche", entete(11, "La Bouche du volcan", "Bouche du volcan",
                                    [("Bouche du volcan", 15, 23), ("Porte de la Grande Forge", 14, 0)], corps),
           gr, (14, 22), [(14, 3, "porte"), (22, 18, "cristal"), (2, 10, "coffre"), (26, 20, "coffre 2")])
    verif(gr, (14, 22), [(8, 22)], "bouche", [(8, 20, ",")])


# ---------------------------------------------------------------------------
# 12-15. La Grande Forge (donjon)
# ---------------------------------------------------------------------------
def forge_soufflets():
    gr = Grille(28, 22, ",")
    gr.mur(1, 6, 26, 6)
    gr[14, 6] = "D"
    gr[14, 3] = "Y"
    gr[14, 21] = "O"
    for (x, y) in ((7, 13), (14, 15), (21, 13)):
        gr[x, y] = "0"
    for (x, y) in ((4, 9), (14, 9), (24, 9)):
        gr[x, y] = "9"
    gr.rect(10, 16, 12, 18, "~"); gr.rect(16, 16, 18, 18, "~")
    gr.rect(1, 17, 3, 20, ";"); gr.rect(24, 17, 26, 20, ";")
    gr[2, 8] = "q"
    gr[25, 15] = "S"
    gr[3, 3] = "c"; gr[24, 3] = "c"
    p = plaques("soufflets", gr, "tuile 14 6 O\ndialogue fb_soufflets_ouverts\n")
    corps = """
au_chargement fb_forge_entree_ev
entree bouche 14 20 haut
entree moules 14 4 bas
sortie 14 21 basalte_bouche forge
sortie 14 3 basalte_forge_moules soufflets
%s
si plaques_soufflets tuile 14 6 O
examiner 2 8 fb_plaque_soufflets
coffre souf_1 3 3 fb_coffre_soufflets Pain de forgeron
coffre souf_2 24 3 fb_coffre_soufflets_2 Champignon doré
rencontre 6 18 cratere
rencontre 21 10 braises
""" % p
    ecrire("basalte_forge_soufflets", entete(12, "Donjon 1 — La Salle des Soufflets", "Forge : Salle des Soufflets",
                                             [("Salle des Soufflets", 14, 22), ("Escalier", 14, 0)], corps,
                                             exterieur=False),
           gr, (14, 20), [(7, 13, "rocher"), (25, 15, "cristal"), (2, 8, "plaque")])
    verif(gr, (14, 20), [(14, 3), (3, 3), (24, 3)], "soufflets", [(14, 6, "O")])
    return sokoban(gr, (14, 20), "soufflets")


def forge_moules():
    gr = Grille(28, 20, ",")
    gr.mur(1, 9, 26, 11)
    gr[14, 10] = ","; gr[14, 9] = ","; gr[14, 11] = ","          # le goulet : le Golem fêlé y attend
    gr.rect(4, 13, 9, 16, "~")                                    # un bain de fonte
    gr[2, 12] = "c"; gr[22, 4] = "c"
    gr[2, 17] = "Y"; gr[14, 2] = "Y"
    gr[25, 17] = "S"
    gr[20, 15] = '"'; gr.rect(19, 13, 21, 13, "#"); gr[19, 14] = "#"; gr[21, 14] = "#"
    gr[19, 15] = "#"; gr[21, 15] = "#"; gr[20, 14] = "c"
    r = roc("moules", 20, 15)
    corps = """
au_chargement fb_moules_ev
entree soufflets 3 17 droite
entree enclumes 14 3 bas
sortie 2 17 basalte_forge_soufflets moules
sortie 14 2 basalte_forge_enclumes moules
%s
si_pas golem_vaincu rencontre 14 10 golem fb_golem_vaincu
coffre moules_1 2 12 fb_coffre_moules Plume de vent
coffre moules_2 22 4 fb_coffre_moules_2 Pain de forgeron
coffre moules_3 20 14 fb_coffre_moules_3 Champignon doré
rencontre 20 17 cratere
rencontre 8 5 cendres
""" % r
    EVENEMENTS.append("== fb_golem_vaincu\ndialogue fb_golem_battu\nobjet Clé de fer\ndrapeau golem_vaincu\n")
    ecrire("basalte_forge_moules", entete(13, "Donjon 2 — La Galerie des Moules", "Forge : Galerie des Moules",
                                          [("Galerie basse", 14, 19), ("Galerie haute", 14, 8)], corps,
                                          exterieur=False),
           gr, (3, 17), [(14, 10, "golem"), (25, 17, "cristal"), (20, 15, "roc")])
    verif(gr, (3, 17), [(14, 2), (22, 4)], "moules", [(14, 10, ",")])
    verif(gr, (3, 17), [(20, 14)], "moules coffre", [(20, 15, ",")])


def forge_enclumes():
    gr = Grille(28, 22, ",")
    gr.mur(1, 6, 26, 6)
    gr[14, 6] = "D"                                               # porte de fer (Clé de fer)
    gr[14, 3] = "Y"
    gr[14, 21] = "O"
    gr.mur(9, 7, 9, 20); gr.mur(18, 7, 18, 20)
    gr[9, 13] = '"'; gr[18, 11] = '"'                             # deux rocs fêlés ouvrent les ailes
    for (x, y) in ((4, 10), (6, 15), (22, 9), (24, 16)):
        gr[x, y] = "X"
    gr[3, 9] = "c"; gr[23, 18] = "c"
    gr[13, 9] = "s"
    gr[24, 12] = "S"
    r1 = roc("enclumes_o", 9, 13)
    r2 = roc("enclumes_e", 18, 11)
    corps = """
au_chargement fb_enclumes_ev
entree moules 14 20 haut
entree coeur 14 4 bas
sortie 14 21 basalte_forge_moules enclumes
sortie 14 3 basalte_forge_coeur enclumes
%s
%s
%s
examiner 13 9 fb_plaque_enclumes_ev
coffre encl_1 3 9 fb_coffre_enclumes Pain de forgeron
coffre encl_2 23 18 fb_coffre_enclumes_2 Champignon doré
rencontre 5 18 cratere
rencontre 13 15 braises
rencontre 22 14 salamandres
""" % (r1, r2, porte_a_cle("fb_porte_fer", 14, 6, "Clé de fer", "fb_porte_fer", "fb_porte_fer_ouverte"))
    ecrire("basalte_forge_enclumes", entete(14, "Donjon 3 — La Salle des Enclumes", "Forge : Salle des Enclumes",
                                            [("Salle des Enclumes", 13, 22), ("Aile ouest", 4, 13), ("Aile est", 23, 13)],
                                            corps, exterieur=False),
           gr, (14, 20), [(14, 6, "porte"), (13, 9, "plaque"), (9, 13, "roc o"), (18, 11, "roc e")])
    verif(gr, (14, 20), [(3, 9), (23, 18), (24, 12)], "enclumes", [(9, 13, ","), (18, 11, ",")])
    verif(gr, (14, 20), [(14, 3)], "enclumes porte", [(14, 6, "O")])


def forge_coeur():
    gr = Grille(24, 18, ",")
    gr[11, 3] = "^"
    gr.rect(1, 2, 3, 16, "'"); gr.rect(20, 2, 22, 16, "'")        # deux coulées… figées
    gr.rect(1, 2, 3, 16, ";"); gr.rect(20, 2, 22, 16, ";")
    gr[11, 17] = "O"
    gr[18, 15] = "S"
    EVENEMENTS.append("""== fb_givrenoir_vaincu
dialogue fb_givrenoir_battu
secousse 20
drapeau givrenoir_vaincu
aller basalte_forge_coeur apres
""")
    EVENEMENTS.append("""== fb_roc_ancre
cinematique basalte_feu
dialogue fb_feu_revient
fin_cinematique
tuile 11 3 -
drapeau ancre_5
dialogue fb_ancre_detruite
flash
aller basalte_hautefonte fete
""")
    corps = """
au_chargement fb_coeur_ev
entree enclumes 11 16 haut
entree apres 11 5 haut
sortie 11 17 basalte_forge_enclumes coeur
si_pas givrenoir_vaincu rencontre 11 6 givrenoir fb_givrenoir_vaincu
si givrenoir_vaincu si_pas ancre_5 roc ancre 11 3 fb_roc_ancre fb_ancre_deja
si_pas givrenoir_vaincu examiner 11 3 fb_ancre_avant
si ancre_5 tuile 11 3 -
si ancre_5 remplacer ; ~
"""
    ecrire("basalte_forge_coeur", entete(15, "Donjon 4 — Le Cœur de la Montagne (fin)", "Forge : Cœur de la Montagne",
                                         [("Cœur de la Montagne (ancre d'ombre)", 11, 0)], corps, exterieur=False),
           gr, (11, 16), [(18, 15, "cristal"), (11, 4, "ancre")])


# ---------------------------------------------------------------------------
# Événements de l'histoire
# ---------------------------------------------------------------------------
def evenements_histoire():
    E = EVENEMENTS
    devinette("fb_marcel_ev", "fb_marcel", "i1", 4, "Le feu|L'eau|Le vent|Un clou")
    devinette("fb_stele_lac_ev", "fb_stele_lac", "i2", 2, "Un marteau|Une ombre|Une pierre|Une étoile")
    devinette("fb_plaque_enclumes_ev", "fb_plaque_enclumes", "i3", 1, "Le silence|Le fer|Le feu|L'eau")
    E.append("""== fb_arrivee
si_pas vu_basalte
attendre 20
cinematique basalte_montagne
dialogue fb_arrivee_cine
fin_cinematique
dialogue fb_arrivee
drapeau vu_basalte

== fb_ville_ev
si_pas vu_hautefonte
dialogue fb_hautefonte_arrivee
drapeau vu_hautefonte

== fb_forge_ev
si_pas lecon_tobias
arreter_si_pas vu_hautefonte
drapeau lecon_tobias
cinematique basalte_forge
dialogue fb_lecon
fin_cinematique
dialogue fb_lecon_suite

== fb_veillee_ev
si_pas veillee_basalte
drapeau veillee_basalte
dialogue fb_veillee

== fb_tobias_ev
dialogue_selon pia_sauvee fb_tobias_merci fb_tobias

== fb_garance_ev
dialogue_selon ancre_5 fb_garance_fin fb_garance
arreter_si ancre_5
arreter_si foyers_rallumes
arreter_si_moins grand_foyer_ 3
dialogue fb_garance_trois
drapeau foyers_rallumes
aller basalte_hautefonte fete

== fb_barnabe_ev
dialogue_selon lanterne_barnabe fb_barnabe_merci fb_barnabe
arreter_si lanterne_barnabe
dialogue fb_barnabe_enigmes
arreter_si_moins choix_i 3
dialogue fb_barnabe_cadeau
objet Lanterne de mineur
drapeau lanterne_barnabe

== fb_lou_ev
dialogue_selon pioche_rendue fb_lou_merci fb_lou
arreter_si pioche_rendue
arreter_si_pas_objet Pioche d'étoile
retirer_objet Pioche d'étoile
dialogue fb_lou_rendu
objet Pain de forgeron
objet Plume de vent
drapeau pioche_rendue

== fb_mines_ev
si_pas vu_mines
dialogue fb_mines_arrivee
drapeau vu_mines

== fb_pia_cris
dialogue fb_pia_cris

== fb_ponts_ev
si_pas vu_ponts
dialogue fb_ponts_arrivee
drapeau vu_ponts

== fb_fumerolles_ev
si_pas vu_fumerolles
dialogue fb_fumerolles_arrivee
drapeau vu_fumerolles

== fb_lac_ev
si_pas vu_lac_lave
dialogue fb_lac_arrivee
drapeau vu_lac_lave

== fb_belvedere_ev
si_pas vu_belvedere
dialogue fb_belvedere_arrivee
drapeau vu_belvedere

== fb_statue_fondeur
dialogue fb_statue_fondeur_texte

== fb_stele_fumerolles
dialogue fb_stele_fumerolles_texte

== fb_bouche_ev
si_pas vu_bouche
dialogue fb_bouche_arrivee
drapeau vu_bouche

== fb_porte_bouche_fermee
dialogue fb_porte_bouche_fermee

== fb_porte_forge_fermee
dialogue fb_porte_forge_fermee

== fb_grand_foyer_froid
dialogue fb_grand_foyer_froid

== fb_grand_foyer_allume
dialogue fb_grand_foyer_allume

== fb_forge_entree_ev
si_pas vu_grande_forge
dialogue fb_forge_arrivee
drapeau vu_grande_forge

== fb_plaque_soufflets
dialogue fb_plaque_soufflets_texte

== fb_moules_ev
si_pas vu_moules
dialogue fb_moules_arrivee
drapeau vu_moules

== fb_enclumes_ev
si_pas vu_enclumes
dialogue fb_enclumes_arrivee
drapeau vu_enclumes

== fb_coeur_ev
si_pas vu_coeur_montagne
dialogue fb_coeur_arrivee
drapeau vu_coeur_montagne

== fb_ancre_avant
dialogue fb_ancre_avant

== fb_fete
si ancre_5
si_pas basalte_fete_vue
dialogue fb_fete
drapeau basalte_fete_vue
objet Marteau de Hautefonte
dialogue fb_fin_partie
""")


if __name__ == "__main__":
    col(); hautefonte(); interieurs()
    n1 = mines()
    ponts()
    n2 = fumerolles()
    lac_lave(); belvedere(); bouche()
    n3 = forge_soufflets()
    forge_moules(); forge_enclumes(); forge_coeur()
    evenements_histoire()
    print("énigmes des rochers résolues (états explorés) : mines %d, fumerolles %d, soufflets %d" % (n1, n2, n3))
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cartes", "evenements.txt")
    s = open(p, encoding="utf-8").read()
    debut = "# === Monde 5 : Forges de Basalte (généré par outils/construire_basalte.py) ==="
    fin = "# === fin du monde 5 (généré) ==="
    if debut in s:
        s = s[:s.index(debut)] + s[s.index(fin) + len(fin):].lstrip("\n")
    s = s.rstrip("\n") + "\n\n" + debut + "\n" + "\n".join(EVENEMENTS) + fin + "\n"
    open(p, "w", encoding="utf-8").write(s)
    print("événements du monde 5 :", len(EVENEMENTS))
