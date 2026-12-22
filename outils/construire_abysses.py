#!/usr/bin/env python3
"""Chapitre 3 — ouverture et MONDE 1 : les Abysses de Corail (cartes/abysses_*.txt), 30 cartes.

De DidiKaria (16/12/2026) : chapitre 3 « Le sort interdit » ; Léo, le frère d'Angel et de Chaos
(fiche personnages/12-leo.md), a été enlevé par Nox et enfermé dans une prison que Nox contrôle
(différente de la prison des âmes) ; on traverse 6 nouveaux mondes (30 cartes chacun) pour le
retrouver ; prison de 70 cartes ; validé : les 6 thèmes, « la Geôle d'Obsidienne » et ses 6 clés
(une par monde). Fiche de Léo : il peut parler en silence à ses frères (lien mental).
PROPOSITION (le reste) : Léo appelle Chaos par le lien mental ; la machine du laboratoire de la
maison d'Angel ouvre la route ; Nacrelle, la cité sous la Grande Bulle ; Calen le Souffleur ;
la première clé, plantée par Nox dans la Perle du temple, vide la Bulle ; boss la Murène d'ombre.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from dimension_commun import terrain, orner, pont_cond  # noqa: E402
from construire_sources import sokoban  # noqa: E402

M = {"prefixe": "abysses_", "titre": "Chapitre 3 — Monde 1", "lieu": "Abysses de Corail",
     "outil": "construire_abysses.py", "ambiance": "poussiere"}
T = "abysses"
CARTES = []
EVENTS_PORTES = []


def C(court, num, titre, lieu, w=26, h=20, iles=None, village=False):
    c = Carte(M, court, num, titre, lieu, w, h, T, fond=",", bord=None)
    c.iles = iles or [(w // 2, h // 2, w // 2 - 2, h // 2 - 2, True)]
    c.village, c.ponts_cond = village, []
    c.choix_decor = "AAaarWGn" if not village else "Aal<n"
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


# ---------------------------------------------------------------------------
# Les 30 cartes
# ---------------------------------------------------------------------------
recif = C("recif", 1, "Le Récif d'arrivée", "Récif d'arrivée")
algues = C("champ_algues", 2, "Le Champ d'algues", "Champ d'algues", 28, 16, [(7, 8, 5, 5, True), (20, 8, 6, 5, True)])
portes = C("portes_bulle", 3, "Les Portes de la Bulle", "Portes de la Bulle")
place = C("place", 4, "La Place de Nacrelle", "Place de Nacrelle", 30, 22, village=True)
coquilles = C("quartier_coquilles", 5, "Le Quartier des Coquilles", "Quartier des Coquilles", 28, 18, village=True)
marche = C("marche_perles", 6, "Le Marché aux perles", "Marché aux perles", 26, 18, village=True)
calen = C("maison_souffleur", 7, "La Maison du Souffleur", "Maison du Souffleur", 24, 18, village=True)
port = C("port_epaves", 8, "Le Port des épaves", "Port des épaves", 28, 18)
pont_epave = C("epave_pont", 9, "La Grande Épave — le pont", "Grande Épave, le pont", 26, 18)
cale = C("epave_cale", 10, "La Grande Épave — la cale", "Grande Épave, la cale", 24, 18)
jardins = C("jardins_corail", 11, "Les Jardins de corail", "Jardins de corail", 28, 18)
grotte = C("grotte_meduses", 12, "La Grotte aux méduses", "Grotte aux méduses", 26, 18)
fosse = C("bord_fosse", 13, "Le Bord de la Fosse", "Bord de la Fosse", 28, 16, [(14, 8, 12, 5, True)])
courants = C("courants", 14, "Les Courants", "Courants", 26, 20, [(7, 10, 5, 7, True), (20, 10, 5, 7, False)])
varech = C("foret_varech", 15, "La Forêt de varech", "Forêt de varech", 28, 18)
bassin = C("bassin_soins", 16, "Le Bassin des soins", "Bassin des soins", 26, 18)
ruines = C("ruines_englouties", 17, "Les Ruines englouties", "Ruines englouties", 30, 20)
echos = C("salle_echos", 18, "La Salle des échos", "Salle des échos", 26, 18)
arche = C("arche_nacre", 19, "L'Arche de nacre", "Arche de nacre", 26, 20, [(13, 5, 9, 3, True), (13, 14, 9, 4, True)])
ombres = C("ombres_recif", 20, "Les Ombres du récif", "Ombres du récif")
perles = C("jardin_perles", 21, "Le Jardin des perles", "Jardin des perles", 24, 18)
tourbillon = C("tourbillon", 22, "Le Tourbillon", "Tourbillon", 28, 18)
sentinelles = C("sentinelles", 23, "Les Sentinelles de corail", "Sentinelles de corail", 28, 18)
parvis = C("parvis_temple", 24, "Le Parvis du Temple", "Parvis du Temple", 28, 20)
t_hall = C("temple_hall", 25, "Le Temple de la Perle — le hall", "Temple de la Perle, le hall")
t_galeries = C("temple_galeries", 26, "Le Temple de la Perle — les galeries", "Temple de la Perle, les galeries", 30, 16, [(15, 8, 13, 5, True)])
t_bassins = C("temple_bassins", 27, "Le Temple de la Perle — les bassins", "Temple de la Perle, les bassins", 28, 18)
t_anti = C("temple_antichambre", 28, "Le Temple de la Perle — l'antichambre", "Temple de la Perle, l'antichambre", 26, 18)
t_coeur = C("temple_coeur", 29, "Le Cœur de la Perle", "Cœur de la Perle", 28, 22)
puits = C("puits_lumiere", 30, "Le Puits de lumière", "Puits de lumière", 26, 20)

relier(recif, "E", 9, algues, "O", 7)
relier(algues, "E", 7, portes, "O", 9)
relier(portes, "N", 12, place, "S", 14)
relier(place, "O", 10, coquilles, "E", 8)
relier(place, "N", 14, marche, "S", 12)
relier(coquilles, "N", 12, calen, "S", 11)
relier(place, "E", 10, port, "O", 8)
relier(port, "N", 13, pont_epave, "S", 12)
relier(pont_epave, "E", 8, cale, "O", 8)
relier(port, "E", 8, jardins, "O", 8)
relier(jardins, "N", 13, grotte, "S", 12)
relier(jardins, "E", 8, fosse, "O", 7)
relier(fosse, "E", 7, courants, "O", 9)
relier(courants, "E", 9, varech, "O", 8)
relier(varech, "N", 13, bassin, "S", 12)
relier(varech, "E", 8, ruines, "O", 9)
relier(ruines, "N", 14, echos, "S", 12)
relier(ruines, "E", 9, arche, "O", 13)
relier(arche, "S", 12, ombres, "N", 12)
relier(ombres, "O", 9, perles, "E", 8)
relier(ombres, "E", 9, tourbillon, "O", 8)
relier(tourbillon, "E", 8, sentinelles, "O", 8)
relier(sentinelles, "N", 13, parvis, "S", 13)
relier(parvis, "N", 13, t_hall, "S", 12)
relier(t_hall, "E", 9, t_galeries, "O", 7)
relier(t_galeries, "E", 7, t_bassins, "O", 8)
relier(t_bassins, "N", 13, t_anti, "S", 12)
relier(t_anti, "N", 12, t_coeur, "S", 13)

gate(arche, "S", 12, "roc_abroc")
gate(ombres, "E", 9, "ombre_abom")
gate(tourbillon, "E", 8, "egide_abeg")
gate(sentinelles, "N", 13, "provoc_abpv")
gate(parvis, "N", 13, "temple_ouvert")
gate(t_anti, "N", 12, "ab_crabe_vaincu")
pont_cond(courants, (13, 10), (14, 10), "jamais_ab", "=")

for _c in CARTES:
    terrain(_c)

# --- Nacrelle : la ville, sol de nacre ----------------------------------------------------------
for c in (place, marche, t_hall, t_galeries, t_bassins, t_anti, t_coeur):
    for y in range(c.h):
        for x in range(c.w):
            if c[x, y] == "," and (c in (place, marche) and (x + y) % 3 or c not in (place, marche)):
                c[x, y] = "m"
for c in (t_hall, t_galeries, t_bassins, t_anti, t_coeur):
    c.choix_decor, c.sol_orne = "AZl", "m"


# --- les perles : on les pousse dans leurs nacelles ----------------------------------------------
def perles_a_pousser(c, paires, nom, note):
    for y in range(2, c.h - 2):
        for x in range(2, c.w - 2):
            c[x, y] = ","
    for (ex, ey, sx, sy) in paires:
        c[ex, ey] = "0"; c[sx, sy] = "9"
        c.voir(sx, sy, "nacelle")
    c.l("plaques %s ab_%s_ev" % (nom, nom), "sol_rocher ,",
        "si plaques_%s remplacer 9 !" % nom, "si plaques_%s remplacer 0 ," % nom)
    c[2, 2] = "<"
    c.l("panneau 2 2 %s" % note)
    assert sokoban(c.gr, c.depart, c.nom), c.nom
    ev("== ab_%s_ev\nflash\nsecousse 10\ndialogue ab_perles_ok" % nom)


perles_a_pousser(cale, [(8, 6, 8, 3), (14, 9, 18, 9), (11, 12, 11, 15)], "p1", "ab_note_cale")
perles_a_pousser(perles, [(15, 6, 15, 3), (9, 9, 5, 9), (12, 12, 12, 15)], "p2", "ab_note_jardin")

# --- la Salle des échos : quatre conques, de la plus grave à la plus aiguë ------------------------
y = echos.h - 5
for k, nom in enumerate(("moyenne", "enorme", "minuscule", "grande")):
    x = 6 + 4 * k
    echos[x, y] = str(k + 1)
    for (a, b) in ((x - 1, y), (x + 1, y), (x - 1, y + 1), (x, y + 1), (x + 1, y + 1)):
        echos[a, b] = "~"
    echos[x, y - 1] = ","
    echos.voir(x, y - 1, "levier %d" % (k + 1))
    echos[x, 4] = "<"
    echos.l("panneau %d 4 ab_conque_%s" % (x, nom))
    echos.voir(x, 5, "conque")
echos[13, 1] = "D"
echos.ouvrir.append((13, 1, "O"))
echos[13, 2] = ","
echos.l("enigme 2413 porte 13 1 ok ab_echos_ok erreur ab_echos_erreur", "si enigme_abysses_salle_echos tuile 13 1 O")
echos[3, 6] = "Z"
echos.l("panneau 3 6 ab_regle_echos")

# --- placements -------------------------------------------------------------------------------------
recif.entree("machine", 13, 10, "haut")
recif.depart = (13, 10)
recif.debut.append("au_chargement ab_arrivee")
algues.l("rencontre 20 6 ab_meduses")
portes[13, 4] = "Z"
portes.l("panneau 13 4 ab_statue_portes", "pnj garde P_HABITANT 15 6 bas parler ab_garde")
portes.debut.append("au_chargement ab_portes_ev")
for c, maisons in ((place, ((6, 5), (23, 5), (7, 17), (22, 16))), (coquilles, ((5, 5), (12, 4), (20, 5), (8, 13), (19, 13))),
                   (marche, ((5, 5), (20, 5))), (calen, ((12, 4),))):
    for (x, yy) in maisons:
        c[x, yy] = "h"
        c.voir(x, yy + 1, "maison")
place[15, 10] = "Z"
place.l("panneau 15 10 ab_fontaine_bulles", "pnj tidi P_HABITANT 11 13 droite parler ab_tidi",
        "pnj vieux P_HABITANT 19 9 bas parler ab_vieux", "pnj mere P_HABITANT 9 8 droite parler ab_mere")
place.debut.append("au_chargement ab_place_ev")
coquilles.l("pnj peintre P_HABITANT 15 9 bas parler ab_peintre", "pnj pecheur P_HABITANT 9 10 droite parler ab_pecheur")
for x in (8, 12, 16):
    marche[x, 9] = "}"
marche.l("pnj myrtha P_HABITANT 12 11 haut parler ab_myrtha", "panneau 12 9 ab_etal",
         "pnj enfant P_HABITANT 17 13 gauche parler ab_enfant_perle")
calen[9, 7] = "n"; calen[15, 7] = "n"
calen.l("pnj calen P_HABITANT 12 8 bas parler ab_calen_parle", "panneau 9 7 ab_soufflets")
calen.debut.append("au_chargement ab_calen_ev")
port[8, 5] = "p"; port[20, 12] = "G"
port.l("panneau 20 12 ab_ancre", "rencontre 18 6 ab_crabes")
port.debut.append("au_chargement ab_port_ev")
pont_epave.l("rencontre 13 7 ab_anguilles", "coffre ab_c_epave 20 12 ab_coffre Perle de soin")
pont_epave[20, 12] = "c"
pont_epave.voir(20, 12, "coffre")
jardins.l("rencontre 9 12 ab_meduses", "rencontre 21 6 ab_crabes")
jardins.debut.append("au_chargement ab_jardins_ev")
grotte[18, 6] = "l"
epreuve(grotte, "brasero abfeu 18 6 ab_feu", "ab_feu", "brasero_abfeu", "ab_feu_ok")
grotte.voir(18, 7, "méduse éteinte")
grotte.debut.append("au_chargement ab_grotte_ev")
grotte.l("coffre ab_c_grotte 8 6 ab_coffre Perle de soin")
grotte[8, 6] = "c"
grotte.voir(8, 6, "coffre")
fosse.l("rencontre 18 8 ab_mix")
fosse.debut.append("au_chargement ab_fosse_ev")
courants[10, 10] = "@"; courants[17, 10] = "@"
courants.l("portail abp 10 10", "portail abp 17 10", "si portail_abp tuile 10 10 &", "si portail_abp tuile 17 10 &")
courants.voir(10, 10, "portail"); courants.voir(17, 10, "portail")
courants.debut.append("au_chargement ab_courants_ev")
varech.l("rencontre 8 6 ab_anguilles", "rencontre 20 12 ab_mix")
bassin[11, 7] = "{"
epreuve(bassin, "source absrc 11 7 ab_source", "ab_source", "source_absrc", "ab_source_ok")
bassin.voir(11, 8, "bassin")
bassin.l("pnj soigneuse P_HABITANT 16 9 gauche parler ab_soigneuse")
ruines.debut.append("au_chargement ab_ruines_ev")
ruines.l("rencontre 20 6 ab_crabes", "rencontre 9 14 ab_meduses")
ruines[15, 5] = "Z"
ruines.l("panneau 15 5 ab_fresque")
arche[13, 8] = "v"
epreuve(arche, "roc abroc 13 8 ab_roc", "ab_roc", "roc_abroc", "ab_roc_ok")
arche.l("si roc_abroc tuile 13 8 ,")
arche.ouvrir.append((13, 8, ","))
arche.voir(13, 7, "corail violet")
epreuve(ombres, "ombre abom 9 9 ab_ombre", "ab_ombre", "ombre_abom", "ab_ombre_ok")
ombres.voir(9, 10, "ombre")
tourbillon[18, 9] = "{"
epreuve(tourbillon, "egide abeg 18 9 ab_egide", "ab_egide", "egide_abeg", "ab_egide_ok")
tourbillon.voir(17, 9, "socle")
tourbillon.l("rencontre 8 6 ab_mix")
sentinelles[20, 9] = "W"
epreuve(sentinelles, "provoc abpv 20 9 ab_provoc", "ab_provoc", "provoc_abpv", "ab_provoc_ok")
sentinelles.l("si provoc_abpv tuile 20 9 ,")
sentinelles.ouvrir.append((20, 9, ","))
sentinelles.voir(19, 9, "sentinelle")
parvis[13, 4] = "Z"
parvis.l("examiner 13 4 ab_porte_temple_ev", "rencontre 20 12 ab_mix")
parvis.voir(13, 5, "porte du temple")
parvis.debut.append("au_chargement ab_parvis_ev")
t_hall.debut.append("au_chargement ab_temple_ev")
t_hall.l("rencontre 13 6 ab_anguilles")
t_galeries.l("rencontre 22 8 ab_mix", "coffre ab_c_galerie 8 6 ab_coffre Perle de soin")
t_galeries[8, 6] = "c"
t_galeries.voir(8, 6, "coffre")
t_bassins.l("rencontre 8 12 ab_meduses", "rencontre 19 7 ab_crabes")
t_anti.l("si_pas ab_crabe_vaincu rencontre 13 8 ab_crabe_noir ab_apres_crabe")
t_anti.debut.append("au_chargement ab_anti_ev")
t_coeur[14, 4] = "{"
t_coeur.voir(14, 5, "Perle")
t_coeur.l("si_pas ab_murene_vaincue rencontre 14 10 ab_murene ab_apres_murene", "examiner 14 4 ab_perle_ev")
t_coeur.debut.append("au_chargement ab_coeur_ev")
puits.entree("perle", 13, 14, "haut")
puits.depart = (13, 14)
puits[13, 5] = "Y"
puits.l("examiner 13 5 ab_porte_suivante", "pnj calen P_HABITANT 17 9 gauche parler ab_calen_fin")
puits.voir(13, 6, "porte de lumière")
puits.debut.append("au_chargement ab_puits_ev")

# =============================================================================
# Événements
# =============================================================================
def une_fois(nom, scene, avant=""):
    ev("== %s\n%ssi_pas vu_%s\nattendre 10\ndialogue %s\ndrapeau vu_%s" % (nom, avant, nom, scene, nom))


# --- L'ouverture du chapitre 3, dans le hall de la maison d'Angel ---------------------------------
ev("""== c3_debut
drapeau chapitre_3
chapitre 3
attendre 160
fin_cinematique
attendre 20
dialogue c3_retour
cinematique lien_mental
dialogue c3_voix_leo
fin_cinematique
dialogue c3_apres_lien
drapeau c3_ouverture_vue
sauvegarder
dialogue c3_objectif""")
ev("""== c3_machine_ev
dialogue_selon ab_fini c3_machine_apres c3_machine
choix c3go 1 Partir pour les Abysses|Pas encore
arreter_si_pas choix_c3go
flash
aller abysses_recif machine""")
ev("""== ab_arrivee
si_pas ab_arrivee_vue
attendre 20
cinematique abysses_vue
dialogue ab_arrivee
fin_cinematique
dialogue ab_arrivee_2
drapeau ab_arrivee_vue
sauvegarder""")
for (nom, scene) in (("ab_portes_ev", "ab_portes"), ("ab_place_ev", "ab_place"), ("ab_calen_ev", "ab_calen"),
                     ("ab_port_ev", "ab_port"), ("ab_jardins_ev", "ab_jardins"), ("ab_grotte_ev", "ab_grotte"),
                     ("ab_fosse_ev", "ab_fosse"), ("ab_courants_ev", "ab_courants"), ("ab_ruines_ev", "ab_ruines"),
                     ("ab_parvis_ev", "ab_parvis"), ("ab_temple_ev", "ab_temple"), ("ab_anti_ev", "ab_anti"),
                     ("ab_coeur_ev", "ab_coeur")):
    une_fois(nom, scene)
ev("""== ab_porte_temple_ev
dialogue ab_porte_temple
arreter_si_pas plaques_p1
arreter_si_pas plaques_p2
arreter_si_pas enigme_abysses_salle_echos
arreter_si temple_ouvert
drapeau temple_ouvert
dialogue ab_temple_ouvert
@@TEMPLE@@""")
ev("""== ab_apres_crabe
drapeau ab_crabe_vaincu
dialogue ab_crabe_vaincu
@@CRABE@@sauvegarder""")
ev("""== ab_apres_murene
drapeau ab_murene_vaincue
dialogue ab_murene_vaincue
cinematique cle_obsidienne
dialogue ab_cle
fin_cinematique
objet Clé d'obsidienne
drapeau cle_geole_1
dialogue ab_lien_leo
flash
secousse 20
dialogue ab_bulle_sauvee
drapeau ab_fini
sauvegarder
aller abysses_puits_lumiere perle""")
ev("== ab_perle_ev\ndialogue_selon ab_fini ab_perle_apres ab_perle")
ev("""== ab_puits_ev
si_pas vu_ab_puits
attendre 20
dialogue ab_puits
drapeau vu_ab_puits
sauvegarder""")
ev("== ab_porte_suivante\ndialogue ab_porte_suivante\nchoix abgo 1 Partir pour Glacebrume|Pas encore\narreter_si_pas choix_abgo\nflash\naller glacebrume_crete porte")

if __name__ == "__main__":
    import monde
    for (ev_id, drapeau, c, scene) in EVENTS_PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, scene))
    ouvre_t = "".join("tuile %d %d %s\n" % xyc for xyc in parvis.ponts_resolus.get("temple_ouvert", []))
    ouvre_c = "".join("tuile %d %d %s\n" % xyc for xyc in t_anti.ponts_resolus.get("ab_crabe_vaincu", []))
    monde.EVENEMENTS[:] = [e.replace("@@TEMPLE@@\n", ouvre_t).replace("@@CRABE@@", ouvre_c) for e in monde.EVENEMENTS]
    for c in CARTES:
        if c not in (cale, perles):
            orner(c)
        else:
            c.tailler()
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(25, "Chapitre 3, Abysses de Corail", M["outil"])
    print("abysses :", n, "cartes")
