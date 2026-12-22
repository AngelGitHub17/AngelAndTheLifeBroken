#!/usr/bin/env python3
"""Chapitre 2 — LABORATOIRE 4 : sous le Champ des Paratonnerres (Plateau des Orages), 15 cartes.

Lieu validé par DidiKaria (« Nickel », 15/12/2026). On y entre par une trappe dans l'enclos
du Champ des Paratonnerres (« là où le ciel frappe toujours au même endroit »), ouverte quand
le laboratoire n° 3 est fini.
Épreuves des élèves : Kaël (portails pour franchir les fosses), Élina (soigner une cuve fêlée),
Noam (apaiser une ombre perdue). Une dynamo alimente le dernier circuit laser.
Boss : le Grand Conducteur. Tout : PROPOSITION.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from labo_commun import meubler, configurer, coffre, arrivee, porte, panneau, circuit, PORTES  # noqa: E402

M = {"prefixe": "labo4_", "titre": "Chapitre 2 — Laboratoire 4", "lieu": "Laboratoire des orages",
     "outil": "construire_labo4.py", "ambiance": "poussiere"}
T = "labo"
configurer("l4_")


def C(court, num, titre, lieu, w, h):
    return Carte(M, court, num, titre, lieu, w, h, T, interieur=True, fond=",")


def portails(c, nom, a, b, pont):
    """Deux pierres de portail que Kaël relie. `pont` : cases de fosse comptées comme
    franchissables pour la vérification (le portail les enjambe)."""
    for (x, y) in (a, b):
        c[x, y] = "@"
        c.voir(x, y, "portail " + nom)
    c.l("portail %s %d %d" % (nom, a[0], a[1]), "portail %s %d %d" % (nom, b[0], b[1]),
        "si portail_%s tuile %d %d &" % (nom, a[0], a[1]), "si portail_%s tuile %d %d &" % (nom, b[0], b[1]))
    c.ouvrir += [(x, y, ",") for (x, y) in pont]


escalier = C("escalier", 1, "Le Puits de cuivre", "Puits de cuivre", 16, 14)
sas = C("sas", 2, "Le Sas des fosses", "Sas des fosses", 20, 16)
hall = C("hall", 3, "Le Hall des bobines", "Hall des bobines", 28, 18)
infirmerie = C("infirmerie", 4, "L'Infirmerie", "Infirmerie", 22, 14)
ombres = C("ombres", 5, "La Salle de l'ombre perdue", "Ombre perdue", 22, 14)
dynamo = C("dynamo", 6, "La Dynamo", "Dynamo", 22, 16)
archives = C("archives", 7, "Les Archives de l'orage", "Archives de l'orage", 22, 16)
laser1 = C("lasers_1", 8, "Les Arcs I", "Arcs I", 22, 18)
laser2 = C("lasers_2", 9, "Les Arcs II", "Arcs II", 24, 18)
bobines = C("bobines", 10, "La Salle des bobines", "Salle des bobines", 24, 16)
enigme = C("enigme", 11, "La Salle du tonnerre", "Salle du tonnerre", 22, 16)
laser3 = C("lasers_3", 12, "Les Arcs III", "Arcs III", 26, 20)
fosses = C("fosses", 13, "Les Grandes Fosses", "Grandes Fosses", 24, 20)
anti = C("antichambre", 14, "L'Antichambre", "Antichambre", 20, 14)
coeur = C("coeur", 15, "Le Cœur du laboratoire", "Cœur du laboratoire", 26, 20)

# --- 1. Le puits de cuivre ----------------------------------------------------------------
c = escalier
c[8, 1] = "Y"
c.taillages.append(("case", 8, 1, "Y"))
c.entree("champ", 8, 2, "bas")
c.l("sortie 8 1 orages_paratonnerres labo4")
c.cibles.append((8, 1, "escalier vers le Champ des Paratonnerres"))
relier(escalier, "S", 7, sas, "N", 9)
c[2, 3] = "}"
panneau(c, 2, 3, "l4_plaque")
c.l("si_pas labo4_fini pnj chaos P_CHAOS 11 5 gauche parler l4_chaos_escalier")
c.piece("Puits de cuivre", 8, 7)
c.debut.append("au_chargement l4_arrivee")

# --- 2. Le sas des fosses : le premier portail de Kaël --------------------------------------
c = sas
relier(sas, "S", 9, hall, "N", 13)
c.rect(1, 7, 18, 9, "~")
portails(c, "l4a", (5, 5), (5, 11), [(5, y) for y in range(7, 10)])
panneau(c, 15, 4, "l4_fosse")
c[15, 4] = "{"
c.piece("Sas des fosses", 10, 4)
arrivee(c, "l4_sas")

# --- 3. Le hall des bobines : deux épreuves pour ouvrir le sud -------------------------------
c = hall
relier(hall, "O", 8, infirmerie, "E", 6)
relier(hall, "E", 8, ombres, "O", 6)
relier(hall, "S", 13, archives, "N", 10)
for (x, y) in ((13, 16), (14, 16)):
    c[x, y] = "D"
    c.ouvrir.append((x, y, "O"))
    c.l("si source_l4soin si ombre_l4ombre tuile %d %d O" % (x, y))
c[11, 15] = "{"
panneau(c, 11, 15, "l4_hall_porte")
for (x, y) in ((4, 4), (23, 4), (4, 13), (23, 13)):
    c[x, y] = ";"
c.l("rencontre 20 6 l4_etincelles")
c.piece("Hall des bobines", 13, 8)
arrivee(c, "l4_hall")

# --- 4. L'infirmerie : Élina soigne la cuve fêlée ---------------------------------------------
c = infirmerie
c[10, 4] = "?"
c.l("source l4soin 10 4 l4_source")
c.voir(10, 5, "cuve fêlée")
for (x, y) in ((3, 3), (17, 3), (3, 11), (17, 11)):
    c[x, y] = "}"
panneau(c, 17, 3, "l4_infirmerie_note")
coffre(c, "l4_c_infirmerie", 2, 7, "Fiole d'Angel", "l1_coffre_fiole")
c.piece("Infirmerie", 10, 8)
arrivee(c, "l4_infirmerie")

# --- 5. La salle de l'ombre perdue : Noam -------------------------------------------------
c = ombres
c.l("ombre l4ombre 11 5 l4_ombre")
c.voir(11, 6, "ombre")
for (x, y) in ((3, 3), (18, 3), (3, 11), (18, 11)):
    c[x, y] = ";"
panneau(c, 18, 3, "l4_ombre_note")
c.piece("Ombre perdue", 11, 9)
arrivee(c, "l4_ombres")

# --- 6. La dynamo --------------------------------------------------------------------------
c = dynamo
c.rect(9, 5, 12, 7, "{")
c.l("examiner 10 7 l4_dynamo_ev")
c.voir(10, 7, "dynamo")
for (x, y) in ((3, 4), (18, 4), (3, 12), (18, 12)):
    c[x, y] = ";"
c.l("rencontre 15 11 bobines")
c.piece("Dynamo", 10, 10)
arrivee(c, "l4_dynamo_salle")

# --- 7. Les archives : notes et enregistrement n° 4 -----------------------------------------
c = archives
relier(archives, "E", 7, laser1, "O", 8)
for x in range(2, 20, 3):
    c[x, 2] = "}"
for (x, y, t) in [(2, 2, "l4_note_1"), (5, 2, "l4_note_2"), (8, 2, "l4_note_3"), (11, 2, "l4_note_4"),
                  (14, 2, "l4_note_5"), (17, 2, "l4_note_6")]:
    panneau(c, x, y, t)
c[10, 8] = "{"
c.l("examiner 10 8 l4_enregistrement_ev")
c.voir(10, 8, "enregistreur")
c.l("si_pas labo4_fini pnj chaos P_CHAOS 5 10 droite parler l4_chaos_archives")
c.piece("Archives de l'orage", 10, 11)
arrivee(c, "l4_archives")

# --- 8. Les arcs I --------------------------------------------------------------------------
c = laser1
relier(laser1, "E", 8, laser2, "O", 8)
porte(c, [(20, 8), (20, 9)], "cible_b1")
circuit(c, "b1", (10, 16, "haut"), [(10, 4), (16, 4), (16, 12)], (19, 12), faux=[(4, 13, "\\")])
c.piece("Arcs I", 5, 9)
arrivee(c, "l4_arcs")

# --- 9. Les arcs II -------------------------------------------------------------------------
c = laser2
relier(laser2, "S", 11, bobines, "N", 10)
porte(c, [(11, 16), (12, 16)], "cible_b2")
circuit(c, "b2", (2, 3, "droite"), [(20, 3), (20, 13), (8, 13), (8, 6)], (15, 6), faux=[(4, 15, "/")])
c.l("rencontre 14 10 l4_etincelles")
c.piece("Arcs II", 4, 9)

# --- 10. La salle des bobines ----------------------------------------------------------------
c = bobines
relier(bobines, "O", 7, dynamo, "E", 7)
relier(bobines, "E", 7, enigme, "O", 7)
for (x, y) in ((5, 4), (9, 11), (14, 4), (18, 11)):
    c[x, y] = ";"
coffre(c, "l4_c_bobines", 21, 3, "Fiole d'Angel", "l1_coffre_fiole")
c.l("rencontre 8 7 bobines", "rencontre 16 9 labo4_mix")
c.piece("Salle des bobines", 12, 7)
arrivee(c, "l4_bobines")

# --- 11. La salle du tonnerre : énigme enregistrée -------------------------------------------
c = enigme
relier(enigme, "N", 10, laser3, "S", 12)
porte(c, [(10, 2), (11, 2)], "choix_l4")
c[16, 8] = "{"
c.l("examiner 16 8 l4_enigme_ev")
c.voir(16, 8, "enregistreur")
c[4, 6] = ";"; c[4, 11] = ";"
c.piece("Salle du tonnerre", 11, 9)
arrivee(c, "l4_enigme_salle")

# --- 12. Les arcs III (il faut la dynamo) ----------------------------------------------------
c = laser3
relier(laser3, "N", 12, fosses, "S", 11)
porte(c, [(12, 2), (13, 2)], "cible_b3")
circuit(c, "b3", (2, 17, "haut"), [(2, 12), (9, 12), (9, 6), (20, 6), (20, 15)], (23, 15),
        faux=[(15, 10, "\\")], condition="si labo4_dynamo ")
c.l("si_pas labo4_dynamo panneau 2 17 l4_emetteur_eteint")
c.l("rencontre 6 16 labo4_mix")
c.piece("Arcs III", 13, 14)
arrivee(c, "l4_arcs3")

# --- 13. Les grandes fosses : deux portails ---------------------------------------------------
c = fosses
relier(fosses, "N", 11, anti, "S", 9)
c.rect(1, 6, 22, 8, "~")
c.rect(1, 12, 22, 14, "~")
portails(c, "l4b", (18, 16), (18, 10), [(18, y) for y in range(12, 15)])
portails(c, "l4c", (5, 10), (5, 4), [(5, y) for y in range(6, 9)])
c.piece("Grandes Fosses", 11, 17)
arrivee(c, "l4_fosses")

# --- 14. L'antichambre --------------------------------------------------------------------------
c = anti
relier(anti, "N", 9, coeur, "S", 12)
for (x, y) in ((3, 4), (16, 4), (3, 10), (16, 10)):
    c[x, y] = ";"
c.l("si_pas labo4_fini pnj chaos P_CHAOS 12 6 gauche parler l4_chaos_anti")
c.piece("Antichambre", 9, 7)
arrivee(c, "l4_antichambre")

# --- 15. Le cœur : le Grand Conducteur ---------------------------------------------------------
c = coeur
c.rect(10, 3, 15, 4, "{")
for (x, y) in ((4, 4), (21, 4), (4, 15), (21, 15)):
    c[x, y] = ";"
c.l("si_pas labo4_gardien rencontre 12 9 conducteur l4_apres_gardien")
c.l("si labo4_fini si_pas chaos_rejoint pnj chaos P_CHAOS 14 11 gauche parler l4_chaos_apres")
c.piece("Cœur du laboratoire", 12, 10)
arrivee(c, "l4_coeur")

# =============================================================================
# Événements
# =============================================================================
ev("""== l4_arrivee
si_pas vu_labo4
attendre 20
dialogue l4_arrivee
drapeau vu_labo4""")
for n in ("b1", "b2", "b3"):
    ouvre = "".join("tuile %d %d O\n" % xy for xy in PORTES["cible_" + n])
    ev("== l4_laser_%s\n%sflash\ndialogue l1_porte_ouverte" % (n, ouvre))
ev("== l4_source\nflash\ndialogue l4_source_ok\narreter_si_pas ombre_l4ombre\ndialogue l4_deux_ok")
ev("== l4_ombre\nflash\ndialogue l4_ombre_ok\narreter_si_pas source_l4soin\ndialogue l4_deux_ok")
ev("""== l4_dynamo_ev
dialogue_selon labo4_dynamo l4_dynamo_marche l4_dynamo
arreter_si labo4_dynamo
secousse 14
flash
drapeau labo4_dynamo
dialogue l4_dynamo_ok""")
ev("""== l4_enregistrement_ev
dialogue_selon l4_enregistrement l4_enregistrement_revu l4_enregistrement
drapeau l4_enregistrement""")
ev("""== l4_enigme_ev
dialogue l4_enigme_salut
arreter_si choix_l4
dialogue l4_enigme_question
choix l4 2 Une étoile|Le tonnerre|Le vent|La pluie
dialogue_selon choix_l4 l4_enigme_bravo bv_enigme_rate
arreter_si_pas choix_l4
tuile 10 2 O
tuile 11 2 O
flash""")
ev("""== l4_apres_gardien
drapeau labo4_gardien
dialogue l4_gardien_vaincu
dialogue l4_indice
drapeau labo4_fini
sauvegarder
dialogue l4_fin_version""")

if __name__ == "__main__":
    for cc in list(Carte.TOUTES.values()):
        if cc.nom.startswith("labo4_") and cc.court not in ("lasers_1", "lasers_2", "lasers_3", "sas", "fosses", "coeur"):
            cc.garnir("?};)", 3 if cc.w * cc.h < 300 else 5)
    for cc in list(Carte.TOUTES.values()):          # v0.30 : du mobilier et des détails partout
        if cc.nom.startswith(M["prefixe"]):
            meubler(cc, "orage")
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(13, "Laboratoire 4", M["outil"])
    print("laboratoire 4 :", n, "cartes")
