#!/usr/bin/env python3
"""Chapitre 2 — LABORATOIRE 1 : sous la maison d'Angel (cartes/labo1_*.txt), 15 cartes.

Demande de DidiKaria du 15/12/2026 (conception/chapitre2.md) :
  - après la mort d'Angel, on découvre Chaos, qui révèle 5 laboratoires ; l'un d'eux
    aurait une machine à voyager à travers les dimensions (pour trouver un ancien
    royaume, ou s'entraîner assez pour battre Nox) ;
  - le laboratoire de la maison d'Angel EST l'un des 5 laboratoires ;
  - 15 cartes par laboratoire.
Fiche de Chaos (personnages/11-chaos.md) : sarcastique, détaché, taquine Elior, provoque
les élèves tout en les protégeant, adore faire perdre patience à Xavier. Il ne devient
jouable qu'à la fin du chapitre 2 : ici, il accompagne le groupe sans combattre.
Rien n'est dit de son passé secret (l'école, le troisième membre de la fratrie).
Tout le reste (plan, salles, notes d'Angel, ennemis, énigmes) : PROPOSITION.
Les ennemis sont des expériences et des automates d'Angel, laissés sans surveillance.

Caractères du thème « labo » :
  ? cuve   { machine   } étagère de fioles   ! émetteur laser   0 récepteur (9 : allumé)
  / \\ miroirs (on les tourne)   ; cristal   ) plante   ~ fosse
"""
import os
import sys
from itertools import product

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire, atteignables, D4  # noqa: E402
from construire_prison import Grille  # noqa: E402
from construire_reflets import rayon, SLASH, ANTI  # noqa: E402

M = {"prefixe": "labo1_", "titre": "Chapitre 2 — Laboratoire 1", "lieu": "Laboratoire d'Angel",
     "outil": "construire_labo1.py", "ambiance": "poussiere"}
T = "labo"


def C(court, num, titre, lieu, w, h):
    return Carte(M, court, num, titre, lieu, w, h, T, interieur=True, fond=",")


def coffre(c, id_, x, y, objet, texte):
    c[x, y] = "c"
    c.l("coffre %s %d %d %s %s" % (id_, x, y, texte, objet))
    c.voir(x, y, "coffre " + id_)


def arrivee(c, scene, flag=None):
    flag = flag or "vu_" + c.nom
    e = "l1_arr_" + c.court
    ev("== %s\nsi_pas %s\nattendre 10\ndialogue %s\ndrapeau %s" % (e, flag, scene, flag))
    c.debut.append("au_chargement " + e)


PORTES = {}


def porte(c, cases, drapeau):
    """Une porte de laboratoire fermée (D) qui s'ouvre quand `drapeau` est levé."""
    PORTES[drapeau] = cases
    for (x, y) in cases:
        c[x, y] = "D"
        c.ouvrir.append((x, y, "O"))
        c.l("si %s tuile %d %d O" % (drapeau, x, y))


def panneau(c, x, y, texte):
    c.l("panneau %d %d %s" % (x, y, texte))
    c.voir(x, y, "panneau " + texte)


def circuit(c, nom, depart, coins, cible, faux=(), acces=None, condition=""):
    """Un circuit laser : émetteur `depart` = (x, y, direction), miroirs aux `coins`,
    récepteur `cible`. TOUS les miroirs sont posés dans le mauvais sens ; on vérifie
    qu'une solution existe et que chaque miroir peut être tourné."""
    gr = c.gr
    px, py, d = depart
    gr[px, py] = "!"
    x, y = px, py
    points = list(coins) + [cible]
    bons = {}
    for i, (cx, cy) in enumerate(points):
        dx = (cx > x) - (cx < x)
        dy = (cy > y) - (cy < y)
        assert dx == 0 or dy == 0, (nom, "coin non aligné", (x, y), (cx, cy))
        while (x + dx, y + dy) != (cx, cy):
            x += dx; y += dy
            if gr[x, y] not in ",~":
                gr[x, y] = ","
        x, y = cx, cy
        if i < len(coins):
            nx, ny = points[i + 1]
            d_out = "droite" if nx > cx else "gauche" if nx < cx else "bas" if ny > cy else "haut"
            d_in = {(1, 0): "droite", (-1, 0): "gauche", (0, 1): "bas", (0, -1): "haut"}[(dx, dy)]
            bons[(cx, cy)] = "/" if SLASH[d_in] == d_out else "\\"
    for pos, ch in bons.items():
        gr[pos] = "\\" if ch == "/" else "/"
    gr[cible] = "0"
    for (fx, fy, ch) in faux:
        gr[fx, fy] = ch
    assert rayon(gr, px, py, d)[0] != cible, (nom, "déjà résolu")
    miroirs = [(a, b) for b in range(gr.h) for a in range(gr.w) if gr[a, b] in "/\\"]
    acc = atteignables(gr, acces or c.depart)
    for (mx, my) in miroirs:
        assert any((mx + a, my + b) in acc for a, b in D4), (nom, "miroir inaccessible", mx, my)
    sol = 0
    for combo in product("/\\", repeat=len(miroirs)):
        v = Grille(gr.w, gr.h)
        v.g = [ligne[:] for ligne in gr.g]
        for (mx, my), ch in zip(miroirs, combo):
            v[mx, my] = ch
        sol += rayon(v, px, py, d)[0] == cible
    assert sol, (nom, "aucune solution")
    c.l("%sprisme %d %d %s" % (condition, px, py, d),
        "cible %s %d %d l1_laser_%s" % (nom, cible[0], cible[1], nom),
        "si cible_%s tuile %d %d 9" % (nom, cible[0], cible[1]))
    for (mx, my) in miroirs:
        c.voir(mx, my, "miroir")


def rangee(c, y, x0, x1, ch, pas=2):
    for x in range(x0, x1 + 1, pas):
        if c[x, y] == ",":
            c[x, y] = ch


# =============================================================================
# Les 15 cartes
# =============================================================================
escalier = C("escalier", 1, "L'Escalier du laboratoire", "Escalier", 16, 14)
sas = C("sas", 2, "Le Sas", "Sas", 20, 16)
couloir = C("couloir", 3, "Le Couloir principal", "Couloir principal", 30, 12)
serre = C("serre", 4, "La Serre souterraine", "Serre souterraine", 24, 18)
fioles = C("fioles", 5, "La Réserve des fioles", "Réserve des fioles", 20, 14)
carnets = C("carnets", 6, "La Salle des carnets", "Salle des carnets", 22, 16)
laser1 = C("lasers_1", 7, "La Salle des lasers I", "Salle des lasers I", 22, 16)
laser2 = C("lasers_2", 8, "La Salle des lasers II", "Salle des lasers II", 24, 18)
cuves = C("cuves", 9, "La Salle des cuves", "Salle des cuves", 24, 16)
atelier = C("atelier", 10, "L'Atelier des automates", "Atelier des automates", 24, 18)
cristaux = C("cristaux", 11, "La Salle des cristaux", "Salle des cristaux", 22, 16)
laser3 = C("lasers_3", 12, "La Salle des lasers III", "Salle des lasers III", 26, 20)
generateur = C("generateur", 13, "Le Générateur", "Générateur", 22, 16)
antichambre = C("antichambre", 14, "L'Antichambre du cœur", "Antichambre", 20, 14)
coeur = C("coeur", 15, "Le Cœur du laboratoire", "Cœur du laboratoire", 26, 20)

# --- 1. L'escalier (on arrive du bureau d'Angel) ---------------------------------
c = escalier
c[8, 1] = "Y"
c.taillages.append(("case", 8, 1, "Y"))
c.entree("bureau", 8, 2, "bas")
c.l("sortie 8 1 manoir_bureau labo")
c.cibles.append((8, 1, "escalier vers le bureau"))
relier(escalier, "S", 7, sas, "N", 9)
c.debut.append("au_chargement l1_arrivee")
c.l("si_pas labo1_fini pnj chaos P_CHAOS 11 5 gauche parler l1_chaos_escalier")
c[2, 3] = "}"; c[13, 3] = "}"; c[2, 11] = ")"; c[13, 11] = ")"
panneau(c, 2, 3, "l1_escalier_etagere")
c.piece("Escalier du laboratoire", 8, 6)

# --- 2. Le sas : premier circuit laser (pour apprendre) -------------------------
c = sas
relier(sas, "E", 7, couloir, "O", 5)
porte(c, [(18, 7), (18, 8)], "cible_sas")
circuit(c, "sas", (3, 13, "droite"), [(12, 13)], (12, 4))
panneau(c, 2, 3, "l1_sas_panneau")
c[2, 3] = "{"
coffre(c, "l1_c_sas", 16, 3, "Fiole d'Angel", "l1_coffre_fiole")
c.piece("Sas", 10, 8)
arrivee(c, "l1_sas")

# --- 3. Le couloir principal ---------------------------------------------------
c = couloir
relier(couloir, "N", 4, serre, "S", 11)
relier(couloir, "N", 13, fioles, "S", 9)
relier(couloir, "N", 22, carnets, "S", 10)
relier(couloir, "E", 5, laser1, "O", 6)
relier(couloir, "S", 13, cuves, "N", 11)
for x in (2, 8, 11, 17, 20, 26):
    c[x, 2] = "?"
for x in (3, 9, 19, 25):
    c[x, 10] = "}"
panneau(c, 11, 2, "l1_cuve_couloir")
panneau(c, 26, 2, "l1_plan_mural")
c.l("rencontre 17 7 automates")
c.piece("Couloir principal", 15, 6)
arrivee(c, "l1_couloir")

# --- 4. La serre souterraine ------------------------------------------------------
c = serre
c.rect(3, 4, 8, 5, ")"); c.rect(15, 4, 20, 5, ")")
c.rect(3, 10, 8, 11, ")"); c.rect(15, 10, 20, 11, ")")
c[11, 7] = ";"; c[12, 7] = ";"
panneau(c, 5, 5, "l1_serre_fleur")
panneau(c, 18, 11, "l1_serre_etiquette")
panneau(c, 11, 7, "l1_serre_cristal")
coffre(c, "l1_c_serre", 21, 3, "Fiole d'Angel", "l1_coffre_fiole")
c.l("rencontre 6 8 spores", "rencontre 18 14 spores")
c.piece("Serre souterraine", 12, 9)
arrivee(c, "l1_serre")

# --- 5. La réserve des fioles ------------------------------------------------------
c = fioles
rangee(c, 2, 2, 17, "}", 1)
c.rect(4, 6, 7, 6, "}"); c.rect(12, 6, 15, 6, "}")
for x in (9, 10):
    c[x, 2] = ","
panneau(c, 5, 6, "l1_etiquettes")
panneau(c, 14, 6, "l1_etiquettes_2")
coffre(c, "l1_c_fioles", 17, 9, "Fiole d'Angel", "l1_coffre_fiole")
c.l("rencontre 9 9 fioles_agitees")
c.piece("Réserve des fioles", 9, 8)
arrivee(c, "l1_fioles")

# --- 6. La salle des carnets : la voix d'Angel ----------------------------------------
c = carnets
for x in range(2, 20, 3):
    c[x, 2] = "}"
c.rect(4, 6, 8, 6, "}"); c.rect(13, 6, 17, 6, "}")
c[10, 4] = "{"
NOTES = [(2, 2, "l1_carnet_1"), (5, 2, "l1_carnet_2"), (8, 2, "l1_carnet_3"), (11, 2, "l1_carnet_4"),
         (14, 2, "l1_carnet_5"), (17, 2, "l1_carnet_6"), (6, 6, "l1_carnet_7"), (15, 6, "l1_carnet_8")]
for (x, y, t) in NOTES:
    panneau(c, x, y, t)
c.l("examiner 10 4 l1_enregistrement_ev")
c.voir(10, 4, "enregistreur")
c.l("si_pas labo1_fini pnj chaos P_CHAOS 10 10 haut parler l1_chaos_carnets")
c.piece("Salle des carnets", 10, 9)
arrivee(c, "l1_carnets")

# --- 7. Les lasers I ----------------------------------------------------------------
c = laser1
relier(laser1, "E", 6, laser2, "O", 7)
porte(c, [(20, 6), (20, 7)], "cible_l1")
circuit(c, "l1", (2, 13, "droite"), [(9, 13), (9, 4), (16, 4)], (16, 10))
c[4, 3] = "?"; c[19, 12] = "?"; c[19, 3] = "}"
panneau(c, 19, 3, "l1_lasers_consigne")
c.piece("Salle des lasers I", 11, 8)
arrivee(c, "l1_lasers")

# --- 8. Les lasers II ---------------------------------------------------------------
c = laser2
relier(laser2, "N", 11, cristaux, "S", 10)
porte(c, [(11, 2), (12, 2)], "cible_l2")
circuit(c, "l2", (2, 15, "droite"), [(8, 15), (8, 9), (15, 9), (15, 5)], (20, 5), faux=[(12, 12, "/")])
c[21, 15] = "?"; c[3, 4] = "?"; c[20, 12] = "}"
c.l("rencontre 18 14 fioles_agitees")
c.piece("Salle des lasers II", 12, 10)

# --- 9. La salle des cuves -----------------------------------------------------------
c = cuves
relier(cuves, "E", 6, atelier, "O", 7)
for y in (4, 10):
    for x in range(3, 21, 3):
        c[x, y] = "?"
c[12, 13] = "?"
panneau(c, 12, 13, "l1_cuve_vide")
panneau(c, 6, 4, "l1_cuve_etiquette")
c.l("rencontre 8 7 fioles_agitees", "rencontre 17 13 labo_mix")
c.piece("Salle des cuves", 12, 7)
arrivee(c, "l1_cuves")

# --- 10. L'atelier des automates ------------------------------------------------------
c = atelier
relier(atelier, "N", 11, generateur, "S", 10)
for (x, y) in ((4, 4), (8, 4), (16, 4), (20, 4), (4, 13), (20, 13)):
    c[x, y] = "{"
panneau(c, 4, 4, "l1_automate_eteint")
panneau(c, 20, 13, "l1_plans_automate")
coffre(c, "l1_c_atelier", 21, 8, "Fiole d'Angel", "l1_coffre_fiole")
c.l("rencontre 8 10 automates", "rencontre 16 14 labo_mix")
c.piece("Atelier des automates", 12, 9)
arrivee(c, "l1_atelier")

# --- 11. La salle des cristaux : l'énigme enregistrée --------------------------------
c = cristaux
relier(cristaux, "E", 6, laser3, "O", 8)
porte(c, [(20, 6), (20, 7)], "choix_l1")
for (x, y) in ((3, 4), (6, 9), (14, 4), (17, 11), (4, 12)):
    c[x, y] = ";"
c[10, 4] = "{"
c.l("examiner 10 4 l1_enigme_ev")
c.voir(10, 4, "enregistreur")
c.piece("Salle des cristaux", 10, 8)
arrivee(c, "l1_cristaux")

# --- 12. Les lasers III (il faut d'abord rallumer le générateur) -----------------------
c = laser3
relier(laser3, "N", 12, antichambre, "S", 9)
porte(c, [(12, 2), (13, 2)], "cible_l3")
circuit(c, "l3", (2, 17, "droite"), [(7, 17), (7, 12), (16, 12), (16, 7), (21, 7)], (21, 3),
        faux=[(11, 15, "\\")], condition="si labo1_courant ")
c.l("si_pas labo1_courant panneau 2 17 l1_emetteur_eteint")
c[23, 16] = "?"; c[3, 4] = "}"
c.l("rencontre 11 9 automates")
c.piece("Salle des lasers III", 13, 10)
arrivee(c, "l1_lasers3")

# --- 13. Le générateur ---------------------------------------------------------------
c = generateur
c.rect(9, 5, 12, 7, "{")
for (x, y) in ((3, 4), (18, 4), (3, 12), (18, 12)):
    c[x, y] = ";"
c.l("examiner 10 7 l1_generateur_ev")
c.voir(10, 7, "générateur")
c.l("rencontre 15 10 automates")
c.piece("Générateur", 10, 10)
arrivee(c, "l1_generateur_salle")

# --- 14. L'antichambre ----------------------------------------------------------------
c = antichambre
relier(antichambre, "N", 9, coeur, "S", 12)
for x in (3, 16):
    c[x, 4] = "?"; c[x, 10] = "?"
c.l("si_pas labo1_fini pnj chaos P_CHAOS 12 6 gauche parler l1_chaos_anti")
c.piece("Antichambre", 9, 7)
arrivee(c, "l1_antichambre")

# --- 15. Le cœur du laboratoire : le gardien ------------------------------------------
c = coeur
c.rect(10, 3, 15, 5, "{")
for (x, y) in ((4, 4), (21, 4), (4, 14), (21, 14)):
    c[x, y] = "?"
for (x, y) in ((7, 9), (18, 9)):
    c[x, y] = ";"
c.l("si_pas labo1_gardien rencontre 12 9 gardien_labo l1_apres_gardien")
c.l("si labo1_fini pnj chaos P_CHAOS 14 11 gauche parler l1_chaos_apres")
c.l("examiner 12 5 l1_machine_ev")
c.voir(12, 5, "machine")
c.piece("Cœur du laboratoire", 12, 10)
arrivee(c, "l1_coeur")

# =============================================================================
# Événements
# =============================================================================
# --- ouverture du chapitre 2 (grand hall de la maison d'Angel) ---------------------------
ev("""== ch2_ouverture
attendre 30
dialogue ch2_retour
cinematique chaos_apparition
dialogue ch2_chaos_cine
fin_cinematique
dialogue ch2_chaos_1
dialogue ch2_chaos_2
dialogue ch2_chaos_3
dialogue ch2_chaos_4
drapeau ch2_chaos_fini
drapeau labo_ouvert
sauvegarder
dialogue ch2_objectif""")
ev("""== l1_arrivee
si_pas vu_labo1
attendre 20
dialogue l1_arrivee
drapeau vu_labo1""")
for n in ("sas", "l1", "l2", "l3"):
    ouvre = "".join("tuile %d %d O\n" % xy for xy in PORTES["cible_" + n])
    ev("== l1_laser_%s\n%sflash\ndialogue l1_porte_ouverte" % (n, ouvre))
ev("""== l1_enregistrement_ev
dialogue_selon l1_enregistrement l1_enregistrement_revu l1_enregistrement
drapeau l1_enregistrement""")
ev("""== l1_enigme_ev
dialogue l1_enigme_salut
arreter_si choix_l1
dialogue l1_enigme_question
choix l1 1 Un trou|Une ombre|Un secret|Une dette
dialogue_selon choix_l1 l1_enigme_bravo bv_enigme_rate
arreter_si_pas choix_l1
tuile 20 6 O
tuile 20 7 O
flash""")
ev("""== l1_generateur_ev
dialogue_selon labo1_courant l1_generateur_marche l1_generateur
arreter_si labo1_courant
secousse 12
flash
drapeau labo1_courant
dialogue l1_courant""")
ev("""== l1_apres_gardien
drapeau labo1_gardien
dialogue l1_gardien_vaincu
dialogue l1_indice
drapeau labo1_fini
sauvegarder
dialogue l1_fin_version""")
ev("== l1_machine_ev\ndialogue_selon labo1_fini l1_machine_apres l1_machine")

# --- le décor semé (gardé seulement s'il ne bloque rien) -------------------------------
for cc in list(Carte.TOUTES.values()):
    if cc.nom.startswith("labo1_") and cc.court not in ("lasers_1", "lasers_2", "lasers_3", "sas"):
        cc.garnir("?};)", 3 if cc.w * cc.h < 300 else 5)

if __name__ == "__main__":
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(10, "Laboratoire 1", M["outil"])
    print("laboratoire 1 :", n, "cartes,", len([e for e in ev.__globals__["EVENEMENTS"] if e.strip()]), "événements")
