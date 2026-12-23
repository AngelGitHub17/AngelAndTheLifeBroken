#!/usr/bin/env python3
"""Chapitre 4 — MONDE 8 : le Champ des Lames (cartes/lame_*.txt), 30 cartes.

Validé par DidiKaria : le monde (une plaine où des milliers d'épées sont plantées), sa place, « lire les épées pour trouver le chemin ».
PROPOSITION (le reste) : la trêve, les deux généraux, les quatre grandes Lames, les combats et toutes les paroles.

Nouveau : les plaines sans fin (ligne « egarement », source/exploration.c, egare_bord) : l'épée du milieu dit où aller.
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monde  # noqa: E402
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from dimension_commun import terrain, orner  # noqa: E402

M = {"prefixe": "lame_", "titre": "Chapitre 4 — Monde 8", "lieu": "Champ des Lames",
     "outil": "construire_lame.py", "ambiance": "poussiere"}
CARTES, PORTES = [], []


def C(court, num, titre, w=26, h=18, iles=None, decor="AAa.", genre="foret"):
    """genre : « vallee » (le brouillard autour), « foret » (palissades et herbe), « maison » (les tentes)."""
    c = Carte(M, court, num, titre, titre, w, h, "lame", fond=",", bord=None)
    c.iles = iles or [(w // 2, h // 2, w // 2 - 2, h // 2 - 2, True)]
    c.village, c.ponts_cond, c.genre, c.choix_decor = False, [], genre, decor
    if genre == "maison": c.ambiance = "poussiere"
    CARTES.append(c)
    return c


def gate(c, cote, pos, drapeau, larg=2):
    cases = [{"E": (c.w - 1 - p, pos + k), "O": (p, pos + k), "N": (pos + k, p), "S": (pos + k, c.h - 1 - p)}[cote] for k in range(larg) for p in (1, 2)]
    c.ponts_cond.append((cases, drapeau, ":" if c.genre == "foret" else "m" if c.genre == "maison" else "=", False))


def epreuve(c, genre, ident, x, y, tuile, devant, enleve=False):
    d = "%s_%s" % (genre, ident)
    c[x, y] = tuile
    c.l("%s %s %d %d lm_%s_ev lm_%s_fini" % (genre, ident, x, y, ident, ident))
    if enleve:
        c.l("si %s tuile %d %d ," % (d, x, y)); c.ouvrir.append((x, y, ","))
    c.voir(devant[0], devant[1], ident)
    PORTES.append(("lm_%s_ev" % ident, d, c, "lm_%s_ok" % ident))


porte = C("porte", 1, "Le Bord de la plaine", 26, 18, genre="vallee", decor="a.A")
camp = C("camp", 2, "Le Camp des Deux Drapeaux", 32, 24, genre="vallee", decor="lGn.")
cartes = C("tente_cartes", 3, "La Tente des cartes", 24, 16, genre="maison", decor="{lG")
atelier = C("atelier", 4, "L'Atelier d'Aldo", 24, 16, genre="maison", decor="{l{")
cantine = C("cantine", 5, "La Cantine", 26, 16, genre="maison", decor="}{l")
infirmerie = C("infirmerie", 6, "L'Infirmerie", 24, 16, genre="maison", decor="{}l")
potager = C("potager", 7, "Le Potager des casques", 26, 18, decor="zz.{")
serments = C("porte_serments", 8, "La Porte des Serments", 30, 20, genre="vallee", decor="Ga.")
tranchees = C("tranchees", 9, "Les Vieilles Tranchées", 30, 20, decor="{anr")
pont = C("pont_boucliers", 10, "Le Pont des Boucliers", 30, 18, genre="vallee", decor="nr.")
plaine1 = C("plaine_est", 11, "La Plaine de l'Est", 16, 12)
stele1 = C("stele_est", 12, "La Lame de l'Est", 24, 16, genre="vallee", decor="..a")
plaine2 = C("plaine_ouest", 13, "La Plaine de l'Ouest", 16, 12)
stele2 = C("stele_ouest", 14, "La Lame de l'Ouest", 24, 16, genre="vallee", decor="..a")
coquelicots = C("coquelicots", 15, "Le Champ de coquelicots", 30, 22, genre="vallee", decor="....a")
colline = C("colline_tambours", 16, "La Colline des tambours", 26, 18, genre="vallee", decor="rG.")
arsenal = C("arsenal", 17, "L'Arsenal", 28, 18, genre="maison", decor="AAn{")
tour = C("tour_guet", 18, "La Tour de guet", 24, 16, genre="maison", decor="{lG")
carrefour = C("carrefour", 19, "Le Carrefour des Étendards", 30, 20, genre="vallee", decor="GGa")
plaine3 = C("plaine_nord", 20, "La Plaine du Nord", 16, 12)
stele3 = C("stele_nord", 21, "La Lame du Nord", 24, 16, genre="vallee", decor="..a")
belier = C("cour_belier", 22, "La Cour du Bélier", 28, 20, decor="{rn")
tertre = C("tertre_promesse", 23, "Le Tertre de la promesse", 26, 18, genre="vallee", decor="...")
plaine4 = C("plaine_soir", 24, "La Plaine du Soir", 16, 12)
stele4 = C("stele_soir", 25, "La Lame du Soir", 24, 16, genre="vallee", decor="..a")
table = C("table_treve", 26, "La Table de la trêve", 26, 18, decor="Gn.")
coeur = C("coeur", 27, "Le Milieu du champ", 30, 22, genre="vallee", decor="AaA")
treve = C("premiere_treve", 28, "La Première Trêve", 30, 22, genre="vallee", decor="..l.")
escalier = C("escalier_etoiles", 29, "L'Escalier des étoiles", 28, 20, genre="vallee", decor="..")
suite = C("seuil_forge", 30, "Au-dessus du champ", 24, 16, genre="vallee", decor="..")
PLAINES = ((plaine1, 1, "AHRGADRB", stele1, tranchees), (plaine2, 2, "RHADCGABRG", stele2, pont),
           (plaine3, 3, "CHRDABCGAGRH", stele3, carrefour), (plaine4, 4, "RBCDAHCBRGCHAD", stele4, tertre))
LES_PLAINES = [p[0] for p in PLAINES]

relier(porte, "N", 12, camp, "S", 15)
relier(camp, "O", 11, cartes, "E", 7)
relier(cartes, "N", 11, atelier, "S", 11)
relier(camp, "E", 11, cantine, "O", 7)
relier(cantine, "N", 12, infirmerie, "S", 11)
relier(infirmerie, "E", 7, potager, "O", 8)
relier(camp, "N", 15, serments, "S", 14)
relier(serments, "E", 9, tranchees, "O", 9)
relier(serments, "O", 9, pont, "E", 8)
relier(serments, "N", 14, coquelicots, "S", 14)
relier(coquelicots, "O", 10, colline, "E", 8)
relier(coquelicots, "E", 10, arsenal, "O", 8)
relier(coquelicots, "N", 14, tour, "S", 11)
relier(tour, "N", 11, carrefour, "S", 14)
relier(carrefour, "N", 14, belier, "S", 13)
relier(belier, "N", 13, tertre, "S", 12)
relier(tertre, "N", 12, table, "S", 12)

gate(camp, "N", 15, "lm_lecon")
gate(serments, "N", 14, "lm_deux")
gate(coquelicots, "N", 14, "source_lmsrc")
gate(tour, "N", 11, "choix_lmtour")
gate(carrefour, "N", 14, "lm_lame_3")
gate(belier, "N", 13, "lm_belier_vaincu")
gate(tertre, "N", 12, "lm_lame_4")

for c in CARTES:
    c.exterieur = False
    if c in LES_PLAINES: continue
    terrain(c)
    if c.genre != "vallee":
        for y in range(c.h):
            for x in range(c.w):
                if c[x, y] == "~": c[x, y] = "#"
                elif c.genre == "maison" and c[x, y] in "=:,": c[x, y] = "m"
                elif c[x, y] == "=": c[x, y] = ":"
        if c.genre == "maison":
            c.sol_orne = "m"
            c.taillages = [t[:5] + ("m",) if t[0] == "passage" else t for t in c.taillages]


# ---------------------------------------------------------------------------
# Outils de placement
# ---------------------------------------------------------------------------
def une_fois(c, nom, avant="", apres=""):
    c.debut.append("au_chargement lm_%s_ev" % nom)
    ev("== lm_%s_ev\nsi_pas vu_lm_%s\nattendre 10\n%sdialogue lm_%s\n%sdrapeau vu_lm_%s" % (nom, nom, avant, nom, apres, nom))


def coffre(c, ident, x, y):
    c[x, y] = "c"; c.l("coffre lm_c_%s %d %d lm_coffre Ragoût de la trêve" % (ident, x, y)); c.voir(x, y, "coffre")


def panneau(c, x, y, tuile, sc):
    c[x, y] = tuile; c.l("panneau %d %d %s" % (x, y, sc)); c.voir(x, y, sc)


def examiner(c, x, y, tuile, e):
    if tuile: c[x, y] = tuile
    c.l("examiner %d %d %s" % (x, y, e)); c.voir(x, y, e)


def pnj(c, ident, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s P_HABITANT %d %d %s %s %s" % (cond, ident, x, y, d, genre, sc))


# ---------------------------------------------------------------------------
# Les plaines sans fin : une case d'écran, quatre bords ouverts, une épée à lire au milieu
# ---------------------------------------------------------------------------
for (c, n, lettres, stele, retour) in PLAINES:
    r = random.Random(800 + n); c.rect(0, 0, c.w - 1, c.h - 1, ",")
    for y in range(2, c.h - 2):
        for x in range(2, c.w - 2):
            if abs(x - 8) + abs(y - 5) > 4 and x not in (7, 8) and y not in (5, 6) and r.random() < .3: c[x, y] = "a" if r.random() < .6 and (x, y) != (8, 8) else "."
    c.rect(7, 4, 9, 6, "m"); c[8, 5] = "*"; c.voir(8, 5, "épée à lire"); examiner(c, 5, 5, "<", "lm_sortir_%d_ev" % n)
    c.entree("plaine", 8, 8, "haut"); c.depart = (8, 8)
    c.l("egarement lm%d %s lm_fin_%d_ev" % (n, lettres, n)); une_fois(c, "plaine_%d" % n)
    ev("== lm_fin_%d_ev\nflash\naller %s plaine" % (n, stele.nom))
    ev("== lm_sortir_%d_ev\ndialogue lm_sortir\naller %s retour" % (n, retour.nom))
    # la grande Lame : on y arrive par la plaine, on en repart par un sentier
    X, Y = stele.w // 2, stele.h // 2
    stele.entree("plaine", X, Y + 3, "haut"); stele.depart = (X, Y + 3); une_fois(stele, "stele_%d" % n)
    examiner(stele, X, Y - 1, "Z", "lm_lame_%d_ev" % n); examiner(stele, X + 3, Y + 2, "<", "lm_retour_%d_ev" % n)
    ev("== lm_retour_%d_ev\ndialogue lm_retour\naller %s retour" % (n, retour.nom))
    ev("== lm_lame_%d_ev\ndialogue_selon lm_lame_%d lm_lame_encore_%d lm_lame_%d\narreter_si lm_lame_%d\ndrapeau lm_lame_%d\nflash\ndialogue lm_lame_%d_fin\nsauvegarder%s" % ((n,) * 7 + ("\narreter_si_pas lm_lame_%d\ndrapeau lm_deux\ndialogue lm_deux\nsauvegarder" % (3 - n) if n < 3 else "",)))


def signal(c, x, y, n, ex, ey, cond=None):
    """Le panneau au bord d'une plaine sans fin."""
    examiner(c, x, y, "<", "lm_vers_%d_ev" % n); c.entree("retour", ex, ey, "bas")
    ev("== lm_vers_%d_ev\n%sdialogue lm_vers_%d\naller %s plaine" % (n, "dialogue_selon %s lm_libre_%d lm_ferme_%d\narreter_si_pas %s\n" % (cond, n, n, cond) if cond else "", n, PLAINES[n - 1][0].nom))


# =============================================================================
# Placements
# =============================================================================
porte.entree("porte", 13, 11, "haut"); porte.depart = (13, 11); porte.debut.append("au_chargement lm_arrivee_ev")
panneau(porte, 17, 8, "<", "lm_bienvenue"); panneau(porte, 9, 9, "a", "lm_premiere_epee")
une_fois(camp, "camp"); examiner(camp, 25, 15, "<", "lm_borne_ev"); camp.entree("borne", 24, 15, "gauche")
for (x, y) in [(8, 6), (11, 6), (20, 6), (23, 7), (6, 14), (8, 17), (20, 18), (24, 18), (26, 14)]:
    if camp[x, y] in ",.:": camp[x, y] = "I"; camp.voir(x, y + 1, "tente")
pnj(camp, "ortie", 15, 8, "bas", "lm_ortie_ev", genre="evenement"); pnj(camp, "lucien", 11, 14, "droite", "lm_lucien"); pnj(camp, "porte_etendard", 21, 10, "gauche", "lm_porte_etendard"); camp[19, 14] = "S"; camp.voir(19, 15, "cristal")
une_fois(cartes, "cartes"); pnj(cartes, "basile", 10, 6, "bas", "lm_basile"); panneau(cartes, 12, 6, "}", "lm_dames"); panneau(cartes, 17, 6, "}", "lm_vieille_carte")
une_fois(atelier, "atelier"); pnj(atelier, "aldo", 12, 6, "bas", "lm_aldo"); panneau(atelier, 8, 6, "{", "lm_socs"); coffre(atelier, "atelier", 17, 9)
une_fois(cantine, "cantine"); pnj(cantine, "cantiniere", 13, 6, "bas", "lm_cantiniere"); panneau(cantine, 18, 7, "}", "lm_menu"); pnj(cantine, "soldat", 8, 9, "droite", "lm_soldat")
une_fois(infirmerie, "infirmerie"); pnj(infirmerie, "mauve", 12, 6, "bas", "lm_mauve"); panneau(infirmerie, 8, 6, "{", "lm_bandages")
une_fois(potager, "potager"); panneau(potager, 13, 8, "z", "lm_choux"); coffre(potager, "potager", 18, 10); potager.l("rencontre 9 12 lm_lames")
une_fois(serments, "serments"); panneau(serments, 17, 9, "<", "lm_poteau"); serments[11, 8] = "S"; serments.voir(11, 9, "cristal"); serments.l("rencontre 20 13 lm_lames")
une_fois(tranchees, "tranchees"); epreuve(tranchees, "egide", "lmeg", 17, 8, "v", (17, 9)); signal(tranchees, 23, 8, 1, 23, 10, "egide_lmeg"); tranchees.l("rencontre 10 13 lm_heaumes"); panneau(tranchees, 9, 7, "{", "lm_lettre_soldat")
une_fois(pont, "pont"); epreuve(pont, "roc", "lmroc", 13, 7, "v", (13, 8)); signal(pont, 7, 7, 2, 7, 9, "roc_lmroc"); pont.l("rencontre 21 11 lm_etendards"); panneau(pont, 22, 6, "n", "lm_boucliers")
une_fois(coquelicots, "coquelicots"); epreuve(coquelicots, "source", "lmsrc", 15, 8, "v", (15, 9)); coquelicots.l("rencontre 8 13 lm_mix", "rencontre 22 14 lm_lames"); panneau(coquelicots, 20, 8, ".", "lm_fleurs")
une_fois(colline, "colline"); epreuve(colline, "provoc", "lmpv", 13, 7, "v", (13, 8)); coffre(colline, "colline", 8, 9); panneau(colline, 18, 8, "r", "lm_tambours")
une_fois(arsenal, "arsenal"); examiner(arsenal, 14, 6, "Z", "lm_parfaite_ev"); panneau(arsenal, 9, 6, "{", "lm_registre"); coffre(arsenal, "arsenal", 21, 11); arsenal.l("rencontre 20 8 lm_heaumes")
une_fois(tour, "tour"); pnj(tour, "eclaireuse", 12, 6, "bas", "lm_guet_ev", genre="evenement"); panneau(tour, 16, 6, "}", "lm_longue_vue")
une_fois(carrefour, "carrefour"); signal(carrefour, 7, 8, 3, 7, 10, "provoc_lmpv"); carrefour.l("rencontre 21 12 lm_etendards", "rencontre 15 6 lm_mix"); carrefour[18, 9] = "S"; carrefour.voir(18, 10, "cristal"); panneau(carrefour, 22, 7, "G", "lm_deux_etendards")
une_fois(belier, "belier"); belier.l("si_pas lm_belier_vaincu rencontre 14 9 lm_belier lm_apres_belier"); panneau(belier, 19, 9, "{", "lm_porte_absente")
une_fois(tertre, "tertre"); signal(tertre, 18, 8, 4, 18, 10); panneau(tertre, 8, 8, "a", "lm_petite_epee")
une_fois(table, "table"); examiner(table, 13, 6, "}", "lm_relire_ev"); table[18, 10] = "S"; table.voir(18, 11, "cristal"); panneau(table, 8, 9, "n", "lm_chaises")
# --- le Milieu du champ ---
coeur.entree("table", 15, 17, "haut"); coeur.depart = (15, 17)
for y in range(8, 18):
    for x in (14, 15): coeur[x, y] = ":" if coeur[x, y] != "~" else "="
coeur.debut.append("au_chargement lm_coeur_ev"); coeur.l("si_pas lm_melee_vaincue rencontre 15 9 lm_melee lm_apres_melee"); coeur.voir(15, 10, "boss"); examiner(coeur, 14, 6, "Z", "lm_tambour_ev")
# --- la trêve, l'escalier, le seuil ---
treve.entree("coeur", 15, 9, "bas"); treve.depart = (15, 9); treve.debut.append("au_chargement lm_treve_ev")
relier(treve, "N", 14, escalier, "S", 13); relier(escalier, "N", 13, suite, "S", 11)
for (c, cotes) in ((treve, (("N", 14),)), (escalier, (("S", 13), ("N", 13))), (suite, (("S", 11),))):
    for cote, p in cotes:
        for k in (p, p + 1):
            y, d = (0, 1) if cote == "N" else (c.h - 1, -1)
            while c[k, y] == "~": c[k, y] = "="; y += d
for (i, x, y, d, sc) in (("ortie", 12, 7, "bas", "lm_t_ortie"), ("basile", 18, 7, "bas", "lm_t_basile"), ("lucien", 9, 11, "droite", "lm_t_lucien"), ("soldat", 21, 11, "gauche", "lm_t_soldat"), ("cantiniere", 11, 14, "droite", "lm_t_cantiniere"), ("aldo", 19, 15, "gauche", "lm_t_aldo")): pnj(treve, i, x, y, d, sc)
SORTIE_T = [(14, 1), (15, 1), (14, 2), (15, 2)]
for q in SORTIE_T: treve[q] = "~"; treve.ouvrir.append((*q, "=")); treve.l("si lm_fini tuile %d %d =" % q)
examiner(treve, 15, 6, "Z", "lm_depart_ev")
escalier.debut.append("au_chargement lm_escalier_ev"); panneau(escalier, 18, 9, "a", "lm_derniere_epee")
une_fois(suite, "suite"); suite[12, 5] = "Y"; suite.voir(12, 6, "porte de lumière"); suite.l("examiner 12 5 lm_porte_suivante_ev")

# =============================================================================
# Événements
# =============================================================================
ev("== lm_arrivee_ev\nsi_pas lm_arrivee_vue\nattendre 20\ncinematique lame_vue\ndialogue lm_arrivee\nfin_cinematique\ndialogue lm_arrivee_2\ndrapeau lm_arrivee_vue\nsauvegarder")
ev("== lm_ortie_ev\ndialogue_selon lm_lecon lm_ortie_rappel lm_ortie\narreter_si lm_lecon\ndrapeau lm_lecon\n@@LECON@@sauvegarder")
ev("== lm_borne_ev\ndialogue lm_borne")
ev("== lm_parfaite_ev\ndialogue_selon vu_lm_parfaite lm_parfaite_encore lm_parfaite\ndrapeau vu_lm_parfaite")
ev("""== lm_guet_ev
dialogue_selon choix_lmtour lm_tour_rappel lm_tour_question
arreter_si choix_lmtour
choix lmtour 2 Sud, puis nord|Nord, puis est|Nord, puis ouest|Sud, puis est
dialogue_selon choix_lmtour lm_tour_ok lm_tour_non
arreter_si_pas choix_lmtour
@@TOUR@@flash
sauvegarder""")
ev("== lm_apres_belier\ndrapeau lm_belier_vaincu\n@@BELIER@@dialogue lm_belier_vaincu\nsauvegarder")
ev("""== lm_relire_ev
dialogue_selon lm_melee_vaincue lm_table_apres lm_table_dressee
arreter_si lm_melee_vaincue
ranger lm_serment
arreter_si_pas recit_lm_serment
flash
dialogue lm_serment_fin
sauvegarder
aller lame_coeur table""")
ev("== lm_coeur_ev\nsi_pas vu_lm_coeur\nattendre 20\ndialogue lm_coeur\ndrapeau vu_lm_coeur")
ev("== lm_tambour_ev\narreter_si_pas lm_melee_vaincue\naller lame_premiere_treve coeur")
ev("""== lm_apres_melee
drapeau lm_melee_vaincue
dialogue lm_melee_vaincue
cinematique lame_nox
dialogue lm_nox
fin_cinematique
dialogue lm_nox_2
objet Éclat du Cœur d'Aube
drapeau eclat_aube_8
flash
dialogue lm_eclat
sauvegarder
aller lame_premiere_treve coeur""")
ev("== lm_treve_ev\nsi_pas vu_lm_treve\nattendre 20\ndialogue lm_treve\ndrapeau vu_lm_treve\nsauvegarder")
ev("""== lm_depart_ev
arreter_si lm_fini
cinematique lame_eclats
dialogue lm_depart
fin_cinematique
dialogue lm_depart_2
drapeau lm_fini
%ssauvegarder""" % "".join("tuile %d %d =\n" % q for q in SORTIE_T))
ev("== lm_escalier_ev\nsi_pas vu_lm_escalier\nattendre 20\ndialogue lm_escalier\ndrapeau vu_lm_escalier\nsauvegarder")
ev("== lm_porte_suivante_ev\ndialogue lm_porte_suivante\nchoix lmsu 1 Passer la porte|Pas encore\narreter_si_pas choix_lmsu\nflash\naller astre_parvis porte")


if __name__ == "__main__":
    for (ev_id, drapeau, c, sc) in PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, sc))
    ouvre = lambda c, d: "".join("tuile %d %d %s\n" % q for q in c.ponts_resolus.get(d, []))                                    # noqa: E731
    S = {"@@LECON@@": ouvre(camp, "lm_lecon"), "@@TOUR@@": ouvre(tour, "choix_lmtour"), "@@BELIER@@": ouvre(belier, "lm_belier_vaincu")}
    for a, b in S.items(): monde.EVENEMENTS[:] = [e.replace(a, b) for e in monde.EVENEMENTS]
    for c in CARTES:
        if c in LES_PLAINES: c.tailler()
        else: orner(c)
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(47, "Chapitre 4, le Champ des Lames", M["outil"])
    TOUR, NOMS = "HDBG", {"H": "nord", "D": "est", "B": "sud", "G": "ouest"}
    for (c, k, t, _, _) in PLAINES:
        print("  %s : %s" % (c.lieu, ", ".join(NOMS[TOUR[(TOUR.index(t[i + 1]) + {"A": 0, "R": 2, "C": 1}[t[i]]) % 4]] for i in range(0, len(t), 2))))
    print("lame :", n, "cartes")
