#!/usr/bin/env python3
"""Chapitre 2 — DIMENSION 4 : le Pays Géant (cartes/dim4_*.txt), 30 cartes.

Thème validé par DidiKaria (« Oui », 15/12/2026) : le groupe est devenu minuscule dans une
maison immense (tiroirs, bibliothèques, jardin). Nox contrôle toujours Chaos (yeux violets).
PROPOSITION : le Petit Peuple des Menus (Pépin, Grand-Mère Bobine) vit dans la maison d'une
géante endormie ; Chaos a éteint la Veilleuse de sa chambre et les cauchemars envahissent la
maison ; on monte de la cuisine à la chambre ; morceaux de sucre à pousser, coffre à jouets
(code des dés), piano (mélodie), épreuves ; COMBAT contre Chaos sur l'étagère (combat scripté,
il retient ses coups quand Elior montre la bague) ; boss le Cauchemar.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from dimension_commun import terrain, orner  # noqa: E402
from construire_sources import sokoban  # noqa: E402

M = {"prefixe": "dim4_", "titre": "Chapitre 2 — Dimension 4", "lieu": "Pays Géant",
     "outil": "construire_dimension4.py", "ambiance": "poussiere"}
T = "geant"
CARTES = []
EVENTS_PORTES = []


def C(court, num, titre, lieu, w=26, h=20, iles=None, village=False):
    c = Carte(M, court, num, titre, lieu, w, h, T, fond=",", bord=None)
    c.iles = iles or [(w // 2, h // 2, w // 2 - 2, h // 2 - 2, True)]
    c.village, c.ponts_cond = village, []
    c.choix_decor = "AAarGnvpW" if not village else "Aalpn"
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
carrelage = C("carrelage", 1, "Le Carrelage de la cuisine", "Carrelage de la cuisine")
plinthe = C("plinthe", 2, "Le Long de la plinthe", "Long de la plinthe", 28, 16, [(7, 8, 5, 5, True), (20, 8, 6, 5, True)])
sous_table = C("sous_table", 3, "Sous la table", "Sous la table")
placard = C("placard", 4, "L'Entrée du Placard", "Entrée du Placard", 28, 16,
            [(7, 8, 5, 5, True), (21, 8, 5, 5, True)])
bourg = C("bourg", 5, "Le Bourg du Placard", "Bourg du Placard", 30, 22, village=True)
bobine = C("grand_mere", 6, "La Maison de Grand-Mère Bobine", "Maison de Grand-Mère Bobine", 26, 18, village=True)
buffet = C("buffet", 7, "Le Bas du buffet", "Bas du buffet", village=True)
tiroir = C("tiroir_sucre", 8, "Le Tiroir à sucre", "Tiroir à sucre", 24, 18)
nappe = C("nappe", 9, "La Nappe", "Nappe", 28, 18)
table = C("table", 10, "Le Dessus de la table", "Dessus de la table", 26, 18)
sucrier = C("sucrier", 11, "Le Sucrier", "Sucrier", 26, 20, [(13, 5, 9, 3, True), (13, 14, 9, 4, True)])
theiere = C("theiere", 12, "La Théière", "Théière", 26, 18)
tapis = C("tapis", 13, "Le Grand Tapis", "Grand Tapis", 30, 20)
jouets = C("coffre_jouets", 14, "Le Coffre à jouets", "Coffre à jouets", 26, 18)
piano = C("piano", 15, "Le Piano", "Piano", 26, 18)
cheminee = C("cheminee", 16, "La Cheminée", "Cheminée", 26, 20, [(7, 10, 5, 7, True), (20, 10, 5, 7, False)])
etagere_b = C("etagere_basse", 17, "L'Étagère basse", "Étagère basse", 28, 16, [(14, 8, 12, 5, True)])
etagere_h = C("etagere_haute", 18, "L'Étagère haute", "Étagère haute", 28, 18)
marche_1 = C("marche_1", 19, "La Première marche", "Première marche")
marche_2 = C("marche_2", 20, "La Deuxième marche", "Deuxième marche", 26, 16, [(13, 8, 11, 5, True)])
rampe = C("rampe", 21, "La Rampe", "Rampe", 28, 18)
palier = C("palier", 22, "Le Palier", "Palier")
couloir = C("couloir", 23, "Le Couloir de l'étage", "Couloir de l'étage", 30, 16, [(15, 8, 13, 5, True)])
ch_porte = C("chambre_porte", 24, "La Porte de la chambre", "Porte de la chambre")
ch_tapis = C("chambre_tapis", 25, "Le Tapis de la chambre", "Tapis de la chambre", 28, 20)
lit = C("pied_lit", 26, "Le Pied du lit", "Pied du lit")
tn_bas = C("table_nuit_bas", 27, "Le Bas de la table de nuit", "Bas de la table de nuit", 24, 18)
tn = C("table_nuit", 28, "La Table de nuit", "Table de nuit", 26, 18)
v_anti = C("veilleuse_anti", 29, "Au pied de la Veilleuse", "Au pied de la Veilleuse", 24, 18)
veilleuse = C("veilleuse", 30, "La Veilleuse", "Veilleuse", 28, 22)

relier(carrelage, "E", 9, plinthe, "O", 7)
relier(plinthe, "E", 7, sous_table, "O", 9)
relier(sous_table, "S", 12, placard, "N", 6)
relier(placard, "E", 7, bourg, "O", 10)
relier(bourg, "N", 14, bobine, "S", 12)
relier(bourg, "E", 10, buffet, "O", 9)
relier(bourg, "S", 14, tapis, "N", 14)
relier(buffet, "N", 12, tiroir, "S", 11)
relier(buffet, "E", 9, nappe, "O", 8)
relier(nappe, "E", 8, table, "O", 8)
relier(table, "S", 12, sucrier, "N", 12)
relier(sucrier, "S", 12, theiere, "N", 12)
relier(tapis, "E", 9, jouets, "O", 8)
relier(tapis, "O", 9, piano, "E", 8)
relier(tapis, "S", 14, cheminee, "N", 6)
relier(cheminee, "E", 9, etagere_b, "O", 7)
relier(etagere_b, "E", 7, etagere_h, "O", 8)
relier(etagere_h, "N", 13, marche_1, "S", 12)
relier(marche_1, "N", 12, marche_2, "S", 12)
relier(marche_2, "E", 7, rampe, "O", 8)
relier(rampe, "N", 13, palier, "S", 12)
relier(palier, "E", 9, couloir, "O", 7)
relier(couloir, "E", 7, ch_porte, "O", 9)
relier(ch_porte, "N", 12, ch_tapis, "S", 13)
relier(ch_tapis, "N", 13, lit, "S", 12)
relier(lit, "E", 9, tn_bas, "O", 8)
relier(tn_bas, "N", 11, tn, "S", 12)
relier(tn, "N", 12, v_anti, "S", 11)
relier(v_anti, "N", 11, veilleuse, "S", 13)

gate(sucrier, "S", 12, "roc_d4roc")
gate(table, "S", 12, "brasero_d4feu")
gate(marche_1, "N", 12, "ombre_d4om")
gate(rampe, "N", 13, "egide_d4eg")
gate(couloir, "E", 7, "provoc_d4pv")
gate(ch_porte, "N", 12, "chambre_ok")
gate(etagere_h, "N", 13, "d4_chaos_combat")
from dimension_commun import pont_cond  # noqa: E402
pont_cond(cheminee, (13, 10), (14, 10), "jamais_d4", "=")

for _c in CARTES:
    terrain(_c)

# --- la cuisine : sol carrelé ---------------------------------------------------------------
for c in (carrelage, plinthe, sous_table):
    for y in range(c.h):
        for x in range(c.w):
            if c[x, y] == ",":
                c[x, y] = "m"
for c in (tapis, ch_tapis):
    for y in range(c.h):
        for x in range(c.w):
            if c[x, y] == "," and (x + y) % 5:
                c[x, y] = "."


# --- le tiroir à sucre : on pousse les morceaux de sucre sur leurs marques ------------------------
def sucre(c, paires, nom):
    for y in range(2, c.h - 2):
        for x in range(2, c.w - 2):
            c[x, y] = ","
    for (ex, ey, sx, sy) in paires:
        c[ex, ey] = "0"; c[sx, sy] = "9"
        c.voir(sx, sy, "marque")
    c.l("plaques %s d4_%s_ev" % (nom, nom), "sol_rocher ,",
        "si plaques_%s remplacer 9 !" % nom, "si plaques_%s remplacer 0 ," % nom)
    c[2, 2] = "Z"
    c.l("panneau 2 2 d4_note_sucre")
    assert sokoban(c.gr, c.depart, c.nom), c.nom
    ev("== d4_%s_ev\nflash\nsecousse 10\ndialogue d4_sucre_ok\narreter_si_pas plaques_sucre\n"
       "arreter_si_pas enigme_dim4_coffre_jouets\narreter_si_pas enigme_dim4_piano\narreter_si chambre_ok\n"
       "drapeau chambre_ok\ndialogue d4_chambre_ok" % nom)


sucre(tiroir, [(8, 6, 8, 3), (12, 9, 15, 9), (16, 12, 16, 15)], "sucre")


# --- le coffre à jouets et le piano : quatre leviers dans des niches --------------------------------
def leviers(c, ordre, panneaux, regle, porte, ok):
    y = c.h - 5
    for k in range(4):
        x = 6 + 4 * k
        c[x, y] = str(k + 1)
        for (a, b) in ((x - 1, y), (x + 1, y), (x - 1, y + 1), (x, y + 1), (x + 1, y + 1)):
            c[a, b] = "~"
        c[x, y - 1] = ","
        c.voir(x, y - 1, "levier %d" % (k + 1))
        c[x, 4] = panneaux[k][0]
        c.l("panneau %d 4 %s" % (x, panneaux[k][1]))
        c.voir(x, 5, "repère")
    px, py = porte
    c[px, py] = "D"
    c.ouvrir.append((px, py, "O"))
    c.l("enigme %s porte %d %d ok %s erreur d4_leviers_erreur" % (ordre, px, py, ok),
        "si enigme_%s tuile %d %d O" % (c.nom, px, py))
    c[3, 6] = "Z"
    c.l("panneau 3 6 %s" % regle)


# le coffre : quatre dés ; on appuie dans l'ordre croissant de leur face (dés : 5, 2, 6, 1 → 4 2 1 3)
leviers(jouets, "4213", [("G", "d4_de_5"), ("G", "d4_de_2"), ("G", "d4_de_6"), ("G", "d4_de_1")],
        "d4_regle_coffre", (13, 2), "d4_coffre_ok")
jouets[12, 2] = "~"; jouets[14, 2] = "~"; jouets[12, 1] = "~"; jouets[14, 1] = "~"
jouets[13, 3] = ","
jouets[13, 1] = "c"
jouets.l("coffre d4_c_jouets 13 1 d4_coffre Miette de gâteau")
# le piano : quatre touches ; la partition dit « Fa, Ré, Sol, Mi » (touches : Ré, Mi, Fa, Sol → 3 1 4 2)
leviers(piano, "3142", [("v", "d4_touche_re"), ("v", "d4_touche_mi"), ("v", "d4_touche_fa"), ("v", "d4_touche_sol")],
        "d4_partition", (13, 2), "d4_piano_ok")
piano[12, 2] = "~"; piano[14, 2] = "~"; piano[12, 1] = "~"; piano[14, 1] = "~"
piano[13, 1] = "c"
piano[13, 3] = ","
piano.l("coffre d4_c_piano 13 1 d4_coffre Miette de gâteau")

# --- la cuisine, le Bourg du Placard --------------------------------------------------------------
carrelage.entree("zenith", 13, 10, "haut")
carrelage.depart = (13, 10)
carrelage.debut.append("au_chargement d4_arrivee")
carrelage.l("si_pas d4_arrivee_vue pnj chaos P_CHAOS 13 5 bas parler d4_chaos_parle")
plinthe.l("rencontre 20 6 d4_miettes")
sous_table.l("pnj pepin P_HABITANT 16 9 bas parler d4_pepin_parle")
sous_table.debut.append("au_chargement d4_pepin_ev")
placard.l("rencontre 21 10 d4_araignees")
for c, maisons in ((bourg, ((6, 5), (23, 5), (7, 17), (20, 16), (13, 5))), (bobine, ((13, 4),)),
                   (buffet, ((6, 5), (19, 5)))):
    for (x, y) in maisons:
        c[x, y] = "h"
        c.voir(x, y + 1, "maison")
bourg[15, 11] = "Z"
bourg.l("panneau 15 11 d4_montre_place", "pnj enfant P_HABITANT 11 13 droite parler d4_enfant",
        "pnj couturier P_HABITANT 19 9 bas parler d4_couturier", "pnj gardien P_HABITANT 9 9 droite parler d4_gardien")
bourg.debut.append("au_chargement d4_bourg_ev")
bobine[10, 6] = "A"; bobine[16, 6] = "a"
bobine.l("pnj bobine P_HABITANT 13 8 bas parler d4_bobine_parle", "panneau 10 6 d4_bobine_fil")
bobine.debut.append("au_chargement d4_bobine_ev")
for x in (8, 12, 16):
    buffet[x, 9] = "}"
buffet.l("pnj marchand P_HABITANT 12 11 haut parler d4_marchand", "panneau 12 9 d4_etal")

# --- la salle à manger ----------------------------------------------------------------------------
nappe.l("rencontre 9 6 d4_miettes", "rencontre 20 12 d4_araignees")
nappe.debut.append("au_chargement d4_nappe_ev")
table[18, 6] = "l"
epreuve(table, "brasero d4feu 18 6 d4_feu", "d4_feu", "brasero_d4feu", "d4_feu_ok")
table.voir(18, 7, "bougie")
table.l("rencontre 8 12 d4_miettes")
sucrier[13, 8] = "{"
epreuve(sucrier, "roc d4roc 13 8 d4_roc", "d4_roc", "roc_d4roc", "d4_roc_ok")
sucrier.l("si roc_d4roc tuile 13 8 ,")
sucrier.ouvrir.append((13, 8, ","))
sucrier.voir(13, 7, "bloc de sucre")
theiere[13, 7] = "n"
epreuve(theiere, "source d4src 13 7 d4_source", "d4_source", "source_d4src", "d4_source_ok")
theiere.voir(13, 8, "théière")
theiere.l("pnj menu_soif P_HABITANT 9 10 droite parler d4_menu_soif")

# --- le salon ---------------------------------------------------------------------------------------
tapis.debut.append("au_chargement d4_tapis_ev")
tapis.l("rencontre 22 6 d4_araignees", "rencontre 7 14 d4_miettes")
cheminee[10, 10] = "@"; cheminee[17, 10] = "@"
cheminee.l("portail d4p 10 10", "portail d4p 17 10", "si portail_d4p tuile 10 10 &", "si portail_d4p tuile 17 10 &")
cheminee.voir(10, 10, "portail"); cheminee.voir(17, 10, "portail")
cheminee.debut.append("au_chargement d4_cheminee_ev")
etagere_b.l("rencontre 20 6 d4_mix")
etagere_h.debut.append("au_chargement d4_etagere_ev")
etagere_h.l("si_pas d4_chaos_combat pnj chaos P_CHAOS 14 6 bas parler d4_chaos_parle")
etagere_h.l("si_pas d4_chaos_combat rencontre 14 8 chaos_d4 d4_apres_chaos")

# --- l'escalier et l'étage ------------------------------------------------------------------------
epreuve(marche_1, "ombre d4om 9 9 d4_ombre", "d4_ombre", "ombre_d4om", "d4_ombre_ok")
marche_1.voir(9, 10, "ombre")
marche_1.debut.append("au_chargement d4_escalier_ev")
marche_2.l("rencontre 18 6 d4_mix")
rampe[18, 9] = "{"
epreuve(rampe, "egide d4eg 18 9 d4_egide", "d4_egide", "egide_d4eg", "d4_egide_ok")
rampe.voir(17, 9, "pupitre")
palier.l("rencontre 13 6 d4_araignees", "rencontre 7 13 d4_miettes")
couloir[24, 8] = "W"
epreuve(couloir, "provoc d4pv 24 8 d4_provoc", "d4_provoc", "provoc_d4pv", "d4_provoc_ok")
couloir.l("si provoc_d4pv tuile 24 8 ,")
couloir.ouvrir.append((24, 8, ","))
couloir.voir(23, 8, "araignée")

# --- la chambre --------------------------------------------------------------------------------------
ch_porte[10, 13] = "Z"
ch_porte.l("panneau 10 13 d4_porte_chambre")
ch_tapis.debut.append("au_chargement d4_chambre_ev")
ch_tapis.l("rencontre 9 8 d4_mix", "rencontre 21 14 d4_araignees")
lit.l("rencontre 18 12 d4_araignees")
tn_bas.l("rencontre 6 12 d4_mix")
tn.debut.append("au_chargement d4_table_nuit_ev")
tn.l("si_pas d4_fini pnj chaos P_CHAOS 15 7 gauche parler d4_chaos_parle")
veilleuse[14, 4] = "l"
veilleuse.l("si_pas d4_cauchemar rencontre 14 10 d4_cauchemar d4_apres_cauchemar",
            "examiner 14 4 d4_veilleuse_ev", "si d4_fini pnj pepin P_HABITANT 17 12 gauche parler d4_pepin_fin")
veilleuse.voir(14, 5, "Veilleuse")
veilleuse.l("si d4_fini tuile 17 14 Y", "si d4_fini sortie 17 14 dim5_seuil veilleuse")   # v0.35 : la dernière porte
veilleuse.voir(17, 14, "porte vers la dimension 5")

# =============================================================================
# Événements
# =============================================================================
def une_fois(nom, scene, avant=""):
    ev("== %s\n%ssi_pas vu_%s\nattendre 10\ndialogue %s\ndrapeau vu_%s" % (nom, avant, nom, scene, nom))


ev("""== d4_arrivee
sort P_CHAOS violet
si_pas d4_arrivee_vue
attendre 20
cinematique geant_vue
dialogue d4_arrivee
fin_cinematique
dialogue d4_chaos_1
flash
cacher chaos
drapeau d4_arrivee_vue
sauvegarder""")
for (nom, scene) in (("d4_pepin_ev", "d4_pepin"), ("d4_bourg_ev", "d4_bourg"), ("d4_bobine_ev", "d4_bobine"),
                     ("d4_nappe_ev", "d4_nappe"), ("d4_tapis_ev", "d4_tapis"), ("d4_cheminee_ev", "d4_cheminee"),
                     ("d4_escalier_ev", "d4_escalier"), ("d4_chambre_ev", "d4_chambre")):
    une_fois(nom, scene)
une_fois("d4_etagere_ev", "d4_etagere", avant="sort P_CHAOS violet\n")
une_fois("d4_table_nuit_ev", "d4_table_nuit", avant="sort P_CHAOS violet\n")
ev("""== d4_apres_chaos
drapeau d4_chaos_combat
sort P_CHAOS violet
dialogue d4_chaos_bague
cinematique chaos_controle
dialogue d4_chaos_lutte
fin_cinematique
dialogue d4_chaos_part
cacher chaos
%ssauvegarder""")
ev("""== d4_apres_cauchemar
drapeau d4_cauchemar
dialogue d4_cauchemar_vaincu
dialogue d4_veilleuse_rallumee
flash
secousse 20
dialogue d4_chaos_fuite
drapeau d4_fini
sauvegarder
dialogue d4_fin_version""")
ev("== d4_veilleuse_ev\ndialogue_selon d4_fini d4_veilleuse_apres d4_veilleuse")
if __name__ == "__main__":
    import monde
    for (ev_id, drapeau, c, scene) in EVENTS_PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, scene))
    # le combat contre Chaos ouvre le passage vers l'escalier
    ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in etagere_h.ponts_resolus.get("d4_chaos_combat", []))
    monde.EVENEMENTS[:] = [e.replace("%ssauvegarder", ouvre + "sauvegarder") for e in monde.EVENEMENTS]
    # la porte de la chambre : le sucre, le coffre et le piano (vérifiée aussi en entrant dans la chambre)
    for (x, y, ch) in ch_porte.ponts_resolus["chambre_ok"]:
        ch_porte.L = [l for l in ch_porte.L if l != "si chambre_ok tuile %d %d %s" % (x, y, ch)]
        ch_porte.l("si plaques_sucre si enigme_dim4_coffre_jouets si enigme_dim4_piano tuile %d %d %s" % (x, y, ch))
    for c in CARTES:
        if c is not tiroir:
            orner(c)
        else:
            c.tailler()
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(23, "Dimension 4", M["outil"])
    print("dimension 4 :", n, "cartes")
