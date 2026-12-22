#!/usr/bin/env python3
"""Chapitre 3 — MONDE 5 : la Jungle des Titans (cartes/jungle_*.txt), 30 cartes.

De DidiKaria : le thème et l'ordre des 6 mondes (validés le 16/12/2026) ; une clé de la Geôle
d'Obsidienne par monde ; Léo parle à ses frères et à leurs alliés par le lien mental (sa fiche).
PROPOSITION (le reste) : Canopée, le village dans les arbres ; Kalo le jeune chef, Amaya la
guérisseuse et le petit Pépin ; la jungle qui se fane depuis que Nox a planté la cinquième clé
dans le cœur du Grand Titan ; les blocs de pierre ; la Fresque des saisons ; la Panthère noire et
le Titan d'ombre.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from dimension_commun import terrain, orner, pont_cond  # noqa: E402
from construire_sources import sokoban  # noqa: E402

M = {"prefixe": "jungle_", "titre": "Chapitre 3 — Monde 5", "lieu": "Jungle des Titans",
     "outil": "construire_jungle.py", "ambiance": "petales"}
T = "jungle"
CARTES = []
EVENTS_PORTES = []


def C(court, num, titre, lieu, w=26, h=20, iles=None, village=False):
    c = Carte(M, court, num, titre, lieu, w, h, T, fond=",", bord=None)
    c.iles = iles or [(w // 2, h // 2, w // 2 - 2, h // 2 - 2, True)]
    c.village, c.ponts_cond = village, []
    c.choix_decor = "AAaarWGnp" if not village else "Aal<n"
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
quai = C("lisiere", 1, "La Lisière", "Lisière")
voies = C("sentier_lianes", 2, "Le Sentier des lianes", "Sentier des lianes", 28, 16, [(7, 8, 5, 5, True), (20, 8, 6, 5, True)])
porte = C("entree_village", 3, "L'Entrée de Canopée", "Entrée de Canopée")
place = C("place", 4, "La Place des Racines", "Place des Racines", 30, 22, village=True)
ateliers = C("quartier_huttes", 5, "Le Quartier des huttes", "Quartier des huttes", 28, 18, village=True)
marche = C("marche_fruits", 6, "Le Marché aux fruits", "Marché aux fruits", 26, 18, village=True)
opaline = C("hutte_kalo", 7, "La Hutte de Kalo", "Hutte de Kalo", 24, 18, village=True)
gare = C("riviere", 8, "La Rivière", "Rivière", 28, 18)
entrepot_1 = C("blocs_1", 9, "Les Blocs du Titan I", "Blocs du Titan I", 24, 18)
chaufferie = C("foret_geante", 10, "La Forêt géante", "Forêt géante", 28, 18)
fourneaux = C("grotte_torches", 11, "La Grotte aux torches", "Grotte aux torches", 26, 18)
passerelles = C("ponts_corde", 12, "Les Ponts de corde", "Ponts de corde", 28, 16, [(14, 8, 12, 5, True)])
ascenseurs = C("cascade", 13, "La Grande Cascade", "Grande Cascade", 26, 20, [(7, 10, 5, 7, True), (20, 10, 5, 7, False)])
fontaine = C("source_vie", 14, "La Source de vie", "Source de vie", 26, 18)
jardin = C("jardin_fleurs", 15, "Le Jardin des fleurs géantes", "Jardin des fleurs géantes", 28, 18)
cadrans = C("fresque_saisons", 16, "La Fresque des saisons", "Fresque des saisons", 26, 18)
usine = C("ruines", 17, "Les Ruines des Titans", "Ruines des Titans", 30, 20)
presse = C("racines", 18, "Les Racines géantes", "Racines géantes", 26, 20, [(13, 5, 9, 3, True), (13, 14, 9, 4, True)])
ombres = C("ombres_jungle", 19, "Les Ombres de la jungle", "Ombres de la jungle")
entrepot_2 = C("blocs_2", 20, "Les Blocs du Titan II", "Blocs du Titan II", 24, 18)
vapeur = C("orage", 21, "L'Orage tropical", "Orage tropical", 28, 18)
sentinelles = C("sentinelles", 22, "Les Sentinelles de pierre", "Sentinelles de pierre", 28, 18)
pied = C("pied_titan", 23, "Le Pied du Grand Titan", "Pied du Grand Titan", 28, 20)
h_hall = C("titan_jambes", 24, "Le Grand Titan — les jambes", "Grand Titan, les jambes")
h_engrenages = C("titan_bras", 25, "Le Grand Titan — les bras", "Grand Titan, les bras", 30, 16, [(15, 8, 13, 5, True)])
h_balancier = C("titan_epaules", 26, "Le Grand Titan — les épaules", "Grand Titan, les épaules", 28, 18)
h_anti = C("titan_gorge", 27, "Le Grand Titan — la gorge", "Grand Titan, la gorge", 26, 18)
h_coeur = C("titan_coeur", 28, "Le Cœur du Titan", "Cœur du Titan", 28, 22)
depot = C("hutte_amaya", 29, "La Hutte d'Amaya", "Hutte d'Amaya", 24, 18)
cadran = C("tete_titan", 30, "La Tête du Titan", "Tête du Titan", 26, 20)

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

gate(presse, "S", 12, "roc_jgroc")
gate(ombres, "E", 9, "ombre_jgom")
gate(vapeur, "E", 8, "egide_jgeg")
gate(sentinelles, "N", 13, "provoc_jgpv")
gate(pied, "N", 13, "titan_ouvert")
gate(h_anti, "N", 12, "jg_panthere_vaincue")
pont_cond(ascenseurs, (13, 10), (14, 10), "jamais_jg", "=")

for _c in CARTES:
    terrain(_c)

# --- dans le Grand Titan et les huttes : dalles du temple ----------------------------------------------
for c in (h_hall, h_engrenages, h_balancier, h_anti, h_coeur, opaline, depot):
    for y in range(c.h):
        for x in range(c.w):
            if c[x, y] == ",":
                c[x, y] = "m"
for c in (h_hall, h_engrenages, h_balancier, h_anti, h_coeur):
    c.choix_decor, c.sol_orne = "GZl", "m"


# --- les blocs du Titan : on pousse les pierres sur leurs marques ------------------------------------------
def blocs(c, paires, nom, note):
    for y in range(2, c.h - 2):
        for x in range(2, c.w - 2):
            c[x, y] = "m"
    for (ex, ey, sx, sy) in paires:
        c[ex, ey] = "0"; c[sx, sy] = "9"
        c.voir(sx, sy, "marque")
    c.l("plaques %s jg_%s_ev" % (nom, nom), "sol_rocher m",
        "si plaques_%s remplacer 9 !" % nom, "si plaques_%s remplacer 0 m" % nom)
    c[2, 2] = "<"
    c.l("panneau 2 2 %s" % note)
    assert sokoban(c.gr, c.depart, c.nom), c.nom
    ev("== jg_%s_ev\nflash\nsecousse 10\ndialogue jg_blocs_ok" % nom)


blocs(entrepot_1, [(8, 6, 8, 3), (14, 9, 18, 9), (11, 12, 11, 15)], "j1", "jg_note_blocs_1")
blocs(entrepot_2, [(15, 6, 15, 3), (9, 9, 5, 9), (12, 12, 12, 15)], "j2", "jg_note_blocs_2")

# --- la Fresque des saisons : du printemps à l'hiver --------------------------------------------------------
y = cadrans.h - 5
for k, nom in enumerate(("automne", "ete", "hiver", "printemps")):
    x = 6 + 4 * k
    cadrans[x, y] = str(k + 1)
    for (a, b) in ((x - 1, y), (x + 1, y), (x - 1, y + 1), (x, y + 1), (x + 1, y + 1)):
        cadrans[a, b] = "~"
    cadrans[x, y - 1] = ","
    cadrans.voir(x, y - 1, "levier %d" % (k + 1))
    cadrans[x, 4] = "<"
    cadrans.l("panneau %d 4 jg_saison_%s" % (x, nom))
    cadrans.voir(x, 5, "fresque")
cadrans[13, 1] = "D"
cadrans.ouvrir.append((13, 1, "O"))
cadrans[13, 2] = ","
cadrans.l("enigme 4213 porte 13 1 ok jg_saisons_ok erreur jg_saisons_erreur",
          "si enigme_jungle_fresque_saisons tuile 13 1 O")
cadrans[3, 6] = "Z"
cadrans.l("panneau 3 6 jg_regle_saisons")

# --- placements --------------------------------------------------------------------------------------
quai.entree("porte", 13, 10, "haut")
quai.depart = (13, 10)
quai.debut.append("au_chargement jg_arrivee")
voies.l("rencontre 20 6 jg_serpents")
porte[13, 4] = "Z"
porte.l("panneau 13 4 jg_statue_entree", "pnj garde P_HABITANT 15 6 bas parler jg_garde")
porte.debut.append("au_chargement jg_entree_ev")
for c, maisons in ((place, ((6, 5), (23, 5), (9, 16), (22, 16))), (ateliers, ((5, 5), (12, 4), (20, 5), (8, 13), (19, 13))),
                   (marche, ((5, 5), (20, 5))), (opaline, ((12, 4),)), (depot, ((6, 5), (17, 5)))):
    for (x, yy) in maisons:
        c[x, yy] = "h"
        c.voir(x, yy + 1, "hutte")
place[15, 10] = "G"
place.l("panneau 15 10 jg_racine_place", "pnj tipo2 P_HABITANT 11 13 droite parler jg_enfant_place",
        "pnj vieux P_HABITANT 19 9 bas parler jg_vieux", "pnj mere P_HABITANT 9 8 droite parler jg_mere")
place.debut.append("au_chargement jg_place_ev")
ateliers.l("pnj pecheur P_HABITANT 15 9 bas parler jg_pecheur", "pnj apprenti P_HABITANT 9 10 droite parler jg_apprenti")
for x in (8, 12, 16):
    marche[x, 9] = "}"
marche.l("pnj marchande P_HABITANT 12 11 haut parler jg_marchande", "panneau 12 9 jg_etal",
         "pnj enfant P_HABITANT 17 13 gauche parler jg_enfant")
opaline[9, 7] = "}"; opaline[15, 7] = "G"
opaline.l("pnj kalo P_HABITANT 12 8 bas parler jg_kalo_parle", "pnj grenouille P_HABITANT 14 10 gauche parler jg_pepin",
          "panneau 15 7 jg_masques")
opaline.debut.append("au_chargement jg_kalo_ev")
depot[11, 9] = "p"
depot.l("panneau 11 9 jg_statue_brisee", "pnj amaya P_HABITANT 15 11 gauche parler jg_amaya",
        "coffre jg_c_cabane 18 12 jg_coffre Fruit de vie")
depot[18, 12] = "c"
depot.voir(18, 12, "coffre")
gare.l("rencontre 18 6 jg_perroquets")
gare.debut.append("au_chargement jg_riviere_ev")
chaufferie.l("rencontre 9 12 jg_serpents", "rencontre 21 6 jg_mix")
fourneaux[18, 6] = "{"
epreuve(fourneaux, "brasero jgfeu 18 6 jg_feu", "jg_feu", "brasero_jgfeu", "jg_feu_ok")
fourneaux.voir(18, 7, "torche éteinte")
fourneaux.l("coffre jg_c_grotte 8 6 jg_coffre Fruit de vie")
fourneaux[8, 6] = "c"
fourneaux.voir(8, 6, "coffre")
fourneaux.debut.append("au_chargement jg_grotte_ev")
passerelles.l("rencontre 18 8 jg_scarabees")
passerelles.debut.append("au_chargement jg_passerelles_ev")
ascenseurs[10, 10] = "@"; ascenseurs[17, 10] = "@"
ascenseurs.l("portail jgp 10 10", "portail jgp 17 10", "si portail_jgp tuile 10 10 &", "si portail_jgp tuile 17 10 &")
ascenseurs.voir(10, 10, "portail"); ascenseurs.voir(17, 10, "portail")
ascenseurs.debut.append("au_chargement jg_cascade_ev")
jardin.l("rencontre 8 6 jg_perroquets", "rencontre 20 12 jg_mix")
fontaine[11, 7] = "{"
epreuve(fontaine, "source jgsrc 11 7 jg_source", "jg_source", "source_jgsrc", "jg_source_ok")
fontaine.voir(11, 8, "source")
fontaine.l("pnj jardinier P_HABITANT 16 9 gauche parler jg_jardinier")
usine.debut.append("au_chargement jg_ruines_ev")
usine.l("rencontre 20 6 jg_scarabees", "rencontre 9 14 jg_serpents")
usine[15, 5] = "n"
usine.l("panneau 15 5 jg_tete_tombee")
presse[13, 8] = "v"
epreuve(presse, "roc jgroc 13 8 jg_roc", "jg_roc", "roc_jgroc", "jg_roc_ok")
presse.l("si roc_jgroc tuile 13 8 ,")
presse.ouvrir.append((13, 8, ","))
presse.voir(13, 7, "racine violette")
epreuve(ombres, "ombre jgom 9 9 jg_ombre", "jg_ombre", "ombre_jgom", "jg_ombre_ok")
ombres.voir(9, 10, "ombre")
vapeur[18, 9] = "{"
epreuve(vapeur, "egide jgeg 18 9 jg_egide", "jg_egide", "egide_jgeg", "jg_egide_ok")
vapeur.voir(17, 9, "socle")
vapeur.l("rencontre 8 6 jg_mix")
sentinelles[20, 9] = "W"
epreuve(sentinelles, "provoc jgpv 20 9 jg_provoc", "jg_provoc", "provoc_jgpv", "jg_provoc_ok")
sentinelles.l("si provoc_jgpv tuile 20 9 ,")
sentinelles.ouvrir.append((20, 9, ","))
sentinelles.voir(19, 9, "sentinelle")
pied[13, 4] = "Z"
pied.l("examiner 13 4 jg_porte_titan_ev", "rencontre 20 12 jg_mix")
pied.voir(13, 5, "pied du titan")
pied.debut.append("au_chargement jg_pied_ev")
h_hall.debut.append("au_chargement jg_titan_ev")
h_hall.l("rencontre 13 6 jg_scarabees")
h_engrenages.l("rencontre 22 8 jg_mix", "coffre jg_c_branches 8 6 jg_coffre Fruit de vie")
h_engrenages[8, 6] = "c"
h_engrenages.voir(8, 6, "coffre")
h_balancier.l("rencontre 8 12 jg_perroquets", "rencontre 19 7 jg_serpents")
h_anti.l("si_pas jg_panthere_vaincue rencontre 13 8 jg_panthere_noire jg_apres_panthere")
h_anti.debut.append("au_chargement jg_anti_ev")
h_coeur[14, 4] = "G"
h_coeur.voir(14, 5, "cœur du titan")
h_coeur.l("si_pas jg_titan_vaincu rencontre 14 10 jg_titan jg_apres_titan", "examiner 14 4 jg_coeur_titan_ev")
h_coeur.debut.append("au_chargement jg_coeur_ev")
cadran.entree("titan", 13, 14, "haut")
cadran.depart = (13, 14)
cadran[13, 5] = "Y"
cadran.l("examiner 13 5 jg_porte_suivante", "pnj kalo P_HABITANT 17 9 gauche parler jg_kalo_fin")
cadran.voir(13, 6, "porte de lumière")
cadran.debut.append("au_chargement jg_tete_ev")

# =============================================================================
# Événements
# =============================================================================
def une_fois(nom, scene, avant=""):
    ev("== %s\n%ssi_pas vu_%s\nattendre 10\ndialogue %s\ndrapeau vu_%s" % (nom, avant, nom, scene, nom))


ev("""== jg_arrivee
si_pas jg_arrivee_vue
attendre 20
cinematique jungle_vue
dialogue jg_arrivee
fin_cinematique
dialogue jg_arrivee_2
drapeau jg_arrivee_vue
sauvegarder""")
for (nom, scene) in (("jg_entree_ev", "jg_entree"), ("jg_place_ev", "jg_place"), ("jg_kalo_ev", "jg_kalo"),
                     ("jg_riviere_ev", "jg_riviere"), ("jg_grotte_ev", "jg_grotte"), ("jg_passerelles_ev", "jg_passerelles"),
                     ("jg_cascade_ev", "jg_cascade"), ("jg_ruines_ev", "jg_ruines"), ("jg_pied_ev", "jg_pied"),
                     ("jg_titan_ev", "jg_titan_interieur"), ("jg_anti_ev", "jg_anti"), ("jg_coeur_ev", "jg_coeur")):
    une_fois(nom, scene)
ev("""== jg_porte_titan_ev
dialogue jg_porte_titan
arreter_si_pas plaques_j1
arreter_si_pas plaques_j2
arreter_si_pas enigme_jungle_fresque_saisons
arreter_si titan_ouvert
drapeau titan_ouvert
dialogue jg_titan_ouvert
@@TITAN@@""")
ev("""== jg_apres_panthere
drapeau jg_panthere_vaincue
dialogue jg_panthere_vaincue
@@PANTHERE@@sauvegarder""")
ev("""== jg_apres_titan
drapeau jg_titan_vaincu
dialogue jg_titan_vaincu
cinematique cle_obsidienne
dialogue jg_cle
fin_cinematique
objet Clé d'obsidienne
drapeau cle_geole_5
dialogue jg_lien_leo
flash
secousse 20
dialogue jg_jungle_refleurit
drapeau jg_fini
sauvegarder
aller jungle_tete_titan titan""")
ev("== jg_coeur_titan_ev\ndialogue_selon jg_fini jg_coeur_titan_apres jg_coeur_titan")
ev("""== jg_tete_ev
si_pas vu_jg_tete
attendre 20
dialogue jg_tete
drapeau vu_jg_tete
sauvegarder""")
ev("== jg_porte_suivante\ndialogue jg_porte_suivante\nchoix jggo 1 Partir pour les Canyons|Pas encore\narreter_si_pas choix_jggo\nflash\naller canyons_corniche porte")

if __name__ == "__main__":
    import monde
    for (ev_id, drapeau, c, scene) in EVENTS_PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, scene))
    ouvre_h = "".join("tuile %d %d %s\n" % xyc for xyc in pied.ponts_resolus.get("titan_ouvert", []))
    ouvre_a = "".join("tuile %d %d %s\n" % xyc for xyc in h_anti.ponts_resolus.get("jg_panthere_vaincue", []))
    monde.EVENEMENTS[:] = [e.replace("@@TITAN@@\n", ouvre_h).replace("@@PANTHERE@@", ouvre_a) for e in monde.EVENEMENTS]
    for c in CARTES:
        if c not in (entrepot_1, entrepot_2):
            orner(c)
        else:
            c.tailler()
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(29, "Chapitre 3, Jungle des Titans", M["outil"])
    print("jungle :", n, "cartes")
