#!/usr/bin/env python3
"""Chapitre 4 — LA FORGE DES ÉTOILES, première moitié : la montée (cartes/astre_*.txt), 35 cartes.

Validé par DidiKaria : le lieu final (70 cartes, une forge au-dessus du ciel), en deux moitiés.
PROPOSITION (le reste) : les Veilleurs, les constellations, la lune, les combats et toutes les paroles.

Nouveau : retracer une constellation au stylet, d'un seul geste (source/constel.c).
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monde  # noqa: E402
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from dimension_commun import terrain, orner  # noqa: E402

M = {"prefixe": "astre_", "titre": "Chapitre 4 — La montée", "lieu": "Forge des Étoiles",
     "outil": "construire_astre.py", "ambiance": "poussiere"}
CARTES, PORTES = [], []


def C(court, num, titre, w=26, h=18, iles=None, decor="AAa.", genre="foret"):
    """genre : « vallee » (la nuit autour), « foret » (murs et nuages), « maison » (les maisons)."""
    c = Carte(M, court, num, titre, titre, w, h, "ciel", fond=",", bord=None)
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
    c.l("%s %s %d %d fo_%s_ev fo_%s_fini" % (genre, ident, x, y, ident, ident))
    if enleve:
        c.l("si %s tuile %d %d ," % (d, x, y)); c.ouvrir.append((x, y, ","))
    c.voir(devant[0], devant[1], ident)
    PORTES.append(("fo_%s_ev" % ident, d, c, "fo_%s_ok" % ident))


parvis = C("parvis", 1, "Le Parvis du ciel", 26, 18, genre="vallee", decor="..A")
relais = C("relais", 2, "Le Relais des Veilleurs", 32, 24, genre="vallee", decor="Al.a")
maison = C("maison_veilleurs", 3, "La Maison des Veilleurs", 24, 16, genre="maison", decor="{Gl")
cuisine = C("cuisine", 4, "La Cuisine au clair de lune", 26, 16, genre="maison", decor="}{l")
dortoir = C("dortoir", 5, "Le Dortoir de jour", 24, 16, genre="maison", decor="WWl")
observatoire = C("observatoire", 6, "Le Petit Observatoire", 26, 18, genre="maison", decor="nGl{")
quai = C("quai_nuages", 7, "Le Quai des nuages", 30, 20, genre="vallee", decor="la.")
cometes = C("jardin_cometes", 8, "Le Jardin des comètes", 28, 18, genre="vallee", decor="Aa..")
pecherie = C("pecherie", 9, "La Pêcherie d'étoiles filantes", 26, 18, genre="vallee", decor="{a.")
f_lanterne = C("ciel_lanterne", 10, "Le Ciel de la Lanterne", 24, 16, genre="vallee", decor=".a")
mer = C("mer_nuages", 11, "La Mer de nuages", 30, 20, genre="vallee", decor="..a")
phare = C("phare", 12, "Le Phare d'en haut", 24, 16, genre="maison", decor="nl{")
f_cerf = C("ciel_cerfvolant", 13, "Le Ciel du Cerf-volant", 24, 16, genre="vallee", decor=".a")
escalier = C("escalier_lune", 14, "L'Escalier de la lune", 28, 20, genre="vallee", decor="r..")
claire = C("face_claire", 15, "La Face claire", 30, 20, genre="vallee", decor="rr.")
cratere = C("cratere", 16, "Le Grand Cratère", 28, 20, genre="vallee", decor="rrr")
poussiere = C("jardin_poussiere", 17, "Le Jardin de poussière", 26, 18, genre="vallee", decor="ra.")
cachee = C("face_cachee", 18, "La Face cachée", 30, 20, genre="vallee", decor="rrA")
f_cle = C("ciel_cle", 19, "Le Ciel de la Clé", 24, 16, genre="vallee", decor=".a")
quartier = C("dernier_quartier", 20, "Le Dernier Quartier", 28, 20, genre="vallee", decor="r.")
aurore = C("pont_aurore", 21, "Le Pont de l'Aurore", 30, 18, genre="vallee", decor="l..")
atelier = C("atelier", 22, "L'Atelier des constellations", 28, 18, genre="maison", decor="nG{l")
archives = C("archives", 23, "Les Archives du ciel", 28, 18, genre="maison", decor="{{}l")
reserve = C("reserve", 24, "La Réserve des couleurs", 24, 16, genre="maison", decor="{{l")
f_livre = C("ciel_livre", 25, "Le Ciel du Grand Livre", 24, 16, genre="vallee", decor=".a")
anneaux = C("anneaux", 26, "Les Anneaux", 30, 22, genre="vallee", decor="r.a")
meteores = C("champ_meteores", 27, "Le Champ de météores", 30, 20, genre="vallee", decor="rrr")
nid = C("nid_comete", 28, "Le Nid de la comète", 24, 16, genre="vallee", decor="a..")
f_epee = C("ciel_epee", 29, "Le Ciel sans nom", 24, 16, genre="vallee", decor=".a")
lait = C("voie_lait", 30, "La Voie de lait", 30, 22, genre="vallee", decor="...")
halte = C("halte", 31, "La Dernière Halte", 26, 18, genre="vallee", decor="Al.")
vestibule = C("vestibule", 32, "Le Vestibule de la Forge", 26, 18, genre="maison", decor="lGl")
eclipse = C("eclipse", 33, "Le Cœur de l'éclipse", 30, 22, genre="vallee", decor="r")
lever = C("grand_lever", 34, "Le Grand Lever", 30, 22, genre="vallee", decor="A.l.")
portes = C("portes", 35, "Les Portes de la Forge", 26, 18, genre="vallee", decor="l.")

relier(parvis, "N", 12, relais, "S", 15)
relier(relais, "O", 11, maison, "E", 7)
relier(maison, "N", 11, dortoir, "S", 11)
relier(relais, "E", 11, cuisine, "O", 7)
relier(relais, "N", 15, observatoire, "S", 12)
relier(observatoire, "N", 12, quai, "S", 14)
relier(quai, "E", 9, cometes, "O", 8)
relier(cometes, "E", 8, pecherie, "O", 8)
relier(cometes, "N", 13, f_lanterne, "S", 11)
relier(quai, "O", 9, mer, "E", 9)
relier(mer, "O", 9, phare, "E", 7)
relier(mer, "N", 14, f_cerf, "S", 11)
relier(quai, "N", 14, escalier, "S", 13)
relier(escalier, "N", 13, claire, "S", 14)
relier(claire, "O", 9, cratere, "E", 9)
relier(claire, "E", 9, poussiere, "O", 8)
relier(claire, "N", 14, cachee, "S", 14)
relier(cratere, "N", 13, f_cle, "S", 11)
relier(cachee, "N", 14, quartier, "S", 13)
relier(quartier, "N", 13, aurore, "S", 14)
relier(aurore, "N", 14, atelier, "S", 13)
relier(atelier, "O", 8, archives, "E", 8)
relier(atelier, "E", 8, reserve, "O", 7)
relier(archives, "N", 13, f_livre, "S", 11)
relier(atelier, "N", 13, anneaux, "S", 14)
relier(anneaux, "E", 10, meteores, "O", 9)
relier(anneaux, "O", 10, nid, "E", 7)
relier(meteores, "N", 14, f_epee, "S", 11)
relier(anneaux, "N", 14, lait, "S", 14)
relier(lait, "N", 14, halte, "S", 12)
relier(halte, "N", 12, vestibule, "S", 12)

gate(observatoire, "N", 12, "constel_cabane")
gate(cometes, "N", 13, "brasero_fofeu")
gate(mer, "N", 14, "ombre_foom")
gate(quai, "N", 14, "fo_deux")
gate(cratere, "N", 13, "roc_foroc")
gate(claire, "N", 14, "provoc_fopv")
gate(cachee, "N", 14, "constel_cle")
gate(quartier, "N", 13, "fo_croissant_vaincu")
gate(archives, "N", 13, "choix_foarch")
gate(atelier, "N", 13, "constel_livre")
gate(meteores, "N", 14, "egide_foeg")
gate(anneaux, "N", 14, "constel_epee")

for c in CARTES:
    c.exterieur = False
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
    c.debut.append("au_chargement fo_%s_ev" % nom)
    ev("== fo_%s_ev\nsi_pas vu_fo_%s\nattendre 10\n%sdialogue fo_%s\n%sdrapeau vu_fo_%s" % (nom, nom, avant, nom, apres, nom))


def coffre(c, ident, x, y):
    c[x, y] = "c"; c.l("coffre fo_c_%s %d %d fo_coffre Biscuit de lune" % (ident, x, y)); c.voir(x, y, "coffre")


def panneau(c, x, y, tuile, sc):
    c[x, y] = tuile; c.l("panneau %d %d %s" % (x, y, sc)); c.voir(x, y, sc)


def examiner(c, x, y, tuile, e):
    if tuile: c[x, y] = tuile
    c.l("examiner %d %d %s" % (x, y, e)); c.voir(x, y, e)


def pnj(c, ident, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s P_HABITANT %d %d %s %s %s" % (cond, ident, x, y, d, genre, sc))


def constellation(c, nom, suite=""):
    """Le pupitre où l'on retrace une constellation ; @@OUVRE_nom@@ : ce qui s'ouvre dans la même carte."""
    X, Y = c.w // 2, c.h // 2 - 2
    examiner(c, X, Y, "Z", "fo_fig_%s_ev" % nom)
    ev("== fo_fig_%s_ev\ndialogue_selon constel_%s fo_f_%s_encore fo_f_%s\narreter_si constel_%s\nconstellation %s\narreter_si_pas constel_%s\n@@OUVRE_%s@@flash\ndialogue fo_f_%s_fin\nsauvegarder%s" % ((nom,) * 9 + (suite,)))


# =============================================================================
# Placements
# =============================================================================
parvis.entree("porte", 13, 11, "haut"); parvis.depart = (13, 11); parvis.debut.append("au_chargement fo_arrivee_ev")
panneau(parvis, 17, 8, "<", "fo_bienvenue"); panneau(parvis, 9, 9, "n", "fo_longue_vue")
une_fois(relais, "relais"); examiner(relais, 25, 15, "<", "fo_borne_ev"); relais.entree("borne", 24, 15, "gauche")
for (x, y) in [(8, 6), (11, 6), (20, 6), (23, 7), (6, 14), (8, 17), (20, 18), (24, 18), (26, 14)]:
    if relais[x, y] in ",.:": relais[x, y] = "I"; relais.voir(x, y + 1, "maison")
pnj(relais, "zenith", 15, 9, "bas", "fo_zenith"); pnj(relais, "nova", 11, 14, "droite", "fo_nova"); pnj(relais, "allumeuse", 21, 10, "gauche", "fo_allumeuse"); relais[19, 14] = "S"; relais.voir(19, 15, "cristal")
une_fois(maison, "maison"); panneau(maison, 9, 6, "G", "fo_sphere"); panneau(maison, 15, 6, "}", "fo_tour_garde"); pnj(maison, "cadran", 12, 8, "bas", "fo_cadran")
une_fois(cuisine, "cuisine"); pnj(cuisine, "nadir", 13, 6, "bas", "fo_nadir"); panneau(cuisine, 18, 7, "}", "fo_menu"); coffre(cuisine, "cuisine", 7, 9)
une_fois(dortoir, "dortoir"); panneau(dortoir, 8, 6, "W", "fo_lit_1"); panneau(dortoir, 15, 6, "W", "fo_lit_2")
une_fois(observatoire, "observatoire"); constellation(observatoire, "cabane"); pnj(observatoire, "azimut", 10, 8, "droite", "fo_azimut"); panneau(observatoire, 18, 8, "n", "fo_telescope")
une_fois(quai, "quai"); panneau(quai, 18, 8, "<", "fo_poteau"); pnj(quai, "altair", 11, 8, "bas", "fo_altair"); quai[20, 12] = "S"; quai.voir(20, 13, "cristal")
une_fois(cometes, "cometes"); epreuve(cometes, "brasero", "fofeu", 14, 7, "v", (14, 8)); cometes.l("rencontre 19 11 fo_cometes"); panneau(cometes, 8, 7, "a", "fo_graines")
une_fois(pecherie, "pecherie"); pnj(pecherie, "lyra", 13, 7, "bas", "fo_lyra"); panneau(pecherie, 17, 7, "{", "fo_prises"); coffre(pecherie, "pecherie", 8, 11)
une_fois(f_lanterne, "lanterne"); constellation(f_lanterne, "lanterne", "\narreter_si_pas constel_cerfvolant\ndrapeau fo_deux\ndialogue fo_deux\nsauvegarder")
une_fois(mer, "mer"); epreuve(mer, "ombre", "foom", 15, 8, "v", (15, 9)); mer.l("rencontre 8 12 fo_lunules", "rencontre 22 12 fo_cometes"); panneau(mer, 21, 7, ".", "fo_mouton")
une_fois(phare, "phare"); panneau(phare, 12, 6, "l", "fo_lampe_phare"); coffre(phare, "phare", 7, 9)
une_fois(f_cerf, "cerfvolant"); constellation(f_cerf, "cerfvolant", "\narreter_si_pas constel_lanterne\ndrapeau fo_deux\ndialogue fo_deux\nsauvegarder")
une_fois(escalier, "escalier"); escalier.l("rencontre 18 10 fo_lunules"); panneau(escalier, 10, 9, "r", "fo_marche")
une_fois(claire, "claire"); epreuve(claire, "provoc", "fopv", 15, 6, "v", (15, 7)); claire[11, 9] = "S"; claire.voir(11, 10, "cristal"); panneau(claire, 20, 8, "<", "fo_poteau_lune"); claire.l("rencontre 22 13 fo_meteores")
une_fois(cratere, "cratere"); epreuve(cratere, "roc", "foroc", 14, 7, "v", (14, 8)); cratere.l("rencontre 8 12 fo_meteores"); panneau(cratere, 20, 8, "r", "fo_empreinte")
une_fois(poussiere, "poussiere"); panneau(poussiere, 13, 7, "a", "fo_rateau"); coffre(poussiere, "poussiere", 18, 10); poussiere.l("rencontre 9 12 fo_lunules")
une_fois(cachee, "cachee"); cachee.l("rencontre 9 12 fo_mix", "rencontre 21 8 fo_lunules"); panneau(cachee, 20, 13, "r", "fo_coin_noir")
une_fois(f_cle, "cle"); constellation(f_cle, "cle")
une_fois(quartier, "quartier"); quartier.l("si_pas fo_croissant_vaincu rencontre 14 9 fo_croissant fo_apres_croissant"); panneau(quartier, 19, 10, "r", "fo_miettes")
une_fois(aurore, "aurore"); aurore.l("rencontre 21 11 fo_cometes"); panneau(aurore, 9, 7, ".", "fo_couleurs")
une_fois(atelier, "atelier"); atelier[18, 10] = "S"; atelier.voir(18, 11, "cristal"); panneau(atelier, 14, 6, "}", "fo_brouillons"); panneau(atelier, 8, 7, "{", "fo_clous")
une_fois(archives, "archives"); pnj(archives, "ephemere", 14, 7, "bas", "fo_archiviste_ev", genre="evenement"); panneau(archives, 8, 7, "{", "fo_registre"); archives.l("rencontre 21 12 fo_lunules")
une_fois(reserve, "reserve"); panneau(reserve, 9, 6, "{", "fo_pots"); panneau(reserve, 15, 6, "{", "fo_pot_vide"); coffre(reserve, "reserve", 17, 10)
une_fois(f_livre, "livre"); constellation(f_livre, "livre")
une_fois(anneaux, "anneaux"); anneaux[18, 11] = "S"; anneaux.voir(18, 12, "cristal"); anneaux.l("rencontre 21 14 fo_meteores", "rencontre 9 14 fo_cometes"); panneau(anneaux, 11, 9, "<", "fo_poteau_anneaux")
une_fois(meteores, "meteores"); epreuve(meteores, "egide", "foeg", 15, 8, "v", (15, 9)); meteores.l("rencontre 22 12 fo_mix"); panneau(meteores, 9, 8, "r", "fo_voeu")
une_fois(nid, "nid"); epreuve(nid, "source", "fosrc", 12, 7, "v", (12, 8)); coffre(nid, "nid", 17, 9)
une_fois(f_epee, "epee"); constellation(f_epee, "epee")
une_fois(lait, "lait"); lait.l("rencontre 21 12 fo_mix", "rencontre 9 9 fo_cometes"); panneau(lait, 17, 13, ".", "fo_gout")
une_fois(halte, "halte"); examiner(halte, 13, 8, "l", "fo_feu_ev"); halte[17, 10] = "S"; halte.voir(17, 11, "cristal")
une_fois(vestibule, "vestibule"); examiner(vestibule, 13, 6, "Z", "fo_fresque_ev"); panneau(vestibule, 8, 9, "G", "fo_enclume")
# --- le Cœur de l'éclipse ---
eclipse.entree("vestibule", 15, 17, "haut"); eclipse.depart = (15, 17)
for y in range(8, 18):
    for x in (14, 15): eclipse[x, y] = ":" if eclipse[x, y] != "~" else "="
eclipse.debut.append("au_chargement fo_eclipse_ev"); eclipse.l("si_pas fo_eclipse_vaincue rencontre 15 9 fo_eclipse fo_apres_eclipse"); eclipse.voir(15, 10, "boss"); examiner(eclipse, 14, 6, "l", "fo_soleil_ev")
# --- le Grand Lever, les portes ---
lever.entree("eclipse", 15, 11, "bas"); lever.depart = (15, 11); lever.debut.append("au_chargement fo_lever_ev")
relier(lever, "N", 14, portes, "S", 12)
for (c, cote, p) in ((lever, "N", 14), (portes, "S", 12)):
    for k in (p, p + 1):
        y, d = (0, 1) if cote == "N" else (c.h - 1, -1)
        while c[k, y] == "~": c[k, y] = "="; y += d
for (i, x, y, d, sc) in (("zenith", 12, 8, "bas", "fo_l_zenith"), ("azimut", 18, 8, "bas", "fo_l_azimut"), ("nova", 9, 11, "droite", "fo_l_nova"), ("cadran", 21, 11, "gauche", "fo_l_cadran"), ("nadir", 11, 15, "droite", "fo_l_nadir"), ("lyra", 19, 15, "gauche", "fo_l_lyra")): pnj(lever, i, x, y, d, sc)
une_fois(portes, "seuil"); portes[13, 6] = "Y"; portes.voir(13, 7, "les portes"); portes.l("si_pas fo_portes examiner 13 6 fo_portes_ev", "si fo_portes examiner 13 6 fo_portes_deja_ev"); panneau(portes, 17, 8, "<", "fo_ecriteau")

# =============================================================================
# Événements
# =============================================================================
ev("== fo_arrivee_ev\nsi_pas fo_arrivee_vue\nattendre 20\ncinematique astre_vue\ndialogue fo_arrivee\nfin_cinematique\ndialogue fo_arrivee_2\ndrapeau fo_arrivee_vue\nsauvegarder")
ev("== fo_borne_ev\ndialogue fo_borne")
ev("""== fo_archiviste_ev
dialogue_selon choix_foarch fo_archiviste_rappel fo_archiviste
arreter_si choix_foarch
choix foarch 3 La première|La deuxième|La troisième|La quatrième
dialogue_selon choix_foarch fo_archiviste_ok fo_archiviste_non
arreter_si_pas choix_foarch
@@ARCH@@flash
sauvegarder""")
ev("== fo_apres_croissant\ndrapeau fo_croissant_vaincu\n@@CROISSANT@@dialogue fo_croissant_vaincu\nsauvegarder")
ev("== fo_feu_ev\ndialogue_selon vu_fo_feu fo_feu_encore fo_feu\ndrapeau vu_fo_feu\nsauvegarder")
ev("""== fo_fresque_ev
dialogue_selon fo_eclipse_vaincue fo_fresque_apres fo_fresque
arreter_si fo_eclipse_vaincue
ranger fo_legende
arreter_si_pas recit_fo_legende
flash
dialogue fo_legende_fin
sauvegarder
aller astre_eclipse vestibule""")
ev("== fo_eclipse_ev\nsi_pas vu_fo_eclipse\nattendre 20\ncinematique astre_nuit\ndialogue fo_eclipse\nfin_cinematique\ndialogue fo_eclipse_2\ndrapeau vu_fo_eclipse")
ev("== fo_soleil_ev\narreter_si_pas fo_eclipse_vaincue\naller astre_grand_lever eclipse")
ev("== fo_apres_eclipse\ndrapeau fo_eclipse_vaincue\ndialogue fo_eclipse_vaincue\nsauvegarder\naller astre_grand_lever eclipse")
ev("== fo_lever_ev\nsi_pas vu_fo_lever\nattendre 20\ncinematique astre_lever\ndialogue fo_lever\nfin_cinematique\ndialogue fo_lever_2\ndrapeau vu_fo_lever\nsauvegarder")
ev("== fo_portes_ev\ndialogue fo_portes_1\ncinematique astre_portes\ndialogue fo_portes_2\nfin_cinematique\ndialogue fo_portes_3\ndrapeau fo_portes\nsauvegarder\nflash\naller forge_seuil porte")
ev("== fo_portes_deja_ev\ndialogue fo_portes_encore\nflash\naller forge_seuil porte")


if __name__ == "__main__":
    for (ev_id, drapeau, c, sc) in PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, sc))
    ouvre = lambda c, d: "".join("tuile %d %d %s\n" % q for q in c.ponts_resolus.get(d, []))                                    # noqa: E731
    S = {"@@ARCH@@": ouvre(archives, "choix_foarch"), "@@CROISSANT@@": ouvre(quartier, "fo_croissant_vaincu"), "@@OUVRE_cabane@@": ouvre(observatoire, "constel_cabane")}
    S.update({"@@OUVRE_%s@@" % n: "" for n in ("lanterne", "cerfvolant", "cle", "livre", "epee")})
    for a, b in S.items(): monde.EVENEMENTS[:] = [e.replace(a, b) for e in monde.EVENEMENTS]
    for c in CARTES: orner(c)
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(48, "Chapitre 4, la montée vers la Forge des Étoiles", M["outil"])
    print("astre :", n, "cartes")
