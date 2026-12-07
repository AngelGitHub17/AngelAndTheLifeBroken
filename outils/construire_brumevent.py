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
from construire_prison import Grille, ecrire, BLOQUANT  # noqa: E402

BLOQUANT.update(set("dgGAaFjJLlTnrzvuoiyQ_%@&$*^-ZIUWV"))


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
    for (x, y) in ((5, 6), (17, 5)):
        gr[x, y] = "s"
    gr[6, 4] = "p"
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
sortie 25 9 brumevent_village quai
sortie 25 10 brumevent_village quai
# APERÇU depuis la Zone de test uniquement : la petite rune de l'ouest y ramène
si demo_intro tuile 3 8 R
si demo_intro sortie 3 8 demo brumevent
si_pas ancre_1 pnj phare P_HABITANT 15 8 gauche parler bv_phare
si ancre_1 pnj phare P_HABITANT 15 8 gauche parler bv_phare_apres
panneau 5 6 bv_longue_vue
panneau 17 5 bv_borne
panneau 6 4 bv_phare_lanterne
panneau 8 13 bv_banc_quai
"""
    ecrire("brumevent_quai", entete, gr, (10, 11), [(25, 9, "pont"), (5, 6, "longue-vue")])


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
    lignes = []
    for (i, x, y, d, sc) in pnjs:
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
si ancre_1 si_pas brumevent_fete_vue au_chargement brumevent_fete
%s
panneau 7 8 bv_porte_doyenne
panneau 6 20 bv_porte_auberge
panneau 23 20 bv_porte_pecheur
panneau 10 24 bv_porte_petite
panneau 11 11 bv_etal_fruits
panneau 12 11 bv_etal_fruits
panneau 19 11 bv_etal_cerfs_volants
panneau 12 17 bv_puits
panneau 13 13 bv_girouette
panneau 24 4 bv_moulin_haut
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
pnj perdu P_HABITANT 17 10 bas parler bv_ventois_perdu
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
    gr = Grille(26, 22, "M")
    gr.mur(1, 9, 24, 9)
    gr[12, 9] = "K"; gr[13, 9] = "#"
    for x in (4, 8, 17, 21):
        gr[x, 1] = "j"
    gr[12, 1] = "t"; gr[13, 1] = "t"
    gr[12, 4] = "^"                                 # l'ancre d'ombre
    gr.rect(11, 10, 14, 20, "k")
    for (x, y) in ((4, 12), (21, 12), (4, 18), (21, 18)):
        gr[x, y] = "s"                              # les quatre vents
    for (x, y) in ((7, 15), (18, 15), (7, 4), (18, 4)):
        gr[x, y] = "p"
    gr[12, 21] = "O"; gr[13, 21] = "O"
    gr[2, 10] = "v"; gr[23, 10] = "v"
    entete = """
# Monde 1 — Archipel de Brumevent : 5. Le Temple des Quatre Vents
# PROPOSITION de Claude. Énigme : la porte à code (l'âge des vents, du plus jeune
# au plus vieux : Sud 1, Est 2, Ouest 4, Nord 7 -> 1247). Puis l'ancre d'ombre.
# piece: Sanctuaire (ancre d'ombre) ; 12 ; 3
# piece: Salle des Quatre Vents ; 12 ; 15
lieu: Brumevent — Temple des Quatre Vents
theme ecole
ambiance ames
au_chargement brumevent_temple_arrivee
entree falaises 12 20 haut
sortie 12 21 brumevent_falaises temple
sortie 13 21 brumevent_falaises temple
porte_code 12 9 1247 bv_porte_temple brumevent_porte_temple
si temple_ouvert tuile 12 9 O
panneau 4 12 bv_vent_nord
panneau 21 12 bv_vent_est
panneau 4 18 bv_vent_ouest
panneau 21 18 bv_vent_sud
panneau 12 1 bv_inscription_temple
si_pas ancre_1 ennemi 12 6 40 Gardien d'ombre
ennemi_vaincu brumevent_gardien_vaincu
si ancre_1 tuile 12 4 -
panneau 12 4 bv_ancre
"""
    EVENEMENTS.append("""== brumevent_porte_temple
tuile 12 9 O
drapeau temple_ouvert
dialogue bv_porte_temple_ouverte

== brumevent_gardien_vaincu
dialogue bv_gardien_vaincu
secousse 20
flash
tuile 12 4 -
drapeau ancre_1
dialogue bv_ancre_detruite
flash
aller brumevent_village fete
""")
    ecrire("brumevent_temple", entete, gr, (12, 20),
           [(12, 21, "sortie"), (12, 9, "porte"), (4, 12, "statue"), (21, 18, "statue")])
    v = Grille(26, 22)
    v.g = [l[:] for l in gr.g]
    v[12, 9] = "O"
    from construire_prison import atteignables
    acc = atteignables(v, (12, 20))
    assert (12, 5) in acc and (12, 6) in acc, "temple : l'ancre doit être atteignable"


if __name__ == "__main__":
    quai(); village(); ilots(); falaises(); temple()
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
