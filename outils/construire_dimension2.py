#!/usr/bin/env python3
"""Chapitre 2 — DIMENSION 2 : la Forêt de Verre (cartes/dim2_*.txt), 30 cartes.

Thème validé par DidiKaria (« Oui », 15/12/2026) : des arbres de cristal qui sonnent quand on
les touche, des énigmes de sons et de lumière. Nox contrôle toujours Chaos (yeux violets).
PROPOSITION : le peuple des Sonneurs (Cristelle, le Vieux Bourdon), le village de Carillon,
la Grande Cloche réduite au silence, trois mélodies, trois chemins de prismes, les épreuves,
la bague de Chaos, le boss la Brisure (une forme d'ombre née de la magie de Nox).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from dimension_commun import terrain, pont_cond, orner  # noqa: E402
from labo_commun import configurer, circuit  # noqa: E402

M = {"prefixe": "dim2_", "titre": "Chapitre 2 — Dimension 2", "lieu": "Forêt de Verre",
     "outil": "construire_dimension2.py", "ambiance": "poussiere"}
T = "verre"
configurer("d2_")
CARTES = []


def C(court, num, titre, lieu, w, h, iles, village=False):
    c = Carte(M, court, num, titre, lieu, w, h, T, fond=",", bord=None)
    c.iles, c.village, c.ponts_cond = iles, village, []
    c.choix_decor = "AAaarnl" if not village else "Aalnn"
    CARTES.append(c)
    return c


def grande(court, num, titre, lieu, w=26, h=20, village=False):
    return C(court, num, titre, lieu, w, h, [(w // 2, h // 2, w // 2 - 2, h // 2 - 2, True)], village)


def gate(c, cote, pos, drapeau, larg=2):
    """Le fourré referme la sortie (côté, position) tant que `drapeau` n'est pas levé."""
    cases = []
    for k in range(larg):
        for p in (1, 2):
            if cote == "E": cases.append((c.w - 1 - p, pos + k))
            elif cote == "O": cases.append((p, pos + k))
            elif cote == "N": cases.append((pos + k, p))
            else: cases.append((pos + k, c.h - 1 - p))
    c.ponts_cond.append((cases, drapeau, ":", False))
    return cases


EVENTS_PORTES = []      # (événement, drapeau, carte, dialogue) : ouvrent leur porte tout de suite


def epreuve(c, ligne, ev_id, drapeau, scene):
    c.l(ligne)
    EVENTS_PORTES.append((ev_id, drapeau, c, scene))


# ---------------------------------------------------------------------------
# Les 30 cartes
# ---------------------------------------------------------------------------
lisiere = grande("lisiere", 1, "La Lisière de verre", "Lisière de verre")
sentier = C("sentier", 2, "Le Sentier tintant", "Sentier tintant", 28, 18,
            [(7, 9, 5, 5, True), (20, 9, 6, 6, True)])
clairiere = grande("clairiere", 3, "La Clairière de l'écho", "Clairière de l'écho")
pont = C("pont_racines", 4, "Le Pont de racines", "Pont de racines", 28, 16,
         [(6, 8, 4, 5, True), (21, 8, 5, 5, True)])
v_entree = grande("carillon_entree", 5, "L'Entrée de Carillon", "Entrée de Carillon", village=True)
place = grande("carillon_place", 6, "La Place de Carillon", "Place de Carillon", 30, 22, village=True)
atelier = grande("atelier", 7, "L'Atelier des verriers", "Atelier des verriers", 26, 18, village=True)
ancien = grande("bourdon", 8, "La Maison du Vieux Bourdon", "Maison du Vieux Bourdon", 26, 18, village=True)
fontaine = grande("fontaine", 9, "La Fontaine de verre", "Fontaine de verre", 26, 18, village=True)
echos = grande("bois_echos", 10, "Le Bois des Échos", "Bois des Échos", 26, 18)
lumiere = grande("futaie", 11, "La Futaie lumineuse", "Futaie lumineuse", 26, 18)
choeur = grande("choeur", 12, "Le Chœur des arbres", "Chœur des arbres", 26, 18)
brise = C("bois_brise", 13, "Le Bois brisé", "Bois brisé", 26, 20,
          [(13, 5, 9, 3, True), (13, 14, 9, 4, True)])
mare = grande("mare", 14, "La Mare de cristal", "Mare de cristal", 26, 18)
b_coeur = grande("coeur_bois", 15, "Le Cœur du bois", "Cœur du bois", 26, 18)
p_entree = grande("prismes", 16, "L'Entrée des Prismes", "Entrée des Prismes")
p1 = grande("prismes_1", 17, "Le Chemin des prismes I", "Chemin des prismes I", 24, 18)
p2 = grande("prismes_2", 18, "Le Chemin des prismes II", "Chemin des prismes II", 24, 18)
p_portail = C("prismes_fourre", 19, "Le Fourré coupé", "Fourré coupé", 26, 20,
              [(7, 10, 5, 7, True), (20, 10, 5, 7, False)])
p_ombre = grande("prismes_ombre", 20, "Le Bosquet sombre", "Bosquet sombre")
p3 = grande("prismes_3", 21, "Le Chemin des prismes III", "Chemin des prismes III", 24, 18)
r_entree = grande("racines", 22, "La Descente des racines", "Descente des racines")
r_prof = grande("racines_profondes", 23, "Les Racines profondes", "Racines profondes", 28, 18)
r_nid = grande("racines_nid", 24, "Le Nid d'échos", "Nid d'échos")
r_chaos = grande("racines_chaos", 25, "La Salle des reflets brisés", "Reflets brisés")
r_sortie = grande("racines_sortie", 26, "La Remontée", "Remontée")
g_porte = grande("porte_clairiere", 27, "La Porte de la Grande Clairière", "Porte de la Grande Clairière")
g_clair = grande("grande_clairiere", 28, "La Grande Clairière", "Grande Clairière", 30, 22)
clocher = grande("clocher", 29, "Le Pied du clocher", "Pied du clocher", 24, 18)
c_cloche = grande("coeur_cloche", 30, "Le Cœur de la Cloche", "Cœur de la Cloche", 28, 22)

# --- les liens ----------------------------------------------------------------------------
relier(lisiere, "E", 9, sentier, "O", 8)
relier(sentier, "E", 8, clairiere, "O", 9)
relier(clairiere, "S", 12, pont, "N", 6)
relier(pont, "E", 7, v_entree, "O", 9)
relier(v_entree, "E", 9, place, "O", 10)
relier(v_entree, "N", 12, ancien, "S", 12)
relier(v_entree, "S", 12, atelier, "N", 12)
relier(place, "N", 14, p_entree, "S", 12)
relier(place, "E", 10, echos, "O", 8)
relier(place, "S", 14, fontaine, "N", 12)
relier(echos, "E", 8, lumiere, "O", 8, larg=1)
relier(lumiere, "E", 8, choeur, "O", 8)
relier(choeur, "S", 12, brise, "N", 12, larg=1)
relier(brise, "S", 12, mare, "N", 12)
relier(mare, "E", 8, b_coeur, "O", 8)
relier(p_entree, "E", 9, p1, "O", 8)
relier(p1, "E", 8, p2, "O", 8)
relier(p2, "E", 8, p_portail, "O", 9)
relier(p_portail, "E", 9, p_ombre, "O", 9)
relier(p_ombre, "N", 12, p3, "S", 11)
relier(p3, "E", 8, r_entree, "O", 9)
relier(r_entree, "S", 12, r_prof, "N", 13)
relier(r_prof, "E", 8, r_nid, "O", 9)
relier(r_nid, "S", 12, r_chaos, "N", 12)
relier(r_chaos, "E", 9, r_sortie, "O", 9)
relier(r_sortie, "N", 12, g_porte, "S", 12)
relier(g_porte, "N", 12, g_clair, "S", 14)
relier(g_clair, "N", 14, clocher, "S", 11)
relier(clocher, "N", 11, c_cloche, "S", 13)

# --- portes fermées ---------------------------------------------------------------------------
gate(echos, "E", 8, "enigme_dim2_bois_echos", 1)
gate(choeur, "S", 12, "enigme_dim2_choeur", 1)
gate(lumiere, "E", 8, "brasero_d2feu")
gate(mare, "E", 8, "source_d2src")
gate(p1, "E", 8, "cible_q1")
gate(p2, "E", 8, "cible_q2")
gate(p3, "E", 8, "cible_q3")
gate(p_ombre, "N", 12, "ombre_d2om")
gate(r_prof, "E", 8, "egide_d2eg")
gate(r_nid, "S", 12, "provoc_d2pv")
gate(g_porte, "N", 12, "cloches_ok")
pont_cond(p_portail, (13, 10), (14, 10), "jamais_d2", ":")       # le fourré entre les deux clairières

for _c in CARTES:
    terrain(_c)

# --- les salles des prismes : une grande clairière, puis le circuit ----------------------------
for c in (p1, p2, p3):
    for y in range(2, c.h - 2):
        for x in range(2, c.w - 3):
            c[x, y] = ","
circuit(p1, "q1", (3, 14, "droite"), [(10, 14), (10, 4), (18, 4)], (18, 11), faux=[(6, 6, "/")])
circuit(p2, "q2", (20, 3, "gauche"), [(13, 3), (13, 13), (5, 13)], (5, 5), faux=[(17, 10, "\\")])
circuit(p3, "q3", (3, 3, "bas"), [(3, 12), (9, 12), (9, 5), (16, 5), (16, 14)], (19, 14), faux=[(12, 9, "/")])


# --- les mélodies : quatre leviers dans des niches, sous quatre arbres-cloches --------------------
def carillon(c, ordre, notes, chant, porte):
    """ordre : l'ordre des leviers (« 3142 ») ; notes : la note de chaque cloche ; chant : le texte
    qui donne la mélodie ; porte : la case de la porte (D) ouverte par la mélodie."""
    y = c.h - 5
    for k in range(4):
        x = 6 + 4 * k
        c[x, y] = str(k + 1)
        for (a, b) in ((x - 1, y), (x + 1, y), (x - 1, y + 1), (x, y + 1), (x + 1, y + 1)):
            c[a, b] = "~"
        c[x, y - 1] = ","
        c.voir(x, y - 1, "levier %d" % (k + 1))
        c[x, 4] = "n"
        c.l("panneau %d 4 d2_note_%s" % (x, notes[k]))
        c.voir(x, 5, "cloche")
    px, py = porte
    c[px, py] = "D"
    c.ouvrir.append((px, py, "O"))
    flag = "enigme_" + c.nom
    c.l("enigme %s porte %d %d ok d2_melodie_ok erreur d2_melodie_erreur" % (ordre, px, py),
        "si %s tuile %d %d O" % (flag, px, py))
    c[3, 6] = "{"
    c.l("panneau 3 6 %s" % chant)


for c, (cx, cy) in ((echos, (24, 8)), (choeur, (12, 16))):
    for (x, y, ch) in c.ponts_resolus.get("enigme_" + c.nom, []):
        c[x, y] = ","
    c.ouvrir = [o for o in c.ouvrir if (o[0], o[1]) not in [(p[0], p[1]) for p in c.ponts_resolus.get("enigme_" + c.nom, [])]]
    c.L = [l for l in c.L if not l.startswith("si enigme_" + c.nom)]
carillon(echos, "3142", ("do", "mi", "sol", "si"), "d2_chant_1", (24, 8))
carillon(choeur, "2413", ("la", "re", "fa", "do"), "d2_chant_2", (12, 16))
carillon(b_coeur, "4132", ("mi", "sol", "si", "re"), "d2_chant_3", (22, 6))
for (x, y) in ((21, 5), (23, 5), (22, 4), (21, 6), (23, 6)):     # la niche du coffre, derrière la porte
    b_coeur[x, y] = "~"
b_coeur[22, 5] = "c"
b_coeur[22, 7] = ","
b_coeur.l("coffre d2_c_coeur 22 5 d2_coffre Éclat chantant")

# --- l'arrivée et le village ------------------------------------------------------------------
lisiere.entree("nid", 13, 10, "haut")
lisiere.depart = (13, 10)
lisiere.debut.append("au_chargement d2_arrivee")
lisiere.l("si_pas d2_arrivee_vue pnj chaos P_CHAOS 13 5 bas parler d2_chaos_parle")
sentier.l("rencontre 20 6 d2_eclats")
clairiere.l("pnj cristelle P_HABITANT 15 8 bas parler d2_cristelle_parle")
clairiere.debut.append("au_chargement d2_clairiere_ev")
pont.l("rencontre 21 10 d2_echos")
for c, maisons in ((v_entree, ((6, 5), (19, 5), (6, 14))), (place, ((6, 5), (23, 5), (7, 17), (22, 17))),
                   (atelier, ((5, 5), (20, 5))), (ancien, ((13, 4),)), (fontaine, ((6, 5), (20, 13)))):
    for (x, y) in maisons:
        c[x, y] = "h"
        c.voir(x, y + 1, "maison")
v_entree.l("pnj veilleur P_HABITANT 15 11 gauche parler d2_veilleur")
place[15, 11] = "Z"
place.l("panneau 15 11 d2_grande_place", "pnj enfant P_HABITANT 11 13 droite parler d2_enfant",
        "pnj sonneuse P_HABITANT 19 9 bas parler d2_sonneuse")
place.debut.append("au_chargement d2_place_ev")
for x in (8, 12, 16):
    atelier[x, 8] = "}"
atelier.l("pnj verrier P_HABITANT 12 10 haut parler d2_verrier", "panneau 12 8 d2_atelier")
ancien.l("pnj bourdon P_HABITANT 13 7 bas parler d2_bourdon_parle")
ancien.debut.append("au_chargement d2_bourdon_ev")
fontaine[13, 8] = "{"
fontaine.l("panneau 13 8 d2_fontaine", "coffre d2_c_fontaine 20 10 d2_coffre Éclat chantant",
           "pnj laveuse P_HABITANT 9 10 droite parler d2_laveuse")
fontaine[20, 10] = "c"

# --- le Bois des Échos -------------------------------------------------------------------------
echos.debut.append("au_chargement d2_bois_ev")
lumiere[18, 6] = "<"
epreuve(lumiere, "brasero d2feu 18 6 d2_feu", "d2_feu", "brasero_d2feu", "d2_feu_ok")
lumiere.l("si brasero_d2feu tuile 18 6 >", "panneau 10 5 d2_cloche_fendue")
lumiere[10, 5] = "n"
lumiere.voir(18, 7, "brasero")
lumiere.l("rencontre 8 12 d2_eclats")
brise.l("rencontre 18 15 d2_echos")
brise.l("panneau 6 13 d2_bois_brise")
brise[6, 13] = "v"
mare[11, 7] = "{"
epreuve(mare, "source d2src 11 7 d2_source", "d2_source", "source_d2src", "d2_source_ok")
mare.voir(11, 8, "source")
mare.l("rencontre 17 12 d2_eclats")
b_coeur.debut.append("au_chargement d2_coeur_bois_ev")

# --- le Chemin des Prismes ---------------------------------------------------------------------
p_entree.debut.append("au_chargement d2_prismes_ev")
p_entree.l("rencontre 8 14 d2_echos")
p_portail[10, 10] = "@"; p_portail[17, 10] = "@"
p_portail.l("portail d2p 10 10", "portail d2p 17 10", "si portail_d2p tuile 10 10 &", "si portail_d2p tuile 17 10 &")
p_portail.voir(10, 10, "portail"); p_portail.voir(17, 10, "portail")
epreuve(p_ombre, "ombre d2om 9 9 d2_ombre", "d2_ombre", "ombre_d2om", "d2_ombre_ok")
p_ombre.voir(9, 10, "ombre")
p_ombre.l("pnj sonneur_perdu P_HABITANT 16 10 gauche parler d2_sonneur_perdu")
p3.debut.append("au_chargement d2_prismes3_ev")

# --- les Racines --------------------------------------------------------------------------------
r_entree.debut.append("au_chargement d2_racines_ev")
r_entree.l("rencontre 18 6 d2_mix")
r_prof[20, 8] = "{"
epreuve(r_prof, "egide d2eg 20 8 d2_egide", "d2_egide", "egide_d2eg", "d2_egide_ok")
r_prof.voir(19, 8, "pupitre")
r_prof.l("rencontre 8 6 d2_echos")
r_nid[12, 14] = "n"
epreuve(r_nid, "provoc d2pv 12 14 d2_provoc", "d2_provoc", "provoc_d2pv", "d2_provoc_ok")
r_nid.voir(12, 13, "nid d'échos")
r_chaos.debut.append("au_chargement d2_chaos_ev")
r_chaos.l("si_pas d2_bague pnj chaos P_CHAOS 13 6 bas parler d2_chaos_parle")
r_sortie.l("rencontre 13 6 d2_mix")
for (x, y) in ((6, 6), (19, 6), (6, 13), (19, 13)):
    r_entree[x, y] = "p"

# --- la Grande Clairière ------------------------------------------------------------------------
g_porte[10, 13] = "{"
g_porte.l("panneau 10 13 d2_porte_clairiere", "panneau 16 13 d2_porte_voyants")
g_porte[16, 13] = "n"
g_clair.debut.append("au_chargement d2_grande_ev")
g_clair.l("rencontre 9 8 d2_mix", "rencontre 21 14 d2_echos")
clocher.debut.append("au_chargement d2_clocher_ev")
clocher.l("si_pas d2_fini pnj chaos P_CHAOS 15 7 gauche parler d2_chaos_parle")
c_cloche[14, 4] = "Z"
c_cloche.l("si_pas d2_brisure rencontre 14 10 d2_brisure d2_apres_brisure",
           "examiner 14 4 d2_cloche_ev", "si d2_fini pnj cristelle P_HABITANT 17 12 gauche parler d2_cristelle_fin",
           )
c_cloche.voir(14, 5, "Grande Cloche")
c_cloche.l("si d2_fini tuile 17 15 Y", "si d2_fini sortie 17 15 dim3_dunes cloche")   # v0.33 : vers la dimension 3
c_cloche.voir(17, 15, "porte vers la dimension 3")

# =============================================================================
# Événements
# =============================================================================
def une_fois(nom, scene, avant="", apres=""):
    ev("== %s\n%ssi_pas vu_%s\nattendre 10\ndialogue %s\n%sdrapeau vu_%s" % (nom, avant, nom, scene, apres, nom))


ev("""== d2_arrivee
sort P_CHAOS violet
si_pas d2_arrivee_vue
attendre 20
cinematique foret_vue
dialogue d2_arrivee
fin_cinematique
dialogue d2_chaos_1
flash
cacher chaos
drapeau d2_arrivee_vue
sauvegarder""")
une_fois("d2_clairiere_ev", "d2_cristelle")
une_fois("d2_place_ev", "d2_place")
une_fois("d2_bourdon_ev", "d2_bourdon")
une_fois("d2_bois_ev", "d2_bois")
une_fois("d2_coeur_bois_ev", "d2_coeur_bois")
une_fois("d2_prismes_ev", "d2_prismes")
une_fois("d2_prismes3_ev", "d2_prismes3")
une_fois("d2_racines_ev", "d2_racines")
une_fois("d2_grande_ev", "d2_grande")
une_fois("d2_clocher_ev", "d2_clocher", avant="sort P_CHAOS violet\n")
ev("""== d2_chaos_ev
sort P_CHAOS violet
si_pas d2_bague
attendre 10
dialogue d2_chaos_bague
cacher chaos
drapeau d2_bague""")
ev("""== d2_apres_brisure
drapeau d2_brisure
dialogue d2_brisure_vaincue
dialogue d2_cloche_rendue
flash
secousse 20
dialogue d2_chaos_fuite
drapeau d2_fini
sauvegarder
dialogue d2_fin_version""")
ev("== d2_cloche_ev\ndialogue_selon d2_fini d2_cloche_apres d2_cloche")

if __name__ == "__main__":
    for (ev_id, drapeau, c, scene) in EVENTS_PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, scene))
    for n in ("q1", "q2", "q3"):
        c = {"q1": p1, "q2": p2, "q3": p3}[n]
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get("cible_" + n, []))
        ev("== d2_laser_%s\n%sflash\ndialogue d2_prisme_ok" % (n, ouvre))
    # la porte de la Grande Clairière : les trois mélodies
    for (x, y, ch) in g_porte.ponts_resolus["cloches_ok"]:
        g_porte.L = [l for l in g_porte.L if l != "si cloches_ok tuile %d %d %s" % (x, y, ch)]
        g_porte.l("si enigme_dim2_bois_echos si enigme_dim2_choeur si enigme_dim2_coeur_bois tuile %d %d %s" % (x, y, ch))
    for c in CARTES:
        orner(c)
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(21, "Dimension 2", M["outil"])
    print("dimension 2 :", n, "cartes")
