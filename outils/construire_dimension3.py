#!/usr/bin/env python3
"""Chapitre 2 — DIMENSION 3 : le Désert des Étoiles (cartes/dim3_*.txt), 30 cartes.

Thème validé par DidiKaria (« Oui », 15/12/2026) : une nuit éternelle ; on avance en reformant
des constellations. Nox contrôle toujours Chaos (yeux violets).
PROPOSITION : les étoiles sont tombées du ciel ; le peuple des Veilleurs (Lyse, l'Astronome Azur),
l'Oasis de Minuit ; trois constellations (la Lyre, le Chariot, la Couronne) à reformer en poussant
les étoiles tombées sur leurs socles ; deux tracés d'étoiles (dalles dans l'ordre d'éclat) ;
le message de Chaos dans le sable ; le boss l'Éclipse (une forme d'ombre née de la magie de Nox).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from dimension_commun import terrain, pont_cond, orner  # noqa: E402
from construire_sources import sokoban  # noqa: E402

M = {"prefixe": "dim3_", "titre": "Chapitre 2 — Dimension 3", "lieu": "Désert des Étoiles",
     "outil": "construire_dimension3.py", "ambiance": "poussiere"}
T = "etoiles"
CARTES = []
EVENTS_PORTES = []


def C(court, num, titre, lieu, w=26, h=20, iles=None, village=False):
    c = Carte(M, court, num, titre, lieu, w, h, T, fond=",", bord=None)
    c.iles = iles or [(w // 2, h // 2, w // 2 - 2, h // 2 - 2, True)]
    c.village, c.ponts_cond = village, []
    c.choix_decor = "AAaarrv" if not village else "Aalpn"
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
dunes = C("dunes", 1, "Les Dunes de minuit", "Dunes de minuit")
piste = C("piste", 2, "La Piste des caravanes", "Piste des caravanes", 28, 18,
          [(7, 9, 5, 6, True), (20, 9, 6, 6, True)])
puits = C("puits", 3, "Le Puits d'étoiles", "Puits d'étoiles")
arche = C("arche", 4, "L'Arche de sable", "Arche de sable", 28, 16, [(7, 8, 5, 5, True), (21, 8, 5, 5, True)])
o_entree = C("oasis_entree", 5, "L'Entrée de l'Oasis de Minuit", "Entrée de l'oasis", village=True)
o_place = C("oasis_place", 6, "La Place de l'Oasis", "Place de l'Oasis", 30, 22, village=True)
marche = C("marche_nuit", 7, "Le Marché de la nuit", "Marché de la nuit", 26, 18, village=True)
astronome = C("astronome", 8, "La Tente de l'Astronome", "Tente de l'Astronome", 26, 18, village=True)
bassin = C("bassin", 9, "Le Bassin de minuit", "Bassin de minuit", 26, 18, village=True)
champ = C("champ", 10, "Le Champ des étoiles tombées", "Champ des étoiles tombées", 28, 20)
lyre = C("lyre", 11, "Le Socle de la Lyre", "Socle de la Lyre", 24, 18)
cratere = C("cratere", 12, "Le Cratère", "Cratère", 26, 20, [(13, 5, 9, 3, True), (13, 14, 9, 4, True)])
chariot = C("chariot", 13, "Le Socle du Chariot", "Socle du Chariot", 24, 18)
fanaux = C("fanaux", 14, "La Colline des fanaux", "Colline des fanaux", 26, 18)
couronne = C("couronne", 15, "Le Socle de la Couronne", "Socle de la Couronne", 24, 18)
d_entree = C("dalles", 16, "L'Entrée des Dalles du ciel", "Entrée des Dalles")
trace_1 = C("trace_lyre", 17, "Le Tracé de la Lyre", "Tracé de la Lyre", 26, 18)
abime = C("abime", 18, "L'Abîme étoilé", "Abîme étoilé", 26, 20, [(7, 10, 5, 7, True), (20, 10, 5, 7, False)])
nuit = C("nuit_noire", 19, "La Nuit noire", "Nuit noire")
pluie = C("pluie", 20, "La Pluie d'étoiles", "Pluie d'étoiles", 28, 18)
trace_2 = C("trace_couronne", 21, "Le Tracé de la Couronne", "Tracé de la Couronne", 26, 18)
canyon = C("canyon", 22, "L'Entrée du canyon", "Entrée du canyon")
c_gorge = C("gorge", 23, "La Gorge d'éclipse", "Gorge d'éclipse", 28, 18)
message = C("message", 24, "Le Sable écrit", "Sable écrit")
c_haut = C("canyon_haut", 25, "Le Haut du canyon", "Haut du canyon")
c_sortie = C("canyon_sortie", 26, "La Sortie du canyon", "Sortie du canyon")
o_porte = C("obs_porte", 27, "La Porte de l'Observatoire", "Porte de l'Observatoire")
o_cour = C("obs_cour", 28, "La Cour de l'Observatoire", "Cour de l'Observatoire", 30, 22)
o_esc = C("obs_escalier", 29, "L'Escalier du Zénith", "Escalier du Zénith", 24, 18)
zenith = C("zenith", 30, "Le Zénith", "Zénith", 28, 22)

relier(dunes, "E", 9, piste, "O", 8)
relier(piste, "E", 8, puits, "O", 9)
relier(puits, "S", 12, arche, "N", 6)
relier(arche, "E", 7, o_entree, "O", 9)
relier(o_entree, "E", 9, o_place, "O", 10)
relier(o_entree, "N", 12, astronome, "S", 12)
relier(o_entree, "S", 12, marche, "N", 12)
relier(o_place, "N", 14, d_entree, "S", 12)
relier(o_place, "E", 10, champ, "O", 9)
relier(o_place, "S", 14, bassin, "N", 12)
relier(champ, "E", 9, lyre, "O", 8)
relier(champ, "S", 13, cratere, "N", 12)
relier(cratere, "S", 12, chariot, "N", 11)
relier(cratere, "E", 13, fanaux, "O", 8)
relier(fanaux, "E", 8, couronne, "O", 8)
relier(d_entree, "N", 12, trace_1, "S", 12)
relier(trace_1, "E", 8, abime, "O", 9, larg=1)
relier(abime, "E", 9, nuit, "O", 9)
relier(nuit, "N", 12, pluie, "S", 13)
relier(pluie, "E", 8, trace_2, "O", 8)
relier(trace_2, "N", 12, canyon, "S", 12, larg=1)
relier(canyon, "E", 9, c_gorge, "O", 8)
relier(c_gorge, "E", 8, message, "O", 9)
relier(message, "N", 12, c_haut, "S", 12)
relier(c_haut, "N", 12, c_sortie, "S", 12)
relier(c_sortie, "N", 12, o_porte, "S", 12)
relier(o_porte, "N", 12, o_cour, "S", 14)
relier(o_cour, "N", 14, o_esc, "S", 11)
relier(o_esc, "N", 11, zenith, "S", 13)

gate(cratere, "S", 12, "roc_d3roc")
gate(fanaux, "E", 8, "brasero_d3feu")
gate(trace_1, "E", 8, "enigme_dim3_trace_lyre", 1)
gate(nuit, "N", 12, "ombre_d3om")
gate(pluie, "E", 8, "egide_d3eg")
gate(trace_2, "N", 12, "enigme_dim3_trace_couronne", 1)
gate(c_gorge, "E", 8, "provoc_d3pv")
gate(o_porte, "N", 12, "constellations_ok")
pont_cond(abime, (13, 10), (14, 10), "jamais_d3", "=")

for _c in CARTES:
    terrain(_c)


# --- les constellations : on pousse les étoiles tombées sur leurs socles -------------------------
def constellation(c, paires, nom, scene):
    for y in range(2, c.h - 2):
        for x in range(2, c.w - 2):
            c[x, y] = ","
    for (ex, ey, sx, sy) in paires:
        c[ex, ey] = "0"; c[sx, sy] = "9"
        c.voir(sx, sy, "socle")
    c.l("plaques %s d3_%s_ev" % (nom, nom), "sol_rocher ,")
    c.l("si plaques_%s remplacer 9 !" % nom, "si plaques_%s remplacer 0 ," % nom)
    c[2, 2] = "Z"
    c.l("panneau 2 2 d3_carte_%s" % nom)
    n = sokoban(c.gr, c.depart, c.nom)
    assert n, (c.nom, "constellation impossible")
    ev("== d3_%s_ev\nflash\nsecousse 10\ndialogue %s\narreter_si_pas plaques_lyre\narreter_si_pas plaques_chariot\n"
       "arreter_si_pas plaques_couronne\narreter_si constellations_ok\ndrapeau constellations_ok\ndialogue d3_constellations_ok"
       % (nom, scene))
    return n


constellation(lyre, [(8, 6, 8, 3), (12, 9, 12, 13), (16, 6, 19, 6)], "lyre", "d3_lyre_ok")
constellation(chariot, [(7, 8, 4, 8), (12, 6, 12, 3), (17, 10, 17, 14)], "chariot", "d3_chariot_ok")
constellation(couronne, [(9, 9, 9, 13), (14, 7, 18, 7), (12, 12, 7, 12)], "couronne", "d3_couronne_ok")


# --- les tracés : marcher sur les dalles d'étoiles dans l'ordre de leur éclat --------------------
def trace(c, ordre, eclats, regle):
    y = c.h - 5
    for (x, yy, ch) in c.ponts_resolus.get("enigme_" + c.nom, []):
        c[x, yy] = ","
    c.ouvrir = [o for o in c.ouvrir if not (o[2] == "=" and (o[0], o[1]) in
                                          [(p[0], p[1]) for p in c.ponts_resolus.get("enigme_" + c.nom, [])])]
    c.L = [l for l in c.L if not l.startswith("si enigme_" + c.nom)]
    for k in range(4):
        x = 6 + 4 * k
        c[x, y] = str(k + 1)
        for (a, b) in ((x - 1, y), (x + 1, y), (x - 1, y + 1), (x, y + 1), (x + 1, y + 1)):
            c[a, b] = "~"
        c[x, y - 1] = ","
        c.voir(x, y - 1, "dalle %d" % (k + 1))
        c[x, 4] = "p"
        c.l("panneau %d 4 d3_eclat_%d" % (x, eclats[k]))
        c.voir(x, 5, "obélisque")
    return ordre


def porte_trace(c, ordre, px, py, regle):
    c[px, py] = "D"
    c.ouvrir.append((px, py, "O"))
    c.l("enigme %s porte %d %d ok d3_trace_ok erreur d3_trace_erreur" % (ordre, px, py),
        "si enigme_%s tuile %d %d O" % (c.nom, px, py))
    c[3, 6] = "Z"
    c.l("panneau 3 6 %s" % regle)


trace(trace_1, "2413", (2, 4, 1, 3), "d3_regle_lyre")
porte_trace(trace_1, "2413", 24, 8, "d3_regle_lyre")
trace(trace_2, "1423", (1, 3, 4, 2), "d3_regle_couronne")
porte_trace(trace_2, "1423", 12, 1, "d3_regle_couronne")

# --- l'arrivée, l'oasis -----------------------------------------------------------------------
dunes.entree("cloche", 13, 10, "haut")
dunes.depart = (13, 10)
dunes.debut.append("au_chargement d3_arrivee")
dunes.l("si_pas d3_arrivee_vue pnj chaos P_CHAOS 13 5 bas parler d3_chaos_parle")
piste.l("rencontre 20 6 d3_poussieres")
puits[13, 7] = "{"
puits.l("pnj lyse P_HABITANT 16 9 bas parler d3_lyse_parle", "panneau 13 7 d3_puits")
puits.debut.append("au_chargement d3_puits_ev")
arche.l("rencontre 21 10 d3_eclipses")
for c, tentes in ((o_entree, ((6, 5), (19, 5), (6, 14))), (o_place, ((6, 5), (23, 5), (7, 17), (20, 16))),
                  (marche, ((5, 5), (20, 5))), (astronome, ((13, 4),)), (bassin, ((6, 5), (20, 13)))):
    for (x, y) in tentes:
        c[x, y] = "h"
        c.voir(x, y + 1, "tente")
o_entree.l("pnj guetteur P_HABITANT 15 11 gauche parler d3_guetteur")
o_place[15, 11] = "Z"
o_place.l("panneau 15 11 d3_carte_place", "pnj enfant P_HABITANT 11 13 droite parler d3_enfant",
          "pnj conteuse P_HABITANT 19 9 bas parler d3_conteuse")
o_place.debut.append("au_chargement d3_place_ev")
for x in (8, 12, 16):
    marche[x, 8] = "}"
marche.l("pnj marchand P_HABITANT 12 10 haut parler d3_marchand", "panneau 12 8 d3_etal")
astronome[10, 6] = "G"; astronome[16, 6] = "n"
astronome.l("pnj azur P_HABITANT 13 8 bas parler d3_azur_parle", "panneau 10 6 d3_telescope")
astronome.debut.append("au_chargement d3_azur_ev")
bassin[13, 8] = "{"
epreuve(bassin, "source d3src 13 8 d3_source", "d3_source", "source_d3src", "d3_source_ok")
bassin.l("coffre d3_c_bassin 20 10 d3_coffre Poussière d'étoile", "pnj porteuse P_HABITANT 9 10 droite parler d3_porteuse")
bassin[20, 10] = "c"

# --- le Champ des étoiles tombées ------------------------------------------------------------------
champ.debut.append("au_chargement d3_champ_ev")
champ.l("rencontre 9 6 d3_poussieres", "rencontre 20 14 d3_eclipses")
cratere[13, 8] = "r"
epreuve(cratere, "roc d3roc 13 8 d3_roc", "d3_roc", "roc_d3roc", "d3_roc_ok")
cratere.l("si roc_d3roc tuile 13 8 ,")
cratere.ouvrir.append((13, 8, ","))
cratere.voir(13, 7, "rocher")
fanaux[18, 6] = "<"
epreuve(fanaux, "brasero d3feu 18 6 d3_feu", "d3_feu", "brasero_d3feu", "d3_feu_ok")
fanaux.l("si brasero_d3feu tuile 18 6 >")
fanaux.voir(18, 7, "fanal")
fanaux.l("rencontre 8 12 d3_poussieres")

# --- les Dalles du ciel ---------------------------------------------------------------------------
d_entree.debut.append("au_chargement d3_dalles_ev")
d_entree.l("rencontre 8 14 d3_eclipses")
abime[10, 10] = "@"; abime[17, 10] = "@"
abime.l("portail d3p 10 10", "portail d3p 17 10", "si portail_d3p tuile 10 10 &", "si portail_d3p tuile 17 10 &")
abime.voir(10, 10, "portail"); abime.voir(17, 10, "portail")
epreuve(nuit, "ombre d3om 9 9 d3_ombre", "d3_ombre", "ombre_d3om", "d3_ombre_ok")
nuit.voir(9, 10, "ombre")
nuit.debut.append("au_chargement d3_nuit_ev")
pluie[18, 9] = "{"
epreuve(pluie, "egide d3eg 18 9 d3_egide", "d3_egide", "egide_d3eg", "d3_egide_ok")
pluie.voir(17, 9, "pupitre")
pluie.l("rencontre 8 6 d3_eclipses")

# --- le canyon ------------------------------------------------------------------------------------
canyon.debut.append("au_chargement d3_canyon_ev")
canyon.l("rencontre 18 6 d3_mix")
c_gorge[20, 9] = "r"
epreuve(c_gorge, "provoc d3pv 20 9 d3_provoc", "d3_provoc", "provoc_d3pv", "d3_provoc_ok")
c_gorge.l("si provoc_d3pv tuile 20 9 ,")
c_gorge.ouvrir.append((20, 9, ","))
c_gorge.voir(19, 9, "gardien d'ombre")
message.debut.append("au_chargement d3_message_ev")
message[13, 7] = "v"
message.l("panneau 13 7 d3_sable_ecrit")
c_haut.l("rencontre 13 6 d3_mix", "rencontre 7 12 d3_poussieres")
c_sortie.l("rencontre 18 12 d3_eclipses")

# --- l'Observatoire du Zénith -----------------------------------------------------------------------
o_porte[10, 13] = "Z"
o_porte.l("panneau 10 13 d3_porte_obs")
o_cour.debut.append("au_chargement d3_cour_ev")
o_cour[9, 6] = "G"; o_cour[21, 6] = "n"
o_cour.l("rencontre 9 12 d3_mix", "rencontre 21 14 d3_eclipses")
o_esc.debut.append("au_chargement d3_escalier_ev")
o_esc.l("si_pas d3_fini pnj chaos P_CHAOS 15 7 gauche parler d3_chaos_parle")
zenith[14, 4] = "n"
zenith.l("si_pas d3_eclipse rencontre 14 10 d3_eclipse d3_apres_eclipse",
         "examiner 14 4 d3_astrolabe_ev", "si d3_fini pnj lyse P_HABITANT 17 12 gauche parler d3_lyse_fin")
zenith.voir(14, 5, "Grand Astrolabe")
zenith.l("si d3_fini tuile 17 14 Y", "si d3_fini sortie 17 14 dim4_carrelage zenith")   # v0.34 : vers la dimension 4
zenith.voir(17, 14, "porte vers la dimension 4")

# =============================================================================
# Événements
# =============================================================================
def une_fois(nom, scene, avant=""):
    ev("== %s\n%ssi_pas vu_%s\nattendre 10\ndialogue %s\ndrapeau vu_%s" % (nom, avant, nom, scene, nom))


ev("""== d3_arrivee
sort P_CHAOS violet
si_pas d3_arrivee_vue
attendre 20
cinematique desert_vue
dialogue d3_arrivee
fin_cinematique
dialogue d3_chaos_1
flash
cacher chaos
drapeau d3_arrivee_vue
sauvegarder""")
for (nom, scene) in (("d3_puits_ev", "d3_lyse"), ("d3_place_ev", "d3_place"), ("d3_azur_ev", "d3_azur"),
                     ("d3_champ_ev", "d3_champ"), ("d3_dalles_ev", "d3_dalles"), ("d3_nuit_ev", "d3_nuit"),
                     ("d3_canyon_ev", "d3_canyon"), ("d3_message_ev", "d3_message"), ("d3_cour_ev", "d3_cour")):
    une_fois(nom, scene)
une_fois("d3_escalier_ev", "d3_escalier", avant="sort P_CHAOS violet\n")
ev("""== d3_apres_eclipse
drapeau d3_eclipse
dialogue d3_eclipse_vaincue
dialogue d3_ciel_rendu
flash
secousse 20
dialogue d3_chaos_fuite
drapeau d3_fini
sauvegarder
dialogue d3_fin_version""")
ev("== d3_astrolabe_ev\ndialogue_selon d3_fini d3_astrolabe_apres d3_astrolabe")

if __name__ == "__main__":
    for (ev_id, drapeau, c, scene) in EVENTS_PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, scene))
    for c in CARTES:
        if c not in (lyre, chariot, couronne):
            orner(c)
        else:
            c.tailler()
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(22, "Dimension 3", M["outil"])
    print("dimension 3 :", n, "cartes")
