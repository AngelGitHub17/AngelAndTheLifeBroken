#!/usr/bin/env python3
"""Chapitre 3 — MONDE 4 : le Marais des Lucioles (cartes/lucioles_*.txt), 30 cartes.

De DidiKaria : le thème et l'ordre des 6 mondes (validés le 16/12/2026) ; une clé de la Geôle
d'Obsidienne par monde ; Léo parle à ses frères et à leurs alliés par le lien mental (sa fiche).
PROPOSITION (le reste) : Hautjonc, le village sur pilotis ; Mère Saule et Maëva la passeuse ; les
lucioles éteintes depuis que Nox a planté la quatrième clé dans l'Arbre-Lanterne ; les troncs
flottants ; le Cercle des lanternes ; le Crapaud noir et le Feu-follet d'ombre.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from dimension_commun import terrain, orner, pont_cond  # noqa: E402
from construire_sources import sokoban  # noqa: E402

M = {"prefixe": "lucioles_", "titre": "Chapitre 3 — Monde 4", "lieu": "Marais des Lucioles",
     "outil": "construire_lucioles.py", "ambiance": "lucioles"}
T = "lucioles"
CARTES = []
EVENTS_PORTES = []


def C(court, num, titre, lieu, w=26, h=20, iles=None, village=False):
    c = Carte(M, court, num, titre, lieu, w, h, T, fond=",", bord=None)
    c.iles = iles or [(w // 2, h // 2, w // 2 - 2, h // 2 - 2, True)]
    c.village, c.ponts_cond = village, []
    c.choix_decor = "AAaarWGn" if not village else "Aal<n"
    CARTES.append(c)
    return c


def gate(c, cote, pos, drapeau, larg=2):
    cases = []
    for k in range(larg):
        for p in (1, 2):
            if cote == "E": cases.append((c.w - 1 - p, pos + k))
            elif cote == "O": cases.append((p, pos + k))
            elif cote == "N": cases.append((pos + k, p))
            else: cases.append((pos + k, c.h - 1 - p))
    c.ponts_cond.append((cases, drapeau, "=", False))


def epreuve(c, ligne, ev_id, drapeau, scene):
    c.l(ligne)
    EVENTS_PORTES.append((ev_id, drapeau, c, scene))




# ---------------------------------------------------------------------------
# Les 30 cartes
# ---------------------------------------------------------------------------
quai = C("ponton", 1, "Le Ponton d'arrivée", "Ponton d'arrivée")
voies = C("roseaux", 2, "Les Roseaux", "Roseaux", 28, 16, [(7, 8, 5, 5, True), (20, 8, 6, 5, True)])
porte = C("entree_village", 3, "L'Entrée de Hautjonc", "Entrée de Hautjonc")
place = C("place", 4, "La Place des Pilotis", "Place des Pilotis", 30, 22, village=True)
ateliers = C("quartier_pecheurs", 5, "Le Quartier des pêcheurs", "Quartier des pêcheurs", 28, 18, village=True)
marche = C("marche_flottant", 6, "Le Marché flottant", "Marché flottant", 26, 18, village=True)
opaline = C("cabane_saule", 7, "La Cabane de Mère Saule", "Cabane de Mère Saule", 24, 18, village=True)
gare = C("embarcadere", 8, "L'Embarcadère", "Embarcadère", 28, 18)
entrepot_1 = C("troncs_1", 9, "Les Troncs flottants I", "Troncs flottants I", 24, 18)
chaufferie = C("mangrove", 10, "La Mangrove", "Mangrove", 28, 18)
fourneaux = C("grotte_lanternes", 11, "La Grotte aux lanternes", "Grotte aux lanternes", 26, 18)
passerelles = C("passerelles", 12, "Les Passerelles de jonc", "Passerelles de jonc", 28, 16, [(14, 8, 12, 5, True)])
ascenseurs = C("eaux_noires", 13, "Les Eaux noires", "Eaux noires", 26, 20, [(7, 10, 5, 7, True), (20, 10, 5, 7, False)])
fontaine = C("source_claire", 14, "La Source claire", "Source claire", 26, 18)
jardin = C("jardin_nenuphars", 15, "Le Jardin de nénuphars", "Jardin de nénuphars", 28, 18)
cadrans = C("cercle_lanternes", 16, "Le Cercle des lanternes", "Cercle des lanternes", 26, 18)
usine = C("saules", 17, "Les Saules pleureurs", "Saules pleureurs", 30, 20)
presse = C("racines", 18, "Les Racines tordues", "Racines tordues", 26, 20, [(13, 5, 9, 3, True), (13, 14, 9, 4, True)])
ombres = C("ombres_marais", 19, "Les Ombres du marais", "Ombres du marais")
entrepot_2 = C("troncs_2", 20, "Les Troncs flottants II", "Troncs flottants II", 24, 18)
vapeur = C("brume", 21, "La Brume épaisse", "Brume épaisse", 28, 18)
sentinelles = C("sentinelles", 22, "Les Sentinelles de jonc", "Sentinelles de jonc", 28, 18)
pied = C("pied_arbre", 23, "Le Pied de l'Arbre-Lanterne", "Pied de l'Arbre-Lanterne", 28, 20)
h_hall = C("arbre_tronc", 24, "L'Arbre-Lanterne — le tronc", "Arbre-Lanterne, le tronc")
h_engrenages = C("arbre_branches", 25, "L'Arbre-Lanterne — les branches", "Arbre-Lanterne, les branches", 30, 16, [(15, 8, 13, 5, True)])
h_balancier = C("arbre_nids", 26, "L'Arbre-Lanterne — les nids", "Arbre-Lanterne, les nids", 28, 18)
h_anti = C("arbre_creux", 27, "L'Arbre-Lanterne — le creux", "Arbre-Lanterne, le creux", 26, 18)
h_coeur = C("arbre_coeur", 28, "Le Cœur de l'Arbre", "Cœur de l'Arbre", 28, 22)
depot = C("cabane_passeuse", 29, "La Cabane de la passeuse", "Cabane de la passeuse", 24, 18)
cadran = C("cime", 30, "La Cime lumineuse", "Cime lumineuse", 26, 20)

relier(quai, "E", 9, voies, "O", 7)
relier(voies, "E", 7, porte, "O", 9)
relier(porte, "N", 12, place, "S", 14)
relier(place, "O", 10, ateliers, "E", 8)
relier(place, "N", 14, marche, "S", 12)
relier(ateliers, "N", 12, opaline, "S", 11)
relier(ateliers, "O", 8, depot, "E", 8)
relier(place, "E", 10, gare, "O", 8)
relier(gare, "N", 13, entrepot_1, "S", 12)
relier(gare, "E", 8, chaufferie, "O", 8)
relier(chaufferie, "N", 13, fourneaux, "S", 12)
relier(chaufferie, "E", 8, passerelles, "O", 7)
relier(passerelles, "E", 7, ascenseurs, "O", 9)
relier(ascenseurs, "E", 9, jardin, "O", 8)
relier(jardin, "N", 13, fontaine, "S", 12)
relier(jardin, "E", 8, usine, "O", 9)
relier(usine, "N", 14, cadrans, "S", 12)
relier(usine, "E", 9, presse, "O", 13)
relier(presse, "S", 12, ombres, "N", 12)
relier(ombres, "O", 9, entrepot_2, "E", 8)
relier(ombres, "E", 9, vapeur, "O", 8)
relier(vapeur, "E", 8, sentinelles, "O", 8)
relier(sentinelles, "N", 13, pied, "S", 13)
relier(pied, "N", 13, h_hall, "S", 12)
relier(h_hall, "E", 9, h_engrenages, "O", 7)
relier(h_engrenages, "E", 7, h_balancier, "O", 8)
relier(h_balancier, "N", 13, h_anti, "S", 12)
relier(h_anti, "N", 12, h_coeur, "S", 13)

gate(presse, "S", 12, "roc_lcroc")
gate(ombres, "E", 9, "ombre_lcom")
gate(vapeur, "E", 8, "egide_lceg")
gate(sentinelles, "N", 13, "provoc_lcpv")
gate(pied, "N", 13, "arbre_ouvert")
gate(h_anti, "N", 12, "lc_crapaud_vaincu")
pont_cond(ascenseurs, (13, 10), (14, 10), "jamais_lc", "=")

for _c in CARTES:
    terrain(_c)

# --- dans l'Arbre-Lanterne et les cabanes : plancher ----------------------------------------------
for c in (h_hall, h_engrenages, h_balancier, h_anti, h_coeur, opaline, depot):
    for y in range(c.h):
        for x in range(c.w):
            if c[x, y] == ",":
                c[x, y] = "m"
for c in (h_hall, h_engrenages, h_balancier, h_anti, h_coeur):
    c.choix_decor, c.sol_orne = "GZl", "m"


# --- les troncs flottants : on les pousse pour faire un chemin ------------------------------------------
def troncs(c, paires, nom, note):
    for y in range(2, c.h - 2):
        for x in range(2, c.w - 2):
            c[x, y] = "m"
    for (ex, ey, sx, sy) in paires:
        c[ex, ey] = "0"; c[sx, sy] = "9"
        c.voir(sx, sy, "marque")
    c.l("plaques %s lc_%s_ev" % (nom, nom), "sol_rocher m",
        "si plaques_%s remplacer 9 !" % nom, "si plaques_%s remplacer 0 m" % nom)
    c[2, 2] = "<"
    c.l("panneau 2 2 %s" % note)
    assert sokoban(c.gr, c.depart, c.nom), c.nom
    ev("== lc_%s_ev\nflash\nsecousse 10\ndialogue lc_troncs_ok" % nom)


troncs(entrepot_1, [(8, 6, 8, 3), (14, 9, 18, 9), (11, 12, 11, 15)], "l1", "lc_note_troncs_1")
troncs(entrepot_2, [(15, 6, 15, 3), (9, 9, 5, 9), (12, 12, 12, 15)], "l2", "lc_note_troncs_2")

# --- le Cercle des lanternes : de la plus petite lumière à la plus grande --------------------------------------------------------
y = cadrans.h - 5
for k, nom in enumerate(("lune", "soleil", "luciole", "etoile")):
    x = 6 + 4 * k
    cadrans[x, y] = str(k + 1)
    for (a, b) in ((x - 1, y), (x + 1, y), (x - 1, y + 1), (x, y + 1), (x + 1, y + 1)):
        cadrans[a, b] = "~"
    cadrans[x, y - 1] = ","
    cadrans.voir(x, y - 1, "levier %d" % (k + 1))
    cadrans[x, 4] = "<"
    cadrans.l("panneau %d 4 lc_lanterne_%s" % (x, nom))
    cadrans.voir(x, 5, "lanterne")
cadrans[13, 1] = "D"
cadrans.ouvrir.append((13, 1, "O"))
cadrans[13, 2] = ","
cadrans.l("enigme 3412 porte 13 1 ok lc_lanternes_ok erreur lc_lanternes_erreur",
          "si enigme_lucioles_cercle_lanternes tuile 13 1 O")
cadrans[3, 6] = "Z"
cadrans.l("panneau 3 6 lc_regle_lanternes")

# --- placements --------------------------------------------------------------------------------------
quai.entree("porte", 13, 10, "haut")
quai.depart = (13, 10)
quai.debut.append("au_chargement lc_arrivee")
voies.l("rencontre 20 6 lc_crapauds")
porte[13, 4] = "Z"
porte.l("panneau 13 4 lc_totem_entree", "pnj garde P_HABITANT 15 6 bas parler lc_garde")
porte.debut.append("au_chargement lc_entree_ev")
for c, maisons in ((place, ((6, 5), (23, 5), (9, 16), (22, 16))), (ateliers, ((5, 5), (12, 4), (20, 5), (8, 13), (19, 13))),
                   (marche, ((5, 5), (20, 5))), (opaline, ((12, 4),)), (depot, ((6, 5), (17, 5)))):
    for (x, yy) in maisons:
        c[x, yy] = "h"
        c.voir(x, yy + 1, "cabane")
place[15, 10] = "G"
place.l("panneau 15 10 lc_lanterne_place", "pnj tipo2 P_HABITANT 11 13 droite parler lc_enfant_place",
        "pnj vieux P_HABITANT 19 9 bas parler lc_vieux", "pnj mere P_HABITANT 9 8 droite parler lc_mere")
place.debut.append("au_chargement lc_place_ev")
ateliers.l("pnj pecheur P_HABITANT 15 9 bas parler lc_pecheur", "pnj apprenti P_HABITANT 9 10 droite parler lc_apprenti")
for x in (8, 12, 16):
    marche[x, 9] = "}"
marche.l("pnj marchande P_HABITANT 12 11 haut parler lc_marchande", "panneau 12 9 lc_etal",
         "pnj enfant P_HABITANT 17 13 gauche parler lc_enfant")
opaline[9, 7] = "}"; opaline[15, 7] = "G"
opaline.l("pnj saule P_HABITANT 12 8 bas parler lc_saule_parle", "pnj grenouille P_HABITANT 14 10 gauche parler lc_tipo",
          "panneau 15 7 lc_herbes")
opaline.debut.append("au_chargement lc_saule_ev")
depot[11, 9] = "p"
depot.l("panneau 11 9 lc_barque", "pnj maeva P_HABITANT 15 11 gauche parler lc_maeva",
        "coffre lc_c_cabane 18 12 lc_coffre Tisane des marais")
depot[18, 12] = "c"
depot.voir(18, 12, "coffre")
gare.l("rencontre 18 6 lc_herons")
gare.debut.append("au_chargement lc_embarcadere_ev")
chaufferie.l("rencontre 9 12 lc_crapauds", "rencontre 21 6 lc_mix")
fourneaux[18, 6] = "{"
epreuve(fourneaux, "brasero lcfeu 18 6 lc_feu", "lc_feu", "brasero_lcfeu", "lc_feu_ok")
fourneaux.voir(18, 7, "lanterne éteinte")
fourneaux.l("coffre lc_c_grotte 8 6 lc_coffre Tisane des marais")
fourneaux[8, 6] = "c"
fourneaux.voir(8, 6, "coffre")
fourneaux.debut.append("au_chargement lc_grotte_ev")
passerelles.l("rencontre 18 8 lc_moustiques")
passerelles.debut.append("au_chargement lc_passerelles_ev")
ascenseurs[10, 10] = "@"; ascenseurs[17, 10] = "@"
ascenseurs.l("portail lcp 10 10", "portail lcp 17 10", "si portail_lcp tuile 10 10 &", "si portail_lcp tuile 17 10 &")
ascenseurs.voir(10, 10, "portail"); ascenseurs.voir(17, 10, "portail")
ascenseurs.debut.append("au_chargement lc_eaux_ev")
jardin.l("rencontre 8 6 lc_herons", "rencontre 20 12 lc_mix")
fontaine[11, 7] = "{"
epreuve(fontaine, "source lcsrc 11 7 lc_source", "lc_source", "source_lcsrc", "lc_source_ok")
fontaine.voir(11, 8, "source")
fontaine.l("pnj jardinier P_HABITANT 16 9 gauche parler lc_jardinier")
usine.debut.append("au_chargement lc_saules_ev")
usine.l("rencontre 20 6 lc_moustiques", "rencontre 9 14 lc_crapauds")
usine[15, 5] = "n"
usine.l("panneau 15 5 lc_saule_ancien")
presse[13, 8] = "v"
epreuve(presse, "roc lcroc 13 8 lc_roc", "lc_roc", "roc_lcroc", "lc_roc_ok")
presse.l("si roc_lcroc tuile 13 8 ,")
presse.ouvrir.append((13, 8, ","))
presse.voir(13, 7, "racine violette")
epreuve(ombres, "ombre lcom 9 9 lc_ombre", "lc_ombre", "ombre_lcom", "lc_ombre_ok")
ombres.voir(9, 10, "ombre")
vapeur[18, 9] = "{"
epreuve(vapeur, "egide lceg 18 9 lc_egide", "lc_egide", "egide_lceg", "lc_egide_ok")
vapeur.voir(17, 9, "socle")
vapeur.l("rencontre 8 6 lc_mix")
sentinelles[20, 9] = "W"
epreuve(sentinelles, "provoc lcpv 20 9 lc_provoc", "lc_provoc", "provoc_lcpv", "lc_provoc_ok")
sentinelles.l("si provoc_lcpv tuile 20 9 ,")
sentinelles.ouvrir.append((20, 9, ","))
sentinelles.voir(19, 9, "sentinelle")
pied[13, 4] = "Z"
pied.l("examiner 13 4 lc_porte_arbre_ev", "rencontre 20 12 lc_mix")
pied.voir(13, 5, "porte de l'arbre")
pied.debut.append("au_chargement lc_pied_ev")
h_hall.debut.append("au_chargement lc_arbre_ev")
h_hall.l("rencontre 13 6 lc_moustiques")
h_engrenages.l("rencontre 22 8 lc_mix", "coffre lc_c_branches 8 6 lc_coffre Tisane des marais")
h_engrenages[8, 6] = "c"
h_engrenages.voir(8, 6, "coffre")
h_balancier.l("rencontre 8 12 lc_herons", "rencontre 19 7 lc_crapauds")
h_anti.l("si_pas lc_crapaud_vaincu rencontre 13 8 lc_crapaud_noir lc_apres_crapaud")
h_anti.debut.append("au_chargement lc_anti_ev")
h_coeur[14, 4] = "G"
h_coeur.voir(14, 5, "cœur de l'arbre")
h_coeur.l("si_pas lc_feufollet_vaincu rencontre 14 10 lc_feufollet lc_apres_feufollet", "examiner 14 4 lc_coeur_arbre_ev")
h_coeur.debut.append("au_chargement lc_coeur_ev")
cadran.entree("arbre", 13, 14, "haut")
cadran.depart = (13, 14)
cadran[13, 5] = "Y"
cadran.l("examiner 13 5 lc_porte_suivante", "pnj saule P_HABITANT 17 9 gauche parler lc_saule_fin")
cadran.voir(13, 6, "porte de lumière")
cadran.debut.append("au_chargement lc_cime_ev")

# =============================================================================
# Événements
# =============================================================================
def une_fois(nom, scene, avant=""):
    ev("== %s\n%ssi_pas vu_%s\nattendre 10\ndialogue %s\ndrapeau vu_%s" % (nom, avant, nom, scene, nom))


ev("""== lc_arrivee
si_pas lc_arrivee_vue
attendre 20
cinematique lucioles_vue
dialogue lc_arrivee
fin_cinematique
dialogue lc_arrivee_2
drapeau lc_arrivee_vue
sauvegarder""")
for (nom, scene) in (("lc_entree_ev", "lc_entree"), ("lc_place_ev", "lc_place"), ("lc_saule_ev", "lc_saule"),
                     ("lc_embarcadere_ev", "lc_embarcadere"), ("lc_grotte_ev", "lc_grotte"), ("lc_passerelles_ev", "lc_passerelles"),
                     ("lc_eaux_ev", "lc_eaux"), ("lc_saules_ev", "lc_saules"), ("lc_pied_ev", "lc_pied"),
                     ("lc_arbre_ev", "lc_arbre"), ("lc_anti_ev", "lc_anti"), ("lc_coeur_ev", "lc_coeur")):
    une_fois(nom, scene)
ev("""== lc_porte_arbre_ev
dialogue lc_porte_arbre
arreter_si_pas plaques_l1
arreter_si_pas plaques_l2
arreter_si_pas enigme_lucioles_cercle_lanternes
arreter_si arbre_ouvert
drapeau arbre_ouvert
dialogue lc_arbre_ouvert
@@ARBRE@@""")
ev("""== lc_apres_crapaud
drapeau lc_crapaud_vaincu
dialogue lc_crapaud_vaincu
@@CRAPAUD@@sauvegarder""")
ev("""== lc_apres_feufollet
drapeau lc_feufollet_vaincu
dialogue lc_feufollet_vaincu
cinematique cle_obsidienne
dialogue lc_cle
fin_cinematique
objet Clé d'obsidienne
drapeau cle_geole_4
dialogue lc_lien_leo
flash
secousse 20
dialogue lc_lucioles_reviennent
drapeau lc_fini
sauvegarder
aller lucioles_cime arbre""")
ev("== lc_coeur_arbre_ev\ndialogue_selon lc_fini lc_coeur_arbre_apres lc_coeur_arbre")
ev("""== lc_cime_ev
si_pas vu_lc_cime
attendre 20
dialogue lc_cime
drapeau vu_lc_cime
sauvegarder""")
ev("== lc_porte_suivante\ndialogue lc_porte_suivante\nchoix lcgo 1 Partir pour la Jungle|Pas encore\narreter_si_pas choix_lcgo\nflash\naller jungle_lisiere porte")

if __name__ == "__main__":
    import monde
    for (ev_id, drapeau, c, scene) in EVENTS_PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, scene))
    ouvre_h = "".join("tuile %d %d %s\n" % xyc for xyc in pied.ponts_resolus.get("arbre_ouvert", []))
    ouvre_a = "".join("tuile %d %d %s\n" % xyc for xyc in h_anti.ponts_resolus.get("lc_crapaud_vaincu", []))
    monde.EVENEMENTS[:] = [e.replace("@@ARBRE@@\n", ouvre_h).replace("@@CRAPAUD@@", ouvre_a) for e in monde.EVENEMENTS]
    for c in CARTES:
        if c not in (entrepot_1, entrepot_2):
            orner(c)
        else:
            c.tailler()
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(28, "Chapitre 3, Marais des Lucioles", M["outil"])
    print("lucioles :", n, "cartes")
