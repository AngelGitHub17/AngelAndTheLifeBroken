#!/usr/bin/env python3
"""Chapitre 2 — DIMENSION 5 : le Seuil Blanc (cartes/dim5_*.txt), 30 cartes. Fin du chapitre 2.

De DidiKaria (conception/chapitre2.md) : à la fin du chapitre, on récupère Chaos, qui révèle qu'un
autre de ses frères, LÉO (« un autre Léo », pas l'élève), connaîtrait un sort de résurrection qui
pourrait ramener Angel. Fiche de Chaos : il rejoint l'équipe et devient jouable après le chapitre 2.
Thème validé : un vide blanc, au bord du royaume ancien (on aperçoit sa porte sans la franchir).
PROPOSITION (le reste) : Lumen, la gardienne du Seuil ; les miroirs de souvenirs (des moments de
ce chapitre, vus par Chaos) ; les fragments à pousser ; la grande stèle des quatre portes ; les
épreuves ; le combat contre Chaos ; l'Emprise de Nox (une forme née de la magie de Nox) qui sort
de Chaos ; le retour à la maison d'Angel.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from dimension_commun import terrain, orner, pont_cond  # noqa: E402
from construire_sources import sokoban  # noqa: E402

M = {"prefixe": "dim5_", "titre": "Chapitre 2 — Dimension 5", "lieu": "Seuil Blanc",
     "outil": "construire_dimension5.py", "ambiance": "poussiere"}
T = "seuil"
CARTES = []
EVENTS_PORTES = []


def C(court, num, titre, lieu, w=26, h=20, iles=None):
    c = Carte(M, court, num, titre, lieu, w, h, T, fond=",", bord=None)
    c.iles = iles or [(w // 2, h // 2, w // 2 - 2, h // 2 - 2, True)]
    c.village, c.ponts_cond = False, []
    c.choix_decor = "AAaahrlp"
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


seuil = C("seuil", 1, "Le Seuil", "Seuil")
grand_blanc = C("grand_blanc", 2, "Le Grand Blanc", "Grand Blanc", 28, 16, [(7, 8, 5, 5, True), (21, 8, 5, 5, True)])
s_hall = C("souvenir_hall", 3, "Le Premier Souvenir", "Premier Souvenir")
lumen = C("halte_lumen", 4, "La Halte de Lumen", "Halte de Lumen")
sentinelles = C("sentinelles", 5, "Les Sentinelles brisées", "Sentinelles brisées", 28, 18)
carrefour = C("carrefour", 6, "Le Carrefour des portes", "Carrefour des portes", 30, 22)
s_fiole = C("souvenir_fiole", 7, "Le Souvenir de la fiole", "Souvenir de la fiole", 24, 18)
s_bague = C("souvenir_bague", 8, "Le Souvenir de la bague", "Souvenir de la bague", 24, 18)
s_voix = C("souvenir_voix", 9, "Le Souvenir de la voix", "Souvenir de la voix", 24, 18)
jardin = C("jardin_blanc", 10, "Le Jardin blanc", "Jardin blanc", 26, 18)
frag_1 = C("fragments_1", 11, "Le Pont des fragments I", "Pont des fragments I", 24, 18)
frag_2 = C("fragments_2", 12, "Le Pont des fragments II", "Pont des fragments II", 24, 18)
eclats = C("eclats", 13, "La Salle des éclats", "Salle des éclats", 26, 20, [(13, 5, 9, 3, True), (13, 14, 9, 4, True)])
lampes = C("lampes", 14, "Les Lampes éteintes", "Lampes éteintes", 26, 18)
source = C("source_blanche", 15, "La Source blanche", "Source blanche", 26, 18)
abime = C("abime_blanc", 16, "L'Abîme blanc", "Abîme blanc", 26, 20, [(7, 10, 5, 7, True), (20, 10, 5, 7, False)])
ombre = C("ombre_blanche", 17, "L'Ombre dans le blanc", "Ombre dans le blanc")
tempete = C("tempete", 18, "La Tempête violette", "Tempête violette", 28, 18)
gardiens = C("gardiens", 19, "Les Gardiens corrompus", "Gardiens corrompus", 28, 18)
stele = C("grande_stele", 20, "La Grande Stèle", "Grande Stèle", 26, 18)
couloir = C("couloir_memoire", 21, "Le Couloir de mémoire", "Couloir de mémoire", 30, 16, [(15, 8, 13, 5, True)])
marches_1 = C("marches_blanches", 22, "Les Marches blanches", "Marches blanches")
marches_2 = C("marches_hautes", 23, "Les Marches hautes", "Marches hautes")
belvedere = C("belvedere_royaume", 24, "Le Belvédère du Royaume", "Belvédère du Royaume", 28, 20)
avant = C("avant_porte", 25, "L'Avant-porte", "Avant-porte")
porte_r = C("porte_royaume", 26, "La Porte du Royaume ancien", "Porte du Royaume ancien", 28, 20)
parvis = C("parvis_final", 27, "Le Parvis blanc", "Parvis blanc")
cercle = C("cercle", 28, "Le Cercle", "Cercle", 28, 20)
emprise = C("emprise", 29, "Le Cœur de l'Emprise", "Cœur de l'Emprise", 28, 22)
retour = C("retour", 30, "Le Chemin du retour", "Chemin du retour", 26, 20)

relier(seuil, "E", 9, grand_blanc, "O", 7)
relier(grand_blanc, "E", 7, s_hall, "O", 9)
relier(s_hall, "S", 12, lumen, "N", 12)
relier(lumen, "E", 9, sentinelles, "O", 8)
relier(sentinelles, "E", 8, carrefour, "O", 10)
relier(carrefour, "N", 14, s_fiole, "S", 11)
relier(s_fiole, "E", 8, s_bague, "O", 8)
relier(s_bague, "E", 8, s_voix, "O", 8)
relier(carrefour, "S", 14, jardin, "N", 12)
relier(jardin, "E", 8, frag_1, "O", 8)
relier(jardin, "O", 8, frag_2, "E", 8)
relier(carrefour, "E", 10, eclats, "O", 13)
relier(eclats, "S", 12, lampes, "N", 12)
relier(lampes, "E", 8, source, "O", 8)
relier(source, "E", 8, abime, "O", 9)
relier(abime, "E", 9, ombre, "O", 9)
relier(ombre, "N", 12, tempete, "S", 13)
relier(tempete, "E", 8, gardiens, "O", 8)
relier(gardiens, "E", 8, stele, "O", 8)
relier(stele, "N", 12, couloir, "S", 14, larg=1)
relier(couloir, "E", 7, marches_1, "O", 9)
relier(marches_1, "N", 12, marches_2, "S", 12)
relier(marches_2, "N", 12, belvedere, "S", 13)
relier(belvedere, "E", 9, avant, "O", 9)
relier(avant, "N", 12, porte_r, "S", 13)
relier(porte_r, "E", 9, parvis, "O", 9)
relier(parvis, "N", 12, cercle, "S", 13)
relier(cercle, "N", 13, emprise, "S", 13)

gate(eclats, "S", 12, "roc_d5roc")
gate(lampes, "E", 8, "brasero_d5feu")
gate(source, "E", 8, "source_d5src")
gate(ombre, "N", 12, "ombre_d5om")
gate(tempete, "E", 8, "egide_d5eg")
gate(gardiens, "E", 8, "provoc_d5pv")
gate(porte_r, "E", 9, "seuil_ok")
gate(cercle, "N", 13, "d5_chaos_combat")
pont_cond(abime, (13, 10), (14, 10), "jamais_d5", "=")

for _c in CARTES:
    terrain(_c)


# --- les ponts de fragments : on pousse les fragments sur leurs marques ---------------------------
def fragments(c, paires, nom):
    for y in range(2, c.h - 2):
        for x in range(2, c.w - 2):
            c[x, y] = ","
    for (ex, ey, sx, sy) in paires:
        c[ex, ey] = "0"; c[sx, sy] = "9"
        c.voir(sx, sy, "marque")
    c.l("plaques %s d5_%s_ev" % (nom, nom), "sol_rocher ,",
        "si plaques_%s remplacer 9 !" % nom, "si plaques_%s remplacer 0 ," % nom)
    c[2, 2] = "p"
    c.l("panneau 2 2 d5_note_fragments")
    assert sokoban(c.gr, c.depart, c.nom), c.nom
    ev("== d5_%s_ev\nflash\nsecousse 10\ndialogue d5_fragments_ok" % nom)


fragments(frag_1, [(8, 6, 8, 3), (14, 9, 18, 9), (11, 12, 11, 15)], "f1")
fragments(frag_2, [(15, 6, 15, 3), (9, 9, 5, 9), (12, 12, 12, 15)], "f2")

# --- la grande stèle : les quatre portes, dans l'ordre où on les a franchies ----------------------
y = stele.h - 5
for k, (nom_porte) in enumerate(("foret", "geant", "archipel", "desert")):
    x = 6 + 4 * k
    stele[x, y] = str(k + 1)
    for (a, b) in ((x - 1, y), (x + 1, y), (x - 1, y + 1), (x, y + 1), (x + 1, y + 1)):
        stele[a, b] = "~"
    stele[x, y - 1] = ","
    stele.voir(x, y - 1, "levier %d" % (k + 1))
    stele[x, 4] = "p"
    stele.l("panneau %d 4 d5_porte_%s" % (x, nom_porte))
    stele.voir(x, 5, "stèle")
stele[12, 1] = "D"
stele.ouvrir.append((12, 1, "O"))
stele.l("enigme 3142 porte 12 1 ok d5_stele_ok erreur d5_stele_erreur", "si enigme_dim5_grande_stele tuile 12 1 O")
stele[3, 6] = "Z"
stele.l("panneau 3 6 d5_grande_stele")

# --- les souvenirs (miroirs) ----------------------------------------------------------------------
for c, t in ((s_hall, "d5_miroir_hall"), (s_fiole, "d5_miroir_fiole"), (s_bague, "d5_miroir_bague"),
             (s_voix, "d5_miroir_voix")):
    c[c.w // 2, 5] = "n"
    c.l("panneau %d 5 %s" % (c.w // 2, t))
    c.voir(c.w // 2, 6, "miroir")

# --- placements ------------------------------------------------------------------------------------
seuil.entree("veilleuse", 13, 10, "haut")
seuil.depart = (13, 10)
seuil.debut.append("au_chargement d5_arrivee")
seuil.l("si_pas d5_arrivee_vue pnj chaos P_CHAOS 13 5 bas parler d5_chaos_parle")
grand_blanc.l("rencontre 20 6 d5_souvenirs")
s_hall.debut.append("au_chargement d5_hall_ev")
lumen.l("pnj lumen P_HABITANT 15 8 bas parler d5_lumen_parle")
lumen.debut.append("au_chargement d5_lumen_ev")
sentinelles.l("rencontre 20 12 d5_gardiens")
for (x, y) in ((6, 5), (11, 4), (18, 4), (23, 5)):
    carrefour[x, y] = "p"
    carrefour.voir(x, y + 1, "cadre")
carrefour.l("panneau 6 5 d5_cadre", "panneau 23 5 d5_cadre")
carrefour.debut.append("au_chargement d5_carrefour_ev")
carrefour.l("rencontre 22 16 d5_souvenirs")
s_voix.l("coffre d5_c_voix 20 10 d5_coffre Larme de lumière")
s_voix[20, 10] = "c"
s_voix.voir(20, 10, "coffre")
jardin.l("coffre d5_c_jardin 20 11 d5_coffre Larme de lumière", "rencontre 8 12 d5_souvenirs")
jardin[20, 11] = "c"
jardin.voir(20, 11, "coffre")
eclats[13, 8] = "v"
epreuve(eclats, "roc d5roc 13 8 d5_roc", "d5_roc", "roc_d5roc", "d5_roc_ok")
eclats.l("si roc_d5roc tuile 13 8 ,")
eclats.ouvrir.append((13, 8, ","))
eclats.voir(13, 7, "cristal violet")
lampes[18, 6] = "<"
epreuve(lampes, "brasero d5feu 18 6 d5_feu", "d5_feu", "brasero_d5feu", "d5_feu_ok")
lampes.l("si brasero_d5feu tuile 18 6 >")
lampes.voir(18, 7, "lampe")
lampes.l("rencontre 8 12 d5_mix")
source[11, 7] = "{"
epreuve(source, "source d5src 11 7 d5_source", "d5_source", "source_d5src", "d5_source_ok")
source.voir(11, 8, "source")
abime[10, 10] = "@"; abime[17, 10] = "@"
abime.l("portail d5p 10 10", "portail d5p 17 10", "si portail_d5p tuile 10 10 &", "si portail_d5p tuile 17 10 &")
abime.voir(10, 10, "portail"); abime.voir(17, 10, "portail")
epreuve(ombre, "ombre d5om 9 9 d5_ombre", "d5_ombre", "ombre_d5om", "d5_ombre_ok")
ombre.voir(9, 10, "ombre")
tempete[18, 9] = "{"
epreuve(tempete, "egide d5eg 18 9 d5_egide", "d5_egide", "egide_d5eg", "d5_egide_ok")
tempete.voir(17, 9, "pupitre")
tempete.l("rencontre 8 6 d5_mix")
gardiens[20, 9] = "v"
epreuve(gardiens, "provoc d5pv 20 9 d5_provoc", "d5_provoc", "provoc_d5pv", "d5_provoc_ok")
gardiens.l("si provoc_d5pv tuile 20 9 ,")
gardiens.ouvrir.append((20, 9, ","))
gardiens.voir(19, 9, "gardien")
couloir.l("rencontre 22 8 d5_gardiens")
marches_1.l("rencontre 13 6 d5_mix")
marches_2.l("rencontre 8 12 d5_souvenirs", "rencontre 19 7 d5_gardiens")
belvedere[14, 4] = "Z"
belvedere.l("panneau 14 4 d5_porte_lointaine")
belvedere.voir(14, 5, "porte du royaume")
belvedere.debut.append("au_chargement d5_belvedere_ev")
avant.l("rencontre 13 6 d5_mix")
porte_r[13, 4] = "Z"
porte_r.l("examiner 13 4 d5_porte_royaume_ev")
porte_r.voir(13, 5, "porte du royaume")
porte_r.debut.append("au_chargement d5_porte_ev")
parvis.l("rencontre 18 12 d5_gardiens")
cercle.debut.append("au_chargement d5_cercle_ev")
cercle.l("si_pas d5_chaos_combat pnj chaos P_CHAOS 14 6 bas parler d5_chaos_parle",
         "si_pas d5_chaos_combat rencontre 14 8 chaos_d5 d5_apres_chaos")
emprise[14, 4] = "v"
emprise.l("si_pas d5_emprise_vaincue rencontre 14 10 d5_emprise d5_apres_emprise")
emprise.debut.append("au_chargement d5_emprise_ev")
retour.entree("liberation", 13, 14, "haut")
retour.depart = (13, 14)
retour[13, 5] = "Y"
retour.l("sortie 13 5 manoir_hall chapitre2_fin", "pnj lumen P_HABITANT 17 9 gauche parler d5_lumen_fin")
retour.voir(13, 5, "porte vers la maison")
retour.debut.append("au_chargement d5_retour_ev")

# =============================================================================
# Événements
# =============================================================================
def une_fois(nom, scene, avant=""):
    ev("== %s\n%ssi_pas vu_%s\nattendre 10\ndialogue %s\ndrapeau vu_%s" % (nom, avant, nom, scene, nom))


ev("""== d5_arrivee
sort P_CHAOS violet
si_pas d5_arrivee_vue
attendre 20
cinematique seuil_vue
dialogue d5_arrivee
fin_cinematique
dialogue d5_chaos_1
flash
cacher chaos
drapeau d5_arrivee_vue
sauvegarder""")
for (nom, scene) in (("d5_hall_ev", "d5_hall"), ("d5_lumen_ev", "d5_lumen"), ("d5_carrefour_ev", "d5_carrefour"),
                     ("d5_belvedere_ev", "d5_belvedere"), ("d5_porte_ev", "d5_porte")):
    une_fois(nom, scene)
une_fois("d5_cercle_ev", "d5_cercle", avant="sort P_CHAOS violet\n")
une_fois("d5_emprise_ev", "d5_emprise_arrivee")
ev("""== d5_porte_royaume_ev
dialogue d5_porte_royaume
arreter_si_pas plaques_f1
arreter_si_pas plaques_f2
arreter_si_pas enigme_dim5_grande_stele
arreter_si seuil_ok
drapeau seuil_ok
dialogue d5_seuil_ok
%s""")
ev("""== d5_apres_chaos
drapeau d5_chaos_combat
sort P_CHAOS violet
dialogue d5_chaos_bague
cinematique chaos_controle
dialogue d5_chaos_lutte
fin_cinematique
dialogue d5_chaos_emprise
cacher chaos
@@CERCLE@@sauvegarder""")
ev("""== d5_apres_emprise
drapeau d5_emprise_vaincue
dialogue d5_emprise_vaincue
fin_sort P_CHAOS
cinematique chaos_libere
dialogue d5_chaos_libre
fin_cinematique
dialogue d5_retrouvailles
groupe_ajouter P_CHAOS
drapeau chaos_rejoint
sauvegarder
aller dim5_retour liberation""")
ev("""== d5_retour_ev
si_pas d5_revelation
attendre 20
dialogue d5_revelation
drapeau d5_revelation
drapeau chapitre_2_fini
cinematique fin_chapitre_2
dialogue d5_fin_chapitre
fin_cinematique
sauvegarder""")

if __name__ == "__main__":
    import monde
    for (ev_id, drapeau, c, scene) in EVENTS_PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, scene))
    ouvre_cercle = "".join("tuile %d %d %s\n" % xyc for xyc in cercle.ponts_resolus.get("d5_chaos_combat", []))
    ouvre_porte = "".join("tuile %d %d %s\n" % xyc for xyc in porte_r.ponts_resolus.get("seuil_ok", []))
    monde.EVENEMENTS[:] = [e.replace("@@CERCLE@@", ouvre_cercle).replace("dialogue d5_seuil_ok\n%s", "dialogue d5_seuil_ok\n" + ouvre_porte.rstrip("\n"))
                           for e in monde.EVENEMENTS]
    # la porte : les deux ponts de fragments, la stèle (vérifié aussi en entrant)
    for (x, y, ch) in porte_r.ponts_resolus["seuil_ok"]:
        porte_r.L = [l for l in porte_r.L if l != "si seuil_ok tuile %d %d %s" % (x, y, ch)]
        porte_r.l("si plaques_f1 si plaques_f2 si enigme_dim5_grande_stele tuile %d %d %s" % (x, y, ch))
    for c in CARTES:
        if c not in (frag_1, frag_2):
            orner(c)
        else:
            c.tailler()
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(24, "Dimension 5", M["outil"])
    print("dimension 5 :", n, "cartes")
