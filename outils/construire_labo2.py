#!/usr/bin/env python3
"""Chapitre 2 — LABORATOIRE 2 : sous le Lac-Miroir (Cité des Reflets), 15 cartes.

DidiKaria (15/12/2026) : les laboratoires sont « à des endroits différents que tu peux
inventer (même dans des mondes déjà visités) ». PROPOSITION : le n° 2 est sous le
Lac-Miroir du monde 3 ; l'indice du n° 1 disait « regarder une carte… à l'envers ».
On y entre par une trappe sur l'îlot du lac, ouverte quand le laboratoire n° 1 est fini.
Énigmes : vannes qui vident l'eau, leviers à actionner dans l'ordre d'un reflet,
trois circuits laser, une pompe, une énigme enregistrée. Boss : le Scaphandrier,
un automate de plongée d'Angel. Tout : PROPOSITION.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from labo_commun import meubler, configurer, coffre, arrivee, porte, panneau, circuit, vanne, PORTES  # noqa: E402

M = {"prefixe": "labo2_", "titre": "Chapitre 2 — Laboratoire 2", "lieu": "Laboratoire du Lac-Miroir",
     "outil": "construire_labo2.py", "ambiance": "poussiere"}
T = "labo"
configurer("l2_")


def C(court, num, titre, lieu, w, h):
    return Carte(M, court, num, titre, lieu, w, h, T, interieur=True, fond=",")


ponton = C("ponton", 1, "Le Ponton immergé", "Ponton immergé", 18, 14)
sas = C("sas", 2, "Le Sas inondé", "Sas inondé", 20, 16)
hall = C("hall", 3, "Le Hall des reflets", "Hall des reflets", 28, 18)
aquarium = C("aquarium", 4, "L'Aquarium", "Aquarium", 22, 16)
leviers = C("leviers", 5, "La Salle des vannes", "Salle des vannes", 22, 16)
biblio = C("bibliotheque", 6, "La Bibliothèque engloutie", "Bibliothèque engloutie", 22, 16)
bulles = C("bulles", 7, "La Salle des bulles", "Salle des bulles", 24, 16)
laser1 = C("lasers_1", 8, "Les Miroirs d'eau I", "Miroirs d'eau I", 22, 18)
laser2 = C("lasers_2", 9, "Les Miroirs d'eau II", "Miroirs d'eau II", 24, 18)
pompe = C("pompe", 10, "La Salle de la pompe", "Salle de la pompe", 22, 16)
bassin = C("bassin", 11, "Le Grand Bassin", "Grand Bassin", 26, 20)
enigme = C("enigme", 12, "La Salle du reflet", "Salle du reflet", 22, 16)
laser3 = C("lasers_3", 13, "Les Miroirs d'eau III", "Miroirs d'eau III", 26, 20)
anti = C("antichambre", 14, "L'Antichambre", "Antichambre", 20, 14)
coeur = C("coeur", 15, "Le Cœur du laboratoire", "Cœur du laboratoire", 26, 20)

# --- 1. Le ponton (on descend de l'îlot du Lac-Miroir) -----------------------------------
c = ponton
c[9, 1] = "Y"
c.taillages.append(("case", 9, 1, "Y"))
c.entree("lac", 9, 2, "bas")
c.l("sortie 9 1 reflets_lac labo2")
c.cibles.append((9, 1, "escalier vers le lac"))
c.rect(1, 5, 4, 11, "%"); c.rect(13, 5, 16, 11, "%")
relier(ponton, "S", 8, sas, "N", 9)
c[2, 3] = "}"
panneau(c, 2, 3, "l2_ponton_plaque")
c.l("si_pas labo2_fini pnj chaos P_CHAOS 11 4 gauche parler l2_chaos_ponton")
c.piece("Ponton immergé", 9, 7)
c.debut.append("au_chargement l2_arrivee")

# --- 2. Le sas inondé : la première vanne ---------------------------------------------------
c = sas
relier(sas, "S", 9, hall, "N", 13)
vanne(c, 3, 4, "sas", [(x, 9) for x in range(1, 19)], "l2_vanne_sas", "l2_vanne_deja")
coffre(c, "l2_c_sas", 17, 4, "Fiole d'Angel", "l1_coffre_fiole")
c.piece("Sas inondé", 10, 5)
arrivee(c, "l2_sas")

# --- 3. Le hall des reflets ----------------------------------------------------------------
c = hall
relier(hall, "O", 8, aquarium, "E", 7)
relier(hall, "E", 8, leviers, "O", 7)
c.rect(9, 6, 18, 12, "%")
for (x, y) in ((3, 3), (24, 3), (3, 15), (24, 15)):
    c[x, y] = ";"
panneau(c, 24, 3, "l2_hall_cristal")
c.l("rencontre 21 12 bulles")
c.piece("Hall des reflets", 13, 4)
arrivee(c, "l2_hall")

# --- 4. L'aquarium ----------------------------------------------------------------------
c = aquarium
for x in range(3, 19, 3):
    c[x, 2] = "?"
c.rect(5, 7, 16, 9, "%")
panneau(c, 9, 2, "l2_aquarium_poisson")
panneau(c, 15, 2, "l2_aquarium_etiquette")
coffre(c, "l2_c_aquarium", 2, 13, "Fiole d'Angel", "l1_coffre_fiole")
c.l("rencontre 10 12 crabes", "rencontre 17 5 bulles")
c.piece("Aquarium", 10, 11)
arrivee(c, "l2_aquarium")

# --- 5. La salle des vannes : les leviers, dans l'ordre d'un reflet ---------------------------
c = leviers
relier(leviers, "N", 10, biblio, "S", 10, larg=1)
c[10, 2] = "D"
c.ouvrir.append((10, 2, "O"))
c.rect(1, 13, 20, 14, "#")                       # les leviers sont dans des niches du mur sud
for i, x in enumerate((5, 9, 13, 17)):
    c[x, 13] = str(i + 1)
c.l("enigme 3142 porte 10 2 ok l2_leviers_ok erreur l2_leviers_erreur",
    "si enigme_labo2_leviers tuile 10 2 O")
c[2, 11] = "}"
panneau(c, 2, 11, "l2_leviers_indice")
c.rect(3, 5, 7, 7, "%"); c.rect(14, 5, 18, 7, "%")
c.piece("Salle des vannes", 11, 8)
arrivee(c, "l2_leviers")

# --- 6. La bibliothèque engloutie : notes d'Angel ----------------------------------------------
c = biblio
relier(biblio, "E", 7, bulles, "O", 7)
for x in range(2, 20, 3):
    c[x, 2] = "}"
c.rect(1, 11, 5, 14, "%"); c.rect(16, 11, 20, 14, "%")
NOTES = [(2, 2, "l2_note_1"), (5, 2, "l2_note_2"), (8, 2, "l2_note_3"), (11, 2, "l2_note_4"),
         (14, 2, "l2_note_5"), (17, 2, "l2_note_6")]
for (x, y, t) in NOTES:
    panneau(c, x, y, t)
c[10, 6] = "{"
c.l("examiner 10 6 l2_enregistrement_ev")
c.voir(10, 6, "enregistreur")
c.l("si_pas labo2_fini pnj chaos P_CHAOS 10 10 haut parler l2_chaos_biblio")
c.piece("Bibliothèque engloutie", 10, 8)
arrivee(c, "l2_biblio")

# --- 7. La salle des bulles ----------------------------------------------------------------------
c = bulles
relier(bulles, "S", 11, laser1, "N", 10)
for (x, y) in ((5, 4), (9, 10), (14, 5), (18, 11), (20, 4)):
    c[x, y] = "?"
c.l("rencontre 7 7 bulles", "rencontre 16 8 crabes", "rencontre 19 6 labo2_mix")
c.piece("Salle des bulles", 12, 7)
arrivee(c, "l2_bulles")

# --- 8. Miroirs d'eau I -------------------------------------------------------------------------
c = laser1
relier(laser1, "E", 8, laser2, "O", 8)
porte(c, [(20, 8), (20, 9)], "cible_m1")
circuit(c, "m1", (2, 15, "droite"), [(6, 15), (6, 5), (14, 5), (14, 12)], (18, 12))
c.rect(16, 14, 19, 16, "%"); c.rect(1, 3, 3, 4, "%")
c.piece("Miroirs d'eau I", 10, 9)
arrivee(c, "l2_miroirs")

# --- 9. Miroirs d'eau II ------------------------------------------------------------------------
c = laser2
relier(laser2, "S", 11, pompe, "N", 10)
porte(c, [(11, 16), (12, 16)], "cible_m2")
circuit(c, "m2", (21, 3, "gauche"), [(16, 3), (16, 10), (5, 10), (5, 14)], (9, 14), faux=[(19, 13, "/")])
c.rect(8, 4, 12, 6, "%")
c.l("rencontre 20 7 crabes")
c.piece("Miroirs d'eau II", 12, 8)

# --- 10. La pompe : elle vide le Grand Bassin ------------------------------------------------------
c = pompe
relier(pompe, "O", 7, bassin, "E", 8)
c.rect(9, 6, 12, 8, "{")
c.l("examiner 10 8 l2_pompe_ev")
c.voir(10, 8, "pompe")
for (x, y) in ((3, 4), (18, 4), (3, 12), (18, 12)):
    c[x, y] = "?"
c.l("rencontre 15 11 labo2_mix")
c.piece("Salle de la pompe", 10, 11)
arrivee(c, "l2_pompe_salle")

# --- 11. Le Grand Bassin (vide quand la pompe tourne) -------------------------------------------
c = bassin
relier(bassin, "O", 9, enigme, "E", 7)
EAU = [(x, y) for x in range(9, 17) for y in range(2, 19) if (x, y) != (12, 10)]
for (x, y) in EAU:
    c[x, y] = "%"
    c.ouvrir.append((x, y, ","))
c.l("si pompe_labo2 remplacer % ,")
for (x, y) in ((3, 3), (22, 3), (3, 16), (22, 16)):
    c[x, y] = ";"
coffre(c, "l2_c_bassin", 12, 10, "Fiole d'Angel", "l1_coffre_fiole")
c.l("rencontre 4 4 crabes")
c.piece("Grand Bassin", 20, 10)
arrivee(c, "l2_bassin")

# --- 12. La salle du reflet : énigme enregistrée ------------------------------------------------
c = enigme
relier(enigme, "N", 10, laser3, "S", 12)
porte(c, [(10, 2), (11, 2)], "choix_l2")
c[16, 8] = "{"
c.l("examiner 16 8 l2_enigme_ev")
c.voir(16, 8, "enregistreur")
c.rect(3, 6, 6, 10, "%")
c.piece("Salle du reflet", 11, 9)
arrivee(c, "l2_enigme_salle")

# --- 13. Miroirs d'eau III ----------------------------------------------------------------------
c = laser3
relier(laser3, "N", 12, anti, "S", 9)
porte(c, [(12, 2), (13, 2)], "cible_m3")
circuit(c, "m3", (2, 3, "bas"), [(2, 9), (9, 9), (9, 5), (18, 5), (18, 14), (22, 14)], (22, 4),
        faux=[(13, 12, "\\")])
c.rect(4, 13, 7, 16, "%")
c.l("rencontre 21 17 labo2_mix")
c.piece("Miroirs d'eau III", 13, 11)
arrivee(c, "l2_miroirs3")

# --- 14. L'antichambre --------------------------------------------------------------------------
c = anti
relier(anti, "N", 9, coeur, "S", 12)
c.rect(2, 4, 4, 10, "%"); c.rect(15, 4, 17, 10, "%")
c.l("si_pas labo2_fini pnj chaos P_CHAOS 12 6 gauche parler l2_chaos_anti")
c.piece("Antichambre", 9, 7)
arrivee(c, "l2_antichambre")

# --- 15. Le cœur : le Scaphandrier --------------------------------------------------------------
c = coeur
c.rect(1, 3, 6, 18, "%"); c.rect(19, 3, 24, 18, "%")
c.rect(10, 3, 15, 4, "{")
c.l("si_pas labo2_gardien rencontre 12 9 scaphandrier l2_apres_gardien")
c.l("si labo2_fini si_pas chaos_rejoint pnj chaos P_CHAOS 14 11 gauche parler l2_chaos_apres")
c.piece("Cœur du laboratoire", 12, 10)
arrivee(c, "l2_coeur")

# =============================================================================
# Événements
# =============================================================================
ev("""== l2_arrivee
si_pas vu_labo2
attendre 20
dialogue l2_arrivee
drapeau vu_labo2""")
for n in ("m1", "m2", "m3"):
    ouvre = "".join("tuile %d %d O\n" % xy for xy in PORTES["cible_" + n])
    ev("== l2_laser_%s\n%sflash\ndialogue l1_porte_ouverte" % (n, ouvre))
ev("""== l2_enregistrement_ev
dialogue_selon l2_enregistrement l2_enregistrement_revu l2_enregistrement
drapeau l2_enregistrement""")
ev("""== l2_enigme_ev
dialogue l2_enigme_salut
arreter_si choix_l2
dialogue l2_enigme_question
choix l2 1 Ton reflet|Ton ombre|Ton jumeau|Ton écho
dialogue_selon choix_l2 l2_enigme_bravo bv_enigme_rate
arreter_si_pas choix_l2
tuile 10 2 O
tuile 11 2 O
flash""")
ev("""== l2_pompe_ev
dialogue_selon pompe_labo2 l2_pompe_marche l2_pompe
arreter_si pompe_labo2
secousse 14
flash
drapeau pompe_labo2
dialogue l2_pompe_ok""")
ev("""== l2_apres_gardien
drapeau labo2_gardien
dialogue l2_gardien_vaincu
dialogue l2_indice
drapeau labo2_fini
sauvegarder
dialogue l2_fin_version""")

if __name__ == "__main__":
    for cc in list(Carte.TOUTES.values()):
        if cc.nom.startswith("labo2_") and cc.court not in ("lasers_1", "lasers_2", "lasers_3", "bassin", "sas"):
            cc.garnir("?};)", 3 if cc.w * cc.h < 300 else 5)
    for cc in list(Carte.TOUTES.values()):          # v0.30 : du mobilier et des détails partout
        if cc.nom.startswith(M["prefixe"]):
            meubler(cc, "lac")
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(11, "Laboratoire 2", M["outil"])
    print("laboratoire 2 :", n, "cartes")
