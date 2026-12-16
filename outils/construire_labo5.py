#!/usr/bin/env python3
"""Chapitre 2 — LABORATOIRE 5, le dernier : sous la Place des Cadrans (Ruines du Sablier), 15 cartes.

Lieu validé par DidiKaria (« Nickel », 15/12/2026) : « là où le temps s'est arrêté ». C'est là
qu'Angel a caché la machine à voyager à travers les dimensions (demande de DidiKaria).
On y entre par une trappe au milieu de la Place des Cadrans, ouverte quand le n° 4 est fini.
La Salle des sept serrures réunit les épreuves de tout le groupe : Léo, Élina, Noam, Soren,
Elior, Seth (qu'on rejoint grâce aux portails de Kaël).
Boss : le Gardien du Temps. À la fin, la machine se réveille.
Tout (salles, notes, scènes) : PROPOSITION.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from labo_commun import meubler, configurer, coffre, arrivee, porte, panneau, circuit, PORTES  # noqa: E402

M = {"prefixe": "labo5_", "titre": "Chapitre 2 — Laboratoire 5", "lieu": "Laboratoire du Temps",
     "outil": "construire_labo5.py", "ambiance": "poussiere"}
T = "labo"
configurer("l5_")


def C(court, num, titre, lieu, w, h):
    return Carte(M, court, num, titre, lieu, w, h, T, interieur=True, fond=",")


escalier = C("escalier", 1, "Le Sablier inversé", "Sablier inversé", 16, 14)
sas = C("sas", 2, "Le Sas des heures", "Sas des heures", 22, 16)
hall = C("hall", 3, "Le Hall des horloges", "Hall des horloges", 28, 18)
serrures = C("serrures", 4, "La Salle des sept serrures", "Sept serrures", 28, 20)
biblio = C("bibliotheque", 5, "La Bibliothèque du temps", "Bibliothèque du temps", 22, 16)
laser1 = C("lasers_1", 6, "Les Heures figées I", "Heures figées I", 22, 18)
laser2 = C("lasers_2", 7, "Les Heures figées II", "Heures figées II", 24, 18)
sabliers = C("sabliers", 8, "La Salle des sabliers", "Salle des sabliers", 24, 16)
atelier = C("atelier", 9, "L'Atelier de la machine", "Atelier de la machine", 24, 18)
enigme = C("enigme", 10, "La Salle de la dernière question", "Dernière question", 22, 16)
laser3 = C("lasers_3", 11, "Les Heures figées III", "Heures figées III", 26, 20)
conden = C("condensateur", 12, "Le Condensateur", "Condensateur", 22, 16)
galerie = C("galerie", 13, "La Galerie des cinq portes", "Galerie des cinq portes", 26, 14)
anti = C("antichambre", 14, "L'Antichambre", "Antichambre", 20, 14)
machine = C("machine", 15, "La Salle de la machine", "Salle de la machine", 26, 20)

# --- 1. Le sablier inversé -----------------------------------------------------------------
c = escalier
c[8, 1] = "Y"
c.taillages.append(("case", 8, 1, "Y"))
c.entree("cadrans", 8, 2, "bas")
c.l("sortie 8 1 sablier_cadrans labo5")
c.cibles.append((8, 1, "escalier vers la Place des Cadrans"))
relier(escalier, "S", 7, sas, "N", 10)
c[2, 3] = "}"
panneau(c, 2, 3, "l5_plaque")
c.l("si_pas labo5_fini pnj chaos P_CHAOS 11 5 gauche parler l5_chaos_escalier")
c.piece("Sablier inversé", 8, 7)
c.debut.append("au_chargement l5_arrivee")

# --- 2. Le sas des heures : quatre leviers, dans l'ordre des heures -------------------------
c = sas
relier(sas, "S", 10, hall, "N", 13, larg=1)
c.rect(1, 12, 20, 14, "#")                      # les leviers sont dans des niches du mur sud
c[10, 12] = ","; c[10, 13] = ","; c[10, 14] = "D"
c.ouvrir.append((10, 14, "O"))
for i, x in enumerate((4, 7, 14, 17)):
    c[x, 12] = str(i + 1)
    c.voir(x, 11, "levier %d" % (i + 1))
c.l("enigme 2413 porte 10 14 ok l5_leviers_ok erreur l5_leviers_erreur",
    "si enigme_labo5_sas tuile 10 14 O")
c[2, 4] = "}"
panneau(c, 2, 4, "l5_leviers_indice")
c.piece("Sas des heures", 10, 6)
arrivee(c, "l5_sas")

# --- 3. Le hall des horloges -----------------------------------------------------------------
c = hall
relier(hall, "O", 8, biblio, "E", 7)
relier(hall, "E", 8, sabliers, "O", 7)
relier(hall, "S", 13, serrures, "N", 13)
c.rect(11, 7, 16, 10, "Z")
panneau(c, 13, 10, "l5_grand_sablier")
c.l("rencontre 21 13 rouages")
c.piece("Hall des horloges", 13, 4)
arrivee(c, "l5_hall")

# --- 4. La salle des sept serrures -------------------------------------------------------------
c = serrures
relier(serrures, "S", 13, laser1, "N", 10)
porte(c, [(13, 18), (14, 18)], "serrures_ok")
# l'alcôve de Seth, derrière une fosse : on la rejoint par les portails de Kaël
c.rect(18, 2, 18, 9, "~"); c.rect(19, 9, 26, 9, "~")
c[23, 4] = "{"
c.l("provoc l5v 23 4 l5_serrure_seth", "si provoc_l5v tuile 23 4 ,")
c.ouvrir.append((23, 4, ","))
c.voir(23, 5, "serrure de Seth")
c[15, 12] = "@"; c[22, 7] = "@"
c.l("portail l5p 15 12", "portail l5p 22 7", "si portail_l5p tuile 15 12 &", "si portail_l5p tuile 22 7 &")
c.voir(15, 12, "portail"); c.voir(22, 7, "portail")
c.ouvrir += [(18, 7, ",")]
# les autres serrures
c[4, 4] = "<"
c.l("brasero l5f 4 4 l5_serrure_leo", "si brasero_l5f tuile 4 4 >")
c.voir(4, 4, "serrure de Léo")
c[9, 4] = "?"
c.l("source l5s 9 4 l5_serrure_elina")
c.voir(9, 5, "serrure d'Élina")
c[14, 4] = "{"
c.l("egide l5e 14 4 l5_serrure_elior")
c.voir(14, 5, "serrure d'Elior")
c.l("ombre l5o 4 12 l5_serrure_noam")
c.voir(4, 13, "serrure de Noam")
c[9, 14] = ";"
c.l("roc l5r 9 14 l5_serrure_soren", "si roc_l5r tuile 9 14 ,")
c.ouvrir.append((9, 14, ","))
c.voir(9, 13, "serrure de Soren")
panneau(c, 11, 16, "l5_serrures_plaque")
c[11, 16] = "}"
c.piece("Sept serrures", 9, 9)
arrivee(c, "l5_serrures")

# --- 5. La bibliothèque du temps : le dernier enregistrement ----------------------------------
c = biblio
for x in range(2, 20, 3):
    c[x, 2] = "l"
for (x, y, t) in [(2, 2, "l5_note_1"), (5, 2, "l5_note_2"), (8, 2, "l5_note_3"), (11, 2, "l5_note_4"),
                  (14, 2, "l5_note_5"), (17, 2, "l5_note_6")]:
    panneau(c, x, y, t)
c[10, 7] = "{"
c.l("examiner 10 7 l5_enregistrement_ev")
c.voir(10, 7, "enregistreur")
coffre(c, "l5_c_biblio", 3, 12, "Fiole d'Angel", "l1_coffre_fiole")
c.l("si_pas labo5_fini pnj chaos P_CHAOS 6 10 droite parler l5_chaos_biblio")
c.piece("Bibliothèque du temps", 10, 10)
arrivee(c, "l5_biblio")

# --- 6–7. Les heures figées I et II -------------------------------------------------------------
c = laser1
relier(laser1, "E", 8, laser2, "O", 8)
porte(c, [(20, 8), (20, 9)], "cible_h1")
circuit(c, "h1", (3, 3, "droite"), [(12, 3), (12, 14), (17, 14)], (17, 5), faux=[(6, 12, "\\")])
c.piece("Heures figées I", 8, 9)
arrivee(c, "l5_heures")

c = laser2
relier(laser2, "S", 11, atelier, "N", 10)
porte(c, [(11, 16), (12, 16)], "cible_h2")
circuit(c, "h2", (22, 16, "haut"), [(22, 4), (14, 4), (14, 12), (4, 12)], (4, 5), faux=[(18, 9, "/")])
c.l("rencontre 9 7 rouages")
c.piece("Heures figées II", 9, 9)

# --- 8. La salle des sabliers ----------------------------------------------------------------
c = sabliers
relier(sabliers, "E", 7, conden, "O", 7)
for (x, y) in ((5, 4), (9, 11), (14, 4), (18, 11)):
    c[x, y] = "Z"
coffre(c, "l5_c_sabliers", 21, 3, "Fiole d'Angel", "l1_coffre_fiole")
c.l("rencontre 8 7 petits_sabliers", "rencontre 16 9 labo5_mix")
c.piece("Salle des sabliers", 12, 7)
arrivee(c, "l5_sabliers")

# --- 9. L'atelier de la machine --------------------------------------------------------------
c = atelier
relier(atelier, "E", 8, enigme, "O", 7)
c.rect(8, 6, 15, 10, "{")
panneau(c, 11, 10, "l5_plans")
c.l("si_pas labo5_fini pnj chaos P_CHAOS 4 12 droite parler l5_chaos_atelier")
c.l("rencontre 19 14 labo5_mix")
c.piece("Atelier de la machine", 11, 13)
arrivee(c, "l5_atelier")

# --- 10. La dernière question ----------------------------------------------------------------
c = enigme
relier(enigme, "N", 10, laser3, "S", 12)
porte(c, [(10, 2), (11, 2)], "choix_l5")
c[16, 8] = "{"
c.l("examiner 16 8 l5_enigme_ev")
c.voir(16, 8, "enregistreur")
c.piece("Dernière question", 11, 9)
arrivee(c, "l5_enigme_salle")

# --- 11. Les heures figées III (il faut le condensateur) ----------------------------------------
c = laser3
relier(laser3, "N", 12, galerie, "S", 12)
porte(c, [(12, 2), (13, 2)], "cible_h3")
circuit(c, "h3", (23, 17, "gauche"), [(17, 17), (17, 10), (6, 10), (6, 4)], (21, 4),
        faux=[(10, 14, "\\")], condition="si labo5_condensateur ")
c.l("si_pas labo5_condensateur panneau 23 17 l5_emetteur_eteint")
c.l("rencontre 3 15 labo5_mix")
c.piece("Heures figées III", 12, 13)
arrivee(c, "l5_heures3")

# --- 12. Le condensateur -----------------------------------------------------------------------
c = conden
c.rect(9, 5, 12, 7, "{")
c.l("examiner 10 7 l5_condensateur_ev")
c.voir(10, 7, "condensateur")
c.l("rencontre 15 11 rouages")
c.piece("Condensateur", 10, 10)
arrivee(c, "l5_condensateur_salle")

# --- 13. La galerie des cinq portes ------------------------------------------------------------
c = galerie
relier(galerie, "N", 12, anti, "S", 9)
for k, x in enumerate((3, 8, 17, 22)):
    c[x, 3] = "}"
    panneau(c, x, 3, "l5_cadre_%d" % (k + 1))
c[3, 10] = "}"
panneau(c, 3, 10, "l5_cadre_5")
c.piece("Galerie des cinq portes", 12, 7)
arrivee(c, "l5_galerie")

# --- 14. L'antichambre -----------------------------------------------------------------------
c = anti
relier(anti, "N", 9, machine, "S", 12)
c.l("si_pas labo5_fini pnj chaos P_CHAOS 12 6 gauche parler l5_chaos_anti")
c.piece("Antichambre", 9, 7)
arrivee(c, "l5_antichambre")

# --- 15. La salle de la machine : le Gardien du Temps ------------------------------------------
c = machine
c.rect(8, 2, 17, 5, "{")
for (x, y) in ((4, 4), (21, 4), (4, 15), (21, 15)):
    c[x, y] = "Z"
c.l("si_pas labo5_gardien rencontre 12 10 gardien_temps l5_apres_gardien")
c.l("si labo5_fini si_pas chaos_rejoint pnj chaos P_CHAOS 14 11 gauche parler l5_chaos_apres")
c.l("examiner 12 5 l5_machine_ev")
c.voir(12, 6, "machine")
c.piece("Salle de la machine", 12, 12)
arrivee(c, "l5_machine_salle")

# =============================================================================
# Événements
# =============================================================================
ev("""== l5_arrivee
si_pas vu_labo5
attendre 20
dialogue l5_arrivee
drapeau vu_labo5""")
for n in ("h1", "h2", "h3"):
    ouvre = "".join("tuile %d %d O\n" % xy for xy in PORTES["cible_" + n])
    ev("== l5_laser_%s\n%sflash\ndialogue l1_porte_ouverte" % (n, ouvre))
for qui in ("leo", "elina", "noam", "soren", "elior", "seth"):
    ev("""== l5_serrure_%s
flash
drapeau serrure_%s
dialogue l5_serrure_%s_ok
arreter_si_moins serrure_ 6
arreter_si serrures_ok
tuile 13 18 O
tuile 14 18 O
secousse 12
drapeau serrures_ok
dialogue l5_serrures_ouvertes""" % (qui, qui, qui))
ev("""== l5_enregistrement_ev
dialogue_selon l5_enregistrement l5_enregistrement_revu l5_enregistrement
drapeau l5_enregistrement""")
ev("""== l5_condensateur_ev
dialogue_selon labo5_condensateur l5_condensateur_plein l5_condensateur
arreter_si labo5_condensateur
secousse 14
flash
drapeau labo5_condensateur
dialogue l5_condensateur_ok""")
ev("""== l5_enigme_ev
dialogue l5_enigme_salut
arreter_si choix_l5
dialogue l5_enigme_question
choix l5 4 Le silence|L'oubli|La nuit|Le temps
dialogue_selon choix_l5 l5_enigme_bravo bv_enigme_rate
arreter_si_pas choix_l5
tuile 10 2 O
tuile 11 2 O
flash""")
ev("""== l5_apres_gardien
drapeau labo5_gardien
dialogue l5_gardien_vaincu
cinematique machine_dimensions
dialogue l5_machine_cine
fin_cinematique
dialogue l5_decision
drapeau labo5_fini
drapeau chapitre2_machine
sauvegarder
dialogue l5_fin_version""")
ev("""== l5_machine_ev
dialogue_selon labo5_fini l5_machine_apres l5_machine
arreter_si_pas labo5_fini
dialogue l5_partir
choix d1go 1 Passer la première porte|Pas encore
arreter_si_pas choix_d1go
flash
aller dim1_porte machine""")

if __name__ == "__main__":
    for cc in list(Carte.TOUTES.values()):
        if cc.nom.startswith(M["prefixe"]):
            meubler(cc, "temps")
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(14, "Laboratoire 5", M["outil"])
    print("laboratoire 5 :", n, "cartes")
