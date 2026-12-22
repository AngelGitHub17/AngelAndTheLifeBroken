#!/usr/bin/env python3
"""Construit le MONDE 7 : le Bastion des Remparts (cartes/remparts_*.txt), 32 cartes.

Le monde d'Elior. Demande de DidiKaria du 14/12/2026 : mondes 7 et 8, 30 à 35 cartes
chacun, qui racontent aussi l'histoire des personnages. Éléments des fiches que
DidiKaria a autorisés pour ce monde : la rencontre d'Angel et d'Elior dans un bar
(le défi de boisson seulement) et la mère d'Elior (paralysée, hospitalisée).
Rien d'autre du passé d'Elior n'est montré (ni le démon supérieur, ni le mot
« mari ») ; aucun secret d'Angel n'est dévoilé.

Plan, noms, personnages, quêtes et textes : PROPOSITION.

L'histoire (PROPOSITION) : Haute-Garde, une ville fortifiée protégée depuis des
siècles par la Grande Égide, un dôme tissé dans ses remparts par les Gardiens de
l'Égide. Depuis que l'ancre est plantée au sommet de la Citadelle, l'égide
s'effiloche et une armée d'ombres assiège la ville. Elior, « le Démon
Protecteur », relève une à une les bornes d'égide. La capitaine Ysolde se méfie
des démons ; Elior, lui aussi, a du mal à faire confiance.

Caractères propres au thème « remparts » :
  ~ douves   " borne d'égide éteinte   ? borne allumée   [ herse   ; éboulis de brèche
  ' étendard   ) tente de réfugiés   L l lit de l'hospice   0 9 ! rochers et plaques
Mot-clé : « egide ID X Y EVENEMENT » (Elior, mini-jeu « Bouclier »).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monde import Carte, relier, relier_porte, relier_escalier, maison, ev, ecrire_evenements, tout_ecrire, EVENEMENTS  # noqa: E402

M = {"prefixe": "remparts_", "titre": "Monde 7 — Bastion des Remparts", "lieu": "Remparts",
     "outil": "construire_remparts.py", "ambiance": "poussiere"}
T = "remparts"


def C(court, num, titre, lieu, w, h, **k):
    return Carte(M, court, num, titre, lieu, w, h, T, **k)


def borne(c, id_, x, y, apres=""):
    """Une borne d'égide : Elior la relève (mini-jeu), elle reste allumée."""
    c[x, y] = '"'
    c.l("egide %s %d %d vr_borne_%s" % (id_, x, y, id_), "si egide_%s tuile %d %d ?" % (id_, x, y))
    ev("""== vr_borne_%s
tuile %d %d ?
flash
dialogue vr_borne_relevee
%s""" % (id_, x, y, apres))
    c.voir(x, y, "borne " + id_)


def coffre(c, id_, x, y, objet, texte=None):
    c[x, y] = "c"
    t = texte or {"Ration du rempart": "vr_coffre_ration", "Champignon doré": "vr_coffre_champignon",
                  "Plume de vent": "vr_coffre_plume", "Bouillon de pluie": "vr_coffre_bouillon",
                  "Pain de forgeron": "vr_coffre_pain"}[objet]
    c.l("coffre %s %d %d %s %s" % (id_, x, y, t, objet))
    c.voir(x, y, "coffre " + id_)


def arrivee(c, ev_nom, drapeau, scene, apres=None):
    """Première arrivée dans un lieu : une scène, une seule fois."""
    ev("== %s\nsi_pas %s\ndialogue %s\n%sdrapeau %s" % (ev_nom, drapeau, scene,
                                                     ("dialogue %s\n" % apres) if apres else "", drapeau))
    c.debut.append("au_chargement %s" % ev_nom)


def devinette(evn, salut, e, bonne, reps):
    ev("""== %s
dialogue %s
arreter_si choix_%s
dialogue vr_%s_question
choix %s %d %s
dialogue_selon choix_%s vr_%s_bravo bv_enigme_rate""" % (evn, salut, e, e, e, bonne, reps, e, e))


# =============================================================================
# Les cartes (dimensions et contenu)
# =============================================================================
cercle = C("cercle", 1, "Le Cercle de la Lande (arrivée)", "Cercle de la Lande", 24, 18, fond=".", bord="A")
camp = C("camp", 2, "Le Camp des Ombres", "Camp des Ombres", 30, 22, fond=".", bord="A")
porte_o = C("porte_ouest", 3, "La Porte de l'Ouest", "Porte de l'Ouest", 26, 20, fond=".", bord="A")
faubourg = C("faubourg", 4, "Le Faubourg", "Faubourg", 32, 26)
lices = C("lices", 5, "Les Lices", "Lices", 26, 20)
marche = C("marche", 6, "Le Marché des Réfugiés", "Marché des Réfugiés", 28, 22)
breche = C("breche_nord", 7, "La Brèche du Nord", "Brèche du Nord", 26, 20)
ronde_o = C("ronde_ouest", 8, "Le Chemin de ronde ouest", "Chemin de ronde ouest", 30, 14)
ronde_e = C("ronde_est", 9, "Le Chemin de ronde est", "Chemin de ronde est", 30, 14)
tour = C("tour_guet", 10, "Intérieur — la Tour de guet", "Tour de guet", 14, 12, interieur=True, fond="m")
porte_m = C("porte_milieu", 11, "La Porte du Milieu", "Porte du Milieu", 24, 18)
ville = C("ville_haute", 12, "La Ville Haute", "Ville Haute", 32, 30)
hospice = C("hospice", 13, "Intérieur — la Maison des Soins", "Maison des Soins", 20, 13, interieur=True, fond="m")
taverne = C("taverne", 14, "Intérieur — la taverne « La Chope du Guet »", "La Chope du Guet", 18, 12, interieur=True, fond="m")
caserne = C("caserne", 15, "Intérieur — la caserne", "Caserne", 20, 12, interieur=True, fond="m")
atelier = C("atelier", 16, "Intérieur — l'atelier de Mabel", "Atelier de Mabel", 16, 11, interieur=True, fond="m")
forge = C("armurerie_ville", 17, "Intérieur — l'armurerie de la ville", "Armurerie", 16, 11, interieur=True, fond="m")
maisons = C("ruelles", 18, "Les Ruelles", "Ruelles", 28, 22)
maison_lise = C("maison_lise", 19, "Intérieur — la maison de Lise", "Maison de Lise", 14, 10, interieur=True, fond="m")
jardin = C("jardin", 20, "Le Jardin des Remparts", "Jardin des Remparts", 28, 22, fond=".")
douves = C("douves", 21, "Les Douves", "Douves", 30, 22)
aqueduc = C("aqueduc", 22, "L'Aqueduc", "Aqueduc", 28, 18, interieur=True, fond=",", exterieur=False)
archives = C("archives", 23, "Intérieur — les Archives de l'Égide", "Archives de l'Égide", 20, 14, interieur=True, fond="M")
rempart_s = C("rempart_sud", 24, "Le Rempart du Sud", "Rempart du Sud", 30, 16)
pont = C("pont_levis", 25, "Le Pont-levis de la Citadelle", "Pont-levis", 24, 22)
cour = C("cour", 26, "La Cour de la Citadelle", "Cour de la Citadelle", 28, 22)
hall = C("cit_hall", 27, "Donjon 1 — Le Hall des Boucliers", "Citadelle — Hall des Boucliers", 26, 20, interieur=True)
herses = C("cit_herses", 28, "Donjon 2 — La Salle des Herses", "Citadelle — Salle des Herses", 26, 20, interieur=True)
armu = C("cit_armurerie", 29, "Donjon 3 — L'Armurerie noire", "Citadelle — Armurerie noire", 26, 20, interieur=True)
escalier = C("cit_escalier", 30, "Donjon 4 — L'Escalier des Guetteurs", "Citadelle — Escalier des Guetteurs", 24, 22, interieur=True)
chapelle = C("cit_chapelle", 31, "Donjon 5 — La Chapelle de l'Égide", "Citadelle — Chapelle de l'Égide", 22, 16, interieur=True, fond="M")
sommet = C("cit_sommet", 32, "Donjon 6 — Le Sommet du Donjon (fin)", "Citadelle — le Sommet", 24, 18, interieur=True)

# =============================================================================
# Passages (le plan du monde)
# =============================================================================
relier(cercle, "N", 11, camp, "S", 14)
relier(camp, "N", 14, porte_o, "S", 12)
relier(porte_o, "N", 12, faubourg, "S", 15)
relier(faubourg, "O", 12, lices, "E", 9)
relier(faubourg, "E", 12, marche, "O", 10)
relier(faubourg, "N", 15, porte_m, "S", 11)
relier(marche, "N", 13, breche, "S", 12)
relier(marche, "E", 10, ronde_e, "O", 6)
relier(lices, "N", 12, ronde_o, "S", 14)
relier(porte_m, "N", 11, ville, "S", 15)
relier(ville, "O", 14, maisons, "E", 10)
relier(ville, "E", 14, jardin, "O", 10)
relier(ville, "N", 15, pont, "S", 11)
relier(jardin, "S", 13, douves, "N", 14)
relier(maisons, "O", 10, rempart_s, "E", 7)
relier(pont, "N", 11, cour, "S", 13)

# =============================================================================
# 1. Le Cercle de la Lande
# =============================================================================
c = cercle
c.rect(1, 1, 22, 16, ".")
for (x, y) in ((11, 9), (12, 9), (11, 10), (12, 10)):
    c[x, y] = "R"
c.entree("arrivee", 12, 12, "haut")
for (x, y) in ((11, 9), (12, 9), (11, 10), (12, 10)):
    c.l("si_pas ancre_7 sortie %d %d orages_cercle arrivee" % (x, y),
        "si ancre_7 sortie %d %d sablier_cercle arrivee" % (x, y))
c[4, 4] = "s"; c[19, 5] = "s"
c.rect(2, 13, 6, 15, "b"); c.rect(17, 12, 21, 15, "b")
coffre(c, "rp_cercle", 20, 2, "Ration du rempart")
c[7, 10] = ","; c.l("panneau 7 10 vr_borne_lande")
c.debut.append("au_chargement vr_arrivee")
c.rect(8, 6, 15, 6, ","); c.rect(11, 2, 12, 8, ",")
c.l("rencontre 6 7 corbeaux_guet")

# =============================================================================
# 2. Le Camp des Ombres (1re borne)
# =============================================================================
c = camp
c.rect(13, 1, 16, 20, ",")
for (x0, y0) in ((3, 4), (6, 9), (3, 15), (22, 4), (25, 10), (21, 15)):
    c.rect(x0, y0, x0 + 2, y0 + 1, ";")                            # carcasses de machines d'ombre
c[9, 6] = "'"; c[20, 7] = "'"; c[9, 16] = "'"; c[20, 17] = "'"   # étendards d'ombre (déchirés)
borne(c, "b1", 15, 11, "drapeau premiere_borne\ndialogue vr_borne_premiere")
c.rect(12, 10, 12, 12, "#"); c.rect(18, 10, 18, 12, "#")
coffre(c, "camp1", 2, 2, "Ration du rempart")
coffre(c, "camp2", 27, 19, "Champignon doré")
c.l("rencontre 6 12 soldats", "rencontre 23 12 siege", "rencontre 14 5 rodeurs")
arrivee(c, "vr_camp_ev", "vu_camp_ombres", "vr_camp_arrivee")

# =============================================================================
# 3. La Porte de l'Ouest (Seth provoque les soldats d'ombre devant la herse)
# =============================================================================
c = porte_o
c.rect(1, 1, 24, 6, "#")                                          # le rempart extérieur
c.rect(1, 7, 24, 7, "~")                                          # les douves
c.rect(11, 7, 14, 7, "=")                                         # le pont
c.rect(12, 1, 13, 6, ",")
c[12, 3] = "["; c[13, 3] = "["                                   # la herse de la porte
c.ouvrir += [(12, 3, ","), (13, 3, ",")]
c.l("si porte_ouest_ouverte tuile 12 3 ,", "si porte_ouest_ouverte tuile 13 3 ,",
    "si_pas porte_ouest_ouverte panneau 12 3 vr_herse_ouest")
c[2, 2] = "'"; c[23, 2] = "'"
c[12, 10] = "|"                                                  # un soldat d'ombre garde le pont
c.l("provoc ouest 12 10 vr_provoc_ouest", "si provoc_ouest tuile 12 10 ,")
c.voir(12, 10, "soldat d'ombre")
ev("""== vr_provoc_ouest
dialogue vr_provoc_ouest
attendre 20
dialogue vr_herse_ouest_ouvre
tuile 12 3 ,
tuile 13 3 ,
drapeau porte_ouest_ouverte""")
coffre(c, "porte1", 2, 17, "Ration du rempart")
c.l("rencontre 5 12 soldats", "rencontre 20 13 rodeurs")
arrivee(c, "vr_porte_ouest_ev", "vu_porte_ouest", "vr_porte_ouest_arrivee")

# =============================================================================
# 4. Le Faubourg (réfugiés)
# =============================================================================
c = faubourg
for x0 in (3, 9, 20, 26):
    for y0 in (3, 18):
        c[x0, y0] = ")"; c[x0 + 1, y0] = ")"
c.rect(13, 1, 18, 24, ",")
c.rect(1, 11, 30, 13, ",")
p = maison(c, 3, 6, 6); p2 = maison(c, 22, 6, 6)
c[p, 8] = "Z"; c[p2, 8] = "Z"                                     # maisons fermées (réfugiés dedans)
c[6, 15] = "*"                                                    # puits
c[25, 15] = "$"
c[16, 7] = "s"
c.l("pnj refugie_a P_HABITANT 11 12 droite parler vr_refugie_a",
    "pnj refugie_b P_HABITANT 20 15 gauche parler vr_refugie_b",
    "pnj garde_f P_HABITANT 17 3 bas parler vr_garde_faubourg",
    "pnj enfant_f P_HABITANT 8 20 haut parler vr_enfant_faubourg",
    "panneau 16 7 vr_statue_gardien", "panneau 6 15 vr_puits_faubourg")
coffre(c, "faub1", 30, 2, "Bouillon de pluie")
coffre(c, "faub2", 1, 23, "Ration du rempart")
c[28, 22] = "S"; c.voir(28, 22, "cristal")
arrivee(c, "vr_faubourg_ev", "vu_faubourg", "vr_faubourg_arrivee")

# =============================================================================
# 5. Les Lices
# =============================================================================
c = lices
c.rect(4, 4, 21, 15, ".")
c.rect(4, 4, 21, 4, "B"); c.rect(4, 15, 21, 15, "B"); c.rect(4, 4, 4, 15, "B"); c.rect(21, 4, 21, 15, "B")
c.rect(4, 9, 4, 10, ","); c.rect(21, 9, 21, 10, ","); c.rect(12, 4, 13, 4, ","); c.rect(12, 15, 13, 15, ",")
c.rect(12, 1, 13, 3, ","); c.rect(22, 9, 24, 10, ",")
for (x, y) in ((8, 7), (17, 7), (8, 12), (17, 12)):
    c[x, y] = "X"                                                 # mannequins d'entraînement
c.l("pnj instructeur P_HABITANT 12 9 bas parler vr_instructeur",
    "panneau 8 7 vr_mannequin")
coffre(c, "lices1", 2, 17, "Pain de forgeron")
c.l("rencontre 15 11 soldats")
arrivee(c, "vr_lices_ev", "vu_lices", "vr_lices_arrivee", "vr_histoire_soren")

# =============================================================================
# 6. Le Marché des Réfugiés
# =============================================================================
c = marche
c.rect(1, 9, 26, 12, ",")
for (x, y) in ((4, 4), (9, 4), (17, 4), (22, 4), (4, 16), (9, 16), (17, 16), (22, 16)):
    c.rect(x, y, x + 2, y, "$")
c[13, 15] = "F"; c[14, 15] = "F"; c[13, 16] = "F"; c[14, 16] = "F"
c.l("pnj marchande P_HABITANT 6 7 bas evenement vr_marchande_ev",
    "pnj vieil_homme P_HABITANT 19 13 haut parler vr_vieil_homme",
    "pnj garcon P_HABITANT 11 19 droite parler vr_garcon_marche")
coffre(c, "marche1", 26, 2, "Champignon doré")
c.l("rencontre 21 10 rodeurs")
arrivee(c, "vr_marche_ev", "vu_marche", "vr_marche_arrivee")
ev("""== vr_marchande_ev
dialogue_selon drap_rouge_recu vr_marchande_merci vr_marchande
arreter_si drap_rouge_recu
arreter_si_pas atelier_vu
dialogue vr_marchande_drap
objet Drap rouge
drapeau drap_rouge_recu""")

# =============================================================================
# 7. La Brèche du Nord (Soren dégage l'éboulis, 2e borne)
# =============================================================================
c = breche
c.rect(1, 1, 24, 7, "#")
c.rect(9, 3, 16, 7, ";")                                          # la brèche, pleine d'éboulis
c[12, 8] = ";"; c[13, 8] = ";"
c.l("roc breche 12 8 vr_roc_breche", "si roc_breche tuile 12 8 ,", "si roc_breche tuile 13 8 ,")
c.ouvrir += [(12, 8, ","), (13, 8, ",")]
ev("""== vr_roc_breche
tuile 12 8 ,
tuile 13 8 ,
secousse 10
dialogue vr_breche_degagee""")
c.rect(4, 12, 8, 14, "X"); c.rect(17, 11, 21, 14, ";")
borne(c, "b2", 12, 11)
c.voir(12, 11, "borne b2")
c[3, 9] = "'"; c[22, 9] = "'"
c.l("pnj macon P_HABITANT 6 9 droite parler vr_macon")
coffre(c, "breche1", 13, 9, "Ration du rempart")      # derrière l'éboulis
c.cibles[-1] = (13, 9, "coffre breche1")
coffre(c, "breche2", 23, 17, "Plume de vent")
c.l("rencontre 18 16 breche", "rencontre 6 16 rodeurs")
arrivee(c, "vr_breche_ev", "vu_breche", "vr_breche_arrivee")

# =============================================================================
# 8-9. Les chemins de ronde
# =============================================================================
c = ronde_o
c.rect(1, 1, 28, 3, "#")
c.rect(1, 4, 28, 4, "#")
for x in range(2, 28, 3):
    c[x, 4] = "w" if x == 99 else "#"
c.rect(1, 5, 28, 12, ",")
c.rect(1, 9, 9, 12, "~")                                          # en contrebas : les douves
relier_porte(c, 22, 4, tour)
c[23, 4] = "#"; c[21, 4] = "#"
c.rect(5, 5, 5, 5, "<")
c.l("brasero guet1 5 5 vr_feu_guet", "si brasero_guet1 tuile 5 5 >")
c.voir(5, 5, "feu de guet")
c[16, 6] = "'"; c[27, 6] = "'"
c.l("pnj guetteur_o P_HABITANT 12 6 bas parler vr_guetteur_ouest")
coffre(c, "ronde1", 27, 11, "Bouillon de pluie")
c.l("rencontre 18 9 corbeaux_guet")
arrivee(c, "vr_ronde_o_ev", "vu_ronde_ouest", "vr_ronde_arrivee")

c = ronde_e
c.rect(1, 1, 28, 4, "#")
c.rect(1, 5, 28, 12, ",")
c.rect(20, 9, 28, 12, "~")
borne(c, "b3", 24, 6)
c[10, 5] = "'"; c[17, 5] = "'"
c.l("pnj guetteuse_e P_HABITANT 14 6 bas parler vr_guetteuse_est")
coffre(c, "ronde2", 2, 11, "Champignon doré")
c.l("rencontre 9 9 corbeaux_guet", "rencontre 18 7 siege")
arrivee(c, "vr_ronde_e_ev", "vu_ronde_est", "vr_ronde_arrivee")

# =============================================================================
# 10. La Tour de guet (intérieur, 2e feu de guet)
# =============================================================================
c = tour
c[6, 4] = "<"
c.l("brasero guet2 6 4 vr_feu_guet", "si brasero_guet2 tuile 6 4 >")
c.voir(6, 4, "feu de guet")
c[2, 2] = "o"; c[11, 2] = "o"; c[2, 8] = "X"
coffre(c, "tour1", 11, 8, "Ration du rempart")
c.l("panneau 2 8 vr_tour_caisses")
ev("""== vr_feu_guet
attendre 10
flash
dialogue_selon brasero_guet2 vr_feu_guet_2 vr_feu_guet_1""")

# =============================================================================
# 11. La Porte du Milieu (s'ouvre avec 3 bornes et les 2 feux de guet)
# =============================================================================
c = porte_m
c.rect(1, 1, 22, 7, "#")
c.rect(10, 1, 13, 7, ",")
c.rect(10, 4, 13, 4, "[")
c.ouvrir += [(x, 4, ",") for x in range(10, 14)]
c.l(*["si milieu_ouverte tuile %d 4 ," % x for x in range(10, 14)])
c.l("si_pas milieu_ouverte panneau 11 4 vr_herse_milieu")
c[8, 6] = "'"; c[15, 6] = "'"
c.l("pnj garde_m P_HABITANT 15 9 gauche parler vr_garde_milieu")
coffre(c, "milieu1", 21, 15, "Bouillon de pluie")
c.debut.append("au_chargement vr_milieu_ev")
ev("""== vr_milieu_ev
arreter_si milieu_ouverte
arreter_si_moins egide_b 3
arreter_si_moins brasero_guet 2
dialogue vr_milieu_ouvre
tuile 10 4 ,
tuile 11 4 ,
tuile 12 4 ,
tuile 13 4 ,
flash
drapeau milieu_ouverte""")

# =============================================================================
# 12. La Ville Haute (place, maisons)
# =============================================================================
c = ville
c.rect(13, 1, 18, 28, ",")
c.rect(1, 13, 30, 16, ",")
for x0, xd, dedans in ((2, 5, hospice), (24, 26, taverne)):
    maison(c, x0, 3, 7, porte=xd)
    relier_porte(c, xd, 5, dedans)
for x0, xd, dedans in ((2, 5, caserne), (24, 26, atelier)):
    maison(c, x0, 20, 7, porte=xd)
    relier_porte(c, xd, 22, dedans)
maison(c, 8, 8, 4, porte=9)
relier_porte(c, 9, 10, forge)
c[15, 10] = "F"; c[16, 10] = "F"; c[15, 11] = "F"; c[16, 11] = "F"
c[20, 10] = "'"                                                   # le grand mât (l'étendard)
c.l("examiner 20 10 vr_mat_ev", "si etendard_hisse tuile 20 10 '")
c[10, 26] = "s"; c[21, 26] = "s"
c.l("pnj crieur P_HABITANT 12 18 droite parler vr_crieur",
    "pnj vieille P_HABITANT 19 17 gauche parler vr_vieille_ville",
    "si_pas ancre_7 pnj soldat_v P_HABITANT 15 2 bas parler vr_soldat_pont",
    "si ancre_7 pnj ysolde_f P_HABITANT 17 13 bas evenement vr_ysolde_fete",
    "panneau 10 26 vr_statue_gardiens")
coffre(c, "ville1", 30, 28, "Ration du rempart")
coffre(c, "ville2", 1, 1, "Pain de forgeron")
c[21, 1] = "S"; c.voir(21, 1, "cristal")
arrivee(c, "vr_ville_ev", "vu_ville_haute", "vr_ville_arrivee")
ev("""== vr_mat_ev
dialogue_selon etendard_hisse vr_mat_hisse vr_mat
arreter_si etendard_hisse
arreter_si_pas_objet Étendard de Haute-Garde
retirer_objet Étendard de Haute-Garde
tuile 20 10 '
flash
dialogue vr_etendard_hisse
drapeau etendard_hisse""")

# =============================================================================
# 13. La Maison des Soins (Élina soigne ; la mère d'Elior)
# =============================================================================
c = hospice
for i, x in enumerate((3, 7, 12, 16)):
    c[x, 3] = "L"; c[x, 4] = "l"
for i, x in enumerate((3, 7, 12)):
    c.l("source vrsoin%d %d 4 vr_soin_ev vr_soin_fini" % (i + 1, x, ))
    c.voir(x, 4, "blessé")
c.rect(1, 8, 2, 9, "e"); c[17, 9] = "T"
c.l("pnj guerisseuse P_HABITANT 10 6 bas evenement vr_guerisseuse_ev",
    "pnj agathe P_HABITANT 16 5 haut evenement vr_agathe_ev",
    "panneau 1 8 vr_herbes_hospice")
coffre(c, "hospice1", 18, 10, "Bouillon de pluie")
ev("""== vr_soin_ev
dialogue vr_soin_un
arreter_si_moins source_vrsoin 3
arreter_si soins_hospice
drapeau soins_hospice
dialogue vr_soins_tous""")

# =============================================================================
# 14. La Chope du Guet (le défi de boisson ; la rencontre d'Angel et d'Elior)
# =============================================================================
c = taverne
c.rect(2, 3, 9, 3, "T")                                           # le comptoir
c[12, 5] = "T"; c[13, 5] = "T"; c[12, 8] = "T"; c[13, 8] = "T"; c[4, 8] = "T"
c[1, 2] = "o"; c[16, 2] = "o"; c[16, 3] = "o"
c.l("pnj tavernier P_HABITANT 5 2 bas evenement vr_tavernier_ev",
    "pnj soldat_a P_HABITANT 11 5 droite parler vr_buveur_a",
    "pnj soldat_b P_HABITANT 14 5 gauche parler vr_buveur_b",
    "panneau 12 8 vr_table_taverne")
coffre(c, "taverne1", 16, 9, "Ration du rempart")
c.debut.append("au_chargement vr_taverne_ev")
ev("""== vr_taverne_ev
si_pas souvenir_bar
attendre 20
dialogue vr_defi
cinematique flash_bar
dialogue vr_souvenir_bar
fin_cinematique
dialogue vr_souvenir_bar_fin
drapeau souvenir_bar""")
devinette("vr_tavernier_ev", "vr_tavernier", "k1", 3, "Une épée|Un bouclier|Une promesse|Une clé")

# =============================================================================
# 15. La caserne (la capitaine Ysolde)
# =============================================================================
c = caserne
for x in (2, 5, 14, 17):
    c[x, 3] = "L"; c[x, 4] = "l"
c.rect(8, 5, 11, 5, "T")
c[1, 8] = "X"; c[2, 8] = "X"; c[18, 8] = "o"
c.l("pnj ysolde P_HABITANT 9 3 bas evenement vr_ysolde_ev",
    "pnj sergent P_HABITANT 15 7 gauche parler vr_sergent",
    "panneau 8 5 vr_carte_ville")
coffre(c, "caserne1", 18, 10, "Pain de forgeron")
ev("""== vr_ysolde_ev
dialogue_selon ysolde_confiance vr_ysolde_confiance vr_ysolde
arreter_si ysolde_confiance
arreter_si_moins egide_b 5
arreter_si_pas etendard_hisse
dialogue vr_ysolde_change
drapeau ysolde_confiance""")

# =============================================================================
# 16. L'atelier de Mabel (Elior, costumier, recoud l'étendard)
# =============================================================================
c = atelier
c.rect(2, 3, 5, 3, "T"); c[10, 3] = "T"; c[11, 3] = "T"
c[1, 6] = "e"; c[14, 6] = "e"; c[14, 7] = "e"
c[7, 6] = "X"
c.l("pnj mabel P_HABITANT 8 4 bas evenement vr_mabel_ev",
    "si_pas ancre_7 pnj lise P_HABITANT 4 7 droite evenement vr_lise_ev",
    "panneau 2 3 vr_table_couture",
    "panneau 7 6 vr_etendard_dechire")
coffre(c, "atelier1", 13, 9, "Ration du rempart")
ev("""== vr_mabel_ev
drapeau atelier_vu
dialogue_selon etendard_recousu vr_mabel_merci vr_mabel
arreter_si etendard_recousu
arreter_si_pas_objet Drap rouge
arreter_si_pas_objet Fil d'argent
retirer_objet Drap rouge
retirer_objet Fil d'argent
dialogue vr_elior_coud
objet Étendard de Haute-Garde
drapeau etendard_recousu""")
ev("""== vr_lise_ev
dialogue_selon etendard_recousu vr_lise_apres vr_lise
arreter_si cadeau_lise
arreter_si_moins choix_k 3
dialogue vr_lise_cadeau
objet Ruban de Lise
drapeau cadeau_lise""")

# =============================================================================
# 17. L'armurerie de la ville
# =============================================================================
c = forge
c[3, 3] = "X"; c[4, 3] = "X"; c[11, 3] = "T"; c[12, 3] = "T"; c[1, 7] = "o"
c.l("pnj armuriere P_HABITANT 8 4 bas parler vr_armuriere",
    "panneau 3 3 vr_ratelier")
coffre(c, "armu1", 14, 8, "Pain de forgeron")

# =============================================================================
# 18-19. Les Ruelles, la maison de Lise
# =============================================================================
c = maisons
c.rect(1, 9, 26, 12, ",")
c.rect(12, 1, 15, 20, ",")
maison(c, 2, 2, 7, porte=5)
c[5, 4] = "Z"
p = maison(c, 18, 2, 7, porte=21)
relier_porte(c, 21, 4, maison_lise)
maison(c, 2, 15, 7, porte=5); c[5, 17] = "Z"
maison(c, 18, 15, 7, porte=21); c[21, 17] = "Z"
c.rect(1, 1, 26, 1, "#")
c.porte(13, 1, archives.nom, "dehors", "archives", "bas")
archives.gr[archives.w // 2, archives.h - 1] = "O"
archives.entree("dehors", archives.w // 2, archives.h - 2, "haut")
archives.l("sortie %d %d %s archives" % (archives.w // 2, archives.h - 1, maisons.nom))
c.l("pnj couple_a P_HABITANT 9 11 droite parler vr_ruelle_a",
    "pnj chat P_HABITANT 24 13 gauche parler vr_ruelle_chat")
coffre(c, "ruelle1", 1, 20, "Champignon doré")
c.l("rencontre 7 10 rodeurs")
arrivee(c, "vr_ruelles_ev", "vu_ruelles", "vr_ruelles_arrivee")

c = maison_lise
c[2, 3] = "L"; c[2, 4] = "l"; c[10, 3] = "T"; c[11, 3] = "T"; c[12, 6] = "e"
c.l("pnj mere_lise P_HABITANT 7 4 bas parler vr_mere_lise", "panneau 10 3 vr_dessins_lise")
coffre(c, "lise1", 12, 7, "Ration du rempart")

# =============================================================================
# 20. Le Jardin des Remparts (4e borne)
# =============================================================================
c = jardin
for (x, y) in ((4, 4), (8, 6), (5, 15), (20, 4), (23, 8), (21, 16), (9, 17)):
    c[x, y] = "A"
c.rect(10, 9, 13, 12, "~"); c[11, 10] = "+"
borne(c, "b4", 18, 11)
c.l("pnj jardinier P_HABITANT 7 11 droite parler vr_jardinier")
coffre(c, "jardin1", 26, 2, "Plume de vent")
c.l("rencontre 17 6 corbeaux_guet", "rencontre 6 18 rodeurs")
arrivee(c, "vr_jardin_ev", "vu_jardin", "vr_jardin_arrivee")

# =============================================================================
# 21. Les Douves (portails de Kaël, rocher et plaque)
# =============================================================================
c = douves
c.rect(1, 9, 28, 12, "~")                                         # les douves, au milieu
c.rect(1, 1, 28, 2, "#")
c.l("portail vrdouves 6 7", "portail vrdouves 22 14")
c[6, 7] = "@"; c[22, 14] = "@"
c.voir(6, 7, "portail")
c.ouvrir += [(x, y, "=") for x in range(14, 15) for y in range(9, 13)]
# rive sud : un rocher à pousser sur une plaque, qui abaisse une passerelle vers l'aqueduc
c[18, 16] = "0"; c[18, 19] = "9"
c.l("plaques douves vr_plaque_douves", "sol_rocher ,")
c.rect(27, 15, 28, 20, "#")
c[27, 17] = "D"
c.l("si plaques_douves tuile 27 17 O")
c.ouvrir += [(27, 17, "O")]
ev("""== vr_plaque_douves
tuile 27 17 O
dialogue vr_douves_grille""")
c.porte(27, 17, aqueduc.nom, "douves", "aqueduc", "gauche", tuile="D")
aqueduc.ouverture("O", 8, 2, douves.nom, "aqueduc", "douves")
coffre(c, "douves1", 2, 20, "Bouillon de pluie")
coffre(c, "douves2", 28, 4, "Champignon doré")
c.l("rencontre 10 5 rodeurs", "rencontre 10 17 breche")
arrivee(c, "vr_douves_ev", "vu_douves", "vr_douves_arrivee")

# =============================================================================
# 22. L'Aqueduc (Soren dégage un passage)
# =============================================================================
c = aqueduc
c.rect(1, 2, 26, 3, "#")
c.rect(4, 6, 23, 7, "~"); c.rect(4, 11, 23, 12, "~")
c[14, 8] = ";"; c[14, 9] = ";"; c[14, 10] = ";"
c.rect(13, 8, 13, 10, "#"); c.rect(15, 8, 15, 10, "#")
c.l("roc aqueduc 14 10 vr_roc_aqueduc", "si roc_aqueduc tuile 14 10 ,", "si roc_aqueduc tuile 14 9 ,",
    "si roc_aqueduc tuile 14 8 ,")
c.ouvrir += [(14, 8, ","), (14, 9, ","), (14, 10, ",")]
ev("""== vr_roc_aqueduc
tuile 14 10 ,
tuile 14 9 ,
tuile 14 8 ,
secousse 10
dialogue vr_aqueduc_degage""")
c.rect(16, 4, 26, 5, ",")
coffre(c, "aqueduc1", 25, 4, "Fil d'argent", "vr_coffre_fil")
c.cibles.append((25, 4, "fil d'argent"))
coffre(c, "aqueduc2", 2, 15, "Ration du rempart")
c.l("rencontre 8 9 rodeurs", "rencontre 20 15 siege")
arrivee(c, "vr_aqueduc_ev", "vu_aqueduc", "vr_aqueduc_arrivee")

# =============================================================================
# 23. Les Archives de l'Égide
# =============================================================================
c = archives
for x in range(1, 19, 3):
    c[x, 2] = "e"
for y in (5, 8):
    c.rect(3, y, 7, y, "e"); c.rect(12, y, 16, y, "e")
c[9, 4] = "d"
c.l("pnj archiviste P_HABITANT 10 4 bas parler vr_archiviste",
    "panneau 9 4 vr_livre_egide",
    "panneau 3 5 vr_livre_gardiens",
    "panneau 12 8 vr_livre_siege")
c.l("examiner 16 5 vr_stele_archives_ev")
c.voir(16, 5, "devinette")
devinette("vr_stele_archives_ev", "vr_stele_archives", "k2", 2, "La nuit|L'ombre|Le silence|Le vent")
coffre(c, "archives1", 18, 11, "Plume de vent")
arrivee(c, "vr_archives_ev", "vu_archives_egide", "vr_archives_arrivee", "vr_histoire_kael")

# =============================================================================
# 24. Le Rempart du Sud (5e borne, Seth)
# =============================================================================
c = rempart_s
c.rect(1, 1, 28, 3, "#")
c.rect(1, 12, 28, 14, "~")
c.rect(4, 5, 10, 10, "#"); c.rect(5, 6, 9, 9, ",")            # le bastion de la 5e borne
borne(c, "b5", 7, 7)
c[7, 10] = "|"                                                    # un soldat d'ombre en garde l'entrée
c.l("provoc sud 7 10 vr_provoc_sud", "si provoc_sud tuile 7 10 ,")
c.ouvrir += [(7, 10, ",")]
c.voir(7, 11, "soldat d'ombre")
ev("""== vr_provoc_sud
tuile 7 10 ,
dialogue vr_provoc_sud""")
c[18, 4] = "'"; c[24, 4] = "'"
c.l("pnj archere P_HABITANT 20 6 bas parler vr_archere")
coffre(c, "sud1", 27, 10, "Champignon doré")
c.l("rencontre 16 8 assaut", "rencontre 24 9 soldats")
arrivee(c, "vr_sud_ev", "vu_rempart_sud", "vr_sud_arrivee")

# =============================================================================
# 25. Le Pont-levis (Ysolde ouvre la Citadelle)
# =============================================================================
c = pont
c.rect(1, 6, 22, 13, "~")
c.rect(11, 6, 12, 13, "_")                                        # le pont-levis, relevé
c.ouvrir += [(x, y, "=") for x in (11, 12) for y in range(6, 14)]
c.l(*["si ysolde_confiance tuile %d %d :" % (x, y) for x in (11, 12) for y in range(6, 14)])
c.l("si_pas ysolde_confiance panneau 11 14 vr_pont_releve")
c.rect(1, 1, 22, 5, ",")
c[3, 2] = "'"; c[20, 2] = "'"
coffre(c, "pont1", 21, 17, "Ration du rempart")
c.l("rencontre 6 17 soldats")
arrivee(c, "vr_pont_ev", "vu_pont_levis", "vr_pont_arrivee")

# =============================================================================
# 26. La Cour de la Citadelle (6e borne : la porte du donjon s'ouvre)
# =============================================================================
c = cour
c.rect(1, 1, 26, 5, "#")
c[13, 5] = "D"; c[14, 5] = "D"
c.ouvrir += [(13, 5, "O"), (14, 5, "O")]
c.l("si egide_b6 tuile 13 5 O", "si egide_b6 tuile 14 5 O",
    "si_pas egide_b6 panneau 13 5 vr_porte_donjon")
borne(c, "b6", 8, 12, "tuile 13 5 O\ntuile 14 5 O\ndialogue vr_donjon_ouvert")
for (x, y) in ((4, 8), (22, 8), (4, 17), (22, 17)):
    c[x, y] = "p"
c[19, 12] = "S"; c.voir(19, 12, "cristal")
coffre(c, "cour1", 25, 19, "Bouillon de pluie")
c.l("rencontre 18 16 assaut", "rencontre 6 18 siege")
arrivee(c, "vr_cour_ev", "vu_cour_citadelle", "vr_cour_arrivee")
c.porte(13, 5, hall.nom, "cour", "hall", "bas", tuile="D")
c.l("sortie 14 5 %s cour" % hall.nom)
hall.gr[13, hall.h - 1] = "O"
hall.entree("cour", 13, hall.h - 2, "haut")
hall.l("sortie 13 %d %s hall" % (hall.h - 1, cour.nom))

# =============================================================================
# 27-32. La Citadelle (donjon)
# =============================================================================
# 27. Hall des Boucliers : deux rochers sur deux plaques ouvrent l'escalier
c = hall
c.rect(1, 2, 24, 6, "#")
c.rect(12, 2, 13, 6, ",")
c[12, 6] = "D"; c[13, 6] = "D"
c.ouvrir += [(12, 6, "O"), (13, 6, "O")]
c.l("plaques hall vr_plaques_hall", "sol_rocher ,", "si plaques_hall tuile 12 6 O", "si plaques_hall tuile 13 6 O")
c[6, 11] = "0"; c[6, 8] = "9"
c[19, 14] = "0"; c[19, 8] = "9"
for (x, y) in ((3, 9), (22, 9), (3, 15), (22, 15)):
    c[x, y] = "p"
ev("== vr_plaques_hall\ntuile 12 6 O\ntuile 13 6 O\nflash\ndialogue vr_hall_ouvert")
coffre(c, "hall1", 1, 17, "Ration du rempart")
c.l("rencontre 16 12 assaut")
arrivee(c, "vr_hall_ev", "vu_hall_boucliers", "vr_hall_arrivee")
relier_escalier(c, 12, 3, herses, 13, 17)
c.voir(12, 3, "escalier")

# 28. Salle des Herses : quatre leviers, dans l'ordre des quatre vents gravés
c = herses
c.rect(1, 2, 24, 6, "#")
c.rect(12, 2, 12, 6, ",")
c[12, 5] = "D"
c.ouvrir += [(12, 5, "O")]
c.l("si enigme_remparts_cit_herses tuile 12 5 O")
for i, x in enumerate((4, 9, 16, 21)):
    c[x, 10] = str(i + 1)
c.l("enigme 3142 porte 12 5 ok vr_leviers_ok erreur vr_leviers_erreur",
    "panneau 11 8 vr_plaque_leviers")
c[11, 8] = "s"
coffre(c, "herses1", 23, 16, "Champignon doré")
c.l("rencontre 6 14 soldats")
arrivee(c, "vr_herses_ev", "vu_salle_herses", "vr_herses_arrivee")
relier_escalier(c, 12, 3, armu, 12, 17)

# 29. L'Armurerie noire : le Bélier noir garde la Clé de la Citadelle
c = armu
c.rect(1, 2, 24, 8, "#")
c.rect(12, 2, 12, 8, ",")
for (x, y) in ((4, 11), (5, 11), (19, 11), (20, 11), (4, 15), (20, 15)):
    c[x, y] = "X"
c.l("si_pas belier_vaincu rencontre 12 8 belier vr_belier_vaincu")
c.voir(12, 9, "Bélier noir")
ev("""== vr_belier_vaincu
dialogue vr_belier_battu
objet Clé de la Citadelle
drapeau belier_vaincu""")
c[2, 17] = "S"; c.voir(2, 17, "cristal")
coffre(c, "armu_n1", 23, 17, "Ration du rempart")
coffre(c, "armu_n2", 1, 9, "Plume de vent")
arrivee(c, "vr_armu_ev", "vu_armurerie_noire", "vr_armu_arrivee")
relier_escalier(c, 12, 3, escalier, 12, 19)

# 30. L'Escalier des Guetteurs : Léo rallume deux feux, Kaël relie deux portails
c = escalier
c.rect(1, 2, 22, 4, "#")
c.rect(1, 9, 22, 11, "~")                                          # un gouffre : l'escalier est effondré
c.l("portail vresc 6 13", "portail vresc 17 7")
c[6, 13] = "@"; c[17, 7] = "@"
c.voir(6, 13, "portail")
c.ouvrir += [(x, y, "=") for x in (17,) for y in range(9, 12)]
c[4, 6] = "<"; c[19, 6] = "<"
c.l("brasero esc1 4 6 vr_feu_escalier", "brasero esc2 19 6 vr_feu_escalier",
    "si brasero_esc1 tuile 4 6 >", "si brasero_esc2 tuile 19 6 >")
c.voir(4, 6, "brasero"); c.voir(19, 6, "brasero")
c[12, 5] = "D"
c.ouvrir += [(12, 5, "O")]
c.l("si escalier_eclaire tuile 12 5 O")
ev("""== vr_feu_escalier
attendre 10
flash
arreter_si_moins brasero_esc 2
tuile 12 5 O
dialogue vr_escalier_eclaire
drapeau escalier_eclaire""")
coffre(c, "esc1", 21, 17, "Champignon doré")
c.l("rencontre 8 16 assaut", "rencontre 15 6 corbeaux_guet")
arrivee(c, "vr_escalier_ev", "vu_escalier_guetteurs", "vr_escalier_arrivee")
relier_escalier(c, 12, 2, chapelle, 11, 13)
c[12, 3] = ","; c[12, 4] = ","

# 31. La Chapelle de l'Égide : la porte de la Clé ; la veillée
c = chapelle
c.rect(1, 2, 20, 5, "#")
c[11, 5] = "D"
c.ouvrir += [(11, 5, "O")]
c.l("examiner 11 5 vr_porte_citadelle", "si vr_porte_citadelle tuile 11 5 O")
ev("""== vr_porte_citadelle
arreter_si vr_porte_citadelle
dialogue vr_porte_cle
arreter_si_pas_objet Clé de la Citadelle
retirer_objet Clé de la Citadelle
tuile 11 5 O
drapeau vr_porte_citadelle
dialogue vr_porte_cle_ouverte""")
for x in (3, 6, 15, 18):
    c[x, 8] = "g"; c[x, 10] = "g"
c[2, 6] = "S"; c.voir(2, 6, "cristal")
c.l("panneau 18 8 vr_vitrail")
arrivee(c, "vr_chapelle_ev", "vu_chapelle_egide", "vr_veillee")
relier_escalier(c, 11, 3, sommet, 11, 15)
c[11, 4] = ","

# 32. Le Sommet du Donjon : le Briseur d'égides ; l'ancre
c = sommet
c[11, 3] = "^"
c.rect(1, 2, 2, 16, "~"); c.rect(21, 2, 22, 16, "~")
c.l("si_pas ancre_7 rencontre 11 6 briseur vr_briseur_vaincu", "si ancre_7 tuile 11 3 -",
    "panneau 11 3 vr_ancre")
c.voir(11, 4, "ancre")
c[18, 14] = "S"; c.voir(18, 14, "cristal")
arrivee(c, "vr_sommet_ev", "vu_sommet_donjon", "vr_sommet_arrivee")
ev("""== vr_briseur_vaincu
dialogue vr_briseur_battu
secousse 20
flash
tuile 11 3 -
drapeau ancre_7
cinematique remparts_egide
dialogue vr_egide_revient
fin_cinematique
dialogue vr_ancre_detruite
flash
aller remparts_ville_haute porte_milieu""")
ev("""== vr_ysolde_fete
dialogue_selon remparts_fete_vue vr_ysolde_apres vr_fete
arreter_si remparts_fete_vue
drapeau remparts_fete_vue
objet Insigne de la Garde
dialogue vr_fin_partie""")

# --- arrivée du monde ---------------------------------------------------------
ev("""== vr_arrivee
si_pas vu_remparts
attendre 20
cinematique remparts_siege
dialogue vr_arrivee_cine
fin_cinematique
dialogue vr_arrivee
drapeau vu_remparts""")

# --- la mère d'Elior (Maison des Soins) -------------------------------------
ev("""== vr_guerisseuse_ev
dialogue_selon soins_hospice vr_guerisseuse_merci vr_guerisseuse""")
ev("""== vr_agathe_ev
arreter_si_pas soins_hospice
dialogue_selon souvenir_mere vr_agathe_apres vr_agathe
arreter_si souvenir_mere
cinematique flash_mere
dialogue vr_souvenir_mere
fin_cinematique
dialogue vr_souvenir_mere_fin
drapeau souvenir_mere""")
devinette("vr_sergent_ev", "vr_sergent", "k3", 1, "Un mur|Un toit|Un pont|Une porte")
EVENEMENTS.append("")

# --- décor semé (gardé seulement s'il ne bloque aucun passage) -------------------
# v0.24 : beaucoup plus de décor (charrettes « { », bacs à fleurs « v », tonneaux, caisses...)
for (carte, cars, n) in ((cercle, "Abf", 18), (camp, "Ab;", 18), (porte_o, "Abf", 14), (faubourg, "oX){vg", 26),
                         (lices, "oXg", 12), (marche, "oX{vg", 22), (breche, ";X{", 14), (ronde_o, "oX", 8),
                         (ronde_e, "oX", 8), (porte_m, "oXgv{", 14), (ville, "gosv{", 28), (maisons, "oXgv{", 18),
                         (jardin, "Abfv", 24), (douves, "oX", 10), (rempart_s, "oX", 10), (pont, "oX", 6),
                         (cour, "pXo", 10), (hall, "pX", 6), (herses, "oX", 6), (armu, "X", 4), (escalier, "o", 4),
                         (sommet, "p", 2), (tour, "oX", 3), (hospice, "e", 4), (taverne, "oT", 5),
                         (caserne, "oX", 4), (atelier, "Xe", 3), (forge, "oX", 3), (maison_lise, "o", 2),
                         (archives, "e", 4), (chapelle, "g", 2)):
    carte.garnir(cars, n)

if __name__ == "__main__":
    # la caserne : le sergent pose la 3e devinette
    caserne.L = [l.replace("pnj sergent P_HABITANT 15 7 gauche parler vr_sergent",
                           "pnj sergent P_HABITANT 15 7 gauche evenement vr_sergent_ev") for l in caserne.L]
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(7, "Bastion des Remparts", M["outil"])
    print("monde 7 :", n, "cartes,", len([e for e in EVENEMENTS if e.strip()]), "événements")
