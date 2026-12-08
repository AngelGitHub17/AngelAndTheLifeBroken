#!/usr/bin/env python3
"""Construit le MONDE 1 : l'Archipel de Brumevent (cartes/brumevent_*.txt).

Idée validée par DidiKaria le 7 décembre 2026 (« Absolute Cinema, tu gardes ce que
tu as imaginé ») : des îles flottantes reliées par des courants d'air ; Kaël trace
des portails au stylet ; on souffle (micro ou stylet) pour relancer les moulins ;
une ancre d'ombre de Nox à détruire. Plan détaillé, noms et textes : PROPOSITION.

Caractères propres à Brumevent (thème « brumevent ») :
  ~ mer de nuages (falaise sous une île)   = pont (horizontal)   : pont (vertical)
  _ pont levé    % courant d'air    @ pierre de portail    & portail actif
  U toit   Z mur de bois   I mur de bois avec fenêtre   $ étal   * puits
  W moulin arrêté (2x2)   V moulin qui tourne (2x2)   ^ ancre d'ombre   - ancre brisée
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from construire_prison import Grille, ecrire, BLOQUANT, atteignables  # noqa: E402

BLOQUANT.update(set("dgGAaFjJLlTnrzvuoiyQ_%@&$*^-ZIUWV{}()"))


def ciel(w, h):
    gr = Grille(w, h, "~")
    gr.rect(0, 0, w - 1, h - 1, "~")
    return gr


def ile(gr, cx, cy, rx, ry, fond="."):
    for y in range(gr.h):
        for x in range(gr.w):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                gr[x, y] = fond


def maison(gr, x, y, w, porte=None):
    """Toit sur deux rangs, puis le mur de bois (fenêtres, porte)."""
    gr.rect(x, y, x + w - 1, y + 1, "U")
    for i in range(w):
        gr[x + i, y + 2] = "I" if i in (1, w - 2) else "Z"
    gr[porte if porte is not None else x + w // 2, y + 2] = "D"


def moulin(gr, x, y, c="W"):
    for dx in (0, 1):
        for dy in (0, 1):
            gr[x + dx, y + dy] = c


def lignes_moulin(drapeau, x, y):
    """Le moulin reste en marche quand on revient (drapeau levé)."""
    return "\n".join("si %s tuile %d %d V" % (drapeau, x + dx, y + dy)
                     for dy in (0, 1) for dx in (0, 1))


def tuiles_moulin(x, y):
    return "\n".join("tuile %d %d V" % (x + dx, y + dy) for dy in (0, 1) for dx in (0, 1))


EVENEMENTS = []     # événements générés (ajoutés à cartes/evenements.txt)


# ---------------------------------------------------------------------------
def quai():
    gr = ciel(26, 20)
    ile(gr, 12, 9.5, 9.5, 6.5)
    gr.rect(13, 9, 21, 10, ",")
    for (x, y) in ((10, 9), (11, 9), (10, 10), (11, 10)):
        gr[x, y] = "R"                              # cercle d'arrivée
    gr.rect(22, 9, 25, 10, "=")
    gr.rect(0, 12, 3, 13, "=")                       # pont vers le Récif des nuages (v0.18)
    for (x, y) in ((5, 6), (17, 5)):
        gr[x, y] = "s"
    gr[6, 4] = "p"
    gr[6, 5] = "O"                                  # porte du phare
    gr[3, 10] = "("                                 # flocon de brume n°1
    gr[4, 11] = "a"; gr[4, 12] = "A"; gr[18, 12] = "a"; gr[18, 13] = "A"
    gr[8, 13] = "g"
    for (x, y) in ((7, 5), (8, 5), (14, 13), (15, 13), (3, 8), (20, 7)):
        gr[x, y] = "f"
    entete = """
# Monde 1 — Archipel de Brumevent : 1. L'île du Cercle (arrivée)
# PROPOSITION de Claude (idée validée le 7/12, détails à valider).
# piece: Cercle d'arrivée ; 10 ; 12
# piece: Phare ; 6 ; 3
lieu: Brumevent — Île du Cercle
theme brumevent
exterieur
ambiance petales
au_chargement brumevent_arrivee
entree arrivee 10 11 bas
entree village 21 9 gauche
entree recif 4 12 droite
sortie 0 12 brumevent_recif quai
sortie 0 13 brumevent_recif quai
sortie 25 9 brumevent_village quai
sortie 25 10 brumevent_village quai
# v0.17 : après l'ancre, le cercle mène au monde 2 (Forêt de Cendrelune)
si ancre_1 sortie 10 9 cendrelune_lisiere arrivee
si ancre_1 sortie 11 9 cendrelune_lisiere arrivee
# APERÇU depuis la Zone de test uniquement : la petite rune de l'ouest y ramène
si demo_intro tuile 3 8 R
si demo_intro sortie 3 8 demo brumevent
pnj phare P_HABITANT 15 8 gauche evenement bv_phare_ev
entree phare 6 6 bas
sortie 6 5 brumevent_phare quai
examiner 3 10 bv_flocon_1
si flocon_1 tuile 3 10 .
si ancre_1 si_pas chapeau_1 tuile 14 12 )
examiner 14 12 bv_chapeau_1
panneau 5 6 bv_longue_vue
panneau 17 5 bv_borne
panneau 6 4 bv_phare_lanterne
panneau 8 13 bv_banc_quai
"""
    ecrire("brumevent_quai", entete, gr, (10, 11),
           [(25, 9, "pont"), (5, 6, "longue-vue"), (6, 5, "phare"), (3, 10, "flocon")])


def village():
    gr = ciel(32, 28)
    ile(gr, 16, 14.5, 14.5, 11.8)
    gr.rect(0, 14, 2, 15, "=")                      # pont vers l'île du Cercle
    gr.rect(3, 14, 28, 15, ",")                     # grand-rue
    gr.rect(15, 4, 16, 25, ",")                     # rue du moulin
    gr.rect(15, 0, 16, 3, "_")                      # pont levé vers les îlots
    maison(gr, 4, 6, 6, porte=7)                    # maison de la doyenne
    maison(gr, 4, 18, 6, porte=6)                   # auberge du Vent-Doux
    maison(gr, 21, 18, 6, porte=23)                 # maison du pêcheur
    gr[6, 20] = "O"; gr[23, 20] = "O"               # on peut entrer
    gr[26, 22] = "("                                # flocon de brume n°2
    maison(gr, 9, 22, 4, porte=10)                  # petite maison
    moulin(gr, 23, 4)
    gr[11, 11] = "$"; gr[12, 11] = "$"; gr[19, 11] = "$"
    gr[12, 17] = "*"
    gr[19, 16] = "S"
    gr[13, 13] = "s"                                # girouette de la place
    for (x, y) in ((3, 11), (28, 10), (27, 20), (6, 25), (24, 24)):
        gr[x, y] = "a"; gr[x, y + 1] = "A"
    gr[10, 19] = "g"; gr[20, 13] = "g"
    for (x0, y0) in ((19, 7), (6, 12), (24, 13), (12, 20)):
        gr.rect(x0, y0, x0 + 1, y0, "f")
    for y in (14, 15):
        gr[29, y] = "."
    pnjs = [
        ("doyenne", 9, 10, "bas", "bv_doyenne"),
        ("tobias", 12, 10, "bas", "bv_tobias"),
        ("aude", 22, 7, "droite", "bv_aude"),
        ("lili", 19, 9, "gauche", "bv_lili"),
        ("firmin", 11, 19, "gauche", "bv_firmin"),
        ("pecheur", 28, 14, "droite", "bv_pecheur"),
        ("habitant_a", 20, 12, "bas", "bv_habitant_a"),
        ("habitant_b", 6, 15, "haut", "bv_habitant_b"),
    ]
    # v0.15 : quêtes et énigmes -> ces habitants lancent un événement
    avec_evenement = {"doyenne", "tobias", "lili", "firmin", "pecheur", "habitant_a", "habitant_b"}
    lignes = []
    for (i, x, y, d, sc) in pnjs:
        if i in avec_evenement:
            lignes.append("pnj %s P_HABITANT %d %d %s evenement %s_ev" % (i, x, y, d, sc))
            continue
        lignes.append("si_pas ancre_1 pnj %s P_HABITANT %d %d %s parler %s" % (i, x, y, d, sc))
        lignes.append("si ancre_1 pnj %s P_HABITANT %d %d %s parler %s_apres" % (i, x, y, d, sc))
    entete = """
# Monde 1 — Archipel de Brumevent : 2. Venteclair, le village des moulins
# PROPOSITION de Claude (idée validée le 7/12, détails à valider).
# piece: Venteclair ; 16 ; 17
# piece: Moulin d'Aude ; 24 ; 7
# piece: Place du marché ; 12 ; 9
# piece: Auberge du Vent-Doux ; 7 ; 22
lieu: Brumevent — Venteclair
theme brumevent
exterieur
entree quai 3 14 droite
entree ilots 15 4 bas
entree fete 16 13 bas
entree auberge 6 21 bas
entree pecheur 23 21 bas
sortie 6 20 brumevent_auberge village
sortie 23 20 brumevent_maison_pecheur village
examiner 26 22 bv_flocon_2
si flocon_2 tuile 26 22 .
examiner 13 13 bv_girouette_ev
sortie 0 14 brumevent_quai village
sortie 0 15 brumevent_quai village
sortie 15 0 brumevent_ilots village
sortie 16 0 brumevent_ilots village
moulin venteclair 23 5 brumevent_moulin_village
%s
si moulin_venteclair tuile 15 0 :
si moulin_venteclair tuile 16 0 :
si moulin_venteclair tuile 15 1 :
si moulin_venteclair tuile 16 1 :
si moulin_venteclair tuile 15 2 :
si moulin_venteclair tuile 16 2 :
si moulin_venteclair tuile 15 3 :
si moulin_venteclair tuile 16 3 :
si moulin_ilots si_pas ancre_1 si_pas veillee_brumevent au_chargement brumevent_veillee
si ancre_1 si_pas brumevent_fete_vue au_chargement brumevent_fete
%s
panneau 7 8 bv_porte_doyenne
panneau 10 24 bv_porte_petite
panneau 11 11 bv_etal_fruits
panneau 12 11 bv_etal_fruits
panneau 19 11 bv_etal_cerfs_volants
panneau 12 17 bv_puits
panneau 10 19 bv_banc_village
""" % (lignes_moulin("moulin_venteclair", 23, 4), "\n".join(lignes))
    EVENEMENTS.append("""== brumevent_moulin_village
%s
secousse 6
tuile 15 0 :
tuile 16 0 :
tuile 15 1 :
tuile 16 1 :
tuile 15 2 :
tuile 16 2 :
tuile 15 3 :
tuile 16 3 :
dialogue bv_moulin_village_tourne
""" % tuiles_moulin(23, 4))
    ecrire("brumevent_village", entete, gr, (3, 14),
           [(0, 14, "pont"), (23, 5, "moulin"), (12, 17, "puits"), (19, 16, "cristal"),
            (15, 4, "pont levé")])


def ilots():
    gr = ciel(32, 32)
    ile(gr, 16, 27, 5.5, 3.2)                       # îlot d'arrivée
    ile(gr, 6, 17, 4.5, 3.2)                        # îlot de l'ouest
    ile(gr, 16, 9, 5.5, 3.6)                        # îlot du moulin
    ile(gr, 28, 9.5, 3.2, 3.2)                      # îlot de l'est (sortie)
    ile(gr, 26, 21, 3.6, 2.4)                       # îlot secret
    gr.rect(15, 30, 16, 31, ":")
    gr[13, 26] = "@"                                # portail 1 (arrivée <-> ouest)
    gr[7, 15] = "@"
    gr[4, 19] = "@"                                 # portail 2 (ouest <-> moulin)
    gr[12, 8] = "@"
    gr[19, 27] = "@"                                # portail 3 (arrivée <-> îlot secret)
    gr[25, 20] = "@"
    moulin(gr, 18, 7)
    gr.rect(22, 9, 25, 10, "_")                     # pont levé vers l'est
    gr.rect(31, 9, 31, 10, "=")
    gr[30, 9] = "="; gr[30, 10] = "="
    gr[3, 16] = "c"                                 # coffres
    gr[28, 21] = "c"
    gr[9, 18] = "s"                                 # stèle
    gr[16, 25] = "f"; gr[17, 25] = "f"; gr[14, 10] = "f"; gr[27, 8] = "f"
    gr[0, 17] = "="; gr[1, 17] = "="                # pont vers les Jardins suspendus
    gr[7, 19] = "("                                 # flocon de brume n°3
    entete = """
# Monde 1 — Archipel de Brumevent : 3. Les Îlots épars
# PROPOSITION de Claude (idée validée le 7/12, détails à valider).
# piece: Îlot d'arrivée ; 16 ; 29
# piece: Îlot de l'ouest ; 6 ; 21
# piece: Îlot du moulin ; 16 ; 12
# piece: Îlot secret ; 26 ; 24
lieu: Brumevent — Îlots épars
theme brumevent
exterieur
au_chargement brumevent_ilots_arrivee
entree village 16 29 haut
entree falaises 29 9 gauche
entree jardins 2 17 droite
sortie 0 17 brumevent_jardins ilots
examiner 7 19 bv_flocon_3
si flocon_3 tuile 7 19 .
sortie 15 31 brumevent_village ilots
sortie 16 31 brumevent_village ilots
sortie 31 9 brumevent_falaises ilots
sortie 31 10 brumevent_falaises ilots
portail p1 13 26
portail p1 7 15
portail p2 4 19
portail p2 12 8
portail p3 19 27
portail p3 25 20
si portail_p1 tuile 13 26 &
si portail_p1 tuile 7 15 &
si portail_p2 tuile 4 19 &
si portail_p2 tuile 12 8 &
si portail_p3 tuile 19 27 &
si portail_p3 tuile 25 20 &
moulin ilots 18 8 brumevent_moulin_ilots
%s
si moulin_ilots tuile 22 9 =
si moulin_ilots tuile 23 9 =
si moulin_ilots tuile 24 9 =
si moulin_ilots tuile 25 9 =
si moulin_ilots tuile 22 10 =
si moulin_ilots tuile 23 10 =
si moulin_ilots tuile 24 10 =
si moulin_ilots tuile 25 10 =
coffre ilots_ouest 3 16 bv_coffre_ilots_ouest Plume de vent
coffre ilots_secret 28 21 bv_coffre_ilots_secret Boussole des nuages
panneau 9 18 bv_stele_ilots
pnj perdu P_HABITANT 17 10 bas evenement bv_ventois_perdu_ev
rencontre 27 11 brume
""" % lignes_moulin("moulin_ilots", 18, 7)
    EVENEMENTS.append("""== brumevent_moulin_ilots
%s
secousse 6
tuile 22 9 =
tuile 23 9 =
tuile 24 9 =
tuile 25 9 =
tuile 22 10 =
tuile 23 10 =
tuile 24 10 =
tuile 25 10 =
dialogue bv_moulin_ilots_tourne
""" % tuiles_moulin(18, 7))
    # vérification : on suppose les portails et le pont ouverts
    v = Grille(32, 32)
    v.g = [l[:] for l in gr.g]
    for (x, y) in ((13, 26), (7, 15), (4, 19), (12, 8), (19, 27), (25, 20)):
        pass
    ecrire("brumevent_ilots", entete, gr, (16, 29),
           [(15, 31, "sortie"), (13, 26, "portail 1")])
    # chaque îlot doit permettre d'atteindre sa pierre / son moulin / son coffre
    from construire_prison import atteignables
    for (depart, cibles) in (((7, 16), [(3, 16), (9, 18), (4, 19)]),
                             ((12, 9), [(18, 8)]),
                             ((25, 21), [(28, 21)])):
        acc = atteignables(gr, depart)
        for c in cibles:
            assert any((c[0] + dx, c[1] + dy) in acc for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))), \
                ("îlots", depart, c)
    v.rect(22, 9, 25, 10, "=")
    acc = atteignables(v, (12, 9))
    assert (31, 9) in acc, "îlots : la sortie est doit être atteignable une fois le pont baissé"


def falaises():
    gr = ciel(32, 24)
    ile(gr, 16, 12.5, 14.5, 9.5)
    gr.rect(0, 12, 1, 13, "=")
    gr.rect(15, 0, 16, 2, "_")                      # pont des vents vers le temple
    for (x, y) in ((4, 5), (5, 5), (27, 5), (28, 5), (3, 20), (28, 19), (29, 19)):
        gr[x, y] = "%"                              # courants d'air
    moulin(gr, 25, 13)                              # moulin de l'est
    moulin(gr, 19, 4)                               # moulin du nord
    moulin(gr, 6, 16)                               # moulin de l'ouest
    gr[12, 11] = "s"                                # stèle de l'énigme
    gr[9, 8] = "a"; gr[9, 9] = "A"; gr[22, 17] = "a"; gr[22, 18] = "A"
    gr.rect(2, 12, 24, 13, ",")
    gr.rect(15, 3, 16, 11, ",")
    for (x0, y0) in ((10, 15), (20, 8), (5, 9)):
        gr.rect(x0, y0, x0 + 1, y0, "f")
    gr[24, 20] = "Y"                                # descente vers la Grotte des Échos
    gr.rect(25, 12, 31, 13, ",")                    # vers le Nid des grands oiseaux (v0.18)
    entete = """
# Monde 1 — Archipel de Brumevent : 4. Les Falaises du Vent
# PROPOSITION de Claude. Énigme : relancer les trois moulins dans le bon ordre
# (est, nord, ouest), indiqué par la stèle.
# piece: Stèle de l'énigme ; 12 ; 10
# piece: Moulin de l'est ; 26 ; 16
# piece: Moulin du nord ; 20 ; 7
# piece: Moulin de l'ouest ; 7 ; 19
lieu: Brumevent — Falaises du Vent
theme brumevent
exterieur
entree ilots 2 12 droite
entree temple 15 3 bas
entree grotte 24 19 haut
entree nid 30 12 gauche
sortie 31 12 brumevent_nid falaises
sortie 31 13 brumevent_nid falaises
sortie 24 20 brumevent_grotte falaises
examiner 20 8 bv_herbe_falaises
si ancre_1 si_pas chapeau_2 tuile 10 16 )
examiner 10 16 bv_chapeau_2
rencontre 21 16 brume
rencontre 8 8 vent
sortie 0 12 brumevent_ilots falaises
sortie 0 13 brumevent_ilots falaises
sortie 15 0 brumevent_temple falaises
sortie 16 0 brumevent_temple falaises
moulin fe 25 14 brumevent_mf_est
moulin fn 19 5 brumevent_mf_nord
moulin fo 6 17 brumevent_mf_ouest
%s
%s
%s
si moulin_fo tuile 15 0 :
si moulin_fo tuile 16 0 :
si moulin_fo tuile 15 1 :
si moulin_fo tuile 16 1 :
si moulin_fo tuile 15 2 :
si moulin_fo tuile 16 2 :
panneau 12 11 bv_stele_falaises
# piece: Grotte des Échos ; 24 ; 22
""" % (lignes_moulin("moulin_fe", 25, 13), lignes_moulin("moulin_fn", 19, 4),
       lignes_moulin("moulin_fo", 6, 16))
    EVENEMENTS.append("""== brumevent_mf_est
%s
dialogue bv_mf_un

== brumevent_mf_nord
drapeau_baisser moulin_fn
dialogue_selon moulin_fe bv_mf_deux bv_mf_faux
arreter_si_pas moulin_fe
drapeau moulin_fn
%s

== brumevent_mf_ouest
drapeau_baisser moulin_fo
dialogue_selon moulin_fn bv_mf_trois bv_mf_faux
arreter_si_pas moulin_fn
drapeau moulin_fo
%s
secousse 10
tuile 15 0 :
tuile 16 0 :
tuile 15 1 :
tuile 16 1 :
tuile 15 2 :
tuile 16 2 :
dialogue bv_pont_des_vents
""" % (tuiles_moulin(25, 13), tuiles_moulin(19, 4), tuiles_moulin(6, 16)))
    ecrire("brumevent_falaises", entete, gr, (2, 12),
           [(0, 12, "pont"), (25, 14, "moulin est"), (19, 5, "moulin nord"), (6, 17, "moulin ouest"),
            (12, 11, "stèle"), (15, 3, "pont des vents")])


def temple():
    """Donjon, salle 1 : le grand hall et la porte à code (fin du monde 1)."""
    gr = Grille(26, 22, "M")
    gr.mur(1, 9, 24, 9)
    gr[12, 9] = "K"; gr[13, 9] = "#"
    for x in (4, 8, 17, 21):
        gr[x, 1] = "j"
    gr[12, 1] = "t"; gr[13, 1] = "t"
    gr.rect(11, 3, 12, 4, "Y")                      # grand escalier vers les étages
    gr.rect(11, 10, 14, 20, "k")
    for (x, y) in ((4, 12), (21, 12), (4, 18), (21, 18)):
        gr[x, y] = "s"                              # les quatre vents
    for (x, y) in ((7, 15), (18, 15), (7, 4), (18, 4)):
        gr[x, y] = "p"
    gr[12, 21] = "O"; gr[13, 21] = "O"
    gr[2, 10] = "v"; gr[23, 10] = "v"
    gr[17, 19] = "S"                                # cristal : soigne et sauvegarde
    entete = """
# Monde 1 — Archipel de Brumevent : Donjon 1 — Grand hall du temple
# DONJON (demandé par DidiKaria le 7/12 : « des donjons qui finiraient la zone »).
# PROPOSITION de Claude. Porte à code : l'âge des vents, du plus jeune au plus
# vieux (Sud 1, Est 2, Ouest 4, Nord 7 -> 1247). L'escalier mène aux étages.
# piece: Grand escalier ; 12 ; 6
# piece: Salle des Quatre Vents ; 12 ; 15
lieu: Brumevent — Temple des Quatre Vents
theme ecole
ambiance ames
au_chargement brumevent_temple_arrivee
entree falaises 12 20 haut
entree courants 12 5 bas
sortie 12 21 brumevent_falaises temple
sortie 13 21 brumevent_falaises temple
sortie 11 3 brumevent_temple_courants hall
sortie 12 3 brumevent_temple_courants hall
porte_code 12 9 1247 bv_porte_temple brumevent_porte_temple
si temple_ouvert tuile 12 9 O
panneau 4 12 bv_vent_nord
panneau 21 12 bv_vent_est
panneau 4 18 bv_vent_ouest
panneau 21 18 bv_vent_sud
panneau 12 1 bv_inscription_temple
panneau 7 4 bv_pilier_temple
"""
    EVENEMENTS.append("""== brumevent_porte_temple
tuile 12 9 O
drapeau temple_ouvert
dialogue bv_porte_temple_ouverte
""")
    ecrire("brumevent_temple", entete, gr, (12, 20),
           [(12, 21, "sortie"), (12, 9, "porte"), (4, 12, "statue"), (21, 18, "statue"), (17, 19, "cristal")])
    v = Grille(26, 22)
    v.g = [l[:] for l in gr.g]
    v[12, 9] = "O"
    from construire_prison import atteignables
    acc = atteignables(v, (12, 20))
    assert (12, 5) in acc, "temple : l'escalier doit être atteignable"


def porte_a_cle(nom, x, y, objet, scene_ferme, scene_ouvre):
    """Porte (D) qui s'ouvre avec un objet du sac (l'objet est utilisé)."""
    EVENEMENTS.append("""== %s
arreter_si %s
dialogue %s
arreter_si_pas_objet %s
retirer_objet %s
tuile %d %d O
drapeau %s
dialogue %s
""" % (nom, nom, scene_ferme, objet, objet, x, y, nom, scene_ouvre))
    return "examiner %d %d %s\nsi %s tuile %d %d O" % (x, y, nom, nom, x, y)


def temple_courants():
    """Donjon, salle 2 : trois zones séparées par des murs de vent. Les moulins
    intérieurs les font tomber ; la petite clé ouvre la porte du haut."""
    gr = Grille(28, 22, "M")
    for x in (3, 7, 13, 15, 20, 24):
        gr[x, 1] = "j"
    for y in range(2, 21):
        gr[9, y] = "%"
        gr[18, y] = "%"
    gr.rect(3, 19, 4, 20, "Y")                      # escalier : retour au hall
    moulin(gr, 2, 4)
    moulin(gr, 11, 4)
    gr[22, 1] = "D"                                 # porte verrouillée vers les passerelles
    gr[25, 3] = "c"; gr[16, 19] = "c"
    for (x, y) in ((6, 10), (13, 14), (24, 10)):
        gr[x, y] = "p"
    gr[1, 12] = "s"; gr[26, 16] = "s"
    entete = """
# Monde 1 — Archipel de Brumevent : Donjon 2 — Galerie des Courants
# PROPOSITION de Claude. Deux murs de vent : le moulin de la zone ouest fait tomber
# le premier, celui de la zone du milieu le second. Petite clé -> porte du haut.
# piece: Zone ouest ; 5 ; 14
# piece: Zone du milieu ; 13 ; 9
# piece: Zone est ; 22 ; 7
lieu: Brumevent — Galerie des Courants
theme ecole
ambiance ames
au_chargement brumevent_courants_arrivee
entree hall 5 19 haut
entree passerelles 22 2 bas
sortie 3 20 brumevent_temple courants
sortie 4 20 brumevent_temple courants
sortie 22 1 brumevent_temple_passerelles courants
moulin tc1 2 5 brumevent_moulin_tc1
moulin tc2 11 5 brumevent_moulin_tc2
%s
%s
%s
%s
coffre tc_cle 25 3 bv_coffre_cle Petite clé
coffre tc_baie 16 19 bv_coffre_baie Baie de brume
rencontre 14 12 brume
rencontre 22 14 vent
panneau 1 12 bv_statue_courants
panneau 26 16 bv_statue_courants_2
panneau 9 12 bv_mur_de_vent
""" % (lignes_moulin("moulin_tc1", 2, 4), lignes_moulin("moulin_tc2", 11, 4),
       "\n".join("si moulin_tc1 tuile 9 %d M" % y for y in range(2, 21)) + "\n"
       + "\n".join("si moulin_tc2 tuile 18 %d M" % y for y in range(2, 21)),
       porte_a_cle("porte_tc", 22, 1, "Petite clé", "bv_porte_verrouillee", "bv_porte_deverrouillee"))
    EVENEMENTS.append("== brumevent_moulin_tc1\n%s\nsecousse 8\n%s\ndialogue bv_mur_tombe\n" % (
        tuiles_moulin(2, 4), "\n".join("tuile 9 %d M" % y for y in range(2, 21))))
    EVENEMENTS.append("== brumevent_moulin_tc2\n%s\nsecousse 8\n%s\ndialogue bv_mur_tombe\n" % (
        tuiles_moulin(11, 4), "\n".join("tuile 18 %d M" % y for y in range(2, 21))))
    ecrire("brumevent_temple_courants", entete, gr, (5, 19), [(3, 20, "escalier"), (2, 5, "moulin 1")])
    from construire_prison import atteignables
    v = Grille(28, 22)
    v.g = [l[:] for l in gr.g]
    for y in range(2, 21):
        v[9, y] = "M"
    assert any(c in atteignables(v, (5, 19)) for c in ((11, 6), (10, 5), (12, 6))), "courants : moulin 2"
    for y in range(2, 21):
        v[18, y] = "M"
    acc = atteignables(v, (5, 19))
    assert (25, 4) in acc and (22, 2) in acc, "courants : zone est"


def temple_passerelles():
    """Donjon, salle 3 : plateformes dans le ciel, portail de Kaël, énigme des
    quatre dalles (l'âge des vents), puis la Sentinelle de brume (mini-boss)."""
    gr = ciel(32, 24)
    ile(gr, 6, 19.5, 4.5, 3.2, ",")                 # plateforme de départ
    ile(gr, 7, 8.5, 5.5, 3.6, ",")                  # plateforme des dalles
    ile(gr, 24, 13, 5.5, 3.6, ",")                  # plateforme de l'est
    ile(gr, 24, 3.5, 6, 2.6, ",")                   # plateforme du sommet
    gr.rect(6, 12, 6, 16, ":")
    gr.rect(5, 22, 6, 23, "Y")
    gr[4, 7] = "1"; gr[6, 7] = "2"; gr[8, 7] = "3"; gr[10, 7] = "4"
    gr[4, 10] = "s"; gr[6, 10] = "s"; gr[8, 10] = "s"; gr[10, 10] = "s"
    gr[11, 9] = "@"; gr[20, 13] = "@"               # portail de Kaël
    gr.rect(24, 6, 24, 9, ":")
    gr[24, 9] = "D"                                 # grille ouverte par l'énigme
    gr[3, 19] = "c"
    gr[29, 3] = "Y"                                 # escalier vers le sommet
    entete = """
# Monde 1 — Archipel de Brumevent : Donjon 3 — Salle des Passerelles
# PROPOSITION de Claude. Dalles : 1 Nord, 2 Est, 3 Ouest, 4 Sud. Du plus jeune au
# plus vieux : Sud, Est, Ouest, Nord -> 4, 2, 3, 1. Puis la Sentinelle de brume.
# piece: Départ ; 6 ; 23
# piece: Dalles des vents ; 7 ; 5
# piece: Plateforme de l'est ; 25 ; 17
# piece: Sommet (Sentinelle) ; 20 ; 1
lieu: Brumevent — Salle des Passerelles
theme brumevent
exterieur
ambiance ames
au_chargement brumevent_passerelles_arrivee
entree courants 6 20 haut
entree sommet 28 3 gauche
sortie 5 23 brumevent_temple_courants passerelles
sortie 6 23 brumevent_temple_courants passerelles
sortie 29 3 brumevent_temple_sommet passerelles
enigme 4231 porte 24 9 ok bv_dalles_ok erreur bv_dalles_erreur
si enigme_brumevent_temple_passere tuile 24 9 O
portail tp1 11 9
portail tp1 20 13
si portail_tp1 tuile 11 9 &
si portail_tp1 tuile 20 13 &
coffre tp_plume 3 19 bv_coffre_plume_temple Plume de vent
panneau 4 10 bv_dalle_nord
panneau 6 10 bv_dalle_est
panneau 8 10 bv_dalle_ouest
panneau 10 10 bv_dalle_sud
rencontre 26 13 corbeau
si_pas sentinelle_vaincue rencontre 22 3 sentinelle bv_sentinelle_ev
"""
    EVENEMENTS.append("""== bv_sentinelle_ev
dialogue bv_sentinelle_vaincue
objet Clé des vents
drapeau sentinelle_vaincue
""")
    ecrire("brumevent_temple_passerelles", entete, gr, (6, 20),
           [(5, 23, "escalier"), (4, 7, "dalle 1"), (10, 7, "dalle 4"), (11, 9, "portail")])
    from construire_prison import atteignables
    v = Grille(32, 24)
    v.g = [l[:] for l in gr.g]
    v[24, 9] = "O"
    acc = atteignables(v, (21, 13))
    assert (28, 3) in acc, "passerelles : le sommet doit être atteignable"


def temple_sommet():
    """Donjon, salle 4 : la porte scellée (Clé des vents), le Gardien d'ombre et
    l'ancre d'ombre. Fin de la zone."""
    gr = Grille(24, 18, "M")
    gr.mur(1, 8, 22, 8)
    gr[11, 8] = "D"
    for x in (4, 8, 15, 19):
        gr[x, 1] = "j"
    gr[11, 1] = "t"
    gr[11, 3] = "^"
    for (x, y) in ((6, 4), (16, 4), (6, 12), (16, 12)):
        gr[x, y] = "p"
    gr.rect(10, 9, 12, 16, "k")
    gr[2, 16] = "Y"
    gr[19, 14] = "S"
    entete = """
# Monde 1 — Archipel de Brumevent : Donjon 4 — Sommet des Vents (fin)
# PROPOSITION de Claude. La porte scellée s'ouvre avec la Clé des vents.
# Boss : le Gardien d'ombre (et deux brumes). Puis l'ancre d'ombre est détruite.
# piece: Antichambre ; 11 ; 13
# piece: Sanctuaire de l'ancre ; 11 ; 6
lieu: Brumevent — Sommet des Vents
theme ecole
ambiance ames
au_chargement brumevent_sommet_arrivee
entree passerelles 3 16 droite
sortie 2 16 brumevent_temple_passerelles sommet
%s
si_pas ancre_1 rencontre 11 5 gardien brumevent_gardien_vaincu
si ancre_1 tuile 11 3 -
panneau 11 3 bv_ancre
panneau 11 1 bv_inscription_sommet
""" % porte_a_cle("porte_sommet", 11, 8, "Clé des vents", "bv_porte_scellee", "bv_porte_scellee_ouverte")
    EVENEMENTS.append("""== brumevent_gardien_vaincu
dialogue bv_gardien_vaincu
secousse 20
flash
tuile 11 3 -
drapeau ancre_1
dialogue bv_ancre_detruite
cinematique brumevent_vent
dialogue bv_vent_revient
fin_cinematique
dialogue bv_brise
flash
aller brumevent_village fete
""")
    ecrire("brumevent_temple_sommet", entete, gr, (3, 16), [(2, 16, "escalier"), (19, 14, "cristal")])
    from construire_prison import atteignables
    v = Grille(24, 18)
    v.g = [l[:] for l in gr.g]
    v[11, 8] = "O"
    assert (11, 4) in atteignables(v, (3, 16)), "sommet : l'ancre doit être atteignable"


# ---------------------------------------------------------------------------
# v0.15 : « fait plus pour avoir le temps nécessaire » (DidiKaria, 7/12)
# ---------------------------------------------------------------------------
def auberge():
    gr = Grille(18, 12, "m")
    gr[4, 1] = "t"; gr[13, 1] = "t"; gr[7, 1] = "j"; gr[10, 1] = "j"
    gr[8, 11] = "O"; gr[9, 11] = "O"
    gr.rect(6, 5, 11, 8, "k")
    gr.rect(3, 4, 4, 4, "T"); gr.rect(3, 8, 4, 8, "T"); gr.rect(13, 8, 14, 8, "T")
    gr.rect(12, 3, 16, 3, "X")                      # comptoir
    gr[16, 5] = "o"; gr[16, 6] = "o"
    for x in range(1, 4):
        gr[x, 2] = "e"
    gr[1, 9] = "v"; gr[16, 9] = "v"
    entete = """
# Monde 1 — Archipel de Brumevent : 6. Auberge du Vent-Doux
# PROPOSITION de Claude. Quête « La soupe du Vent-Doux » ; énigme e3.
# piece: Auberge du Vent-Doux ; 9 ; 9
lieu: Brumevent — Auberge du Vent-Doux
theme brumevent
entree village 8 10 haut
sortie 8 11 brumevent_village auberge
sortie 9 11 brumevent_village auberge
pnj basile P_HABITANT 14 4 bas evenement bv_aubergiste_ev
pnj client P_HABITANT 5 8 gauche evenement bv_client_ev
panneau 3 4 bv_auberge_table
panneau 2 2 bv_auberge_etagere
panneau 16 5 bv_auberge_tonneaux
panneau 13 8 bv_auberge_table_2
"""
    ecrire("brumevent_auberge", entete, gr, (8, 10), [(8, 11, "sortie"), (14, 4, "aubergiste")])


def maison_pecheur():
    gr = Grille(14, 10, "m")
    gr[3, 1] = "j"; gr[10, 1] = "j"; gr[7, 1] = "t"
    gr[6, 9] = "O"; gr[7, 9] = "O"
    for x in (1, 2, 11, 12):
        gr[x, 2] = "{"
    gr[2, 6] = "L"; gr[2, 7] = "l"
    gr[11, 6] = "c"
    gr.rect(6, 4, 7, 4, "T")
    gr[12, 8] = "o"
    entete = """
# Monde 1 — Archipel de Brumevent : 7. La maison du pêcheur de nuages
# PROPOSITION de Claude.
# piece: Maison du pêcheur ; 7 ; 7
lieu: Brumevent — Maison du pêcheur
theme brumevent
entree village 6 8 haut
sortie 6 9 brumevent_village pecheur
sortie 7 9 brumevent_village pecheur
pnj ventoise P_HABITANT 9 5 gauche evenement bv_ventoise_ev
coffre pecheur 11 6 bv_coffre_pecheur Hameçon des nuages
panneau 1 2 bv_filets
panneau 12 2 bv_filets
panneau 6 4 bv_table_pecheur
panneau 2 6 bv_lit_pecheur
"""
    ecrire("brumevent_maison_pecheur", entete, gr, (6, 8), [(6, 9, "sortie"), (11, 6, "coffre")])


def phare():
    gr = Grille(12, 14, "m")
    gr[5, 13] = "O"; gr[6, 13] = "O"
    gr[2, 1] = "j"; gr[9, 1] = "j"; gr[5, 1] = "q"
    gr.rect(4, 4, 7, 7, "k")
    gr[5, 3] = "s"                                  # le mécanisme de la lanterne
    gr.rect(9, 9, 10, 10, "Y")
    gr[1, 9] = "o"; gr[1, 10] = "o"; gr[2, 11] = "X"
    for y in range(3, 7):
        gr[10, y] = "e"
    entete = """
# Monde 1 — Archipel de Brumevent : 8. Le phare (île du Cercle)
# PROPOSITION de Claude. Quête « La lanterne du phare » ; énigme e6 (plaque).
# piece: Phare ; 6 ; 10
lieu: Brumevent — Phare
theme brumevent
entree quai 5 12 haut
sortie 5 13 brumevent_quai phare
sortie 6 13 brumevent_quai phare
examiner 5 3 bv_lanterne_ev
examiner 5 1 bv_plaque_phare_ev
panneau 9 9 bv_escalier_phare
panneau 10 4 bv_livres_phare
panneau 1 9 bv_huile_phare
"""
    ecrire("brumevent_phare", entete, gr, (5, 12), [(5, 13, "sortie"), (5, 3, "lanterne"), (5, 1, "plaque")])


def jardins():
    gr = ciel(32, 24)
    ile(gr, 9, 12, 8.5, 7.5)                        # jardin bas
    ile(gr, 23, 9, 7.5, 6.5)                        # terrasse haute
    ile(gr, 22, 19, 5, 3)                           # verger
    gr.rect(30, 11, 31, 12, "=")                    # pont vers les îlots
    gr.rect(28, 11, 29, 12, ".")
    gr.rect(16, 11, 16, 11, ".")
    gr.rect(15, 11, 16, 12, "=")                    # passerelle entre les jardins
    gr.rect(21, 15, 22, 16, ":")                    # passerelle vers le verger
    for (x, y) in ((5, 7), (12, 6), (4, 15), (13, 16), (20, 5), (27, 6), (25, 12), (19, 19), (25, 19)):
        gr[x, y] = "a"; gr[x, y + 1] = "A"
    gr[22, 5] = "}"                                 # le cerf-volant de Lili, coincé
    for (x0, y0) in ((6, 10), (10, 13), (21, 8), (24, 10), (2, 12)):
        gr.rect(x0, y0, x0 + 2, y0, "f")
    for (x, y) in ((8, 9), (9, 9), (8, 10), (9, 10)):
        gr[x, y] = "F"
    gr[11, 12] = "s"                                # stèle de l'énigme e9
    gr[4, 11] = "c"
    gr[13, 9] = "g"; gr[20, 11] = "g"
    gr[6, 15] = "("                                 # flocons n°4 et n°5
    gr[24, 20] = "("
    entete = """
# Monde 1 — Archipel de Brumevent : 9. Les Jardins suspendus
# PROPOSITION de Claude. Cerf-volant de Lili, flocons, énigmes e2 et e9, combat.
# piece: Jardin bas ; 9 ; 17
# piece: Terrasse haute ; 24 ; 4
# piece: Verger ; 22 ; 22
lieu: Brumevent — Jardins suspendus
theme brumevent
exterieur
ambiance petales
entree ilots 29 11 gauche
sortie 31 11 brumevent_ilots jardins
sortie 31 12 brumevent_ilots jardins
pnj nino P_HABITANT 12 10 bas evenement bv_nino_ev
examiner 22 5 bv_cerf_volant_ev
si cerf_volant_pris tuile 22 5 .
examiner 6 15 bv_flocon_4
si flocon_4 tuile 6 15 .
examiner 24 20 bv_flocon_5
si flocon_5 tuile 24 20 .
examiner 11 12 bv_stele_jardins_ev
coffre jardins 4 11 bv_coffre_jardins Graine de nuage
panneau 8 9 bv_fontaine_jardins
panneau 13 9 bv_banc_jardins
si ancre_1 si_pas chapeau_3 tuile 23 18 )
examiner 23 18 bv_chapeau_3
rencontre 6 13 corbeau
rencontre 25 8 brume
"""
    ecrire("brumevent_jardins", entete, gr, (29, 11),
           [(31, 11, "pont"), (22, 5, "cerf-volant"), (6, 15, "flocon 4"), (24, 20, "flocon 5"),
            (11, 12, "stèle"), (4, 11, "coffre"), (12, 10, "Nino")])


def grotte():
    gr = Grille(28, 22, ",")
    g = gr
    # parois irrégulières
    for (x0, y0, x1, y1) in ((1, 2, 4, 5), (22, 2, 26, 4), (1, 15, 3, 20), (24, 14, 26, 20), (9, 11, 11, 13),
                             (17, 11, 18, 12)):
        g.rect(x0, y0, x1, y1, "#")
    g.mur(1, 7, 26, 7)                              # paroi entre la grotte et la salle du fond
    g[14, 7] = "D"                                  # porte de l'énigme
    for x in (6, 13, 20):
        g[x, 7] = "q"                               # plaques des échos (côté sud)
    g[14, 20] = "Y"; g[13, 20] = "Y"                # remontée vers les falaises
    g[8, 16] = "1"; g[14, 13] = "2"; g[20, 16] = "3"
    g[3, 10] = "X"; g[23, 9] = "X"; g[22, 9] = "o"
    g[7, 3] = "c"; g[20, 3] = "c"
    g[14, 3] = "s"
    for (x, y) in ((6, 18), (19, 19), (11, 9)):
        g[x, y] = "p"
    entete = """
# Monde 1 — Archipel de Brumevent : 10. Grotte des Échos
# PROPOSITION de Claude. Énigme des échos : les plaques disent « deux, un, trois »,
# mais l'écho répète à l'envers -> l'ordre est 3, 1, 2. Sel de nuage (quête de la soupe).
# piece: Grotte des Échos ; 14 ; 17
# piece: Salle du fond ; 14 ; 5
lieu: Brumevent — Grotte des Échos
ambiance poussiere
entree falaises 14 19 haut
sortie 14 20 brumevent_falaises grotte
sortie 13 20 brumevent_falaises grotte
enigme 312 porte 14 7 ok bv_grotte_ok erreur bv_grotte_erreur
si enigme_brumevent_grotte tuile 14 7 O
panneau 6 7 bv_echo_1
panneau 13 7 bv_echo_2
panneau 20 7 bv_echo_3
coffre grotte_sel 7 3 bv_coffre_sel Sel de nuage
coffre grotte_plume 20 3 bv_coffre_grotte Plume de vent
examiner 14 3 bv_plaque_grotte_ev
rencontre 14 10 chauve
rencontre 21 12 chauve
"""
    ecrire("brumevent_grotte", entete, gr, (14, 19),
           [(14, 20, "sortie"), (8, 16, "interrupteur 1"), (14, 13, "interrupteur 2"),
            (20, 16, "interrupteur 3"), (14, 7, "porte"), (6, 7, "plaque")])
    v = Grille(28, 22)
    v.g = [l[:] for l in gr.g]
    v[14, 7] = "O"
    from construire_prison import atteignables
    acc = atteignables(v, (14, 19))
    for c in ((7, 4), (20, 4), (14, 4)):
        assert c in acc, ("grotte", c)


# ---------------------------------------------------------------------------
# v0.15 : quêtes, énigmes des Ventois et objets à ramasser (événements générés)
# ---------------------------------------------------------------------------
# id, bonne réponse (1 à 4), réponses, salut (sinon), salut après l'ancre (ou None)
ENIGMES = {
    "e1": (3, "5 pommes|6 pommes|7 pommes|9 pommes"),
    "e2": (3, "8 bouts|10 bouts|12 bouts|6 bouts"),
    "e3": (4, "À l'ouest|À l'est|Sur le toit|Nulle part : un coq ne pond pas"),
    "e4": (3, "5 heures|8 heures|9 heures|10 heures"),
    "e5": (2, "4 ponts|6 ponts|8 ponts|12 ponts"),
    "e6": (2, "12 tours|15 tours|20 tours|60 tours"),
    "e7": (2, "6 bols|4 bols|10 bols|Aucun"),
    "e8": (1, "Le vent|Un oiseau|Un nuage|La pluie"),
    "e9": (2, "1 heure|3 heures|9 heures|Un tiers d'heure"),
    "e10": (1, "Des pas|Des pierres|Du temps|Des plumes"),
}


def bloc_enigme(e):
    bonne, reps = ENIGMES[e]
    return """arreter_si choix_%s
dialogue bv_%s_question
choix %s %d %s
dialogue_selon choix_%s bv_%s_bravo bv_enigme_rate
arreter_si_pas choix_%s
""" % (e, e, e, bonne, reps, e, e, e)


def evenements_quetes():
    E = EVENEMENTS
    # énigmes posées par des habitants (salut avant / après l'ancre, puis l'énigme)
    for (ev, salut, e, apres) in (("bv_habitant_a_ev", "bv_habitant_a", "e5", ""),
                                  ("bv_habitant_b_ev", "bv_habitant_b", "e4", ""),
                                  ("bv_nino_ev", None, "e2", ""),
                                  ("bv_client_ev", None, "e3", ""),
                                  ("bv_tobias_ev", "bv_tobias", "e1", "objet Pomme d'altitude\n")):
        tete = ("dialogue_selon ancre_1 %s_apres %s\n" % (salut, salut)) if salut else \
               "dialogue bv_%s\n" % ev[3:-3]
        E.append("== %s\n%s%s%s" % (ev, tete, bloc_enigme(e), apres))
    # énigmes sur des objets (plaques, stèles, girouette)
    for (ev, texte, e) in (("bv_plaque_phare_ev", "bv_plaque_phare", "e6"),
                           ("bv_girouette_ev", "bv_girouette", "e8"),
                           ("bv_stele_jardins_ev", "bv_stele_jardins", "e9"),
                           ("bv_plaque_grotte_ev", "bv_plaque_grotte", "e10")):
        E.append("== %s\ndialogue %s\n%s" % (ev, texte, bloc_enigme(e)))
    E.append("""== bv_ventois_perdu_ev
dialogue_selon moulin_ilots bv_ventois_libre bv_ventois_perdu
""" + bloc_enigme("e7"))
    # flocons de brume (quête du pêcheur)
    pos = {1: (3, 10), 2: (26, 22), 3: (7, 19), 4: (6, 15), 5: (24, 20)}
    for n, (x, y) in pos.items():
        E.append("""== bv_flocon_%d
arreter_si flocon_%d
tuile %d %d .
drapeau flocon_%d
dialogue bv_flocon_pris
""" % (n, n, x, y, n))
    # chapeaux de Firmin (après l'ancre : le vent les a emportés)
    pos = {1: (14, 12), 2: (10, 16), 3: (23, 18)}
    for n, (x, y) in pos.items():
        E.append("""== bv_chapeau_%d
si ancre_1
si_pas chapeau_%d
tuile %d %d .
drapeau chapeau_%d
objet Chapeau de Firmin
dialogue bv_chapeau_pris
""" % (n, n, x, y, n))
    E.append("""== bv_doyenne_ev
dialogue_selon ancre_1 bv_doyenne_apres bv_doyenne
arreter_si medaille_vents
dialogue bv_doyenne_enigmes
arreter_si_moins choix_e 10
dialogue bv_doyenne_medaille
objet Médaille des Quatre Vents
drapeau medaille_vents

== bv_lili_ev
dialogue_selon quete_lili bv_lili_merci bv_lili
arreter_si quete_lili
arreter_si_pas_objet Cerf-volant de Lili
retirer_objet Cerf-volant de Lili
dialogue bv_lili_rendu
objet Ruban porte-bonheur
drapeau quete_lili

== bv_cerf_volant_ev
arreter_si cerf_volant_pris
dialogue bv_cerf_volant_trouve
tuile 22 5 .
objet Cerf-volant de Lili
drapeau cerf_volant_pris

== bv_pecheur_ev
dialogue_selon ancre_1 bv_pecheur_apres bv_pecheur
arreter_si quete_flocons
dialogue bv_pecheur_quete
arreter_si_moins flocon_ 5
dialogue bv_pecheur_rendu
objet Mèche de laine de brume
drapeau quete_flocons

== bv_ventoise_ev
dialogue_selon quete_flocons bv_ventoise_apres bv_ventoise

== bv_phare_ev
dialogue_selon vu_phare bv_phare_salut bv_phare
drapeau vu_phare
dialogue_selon quete_lanterne bv_phare_merci bv_phare_quete

== bv_lanterne_ev
dialogue_selon quete_lanterne bv_lanterne_allumee bv_lanterne_eteinte
arreter_si quete_lanterne
arreter_si_pas_objet Mèche de laine de brume
retirer_objet Mèche de laine de brume
dialogue bv_lanterne_rallumee
flash
objet Longue-vue du phare
drapeau quete_lanterne

== bv_aubergiste_ev
dialogue_selon quete_soupe bv_basile_merci bv_basile
arreter_si quete_soupe
arreter_si_pas_objet Pomme d'altitude
arreter_si_pas_objet Sel de nuage
arreter_si_pas_objet Herbe des falaises
retirer_objet Pomme d'altitude
retirer_objet Sel de nuage
retirer_objet Herbe des falaises
dialogue bv_basile_soupe
objet Soupe du Vent-Doux
drapeau quete_soupe

== bv_herbe_falaises
arreter_si herbe_prise
dialogue bv_herbe_trouvee
objet Herbe des falaises
drapeau herbe_prise

== bv_firmin_ev
dialogue_selon ancre_1 bv_firmin_apres bv_firmin
arreter_si_pas ancre_1
arreter_si quete_chapeaux
arreter_si_moins chapeau_ 3
retirer_objet Chapeau de Firmin
retirer_objet Chapeau de Firmin
retirer_objet Chapeau de Firmin
dialogue bv_firmin_chapeaux
objet Carte des vents
drapeau quete_chapeaux

== combat_brumevent
dialogue bv_combat_gagne
""")


# ---------------------------------------------------------------------------
# v0.18 : 15 zones par monde (DidiKaria, 7/12)
# ---------------------------------------------------------------------------
def recif():
    gr = ciel(30, 22)
    ile(gr, 26, 11, 3.5, 3)                         # îlot d'arrivée (est)
    ile(gr, 16, 6, 4, 3)
    ile(gr, 15, 16, 4.5, 3)
    ile(gr, 4, 10, 3.5, 3.5)                        # îlot de l'œuf
    gr.rect(28, 11, 29, 12, "=")
    gr.rect(20, 7, 22, 7, "="); gr.rect(22, 7, 22, 9, ":"); gr[23, 9] = "="
    gr.rect(20, 15, 22, 15, "="); gr.rect(22, 13, 22, 15, ":"); gr[23, 13] = "="
    gr[13, 16] = "@"; gr[6, 11] = "@"               # portail de Kaël vers l'îlot de l'œuf
    gr[17, 5] = "c"; gr[3, 9] = "c"
    gr[5, 8] = "("                                  # (décor) touffe de brume
    gr[5, 8] = "."
    gr[16, 17] = "s"
    entete = """
# Monde 1 — Archipel de Brumevent : 14. Le Récif des nuages
# PROPOSITION de Claude. Îlots, portail de Kaël, l'Œuf de nuage (quête du Nid).
# piece: Récif des nuages ; 22 ; 20
# piece: Îlot de l'œuf ; 4 ; 15
lieu: Brumevent — Récif des nuages
theme brumevent
exterieur
ambiance petales
entree quai 27 11 gauche
sortie 29 11 brumevent_quai recif
sortie 29 12 brumevent_quai recif
portail p4 13 16
portail p4 6 11
si portail_p4 tuile 13 16 &
si portail_p4 tuile 6 11 &
coffre recif_1 17 5 bv_coffre_recif Baie de brume
examiner 3 9 bv_oeuf_ev
si oeuf_pris tuile 3 9 .
panneau 16 17 bv_stele_recif
rencontre 15 6 corbeau
rencontre 16 15 brume
"""
    ecrire("brumevent_recif", entete, gr, (27, 11), [(17, 5, "coffre"), (13, 16, "portail")])
    acc = atteignables(gr, (6, 12))
    assert any(c in acc for c in ((3, 10), (2, 9), (4, 9), (3, 8))), "récif : l'œuf"


def nid():
    gr = ciel(28, 22)
    ile(gr, 12, 12, 11, 8)
    gr.rect(23, 12, 27, 13, ",")
    gr.rect(5, 5, 9, 8, "b")                        # le grand nid (branchages)
    gr.rect(6, 6, 8, 7, ",")
    gr[7, 6] = "s"                                  # l'oiseau de pierre ? non : statue du nid
    for (x, y) in ((15, 6), (18, 16), (6, 16), (20, 9)):
        gr[x, y] = "a"; gr[x, y + 1] = "A"
    gr[4, 13] = "c"; gr[16, 18] = "c"
    gr[13, 8] = "%"; gr[14, 8] = "%"
    entete = """
# Monde 1 — Archipel de Brumevent : 15. Le Nid des grands oiseaux
# PROPOSITION de Claude. Rapporter l'Œuf de nuage au nid ; combat difficile.
# piece: Grand nid ; 7 ; 3
# piece: Sommet des falaises ; 13 ; 17
lieu: Brumevent — Nid des grands oiseaux
theme brumevent
exterieur
ambiance petales
entree falaises 26 12 gauche
sortie 27 12 brumevent_falaises nid
sortie 27 13 brumevent_falaises nid
examiner 7 6 bv_nid_ev
coffre nid_1 4 13 bv_coffre_nid Plume de vent
coffre nid_2 16 18 bv_coffre_nid_2 Graine de nuage
panneau 13 8 bv_courant_nid
rencontre 12 12 temple
rencontre 18 6 corbeau
"""
    ecrire("brumevent_nid", entete, gr, (26, 12), [(4, 13, "coffre"), (6, 8, "nid")])


def evenements_v018():
    EVENEMENTS.append("""== bv_oeuf_ev
arreter_si oeuf_pris
dialogue bv_oeuf_trouve
tuile 3 9 .
objet Œuf de nuage
drapeau oeuf_pris

== bv_nid_ev
dialogue_selon quete_nid bv_nid_merci bv_nid
arreter_si quete_nid
arreter_si_pas_objet Œuf de nuage
retirer_objet Œuf de nuage
dialogue bv_nid_rendu
objet Plume de vent
objet Plume de vent
objet Graine de nuage
drapeau quete_nid
""")


if __name__ == "__main__":
    quai(); village(); ilots(); falaises(); temple()
    auberge(); maison_pecheur(); phare(); jardins(); grotte()
    temple_courants(); temple_passerelles(); temple_sommet()
    recif(); nid(); evenements_v018()
    evenements_quetes()
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cartes",
                     "evenements.txt")
    s = open(p, encoding="utf-8").read()
    debut = "# === Monde 1 : Archipel de Brumevent (généré par outils/construire_brumevent.py) ==="
    fin = "# === fin du monde 1 (généré) ==="
    if debut in s:
        s = s[:s.index(debut)] + s[s.index(fin) + len(fin):].lstrip("\n")
    s = s.rstrip("\n") + "\n\n" + debut + "\n" + "\n".join(EVENEMENTS) + fin + "\n"
    open(p, "w", encoding="utf-8").write(s)
    print("événements du monde 1 :", len(EVENEMENTS))
