#!/usr/bin/env python3
"""Construit le MONDE 8 : les Ruines du Sablier (cartes/sablier_*.txt), 32 cartes.

Le monde d'Angel. Demande de DidiKaria du 14/12/2026 : 30 à 35 cartes, et raconter
aussi l'histoire des personnages. Éléments des fiches que DidiKaria a autorisés :
les années d'école d'Angel, Seth et Nox (le trio qui fait les quatre cents coups,
le départ d'Angel SANS en donner la raison), le meurtre commis par Nox et le renvoi
de Nox et Seth, puis les emprisonnements (Angel enferme Nox, puis Seth).
Restent cachés : la raison du départ d'Angel, la nature du lien Angel / Nox, la
malédiction d'Amanda, Marie, l'œil d'Angel, le démon supérieur.

Plan, noms, personnages, quêtes et textes : PROPOSITION.

L'histoire (PROPOSITION) : Ammaré, la Cité des Heures, au milieu du désert.
Depuis que l'ancre est plantée au cœur du Palais du Sablier, le temps s'est
arrêté dans la ville : les habitants sont figés au milieu d'un geste, le sable
reste suspendu dans l'air. Seuls ceux qui étaient hors des murs bougent encore :
la caravane de Zahra, à l'oasis, et le vieil ermite Sélim. Angel brise les
sceaux du temps ; on remet en marche les trois sabliers des quartiers.

Caractères propres au thème « sablier » :
  ~ sables suspendus   . sable   " sceau du temps   [ sablier arrêté   ? sablier en marche
  ; colonne brisée   ' rideau de sable figé   | habitant figé   A a palmier
Mot-clé : « sceau ID X Y EVENEMENT » (Angel, mini-jeu « Sceaux »).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monde import Carte, relier, relier_porte, relier_escalier, maison, ev, ecrire_evenements, tout_ecrire, EVENEMENTS  # noqa: E402

M = {"prefixe": "sablier_", "titre": "Monde 8 — Ruines du Sablier", "lieu": "Sablier",
     "outil": "construire_sablier.py", "ambiance": "poussiere"}
T = "sablier"


def C(court, num, titre, lieu, w, h, **k):
    return Carte(M, court, num, titre, lieu, w, h, T, **k)


def coffre(c, id_, x, y, objet, texte=None):
    c[x, y] = "c"
    t = texte or {"Datte dorée": "sb_coffre_datte", "Champignon doré": "sb_coffre_champignon",
                  "Plume de vent": "sb_coffre_plume", "Ration du rempart": "sb_coffre_ration",
                  "Bouillon de pluie": "sb_coffre_bouillon"}[objet]
    c.l("coffre %s %d %d %s %s" % (id_, x, y, t, objet))
    c.voir(x, y, "coffre " + id_)


def arrivee(c, ev_nom, drapeau, scene, apres=None):
    ev("== %s\nsi_pas %s\ndialogue %s\n%sdrapeau %s" % (ev_nom, drapeau, scene,
                                                     ("dialogue %s\n" % apres) if apres else "", drapeau))
    c.debut.append("au_chargement %s" % ev_nom)


def devinette(evn, salut, e, bonne, reps):
    ev("""== %s
dialogue %s
arreter_si choix_%s
dialogue sb_%s_question
choix %s %d %s
dialogue_selon choix_%s sb_%s_bravo bv_enigme_rate""" % (evn, salut, e, e, e, bonne, reps, e, e))


def figes(c, drapeau, gens):
    """Habitants figés : ils reprennent vie quand le sablier du quartier repart.
    gens : (id, x, y, direction, scène)."""
    for (id_, x, y, d, scene) in gens:
        c[x, y] = "|"
        c.l("si %s tuile %d %d ," % (drapeau, x, y),
            "si %s pnj %s P_HABITANT %d %d %s parler %s" % (drapeau, id_, x, y, d, scene),
            "si_pas %s panneau %d %d sb_fige" % (drapeau, x, y))


def rideaux(c, drapeau, cases):
    for (x, y) in cases:
        c[x, y] = "'"
        c.l("si %s tuile %d %d ," % (drapeau, x, y))
        c.ouvrir.append((x, y, ","))


def sablier_quartier(c, n, x, y, nom):
    """Le sablier d'un quartier : Angel brise le sceau qui le bloque, il repart."""
    c[x, y] = "["
    c.l("sceau s%d %d %d sb_sablier_%d" % (n, x, y, n), "si sceau_s%d tuile %d %d ?" % (n, x, y))
    c.voir(x, y, "sablier " + nom)
    ev("""== sb_sablier_%d
tuile %d %d ?
flash
dialogue sb_sablier_repart_%d
aller %s %s""" % (n, x, y, n, c.nom, c.court_retour))


# =============================================================================
# Les cartes
# =============================================================================
cercle = C("cercle", 1, "Le Cercle des Dunes (arrivée)", "Cercle des Dunes", 24, 18, fond=".", bord="~")
dunes = C("dunes", 2, "La Mer de dunes", "Mer de dunes", 30, 24, fond=".", bord="~")
oasis = C("oasis", 3, "L'Oasis de la caravane", "Oasis", 30, 22, fond=".", bord="~")
tente = C("tente", 4, "Intérieur — la tente de Zahra", "Tente de Zahra", 16, 11, interieur=True, fond="m")
ermitage = C("ermitage", 5, "Intérieur — l'ermitage de Sélim", "Ermitage de Sélim", 14, 10, interieur=True, fond="m")
porte = C("porte_heures", 6, "La Porte des Heures", "Porte des Heures", 26, 20, fond=".", bord="~")
avenue = C("avenue", 7, "La Grande Avenue", "Grande Avenue", 32, 24)
marche = C("marche", 8, "Le Marché figé", "Marché figé", 28, 24)
potier = C("maison_potier", 9, "Intérieur — la maison du potier", "Maison du potier", 14, 10, interieur=True, fond="m")
bains = C("bains", 10, "Intérieur — les Bains d'Ammaré", "Bains", 22, 14, interieur=True, fond="M")
artisans = C("artisans", 11, "Le Quartier des Artisans", "Quartier des Artisans", 28, 24)
horloger = C("horloger", 12, "Intérieur — l'atelier de l'horloger", "Atelier de l'horloger", 16, 11, interieur=True, fond="m")
jardins = C("jardins", 13, "Les Jardins suspendus", "Jardins suspendus", 28, 24, fond=".")
biblio = C("bibliotheque", 14, "Intérieur — la Bibliothèque des Heures", "Bibliothèque des Heures", 22, 14, interieur=True, fond="M")
observ = C("observatoire", 15, "Intérieur — l'Observatoire", "Observatoire", 22, 16, interieur=True, fond="M")
canal = C("canal", 16, "Le Canal sec", "Canal sec", 30, 20)
cadrans = C("cadrans", 17, "La Place des Cadrans", "Place des Cadrans", 30, 26)
cadrans.l("si labo4_fini tuile 14 9 Y", "si labo4_fini sortie 14 9 labo5_escalier cadrans", "entree labo5 14 10 bas")  # v0.30 : la trappe du laboratoire n° 5
nord = C("quartier_nord", 18, "Le Quartier du Nord", "Quartier du Nord", 28, 22)
maison_c = C("maison_cadran", 19, "Intérieur — la maison du cadran", "Maison du cadran", 14, 10, interieur=True, fond="m")
echos = C("cour_echos", 20, "La Cour des Échos", "Cour des Échos", 28, 22)
tribunal = C("tribunal", 21, "Intérieur — la Salle du Jugement", "Salle du Jugement", 22, 15, interieur=True, fond="M")
arenes = C("arenes", 22, "Les Arènes", "Arènes", 28, 22, fond=".")
puits = C("puits", 23, "Le Puits des Heures", "Puits des Heures", 22, 18)
galeries = C("galeries", 24, "Les Galeries de sable", "Galeries de sable", 28, 20, interieur=True, fond=",")
galeries2 = C("galeries_profondes", 25, "Les Galeries profondes", "Galeries profondes", 28, 20, interieur=True, fond=",")
pporte = C("palais_porte", 26, "Le Parvis du Palais", "Parvis du Palais", 28, 22)
vestibule = C("pal_vestibule", 27, "Donjon 1 — Le Vestibule", "Palais — Vestibule", 24, 18, interieur=True)
sable = C("pal_salle_sable", 28, "Donjon 2 — La Salle du Sable", "Palais — Salle du Sable", 26, 20, interieur=True)
galerie = C("pal_galerie", 29, "Donjon 3 — La Galerie des Heures", "Palais — Galerie des Heures", 26, 20, interieur=True)
meca = C("pal_mecanisme", 30, "Donjon 4 — La Salle du Mécanisme", "Palais — Salle du Mécanisme", 26, 20, interieur=True)
antich = C("pal_antichambre", 31, "Donjon 5 — L'Antichambre", "Palais — Antichambre", 22, 16, interieur=True, fond="M")
coeur = C("pal_coeur", 32, "Donjon 6 — Le Cœur du Sablier (fin)", "Palais — Cœur du Sablier", 24, 18, interieur=True)

# =============================================================================
# Passages
# =============================================================================
relier(cercle, "N", 11, dunes, "S", 14)
relier(dunes, "E", 11, oasis, "O", 10)
relier(dunes, "N", 14, porte, "S", 12)
relier(porte, "N", 12, avenue, "S", 15)
relier(avenue, "O", 11, marche, "E", 11)
relier(avenue, "E", 11, artisans, "O", 11)
relier(avenue, "N", 15, cadrans, "S", 14)
relier(cadrans, "O", 12, jardins, "E", 11)
relier(cadrans, "E", 12, canal, "O", 14)
relier(cadrans, "N", 14, pporte, "S", 13)
relier(canal, "N", 14, echos, "S", 13, cond_a="")
relier(echos, "E", 10, arenes, "O", 10)
relier(echos, "N", 13, nord, "S", 13)
relier(nord, "E", 10, puits, "O", 8)
relier(galeries, "E", 9, galeries2, "O", 9)

for c in (marche, artisans, jardins):
    c.court_retour = "avenue" if c is not jardins else "cadrans"

# =============================================================================
# 1. Le Cercle des Dunes
# =============================================================================
c = cercle
for (x, y) in ((11, 8), (12, 8), (11, 9), (12, 9)):
    c[x, y] = "R"
c.entree("arrivee", 12, 11, "haut")
for (x, y) in ((11, 8), (12, 8), (11, 9), (12, 9)):
    c.l("sortie %d %d remparts_cercle arrivee" % (x, y))
for (x, y) in ((5, 5), (18, 4), (4, 13), (19, 13)):
    c[x, y] = ";"
coffre(c, "sb_cercle", 20, 15, "Datte dorée")
c.debut.append("au_chargement sb_arrivee")
c.l("rencontre 6 9 tourbillons")

# =============================================================================
# 2. La Mer de dunes
# =============================================================================
c = dunes
c.rect(1, 5, 9, 9, "~"); c.rect(20, 14, 28, 18, "~"); c.rect(18, 3, 24, 6, "~")
c[6, 16] = ";"; c[7, 16] = ";"
coffre(c, "dunes1", 2, 21, "Datte dorée")
coffre(c, "dunes2", 27, 2, "Champignon doré")
c.l("rencontre 10 13 scarabees", "rencontre 18 10 tourbillons", "rencontre 23 21 desert",
    "panneau 6 16 sb_borne_dunes")
arrivee(c, "sb_dunes_ev", "vu_dunes", "sb_dunes_arrivee")

# =============================================================================
# 3. L'Oasis (la caravane de Zahra ; la veillée : l'école)
# =============================================================================
c = oasis
c.rect(10, 8, 17, 13, "%")
for (x, y) in ((8, 7), (19, 7), (8, 14), (19, 14), (13, 6), (14, 15)):
    c[x, y] = "A"
# l'eau de l'oasis (hors des murs, le temps y passe encore)
maison(c, 21, 2, 6, porte=24, toit="U")
relier_porte(c, 24, 4, tente)
maison(c, 3, 2, 5, porte=5)
relier_porte(c, 5, 4, ermitage)
c.l("pnj nour P_HABITANT 20 16 gauche parler sb_nour",
    "pnj chamelier P_HABITANT 6 17 droite parler sb_chamelier",
    "panneau 13 6 sb_palmier_oasis")
coffre(c, "oasis1", 28, 20, "Datte dorée")
c[2, 19] = "S"; c.voir(2, 19, "cristal")
c.debut.append("au_chargement sb_oasis_ev")
ev("""== sb_oasis_ev
si_pas vu_oasis
dialogue sb_oasis_arrivee
drapeau vu_oasis
dialogue sb_veillee_ecole
cinematique flash_trois
dialogue sb_souvenir_trois
fin_cinematique
dialogue sb_veillee_ecole_2
cinematique flash_depart
dialogue sb_souvenir_depart
fin_cinematique
dialogue sb_veillee_ecole_fin
drapeau souvenir_ecole""")

c = tente
c[3, 3] = "k"; c[4, 3] = "k"; c[11, 3] = "o"; c[12, 3] = "o"; c[2, 7] = "X"; c[13, 7] = "X"
c.l("pnj zahra P_HABITANT 8 4 bas evenement sb_zahra_ev", "panneau 2 7 sb_marchandises")
coffre(c, "tente1", 14, 8, "Datte dorée")
ev("""== sb_zahra_ev
dialogue_selon ancre_8 sb_zahra_fin sb_zahra
arreter_si dattes_zahra
dialogue sb_zahra_cadeau
objet Datte dorée
objet Datte dorée
drapeau dattes_zahra""")

c = ermitage
c[2, 3] = "e"; c[3, 3] = "e"; c[10, 3] = "T"; c[2, 6] = "L"; c[2, 7] = "l"; c[11, 6] = "["
c.l("pnj selim P_HABITANT 7 4 bas evenement sb_selim_ev", "examiner 11 6 sb_selim_cadeau_ev",
    "panneau 2 3 sb_livres_selim")
coffre(c, "ermitage1", 11, 8, "Champignon doré")
devinette("sb_selim_ev", "sb_selim", "m1", 4, "L'eau|Le vent|Le feu|Le temps")

# =============================================================================
# 6. La Porte des Heures (le premier sceau)
# =============================================================================
c = porte
c.rect(1, 1, 24, 7, "#")
c.rect(12, 1, 13, 7, ",")
c[12, 5] = '"'; c[13, 5] = "'"
c.l("sceau porte 12 5 sb_sceau_porte", "si sceau_porte tuile 12 5 ,", "si sceau_porte tuile 13 5 ,")
c.ouvrir += [(12, 5, ","), (13, 5, ",")]
c.voir(12, 6, "sceau de la porte")
ev("""== sb_sceau_porte
tuile 12 5 ,
tuile 13 5 ,
flash
dialogue sb_porte_ouverte""")
for (x, y) in ((5, 10), (20, 10), (5, 15), (20, 15)):
    c[x, y] = ";"
coffre(c, "sb_porte1", 2, 17, "Datte dorée")
c.l("rencontre 7 13 scarabees", "rencontre 18 13 faucons")
arrivee(c, "sb_porte_ev", "vu_porte_heures", "sb_porte_arrivee")

# =============================================================================
# 7. La Grande Avenue (habitants figés)
# =============================================================================
c = avenue
c.rect(13, 1, 18, 22, ","); c.rect(1, 10, 30, 13, ",")
for x in (11, 20):
    for y in (3, 7, 16, 20):
        c[x, y] = "p"
figes(c, "ancre_8", [("passant_a", 15, 6, "bas", "sb_passant_a"), ("passant_b", 16, 17, "haut", "sb_passant_b"),
                     ("porteur", 7, 11, "droite", "sb_porteur"), ("fillette", 24, 12, "gauche", "sb_fillette")])
c.rect(2, 2, 9, 7, "#"); c.rect(22, 2, 29, 7, "#"); c.rect(2, 16, 9, 21, "#"); c.rect(22, 16, 29, 21, "#")
c[5, 7] = "j"; c[25, 7] = "j"; c[5, 21] = "j"; c[25, 21] = "j"
c.l("panneau 15 11 sb_avenue_sol")
c[15, 11] = "R"
coffre(c, "avenue1", 30, 22, "Datte dorée")
c.l("rencontre 15 19 heures")
arrivee(c, "sb_avenue_ev", "vu_avenue", "sb_avenue_arrivee")

# =============================================================================
# 8. Le Marché figé (1er sablier)
# =============================================================================
c = marche
for (x, y) in ((4, 4), (9, 4), (16, 4), (21, 4), (4, 18), (9, 18), (16, 18), (21, 18)):
    c.rect(x, y, x + 2, y, "$")
figes(c, "sceau_s1", [("marchand", 6, 5, "bas", "sb_marchand"), ("cliente", 11, 6, "haut", "sb_cliente"),
                      ("chien", 18, 7, "gauche", "sb_chien"), ("enfant", 22, 17, "haut", "sb_enfant_marche")])
c.rect(12, 10, 15, 13, "'")
for x in range(12, 16):
    for y in range(10, 14):
        c.l("si sceau_s1 tuile %d %d ," % (x, y))
c[13, 11] = ","; c[14, 11] = ","; c[13, 12] = ","; c[14, 12] = ","
sablier_quartier(c, 1, 13, 9, "du marché")
c.rect(11, 9, 16, 9, ";"); c[13, 9] = "["
maison(c, 2, 19, 6, porte=5); relier_porte(c, 5, 21, potier)
maison(c, 19, 19, 6, porte=22); relier_porte(c, 22, 21, bains)
coffre(c, "sb_marche1", 26, 2, "Champignon doré")
c.l("rencontre 7 14 scarabees", "rencontre 21 12 heures")
c.cibles.append((13, 8, "sablier"))
arrivee(c, "sb_marche_ev", "vu_marche", "sb_marche_arrivee")

c = potier
c[2, 3] = "o"; c[3, 3] = "o"; c[4, 3] = "o"; c[10, 3] = "T"
figes(c, "sceau_s1", [("potier", 7, 4, "bas", "sb_potier")])
coffre(c, "potier1", 12, 7, "Datte dorée")
c.l("panneau 2 3 sb_jarres")

c = bains
c.rect(4, 4, 17, 8, "%")
for x in (3, 18):
    c[x, 3] = "p"; c[x, 9] = "p"
c[9, 10] = "0"; c[9, 12] = "9"
c.l("plaques bains sb_plaque_bains", "sol_rocher M")
c.rect(1, 9, 4, 9, "#"); c.rect(4, 10, 4, 12, "#")             # la réserve des bains
c[4, 11] = "D"
c.ouvrir += [(4, 11, "O")]
c.l("si plaques_bains tuile 4 11 O")
ev("== sb_plaque_bains\ntuile 4 11 O\ndialogue sb_bains_porte")
coffre(c, "bains1", 2, 11, "Plume de vent")
c.l("panneau 3 3 sb_bains_mosaique")

# =============================================================================
# 11. Le Quartier des Artisans (2e sablier, derrière une porte : Clé de l'horloger)
# =============================================================================
c = artisans
c.rect(1, 10, 26, 13, ",")
maison(c, 3, 2, 7, porte=6); relier_porte(c, 6, 4, horloger)
maison(c, 17, 2, 7, porte=20); relier_porte(c, 20, 4, observ)
c.rect(16, 15, 26, 22, "#"); c.rect(17, 16, 25, 21, ",")
c[20, 15] = "D"
c.ouvrir += [(20, 15, "O")]
c.l("examiner 20 15 sb_porte_atelier_ev", "si porte_cour_artisans tuile 20 15 O")
ev("""== sb_porte_atelier_ev
arreter_si porte_cour_artisans
dialogue sb_porte_cour
arreter_si_pas_objet Clé de l'horloger
retirer_objet Clé de l'horloger
tuile 20 15 O
drapeau porte_cour_artisans
dialogue sb_porte_cour_ouverte""")
sablier_quartier(c, 2, 21, 19, "des artisans")
figes(c, "sceau_s2", [("forgeron", 8, 11, "droite", "sb_forgeron_a"), ("tisserande", 4, 16, "haut", "sb_tisserande"),
                      ("apprenti", 13, 18, "gauche", "sb_apprenti")])
coffre(c, "artisans1", 26, 2, "Datte dorée")
c.l("rencontre 9 17 heures", "rencontre 13 7 faucons")
arrivee(c, "sb_artisans_ev", "vu_artisans", "sb_artisans_arrivee")

c = horloger
c.rect(2, 3, 5, 3, "T"); c[10, 3] = "h"; c[12, 3] = "h"; c[1, 7] = "e"; c[14, 7] = "e"
figes(c, "sceau_s2", [("ozias", 8, 4, "bas", "sb_ozias")])
c.l("panneau 2 3 sb_etabli", "panneau 10 3 sb_horloges")
coffre(c, "horloger1", 13, 8, "Champignon doré")

c = observ
c.rect(1, 6, 20, 8, "~")
c.l("portail sbobs 5 10", "portail sbobs 16 4")
c[5, 10] = "@"; c[16, 4] = "@"
c.voir(5, 10, "portail")
c.ouvrir += [(16, y, "=") for y in range(6, 9)]
c[10, 3] = "R"; c[11, 3] = "R"
c.l("panneau 10 3 sb_carte_ciel")
coffre(c, "observ1", 19, 3, "Plume de vent")
c[2, 3] = "S"; c.voir(2, 3, "cristal")

# =============================================================================
# 13. Les Jardins suspendus (3e sablier : Élina rend vie aux palmiers)
# =============================================================================
c = jardins
for (x, y) in ((4, 4), (8, 4), (4, 9), (19, 4), (23, 4), (23, 9), (4, 18), (23, 18)):
    c[x, y] = "a"
c[8, 15] = "a"; c[19, 15] = "a"
c.l("source palme1 8 15 sb_palme_ev sb_palme_soignee", "source palme2 19 15 sb_palme_ev sb_palme_soignee")
c.voir(8, 15, "palmier"); c.voir(19, 15, "palmier")
c.rect(11, 8, 16, 13, "'")
c.rect(12, 9, 15, 12, ",")
for x in range(11, 17):
    for y in range(8, 14):
        if x in (11, 16) or y in (8, 13):
            c.l("si jardins_rideau tuile %d %d ." % (x, y))
            c.ouvrir.append((x, y, "."))
sablier_quartier(c, 3, 13, 10, "des jardins")
ev("""== sb_palme_ev
dialogue sb_palme_un
arreter_si_moins source_palme 2
arreter_si jardins_rideau
drapeau jardins_rideau
dialogue sb_jardins_rideau
aller sablier_jardins cadrans""")
c.rect(1, 1, 26, 1, "#")
c.porte(13, 1, biblio.nom, "dehors", "bibliotheque", "bas")
biblio.gr[biblio.w // 2, biblio.h - 1] = "O"
biblio.taillages.append(("case", biblio.w // 2, biblio.h - 1, "O"))
biblio.entree("dehors", biblio.w // 2, biblio.h - 2, "haut")
biblio.l("sortie %d %d %s bibliotheque" % (biblio.w // 2, biblio.h - 1, jardins.nom))
figes(c, "sceau_s3", [("jardiniere", 6, 12, "droite", "sb_jardiniere"), ("poete", 21, 12, "gauche", "sb_poete")])
coffre(c, "jardins1", 26, 22, "Datte dorée")
c.l("rencontre 6 20 desert", "rencontre 21 20 tourbillons")
arrivee(c, "sb_jardins_ev", "vu_jardins", "sb_jardins_arrivee", "sb_histoire_elina")

c = biblio
for x in range(1, 21, 3):
    c[x, 2] = "e"
for y in (5, 9):
    c.rect(3, y, 8, y, "e"); c.rect(13, y, 18, y, "e")
c[10, 4] = "d"
figes(c, "sceau_s3", [("bibliothecaire", 11, 4, "bas", "sb_bibliothecaire")])
c.l("panneau 10 4 sb_livre_ammare", "panneau 3 5 sb_livre_sablier", "panneau 13 9 sb_livre_ecole")
coffre(c, "biblio1", 20, 11, "Plume de vent")

# =============================================================================
# 16. Le Canal sec (Noam apaise les ombres figées)
# =============================================================================
c = canal
c.rect(1, 8, 28, 11, "~")
c.rect(13, 8, 16, 11, ",")
c[6, 5] = ","; c[22, 14] = ","
c.l("ombre canal1 6 5 sb_ombre_canal", "ombre canal2 22 14 sb_ombre_canal")
c.voir(6, 5, "ombre"); c.voir(22, 14, "ombre")
rideaux(c, "canal_rideau", [(14, 1), (15, 1), (14, 2), (15, 2)])
ev("""== sb_ombre_canal
dialogue sb_ombre_un
arreter_si_moins ombre_canal 2
arreter_si canal_rideau
drapeau canal_rideau
tuile 14 1 ,
tuile 15 1 ,
tuile 14 2 ,
tuile 15 2 ,
dialogue sb_canal_rideau""")
coffre(c, "canal1", 28, 18, "Champignon doré")
c.l("rencontre 7 15 scarabees", "rencontre 22 4 heures")
arrivee(c, "sb_canal_ev", "vu_canal", "sb_canal_arrivee", "sb_histoire_noam")

# =============================================================================
# 17. La Place des Cadrans (leviers ; vers le Palais)
# =============================================================================
c = cadrans
c.rect(13, 1, 16, 24, ","); c.rect(1, 11, 28, 14, ",")
for (x, y) in ((6, 5), (23, 5), (6, 19), (23, 19)):
    c[x, y] = "R"
c.l("panneau 6 5 sb_cadran_n", "panneau 23 5 sb_cadran_e", "panneau 6 19 sb_cadran_o", "panneau 23 19 sb_cadran_s")
figes(c, "ancre_8", [("astronome", 10, 12, "droite", "sb_astronome"), ("crieur", 19, 13, "gauche", "sb_crieur")])
c.rect(13, 1, 16, 2, "'")
for x in range(13, 17):
    for y in (1, 2):
        c.l("si sabliers_trois tuile %d %d ," % (x, y))
        c.ouvrir.append((x, y, ","))
c.l("si_pas sabliers_trois panneau 14 3 sb_rideau_palais")
c.debut.append("au_chargement sb_cadrans_ev")
ev("""== sb_cadrans_ev
arreter_si sabliers_trois
arreter_si_moins sceau_s 3
dialogue sb_trois_sabliers
tuile 13 1 ,
tuile 14 1 ,
tuile 15 1 ,
tuile 16 1 ,
tuile 13 2 ,
tuile 14 2 ,
tuile 15 2 ,
tuile 16 2 ,
flash
drapeau sabliers_trois""")
coffre(c, "cadrans1", 28, 24, "Datte dorée")
c[1, 1] = "S"; c.voir(1, 1, "cristal")
c.l("rencontre 7 22 heures", "rencontre 22 8 ruines")
c.l("panneau 14 12 sb_cadrans_arrivee")
c[14, 12] = "R"

# =============================================================================
# 18-19. Le Quartier du Nord, la maison du cadran
# =============================================================================
c = nord
c.rect(1, 9, 26, 12, ","); c.rect(12, 1, 15, 20, ",")
maison(c, 3, 2, 6, porte=6); relier_porte(c, 6, 4, maison_c)
maison(c, 18, 2, 6, porte=21); c[21, 4] = "Z"
maison(c, 3, 15, 6, porte=6); c[6, 17] = "Z"
figes(c, "ancre_8", [("veilleur", 14, 6, "bas", "sb_veilleur"), ("vieille_n", 20, 11, "gauche", "sb_vieille_nord")])
coffre(c, "nord1", 26, 20, "Champignon doré")
c.l("rencontre 7 10 ruines", "rencontre 20 16 faucons")
arrivee(c, "sb_nord_ev", "vu_quartier_nord", "sb_nord_arrivee")

c = maison_c
c[2, 3] = "L"; c[2, 4] = "l"; c[10, 3] = "h"; c[11, 6] = "T"
figes(c, "ancre_8", [("famille", 7, 5, "bas", "sb_famille")])
c.l("panneau 10 3 sb_cadran_maison")
coffre(c, "maison_c1", 12, 7, "Datte dorée")

# =============================================================================
# 20-21. La Cour des Échos ; la Salle du Jugement (l'histoire de Seth)
# =============================================================================
c = echos
for (x, y) in ((5, 5), (22, 5), (5, 16), (22, 16)):
    c[x, y] = ";"
c.rect(1, 1, 26, 1, "#")
c.porte(8, 1, tribunal.nom, "dehors", "tribunal", "bas")
tribunal.gr[tribunal.w // 2, tribunal.h - 1] = "O"
tribunal.taillages.append(("case", tribunal.w // 2, tribunal.h - 1, "O"))
tribunal.entree("dehors", tribunal.w // 2, tribunal.h - 2, "haut")
tribunal.l("sortie %d %d %s tribunal" % (tribunal.w // 2, tribunal.h - 1, echos.nom))
c.l("examiner 14 10 sb_echo_ev")
c[14, 10] = "R"
coffre(c, "echos1", 26, 20, "Datte dorée")
c.l("rencontre 8 12 ruines", "rencontre 19 7 heures")
arrivee(c, "sb_echos_arr", "vu_cour_echos", "sb_echos_arrivee")
ev("== sb_echo_ev\ndialogue sb_echo")

c = tribunal
c.rect(5, 3, 16, 3, "d")
for x in (3, 7, 14, 18):
    c[x, 6] = "s"
for x in range(4, 18, 3):
    c[x, 9] = "g"
c.l("panneau 3 6 sb_statue_juge")
c.debut.append("au_chargement sb_tribunal_ev")
ev("""== sb_tribunal_ev
si souvenir_ecole
si_pas souvenir_renvoi
attendre 20
dialogue sb_tribunal_arrivee
cinematique flash_exclusion
dialogue sb_souvenir_renvoi
fin_cinematique
dialogue sb_souvenir_renvoi_fin
drapeau souvenir_renvoi""")
coffre(c, "tribunal1", 20, 12, "Champignon doré")
c[1, 12] = "S"; c.voir(1, 12, "cristal")

# =============================================================================
# 22. Les Arènes (Seth provoque le Champion figé)
# =============================================================================
c = arenes
c.rect(4, 3, 23, 18, ",")
for x in range(4, 24):
    for y in (3, 18):
        c[x, y] = "#"
for y in range(3, 19):
    c[4, y] = "#"; c[23, y] = "#"
c.rect(4, 9, 4, 11, ",")
c.rect(12, 4, 14, 7, "#"); c[13, 6] = ","; c[13, 7] = ","     # la loge du champion
coffre(c, "arenes1", 13, 5, "Plume de vent")
c[13, 8] = "|"
c.l("provoc champion 13 8 sb_provoc_champion", "si provoc_champion tuile 13 8 ,")
c.voir(13, 9, "champion")
c.ouvrir += [(13, 8, ",")]
ev("""== sb_provoc_champion
tuile 13 8 ,
dialogue sb_champion_parti""")
coffre(c, "arenes2", 26, 20, "Datte dorée")
c.l("rencontre 9 14 heures", "rencontre 18 14 ruines")
arrivee(c, "sb_arenes_ev", "vu_arenes", "sb_arenes_arrivee")

# =============================================================================
# 23-25. Le Puits des Heures et les galeries (la Clé de l'horloger)
# =============================================================================
c = puits
c.rect(8, 6, 13, 10, "~"); c.rect(9, 7, 12, 9, "~")
relier_escalier(c, 10, 12, galeries, 3, 17)
c[3, 3] = ";"; c[18, 3] = ";"
coffre(c, "puits1", 20, 16, "Datte dorée")
c.l("rencontre 15 13 scarabees")
c.l("panneau 3 3 sb_puits_inscription")
arrivee(c, "sb_puits_ev", "vu_puits_heures", "sb_puits_arrivee")

c = galeries
c.rect(1, 2, 26, 3, "#")
c.rect(6, 4, 7, 14, "#"); c.rect(13, 7, 14, 17, "#"); c.rect(20, 4, 21, 14, "#")
c.rect(8, 9, 12, 9, "'")
coffre(c, "gal1", 10, 5, "Champignon doré")
c.l("rencontre 17 10 scarabees", "rencontre 10 14 tourbillons")
arrivee(c, "sb_galeries_ev", "vu_galeries", "sb_galeries_arrivee")

c = galeries2
c.rect(1, 2, 26, 3, "#")
c.rect(1, 9, 17, 10, "~"); c.rect(8, 4, 8, 8, "#")
c[3, 5] = "0"; c[3, 7] = "9"
c.l("plaques galeries sb_plaque_galeries", "sol_rocher ,")
c[21, 9] = "D"; c[21, 10] = "D"
c.rect(21, 4, 21, 8, "#"); c.rect(21, 11, 21, 17, "#")
c.ouvrir += [(21, 9, "O"), (21, 10, "O")]
c.l("si plaques_galeries tuile 21 9 O", "si plaques_galeries tuile 21 10 O")
ev("== sb_plaque_galeries\ntuile 21 9 O\ntuile 21 10 O\ndialogue sb_galeries_porte")
coffre(c, "cle_horloger", 25, 9, "Clé de l'horloger", "sb_coffre_cle_horloger")
coffre(c, "gal2", 25, 17, "Datte dorée")
c.l("rencontre 15 14 heures")

# =============================================================================
# 26. Le Parvis du Palais (le grand sceau)
# =============================================================================
c = pporte
c.rect(1, 1, 26, 6, "#")
c[13, 6] = '"'; c[14, 6] = '"'
c.rect(13, 1, 14, 5, ",")
c.ouvrir += [(13, 6, ","), (14, 6, ",")]
c.l("sceau palais 13 6 sb_sceau_palais", "si sceau_palais tuile 13 6 ,", "si sceau_palais tuile 14 6 ,")
c.voir(13, 7, "grand sceau")
ev("""== sb_sceau_palais
tuile 13 6 ,
tuile 14 6 ,
flash
secousse 10
dialogue sb_palais_ouvert""")
for x in (9, 18):
    for y in (10, 14, 18):
        c[x, y] = "p"
c[3, 19] = "S"; c.voir(3, 19, "cristal")
coffre(c, "pporte1", 26, 20, "Datte dorée")
c.l("rencontre 6 13 heures", "rencontre 21 13 ruines")
arrivee(c, "sb_pporte_ev", "vu_parvis_palais", "sb_pporte_arrivee")
c.porte(13, 0, vestibule.nom, "parvis", "vestibule", "bas", tuile="O")
c.l("sortie 14 0 %s parvis" % vestibule.nom)
c[14, 0] = "O"
c.taillages.append(("case", 14, 0, "O"))
vestibule.gr[12, vestibule.h - 1] = "O"
vestibule.taillages.append(("case", 12, vestibule.h - 1, "O"))
vestibule.entree("parvis", 12, vestibule.h - 2, "haut")
vestibule.l("sortie 12 %d %s vestibule" % (vestibule.h - 1, pporte.nom))

# =============================================================================
# 27-32. Le Palais du Sablier
# =============================================================================
c = vestibule
for (x, y) in ((4, 4), (19, 4), (4, 12), (19, 12)):
    c[x, y] = "p"
c[7, 8] = "|"; c[16, 8] = "|"
c.l("panneau 7 8 sb_garde_fige", "panneau 16 8 sb_garde_fige")
coffre(c, "vest1", 1, 15, "Datte dorée")
c.l("rencontre 12 10 heures")
arrivee(c, "sb_vestibule_ev", "vu_vestibule", "sb_vestibule_arrivee")
relier_escalier(c, 12, 2, sable, 13, 17)

c = sable
c.rect(1, 2, 24, 6, "#"); c.rect(12, 2, 13, 6, ",")
c[12, 6] = "D"; c[13, 6] = "D"
c.ouvrir += [(12, 6, "O"), (13, 6, "O")]
c.l("plaques sable sb_plaques_sable", "sol_rocher ,", "si plaques_sable tuile 12 6 O", "si plaques_sable tuile 13 6 O")
c[5, 12] = "0"; c[5, 9] = "9"; c[20, 13] = "0"; c[20, 9] = "9"
c.rect(9, 10, 16, 14, "~")
ev("== sb_plaques_sable\ntuile 12 6 O\ntuile 13 6 O\nflash\ndialogue sb_sable_ouvert")
coffre(c, "sable1", 24, 17, "Champignon doré")
c.l("rencontre 4 16 tourbillons")
arrivee(c, "sb_sable_ev", "vu_salle_sable", "sb_sable_arrivee")
relier_escalier(c, 12, 3, galerie, 12, 17)

c = galerie
c.rect(1, 2, 24, 8, "#"); c.rect(12, 2, 12, 8, ",")
c.l("si_pas colosse_heures_vaincu rencontre 12 8 colosse_heures sb_colosse_vaincu")
c.voir(12, 9, "Colosse des Heures")
ev("""== sb_colosse_vaincu
dialogue sb_colosse_battu
objet Clé du Sablier
drapeau colosse_heures_vaincu""")
for x in (3, 7, 17, 21):
    c[x, 12] = "|"
c.l("panneau 3 12 sb_garde_fige")
c[23, 17] = "S"; c.voir(23, 17, "cristal")
coffre(c, "galerie1", 1, 17, "Datte dorée")
arrivee(c, "sb_galerie_ev", "vu_galerie_heures", "sb_galerie_arrivee")
relier_escalier(c, 12, 3, meca, 12, 17)

c = meca
c.rect(1, 2, 24, 6, "#"); c.rect(12, 2, 12, 6, ",")
c[12, 5] = "D"
c.ouvrir += [(12, 5, "O")]
c.l("si enigme_sablier_pal_mecanisme tuile 12 5 O")
for i, x in enumerate((4, 9, 16, 21)):
    c[x, 10] = str(i + 1)
c.l("enigme 2413 porte 12 5 ok sb_leviers_ok erreur sb_leviers_erreur",
    "panneau 12 9 sb_plaque_mecanisme")
c[12, 9] = "s"
c[4, 14] = "<"; c[21, 14] = "<"
c.l("brasero meca1 4 14 sb_feu_meca", "brasero meca2 21 14 sb_feu_meca",
    "si brasero_meca1 tuile 4 14 >", "si brasero_meca2 tuile 21 14 >")
ev("== sb_feu_meca\nattendre 10\nflash\ndialogue sb_feu_meca")
coffre(c, "meca1", 24, 17, "Plume de vent")
c.l("rencontre 8 15 heures")
arrivee(c, "sb_meca_ev", "vu_mecanisme", "sb_meca_arrivee", "sb_histoire_leo")
relier_escalier(c, 12, 3, antich, 11, 13)

c = antich
c.rect(1, 2, 20, 5, "#")
c[11, 5] = "D"
c.ouvrir += [(11, 5, "O")]
c.l("examiner 11 5 sb_porte_coeur_ev", "si sb_porte_coeur tuile 11 5 O")
ev("""== sb_porte_coeur_ev
arreter_si sb_porte_coeur
dialogue sb_porte_coeur
arreter_si_pas_objet Clé du Sablier
retirer_objet Clé du Sablier
tuile 11 5 O
drapeau sb_porte_coeur
dialogue sb_porte_coeur_ouverte""")
for x in (4, 7, 14, 17):
    c[x, 9] = "g"
c[2, 7] = "S"; c.voir(2, 7, "cristal")
c.debut.append("au_chargement sb_antich_ev")
ev("""== sb_antich_ev
si_pas souvenir_prison
attendre 20
dialogue sb_aveu_angel
cinematique flash_nox_enferme
dialogue sb_souvenir_nox
fin_cinematique
dialogue sb_aveu_angel_2
cinematique flash_seth_enferme
dialogue sb_souvenir_seth
fin_cinematique
dialogue sb_aveu_angel_fin
drapeau souvenir_prison""")
relier_escalier(c, 11, 3, coeur, 11, 15)
c[11, 4] = ","

c = coeur
c[11, 3] = "^"
c.rect(1, 2, 3, 16, "~"); c.rect(20, 2, 22, 16, "~")
c[6, 5] = "["; c[16, 5] = "["
c.l("si_pas ancre_8 rencontre 11 6 horloge_noire sb_horloge_vaincue", "si ancre_8 tuile 11 3 -",
    "si ancre_8 tuile 6 5 ?", "si ancre_8 tuile 16 5 ?", "panneau 11 3 sb_ancre")
c.voir(11, 4, "ancre")
c[18, 14] = "S"; c.voir(18, 14, "cristal")
arrivee(c, "sb_coeur_ev", "vu_coeur_sablier", "sb_coeur_arrivee")
ev("""== sb_horloge_vaincue
dialogue sb_horloge_battue
secousse 20
flash
tuile 11 3 -
tuile 6 5 ?
tuile 16 5 ?
drapeau ancre_8
cinematique sablier_temps
dialogue sb_temps_repart
fin_cinematique
dialogue sb_ancre_detruite
cinematique sablier_barriere
dialogue sb_barriere_tombe
fin_cinematique
flash
aller sablier_avenue cadrans""")

# --- la fin : la ville se réveille ---------------------------------------------
avenue.l("si ancre_8 pnj zahra_v P_HABITANT 14 12 bas evenement sb_fete_ev")
ev("""== sb_fete_ev
dialogue_selon sablier_fete_vue sb_fete_apres sb_fete
arreter_si sablier_fete_vue
drapeau sablier_fete_vue
objet Sablier de poche
dialogue sb_fin_partie""")

# --- arrivée du monde ---------------------------------------------------------
ev("""== sb_arrivee
si_pas vu_sablier
attendre 20
cinematique sablier_ruines
dialogue sb_arrivee_cine
fin_cinematique
dialogue sb_arrivee
drapeau vu_sablier""")
devinette("sb_bibliothecaire_ev", "sb_bibliothecaire", "m2", 1, "Un livre|Une ombre|Un écho|Un miroir")
devinette("sb_ozias_ev", "sb_ozias", "m3", 3, "Le soleil|La lune|Une horloge|Une bougie")
ev("""== sb_selim_cadeau_ev
dialogue sb_petit_sablier
arreter_si cadeau_selim
arreter_si_moins choix_m 3
dialogue sb_selim_cadeau
objet Grain d'éternité
drapeau cadeau_selim""")

# devinettes 2 et 3 : une fois les habitants réveillés
biblio.L = [l.replace("parler sb_bibliothecaire", "evenement sb_bibliothecaire_ev") for l in biblio.L]
horloger.L = [l.replace("parler sb_ozias", "evenement sb_ozias_ev") for l in horloger.L]

# --- décor semé (v0.24 : jarres « o », obélisques « } », auvents « ) », colonnes « ; »...) ------
for (carte, cars, n) in ((cercle, "A;}", 10), (dunes, "A;", 16), (oasis, "oX)A", 14), (porte, "A;}", 10),
                         (avenue, ";o})", 22), (marche, "o)X", 16), (artisans, "oX;)", 18), (jardins, "fA", 18),
                         (canal, ";}", 10), (cadrans, ";o}", 18), (nord, ";o)", 14), (echos, ";}", 12),
                         (arenes, "A", 8), (puits, ";o", 8), (galeries, ";", 8), (galeries2, ";", 6),
                         (pporte, ";}", 10), (vestibule, "po", 4), (sable, "o", 4), (galerie, "o", 3), (meca, "o", 3),
                         (coeur, "p", 2), (potier, "o", 3), (bains, "p", 2), (horloger, "o", 2), (biblio, "e", 3),
                         (observ, "o", 2), (maison_c, "o", 2), (tribunal, "g", 2), (tente, "o", 3), (ermitage, "o", 2)):
    carte.garnir(cars, n)

if __name__ == "__main__":
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(8, "Ruines du Sablier", M["outil"])
    print("monde 8 :", n, "cartes,", len([e for e in EVENEMENTS if e.strip()]), "événements")
