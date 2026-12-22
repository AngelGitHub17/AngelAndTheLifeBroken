#!/usr/bin/env python3
"""Chapitre 2 — LABORATOIRE 3 : sous la Bouche du volcan (Forges de Basalte), 15 cartes.

PROPOSITION (lieux validés par DidiKaria le 15/12/2026 : « Nickel ») : le n° 3 est sous la
Bouche du volcan gelé du monde 5 (« là où le feu dort sous la glace »). On y entre par une
trappe ouverte quand le laboratoire n° 2 est fini.
Épreuves des personnages : Elior (égide contre la vapeur), Léo (rallumer les trois foyers
du grand four), Soren (briser un cristal de basalte), Seth (provoquer un automate).
Trois circuits laser ; le dernier ne marche que si le grand four est rallumé.
Boss : la Grande Forgeuse, un automate d'Angel. Tout : PROPOSITION.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from labo_commun import meubler, configurer, coffre, arrivee, porte, panneau, circuit, PORTES  # noqa: E402

M = {"prefixe": "labo3_", "titre": "Chapitre 2 — Laboratoire 3", "lieu": "Laboratoire du volcan",
     "outil": "construire_labo3.py", "ambiance": "cendres"}
T = "labo"
configurer("l3_")


def C(court, num, titre, lieu, w, h):
    return Carte(M, court, num, titre, lieu, w, h, T, interieur=True, fond=",")


escalier = C("escalier", 1, "La Descente de basalte", "Descente de basalte", 16, 14)
sas = C("sas", 2, "Le Sas brûlant", "Sas brûlant", 20, 14)
hall = C("hall", 3, "Le Hall des forges", "Hall des forges", 28, 18)
fonderie = C("fonderie", 4, "La Fonderie", "Fonderie", 24, 16)
moules = C("moules", 5, "La Salle des moules", "Salle des moules", 22, 16)
reserve = C("reserve", 6, "La Réserve d'Angel", "Réserve d'Angel", 22, 16)
cristaux = C("cristaux", 7, "La Salle des cristaux noirs", "Cristaux noirs", 22, 18)
galerie = C("galerie", 8, "La Galerie chaude", "Galerie chaude", 26, 14)
laser1 = C("lasers_1", 9, "Les Rayons ardents I", "Rayons ardents I", 22, 18)
laser2 = C("lasers_2", 10, "Les Rayons ardents II", "Rayons ardents II", 24, 18)
atelier = C("atelier", 11, "L'Atelier des enclumes", "Atelier des enclumes", 24, 16)
enigme = C("enigme", 12, "La Salle de la braise", "Salle de la braise", 22, 16)
laser3 = C("lasers_3", 13, "Les Rayons ardents III", "Rayons ardents III", 26, 20)
anti = C("antichambre", 14, "L'Antichambre", "Antichambre", 20, 14)
coeur = C("coeur", 15, "Le Cœur du laboratoire", "Cœur du laboratoire", 26, 20)

# --- 1. La descente ---------------------------------------------------------------------
c = escalier
c[8, 1] = "Y"
c.taillages.append(("case", 8, 1, "Y"))
c.entree("bouche", 8, 2, "bas")
c.l("sortie 8 1 basalte_bouche labo3")
c.cibles.append((8, 1, "escalier vers la Bouche du volcan"))
relier(escalier, "S", 7, sas, "N", 9)
c[2, 3] = "}"
panneau(c, 2, 3, "l3_plaque")
c.l("si_pas labo3_fini pnj chaos P_CHAOS 11 5 gauche parler l3_chaos_escalier")
c.piece("Descente de basalte", 8, 7)
c.debut.append("au_chargement l3_arrivee")

# --- 2. Le sas brûlant : l'égide d'Elior ---------------------------------------------------
c = sas
relier(sas, "E", 6, hall, "O", 8)
porte(c, [(18, 6), (18, 7)], "egide_sas3")
c[9, 4] = "{"
c.l("egide sas3 9 4 l3_egide_sas")
c.voir(9, 4, "égide")
panneau(c, 15, 3, "l3_vapeur")
c[15, 3] = "{"
c.piece("Sas brûlant", 10, 8)
arrivee(c, "l3_sas")

# --- 3. Le hall des forges -------------------------------------------------------------------
c = hall
relier(hall, "N", 13, fonderie, "S", 11)
relier(hall, "E", 8, moules, "O", 7)
relier(hall, "S", 13, cristaux, "N", 10)
for (x, y) in ((4, 4), (22, 4), (4, 14), (22, 14)):
    c[x, y] = "<"
panneau(c, 4, 4, "l3_hall_foyer")
c.l("rencontre 20 10 l3_braises")
c.piece("Hall des forges", 13, 9)
arrivee(c, "l3_hall")

# --- 4. La fonderie : Léo rallume le grand four ----------------------------------------------
c = fonderie
c.rect(9, 3, 14, 5, "{")
panneau(c, 11, 5, "l3_grand_four")
for k, (x, y) in enumerate(((4, 5), (19, 5), (11, 11))):
    c[x, y] = "<"
    c.l("brasero l3f%d %d %d l3_feu" % (k + 1, x, y), "si brasero_l3f%d tuile %d %d >" % (k + 1, x, y))
    c.voir(x, y, "foyer")
c.l("rencontre 18 11 l3_braises")
c.piece("Fonderie", 11, 8)
arrivee(c, "l3_fonderie")

# --- 5. La salle des moules ------------------------------------------------------------------
c = moules
relier(moules, "E", 7, reserve, "O", 7)
for x in range(3, 19, 4):
    c[x, 4] = "?"; c[x + 1, 11] = "?"
panneau(c, 7, 4, "l3_moule")
c.l("rencontre 10 8 enclumes", "rencontre 16 13 labo3_mix")
c.piece("Salle des moules", 11, 8)
arrivee(c, "l3_moules")

# --- 6. La réserve d'Angel : notes et enregistrement -----------------------------------------
c = reserve
for x in range(2, 20, 3):
    c[x, 2] = "}"
NOTES = [(2, 2, "l3_note_1"), (5, 2, "l3_note_2"), (8, 2, "l3_note_3"), (11, 2, "l3_note_4"),
         (14, 2, "l3_note_5"), (17, 2, "l3_note_6")]
for (x, y, t) in NOTES:
    panneau(c, x, y, t)
c[10, 7] = "{"
c.l("examiner 10 7 l3_enregistrement_ev")
c.voir(10, 7, "enregistreur")
coffre(c, "l3_c_reserve", 19, 12, "Fiole d'Angel", "l1_coffre_fiole")
c.l("si_pas labo3_fini pnj chaos P_CHAOS 6 10 droite parler l3_chaos_reserve")
c.piece("Réserve d'Angel", 10, 10)
arrivee(c, "l3_reserve")

# --- 7. Les cristaux noirs : Soren ouvre le passage -------------------------------------------
c = cristaux
relier(cristaux, "S", 10, galerie, "N", 11)
c.rect(1, 10, 20, 10, "#")
c[10, 10] = ";"
c.l("roc cristal3 10 10 l3_roc", "si roc_cristal3 tuile 10 10 ,")
c.ouvrir.append((10, 10, ","))
c.voir(10, 9, "cristal")
for (x, y) in ((4, 4), (16, 5), (6, 14), (15, 14)):
    c[x, y] = ";"
c.piece("Cristaux noirs", 10, 6)
arrivee(c, "l3_cristaux")

# --- 8. La galerie chaude ---------------------------------------------------------------------
c = galerie
relier(galerie, "E", 6, laser1, "O", 8)
for x in range(3, 23, 4):
    c[x, 3] = "<"
coffre(c, "l3_c_galerie", 2, 11, "Fiole d'Angel", "l1_coffre_fiole")
c.l("rencontre 8 8 enclumes", "rencontre 18 10 l3_braises")
c.piece("Galerie chaude", 13, 7)
arrivee(c, "l3_galerie")

# --- 9. Rayons ardents I -------------------------------------------------------------------
c = laser1
relier(laser1, "E", 8, laser2, "O", 8)
porte(c, [(20, 8), (20, 9)], "cible_a1")
circuit(c, "a1", (3, 3, "droite"), [(12, 3), (12, 14), (17, 14)], (17, 5), faux=[(6, 12, "/")])
c.piece("Rayons ardents I", 8, 9)
arrivee(c, "l3_rayons")

# --- 10. Rayons ardents II ------------------------------------------------------------------
c = laser2
relier(laser2, "S", 11, atelier, "N", 10)
porte(c, [(11, 16), (12, 16)], "cible_a2")
circuit(c, "a2", (22, 16, "haut"), [(22, 4), (14, 4), (14, 12), (4, 12)], (4, 5), faux=[(19, 10, "\\")])
c.l("rencontre 9 7 l3_braises")
c.piece("Rayons ardents II", 9, 9)

# --- 11. L'atelier des enclumes : Seth provoque l'automate -------------------------------------
c = atelier
relier(atelier, "E", 7, enigme, "O", 7)
c.rect(16, 2, 16, 14, "#")
c[16, 7] = "{"
c.l("provoc enclume3 16 7 l3_provoc", "si provoc_enclume3 tuile 16 7 ,")
c.ouvrir.append((16, 7, ","))
c.voir(15, 7, "automate")
for (x, y) in ((3, 4), (8, 4), (3, 12), (11, 12)):
    c[x, y] = "{"
panneau(c, 3, 4, "l3_enclume_note")
c.l("rencontre 8 9 enclumes")
c.piece("Atelier des enclumes", 8, 8)
arrivee(c, "l3_atelier")

# --- 12. La salle de la braise : énigme enregistrée --------------------------------------------
c = enigme
relier(enigme, "N", 10, laser3, "S", 12)
porte(c, [(10, 2), (11, 2)], "choix_l3")
c[16, 8] = "{"
c.l("examiner 16 8 l3_enigme_ev")
c.voir(16, 8, "enregistreur")
c[4, 6] = "<"; c[4, 11] = "<"
c.piece("Salle de la braise", 11, 9)
arrivee(c, "l3_enigme_salle")

# --- 13. Rayons ardents III (il faut le grand four) --------------------------------------------
c = laser3
relier(laser3, "N", 12, anti, "S", 9)
porte(c, [(12, 2), (13, 2)], "cible_a3")
circuit(c, "a3", (23, 17, "gauche"), [(17, 17), (17, 10), (6, 10), (6, 4)], (21, 4),
        faux=[(10, 14, "/")], condition="si labo3_four ")
c.l("si_pas labo3_four panneau 23 17 l3_emetteur_froid")
c.l("rencontre 3 15 labo3_mix")
c.piece("Rayons ardents III", 12, 13)
arrivee(c, "l3_rayons3")

# --- 14. L'antichambre -------------------------------------------------------------------------
c = anti
relier(anti, "N", 9, coeur, "S", 12)
for (x, y) in ((3, 4), (16, 4), (3, 10), (16, 10)):
    c[x, y] = "<"
c.l("si_pas labo3_fini pnj chaos P_CHAOS 12 6 gauche parler l3_chaos_anti")
c.piece("Antichambre", 9, 7)
arrivee(c, "l3_antichambre")

# --- 15. Le cœur : la Grande Forgeuse ---------------------------------------------------------
c = coeur
c.rect(10, 3, 15, 4, "{")
for (x, y) in ((4, 4), (21, 4), (4, 15), (21, 15)):
    c[x, y] = ">"
c.l("si_pas labo3_gardien rencontre 12 9 forgeuse l3_apres_gardien")
c.l("si labo3_fini si_pas chaos_rejoint pnj chaos P_CHAOS 14 11 gauche parler l3_chaos_apres")
c.piece("Cœur du laboratoire", 12, 10)
arrivee(c, "l3_coeur")

# =============================================================================
# Événements
# =============================================================================
ev("""== l3_arrivee
si_pas vu_labo3
attendre 20
dialogue l3_arrivee
drapeau vu_labo3""")
for n in ("a1", "a2", "a3"):
    ouvre = "".join("tuile %d %d O\n" % xy for xy in PORTES["cible_" + n])
    ev("== l3_laser_%s\n%sflash\ndialogue l1_porte_ouverte" % (n, ouvre))
ev("== l3_egide_sas\ntuile 18 6 O\ntuile 18 7 O\nflash\ndialogue l3_egide_ok")
ev("""== l3_feu
attendre 10
flash
dialogue l3_foyer
arreter_si_moins brasero_l3f 3
arreter_si labo3_four
secousse 14
drapeau labo3_four
dialogue l3_four""")
ev("== l3_roc\ntuile 10 10 ,\nsecousse 10\ndialogue l3_roc_ok")
ev("== l3_provoc\ntuile 16 7 ,\nflash\ndialogue l3_provoc_ok")
ev("""== l3_enregistrement_ev
dialogue_selon l3_enregistrement l3_enregistrement_revu l3_enregistrement
drapeau l3_enregistrement""")
ev("""== l3_enigme_ev
dialogue l3_enigme_salut
arreter_si choix_l3
dialogue l3_enigme_question
choix l3 3 Le vent|La pluie|Le feu|La nuit
dialogue_selon choix_l3 l3_enigme_bravo bv_enigme_rate
arreter_si_pas choix_l3
tuile 10 2 O
tuile 11 2 O
flash""")
ev("""== l3_apres_gardien
drapeau labo3_gardien
dialogue l3_gardien_vaincu
dialogue l3_indice
drapeau labo3_fini
sauvegarder
dialogue l3_fin_version""")

if __name__ == "__main__":
    for cc in list(Carte.TOUTES.values()):
        if cc.nom.startswith("labo3_") and cc.court not in ("lasers_1", "lasers_2", "lasers_3", "cristaux", "atelier"):
            cc.garnir("?};)", 3 if cc.w * cc.h < 300 else 5)
    for cc in list(Carte.TOUTES.values()):          # v0.30 : du mobilier et des détails partout
        if cc.nom.startswith(M["prefixe"]):
            meubler(cc, "forge")
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(12, "Laboratoire 3", M["outil"])
    print("laboratoire 3 :", n, "cartes")
