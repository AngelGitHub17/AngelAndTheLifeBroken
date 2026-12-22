#!/usr/bin/env python3
"""Chapitre 3 — MONDE 3 : Rouages (cartes/rouages_*.txt), 30 cartes.

De DidiKaria : le thème et l'ordre des 6 mondes (validés le 16/12/2026) ; une clé de la Geôle
d'Obsidienne par monde ; Léo parle à ses frères et à leurs alliés par le lien mental (sa fiche).
PROPOSITION (le reste) : Engrenville, la ville des horlogers ; maîtresse Opaline et l'automate
Bouton ; le temps arrêté à midi moins une depuis que Nox a planté la troisième clé dans le Cœur
de la Grande Horloge ; les caisses des entrepôts ; la Salle des cadrans ; l'Automate noir et le
Mécanisme d'ombre.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from dimension_commun import terrain, orner, pont_cond  # noqa: E402
from construire_sources import sokoban  # noqa: E402

M = {"prefixe": "rouages_", "titre": "Chapitre 3 — Monde 3", "lieu": "Rouages",
     "outil": "construire_rouages.py", "ambiance": "poussiere"}
T = "rouages"
CARTES = []
EVENTS_PORTES = []


def C(court, num, titre, lieu, w=26, h=20, iles=None, village=False):
    c = Carte(M, court, num, titre, lieu, w, h, T, fond=",", bord=None)
    c.iles = iles or [(w // 2, h // 2, w // 2 - 2, h // 2 - 2, True)]
    c.village, c.ponts_cond = village, []
    c.choix_decor = "AAarWGnp" if not village else "Aal<n"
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
quai = C("quai", 1, "Le Quai d'arrivée", "Quai d'arrivée")
voies = C("voies", 2, "Les Voies de fret", "Voies de fret", 28, 16, [(7, 8, 5, 5, True), (20, 8, 6, 5, True)])
porte = C("porte_ville", 3, "La Porte d'Engrenville", "Porte d'Engrenville")
place = C("place", 4, "La Place du Grand Ressort", "Place du Grand Ressort", 30, 22, village=True)
ateliers = C("quartier_ateliers", 5, "Le Quartier des ateliers", "Quartier des ateliers", 28, 18, village=True)
marche = C("marche_pieces", 6, "Le Marché aux pièces", "Marché aux pièces", 26, 18, village=True)
opaline = C("atelier_opaline", 7, "L'Atelier d'Opaline", "Atelier d'Opaline", 24, 18, village=True)
gare = C("gare_vapeur", 8, "La Gare à vapeur", "Gare à vapeur", 28, 18)
entrepot_1 = C("entrepot_1", 9, "L'Entrepôt I", "Entrepôt I", 24, 18)
chaufferie = C("chaufferie", 10, "La Chaufferie", "Chaufferie", 28, 18)
fourneaux = C("fourneaux", 11, "Les Fourneaux éteints", "Fourneaux éteints", 26, 18)
passerelles = C("passerelles", 12, "Les Passerelles", "Passerelles", 28, 16, [(14, 8, 12, 5, True)])
ascenseurs = C("ascenseurs", 13, "Les Ascenseurs", "Ascenseurs", 26, 20, [(7, 10, 5, 7, True), (20, 10, 5, 7, False)])
fontaine = C("fontaine_huile", 14, "La Fontaine d'huile", "Fontaine d'huile", 26, 18)
jardin = C("jardin_mecanique", 15, "Le Jardin mécanique", "Jardin mécanique", 28, 18)
cadrans = C("salle_cadrans", 16, "La Salle des cadrans", "Salle des cadrans", 26, 18)
usine = C("usine", 17, "L'Usine silencieuse", "Usine silencieuse", 30, 20)
presse = C("presse", 18, "La Presse", "Presse", 26, 20, [(13, 5, 9, 3, True), (13, 14, 9, 4, True)])
ombres = C("ombres_rouages", 19, "Les Ombres des rouages", "Ombres des rouages")
entrepot_2 = C("entrepot_2", 20, "L'Entrepôt II", "Entrepôt II", 24, 18)
vapeur = C("tempete_vapeur", 21, "La Tempête de vapeur", "Tempête de vapeur", 28, 18)
sentinelles = C("sentinelles", 22, "Les Sentinelles de cuivre", "Sentinelles de cuivre", 28, 18)
pied = C("pied_horloge", 23, "Le Pied de la Grande Horloge", "Pied de la Grande Horloge", 28, 20)
h_hall = C("horloge_hall", 24, "La Grande Horloge — le hall", "Grande Horloge, le hall")
h_engrenages = C("horloge_engrenages", 25, "La Grande Horloge — les engrenages", "Grande Horloge, les engrenages", 30, 16, [(15, 8, 13, 5, True)])
h_balancier = C("horloge_balancier", 26, "La Grande Horloge — le balancier", "Grande Horloge, le balancier", 28, 18)
h_anti = C("horloge_antichambre", 27, "La Grande Horloge — l'antichambre", "Grande Horloge, l'antichambre", 26, 18)
h_coeur = C("horloge_coeur", 28, "Le Cœur de l'Horloge", "Cœur de l'Horloge", 28, 22)
depot = C("depot_automates", 29, "Le Dépôt des automates", "Dépôt des automates", 24, 18)
cadran = C("cadran_sommet", 30, "Le Cadran du sommet", "Cadran du sommet", 26, 20)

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

gate(presse, "S", 12, "roc_rgroc")
gate(ombres, "E", 9, "ombre_rgom")
gate(vapeur, "E", 8, "egide_rgeg")
gate(sentinelles, "N", 13, "provoc_rgpv")
gate(pied, "N", 13, "horloge_ouverte")
gate(h_anti, "N", 12, "rg_automate_vaincu")
pont_cond(ascenseurs, (13, 10), (14, 10), "jamais_rg", "=")

for _c in CARTES:
    terrain(_c)

# --- dans la Grande Horloge et les ateliers : parquet ----------------------------------------------
for c in (h_hall, h_engrenages, h_balancier, h_anti, h_coeur, opaline, depot):
    for y in range(c.h):
        for x in range(c.w):
            if c[x, y] == ",":
                c[x, y] = "m"
for c in (h_hall, h_engrenages, h_balancier, h_anti, h_coeur):
    c.choix_decor, c.sol_orne = "AGZl", "m"


# --- les entrepôts : caisses à pousser sur leurs marques ------------------------------------------
def entrepot(c, paires, nom, note):
    for y in range(2, c.h - 2):
        for x in range(2, c.w - 2):
            c[x, y] = "m"
    for (ex, ey, sx, sy) in paires:
        c[ex, ey] = "0"; c[sx, sy] = "9"
        c.voir(sx, sy, "marque")
    c.l("plaques %s rg_%s_ev" % (nom, nom), "sol_rocher m",
        "si plaques_%s remplacer 9 !" % nom, "si plaques_%s remplacer 0 m" % nom)
    c[2, 2] = "<"
    c.l("panneau 2 2 %s" % note)
    assert sokoban(c.gr, c.depart, c.nom), c.nom
    ev("== rg_%s_ev\nflash\nsecousse 10\ndialogue rg_caisses_ok" % nom)


entrepot(entrepot_1, [(8, 6, 8, 3), (14, 9, 18, 9), (11, 12, 11, 15)], "e1", "rg_note_entrepot_1")
entrepot(entrepot_2, [(15, 6, 15, 3), (9, 9, 5, 9), (12, 12, 12, 15)], "e2", "rg_note_entrepot_2")

# --- la Salle des cadrans : de l'aube au soir --------------------------------------------------------
y = cadrans.h - 5
for k, nom in enumerate(("18h", "6h", "12h", "9h")):
    x = 6 + 4 * k
    cadrans[x, y] = str(k + 1)
    for (a, b) in ((x - 1, y), (x + 1, y), (x - 1, y + 1), (x, y + 1), (x + 1, y + 1)):
        cadrans[a, b] = "~"
    cadrans[x, y - 1] = ","
    cadrans.voir(x, y - 1, "levier %d" % (k + 1))
    cadrans[x, 4] = "<"
    cadrans.l("panneau %d 4 rg_cadran_%s" % (x, nom))
    cadrans.voir(x, 5, "cadran")
cadrans[13, 1] = "D"
cadrans.ouvrir.append((13, 1, "O"))
cadrans[13, 2] = ","
cadrans.l("enigme 2431 porte 13 1 ok rg_cadrans_ok erreur rg_cadrans_erreur",
          "si enigme_rouages_salle_cadrans tuile 13 1 O")
cadrans[3, 6] = "Z"
cadrans.l("panneau 3 6 rg_regle_cadrans")

# --- placements --------------------------------------------------------------------------------------
quai.entree("porte", 13, 10, "haut")
quai.depart = (13, 10)
quai.debut.append("au_chargement rg_arrivee")
voies.l("rencontre 20 6 rg_rouages")
porte[13, 4] = "Z"
porte.l("panneau 13 4 rg_statue_porte", "pnj garde P_HABITANT 15 6 bas parler rg_garde")
porte.debut.append("au_chargement rg_porte_ev")
for c, maisons in ((place, ((6, 5), (23, 5), (9, 16), (22, 16))), (ateliers, ((5, 5), (12, 4), (20, 5), (8, 13), (19, 13))),
                   (marche, ((5, 5), (20, 5))), (opaline, ((12, 4),)), (depot, ((6, 5), (17, 5)))):
    for (x, yy) in maisons:
        c[x, yy] = "h"
        c.voir(x, yy + 1, "atelier")
place[15, 10] = "G"
place.l("panneau 15 10 rg_pendule_place", "pnj lisette P_HABITANT 11 13 droite parler rg_lisette",
        "pnj vieux P_HABITANT 19 9 bas parler rg_vieux", "pnj mere P_HABITANT 9 8 droite parler rg_mere")
place.debut.append("au_chargement rg_place_ev")
ateliers.l("pnj horloger P_HABITANT 15 9 bas parler rg_horloger", "pnj apprenti P_HABITANT 9 10 droite parler rg_apprenti")
for x in (8, 12, 16):
    marche[x, 9] = "}"
marche.l("pnj marchand P_HABITANT 12 11 haut parler rg_marchand", "panneau 12 9 rg_etal",
         "pnj enfant P_HABITANT 17 13 gauche parler rg_enfant")
opaline[9, 7] = "}"; opaline[15, 7] = "G"
opaline.l("pnj opaline P_HABITANT 12 8 bas parler rg_opaline_parle", "pnj bouton P_HABITANT 14 10 gauche parler rg_bouton",
          "panneau 15 7 rg_pendule_opaline")
opaline.debut.append("au_chargement rg_opaline_ev")
depot[11, 9] = "p"
depot.l("panneau 11 9 rg_automate_casse", "pnj gardienne P_HABITANT 15 11 gauche parler rg_gardienne",
        "coffre rg_c_depot 18 12 rg_coffre Huile de soin")
depot[18, 12] = "c"
depot.voir(18, 12, "coffre")
gare.l("rencontre 18 6 rg_coucous")
gare.debut.append("au_chargement rg_gare_ev")
chaufferie.l("rencontre 9 12 rg_rouages", "rencontre 21 6 rg_mix")
fourneaux[18, 6] = "{"
epreuve(fourneaux, "brasero rgfeu 18 6 rg_feu", "rg_feu", "brasero_rgfeu", "rg_feu_ok")
fourneaux.voir(18, 7, "fourneau éteint")
fourneaux.l("coffre rg_c_fourneaux 8 6 rg_coffre Huile de soin")
fourneaux[8, 6] = "c"
fourneaux.voir(8, 6, "coffre")
fourneaux.debut.append("au_chargement rg_fourneaux_ev")
passerelles.l("rencontre 18 8 rg_ressorts")
passerelles.debut.append("au_chargement rg_passerelles_ev")
ascenseurs[10, 10] = "@"; ascenseurs[17, 10] = "@"
ascenseurs.l("portail rgp 10 10", "portail rgp 17 10", "si portail_rgp tuile 10 10 &", "si portail_rgp tuile 17 10 &")
ascenseurs.voir(10, 10, "portail"); ascenseurs.voir(17, 10, "portail")
ascenseurs.debut.append("au_chargement rg_ascenseurs_ev")
jardin.l("rencontre 8 6 rg_coucous", "rencontre 20 12 rg_mix")
fontaine[11, 7] = "{"
epreuve(fontaine, "source rgsrc 11 7 rg_source", "rg_source", "source_rgsrc", "rg_source_ok")
fontaine.voir(11, 8, "fontaine")
fontaine.l("pnj jardinier P_HABITANT 16 9 gauche parler rg_jardinier")
usine.debut.append("au_chargement rg_usine_ev")
usine.l("rencontre 20 6 rg_ressorts", "rencontre 9 14 rg_rouages")
usine[15, 5] = "n"
usine.l("panneau 15 5 rg_affiche")
presse[13, 8] = "v"
epreuve(presse, "roc rgroc 13 8 rg_roc", "rg_roc", "roc_rgroc", "rg_roc_ok")
presse.l("si roc_rgroc tuile 13 8 ,")
presse.ouvrir.append((13, 8, ","))
presse.voir(13, 7, "métal violet")
epreuve(ombres, "ombre rgom 9 9 rg_ombre", "rg_ombre", "ombre_rgom", "rg_ombre_ok")
ombres.voir(9, 10, "ombre")
vapeur[18, 9] = "{"
epreuve(vapeur, "egide rgeg 18 9 rg_egide", "rg_egide", "egide_rgeg", "rg_egide_ok")
vapeur.voir(17, 9, "chaudière")
vapeur.l("rencontre 8 6 rg_mix")
sentinelles[20, 9] = "W"
epreuve(sentinelles, "provoc rgpv 20 9 rg_provoc", "rg_provoc", "provoc_rgpv", "rg_provoc_ok")
sentinelles.l("si provoc_rgpv tuile 20 9 ,")
sentinelles.ouvrir.append((20, 9, ","))
sentinelles.voir(19, 9, "sentinelle")
pied[13, 4] = "Z"
pied.l("examiner 13 4 rg_porte_horloge_ev", "rencontre 20 12 rg_mix")
pied.voir(13, 5, "porte de l'horloge")
pied.debut.append("au_chargement rg_pied_ev")
h_hall.debut.append("au_chargement rg_horloge_ev")
h_hall.l("rencontre 13 6 rg_ressorts")
h_engrenages.l("rencontre 22 8 rg_mix", "coffre rg_c_engrenages 8 6 rg_coffre Huile de soin")
h_engrenages[8, 6] = "c"
h_engrenages.voir(8, 6, "coffre")
h_balancier.l("rencontre 8 12 rg_coucous", "rencontre 19 7 rg_rouages")
h_anti.l("si_pas rg_automate_vaincu rencontre 13 8 rg_automate_noir rg_apres_automate")
h_anti.debut.append("au_chargement rg_anti_ev")
h_coeur[14, 4] = "G"
h_coeur.voir(14, 5, "cœur de l'horloge")
h_coeur.l("si_pas rg_mecanisme_vaincu rencontre 14 10 rg_mecanisme rg_apres_mecanisme", "examiner 14 4 rg_coeur_horloge_ev")
h_coeur.debut.append("au_chargement rg_coeur_ev")
cadran.entree("horloge", 13, 14, "haut")
cadran.depart = (13, 14)
cadran[13, 5] = "Y"
cadran.l("examiner 13 5 rg_porte_suivante", "pnj opaline P_HABITANT 17 9 gauche parler rg_opaline_fin")
cadran.voir(13, 6, "porte de lumière")
cadran.debut.append("au_chargement rg_cadran_ev")

# =============================================================================
# Événements
# =============================================================================
def une_fois(nom, scene, avant=""):
    ev("== %s\n%ssi_pas vu_%s\nattendre 10\ndialogue %s\ndrapeau vu_%s" % (nom, avant, nom, scene, nom))


ev("""== rg_arrivee
si_pas rg_arrivee_vue
attendre 20
cinematique rouages_vue
dialogue rg_arrivee
fin_cinematique
dialogue rg_arrivee_2
drapeau rg_arrivee_vue
sauvegarder""")
for (nom, scene) in (("rg_porte_ev", "rg_porte"), ("rg_place_ev", "rg_place"), ("rg_opaline_ev", "rg_opaline"),
                     ("rg_gare_ev", "rg_gare"), ("rg_fourneaux_ev", "rg_fourneaux"), ("rg_passerelles_ev", "rg_passerelles"),
                     ("rg_ascenseurs_ev", "rg_ascenseurs"), ("rg_usine_ev", "rg_usine"), ("rg_pied_ev", "rg_pied"),
                     ("rg_horloge_ev", "rg_horloge"), ("rg_anti_ev", "rg_anti"), ("rg_coeur_ev", "rg_coeur")):
    une_fois(nom, scene)
ev("""== rg_porte_horloge_ev
dialogue rg_porte_horloge
arreter_si_pas plaques_e1
arreter_si_pas plaques_e2
arreter_si_pas enigme_rouages_salle_cadrans
arreter_si horloge_ouverte
drapeau horloge_ouverte
dialogue rg_horloge_ouverte
@@HORLOGE@@""")
ev("""== rg_apres_automate
drapeau rg_automate_vaincu
dialogue rg_automate_vaincu
@@AUTOMATE@@sauvegarder""")
ev("""== rg_apres_mecanisme
drapeau rg_mecanisme_vaincu
dialogue rg_mecanisme_vaincu
cinematique cle_obsidienne
dialogue rg_cle
fin_cinematique
objet Clé d'obsidienne
drapeau cle_geole_3
dialogue rg_lien_leo
flash
secousse 20
dialogue rg_temps_repart
drapeau rg_fini
sauvegarder
aller rouages_cadran_sommet horloge""")
ev("== rg_coeur_horloge_ev\ndialogue_selon rg_fini rg_coeur_horloge_apres rg_coeur_horloge")
ev("""== rg_cadran_ev
si_pas vu_rg_cadran
attendre 20
dialogue rg_cadran
drapeau vu_rg_cadran
sauvegarder""")
ev("== rg_porte_suivante\ndialogue rg_porte_suivante\nchoix rggo 1 Partir pour le Marais|Pas encore\narreter_si_pas choix_rggo\nflash\naller lucioles_ponton porte")

if __name__ == "__main__":
    import monde
    for (ev_id, drapeau, c, scene) in EVENTS_PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, scene))
    ouvre_h = "".join("tuile %d %d %s\n" % xyc for xyc in pied.ponts_resolus.get("horloge_ouverte", []))
    ouvre_a = "".join("tuile %d %d %s\n" % xyc for xyc in h_anti.ponts_resolus.get("rg_automate_vaincu", []))
    monde.EVENEMENTS[:] = [e.replace("@@HORLOGE@@\n", ouvre_h).replace("@@AUTOMATE@@", ouvre_a) for e in monde.EVENEMENTS]
    for c in CARTES:
        if c not in (entrepot_1, entrepot_2):
            orner(c)
        else:
            c.tailler()
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(27, "Chapitre 3, Rouages", M["outil"])
    print("rouages :", n, "cartes")
