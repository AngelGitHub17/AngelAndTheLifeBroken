#!/usr/bin/env python3
"""Chapitre 4 — MONDE 3 : la Grande Bibliothèque (cartes/livres_*.txt), 30 cartes.

De DidiKaria (22/12/2026) : le monde, sa place et le troisième éclat ; les frères de Karia parlent un peu de lui.
PROPOSITION (le reste) : Octavie la bibliothécaire, Anselme le copiste, les mots disparus, les trois
livres où l'on entre (le Commandant, le Géant, le Bonhomme de neige), le Relieur et la Grande Rature.

Nouveau : « ranger SCENE » (source/recit.c), une histoire à remettre dans l'ordre au stylet ; les
chouettes de pierre du silence (« oeil », comme dans la Geôle) ; des livres dont on visite l'intérieur.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monde  # noqa: E402
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from dimension_commun import terrain, orner, pont_cond  # noqa: E402

M = {"prefixe": "livres_", "titre": "Chapitre 4 — Monde 3", "lieu": "Grande Bibliothèque",
     "outil": "construire_livres.py", "ambiance": "poussiere"}
CARTES, PORTES, FIGEES = [], [], []


def C(court, num, titre, w=26, h=18, iles=None, decor="AaaprZ", mur=True, theme="livres"):
    c = Carte(M, court, num, titre, titre, w, h, theme, fond=",", bord=None)
    c.iles = iles or [(w // 2, h // 2, w // 2 - 2, h // 2 - 2, True)]
    c.village, c.ponts_cond, c.mur, c.choix_decor = False, [], mur, decor
    CARTES.append(c)
    return c


def gate(c, cote, pos, drapeau, larg=2):
    cases = [{"E": (c.w - 1 - p, pos + k), "O": (p, pos + k), "N": (pos + k, p), "S": (pos + k, c.h - 1 - p)}[cote] for k in range(larg) for p in (1, 2)]
    c.ponts_cond.append((cases, drapeau, "=", False))


def epreuve(c, genre, ident, x, y, tuile, devant, enleve=False):
    d = "%s_%s" % (genre, ident)
    c[x, y] = tuile
    c.l("%s %s %d %d li_%s_ev li_%s_fini" % (genre, ident, x, y, ident, ident))
    if enleve:
        c.l("si %s tuile %d %d ," % (d, x, y)); c.ouvrir.append((x, y, ","))
    c.voir(devant[0], devant[1], ident)
    PORTES.append(("li_%s_ev" % ident, d, c, "li_%s_ok" % ident))


perron = C("perron", 1, "Le Perron", 26, 18, mur=False, decor="lnAa")
hall = C("grand_hall", 2, "Le Grand Hall", 32, 24, decor="AarlnG")
prets = C("bureau_prets", 3, "Le Bureau des prêts", 24, 16, decor="aAl")
voyages = C("rayon_voyages", 4, "Le Rayon des Voyages", 26, 18, decor="rrpAaW")
mer1 = C("capitaine_quai", 5, "Le Commandant, première page", 28, 18, mur=False, theme="abysses", decor="AAaarl")
mer2 = C("capitaine_epave", 6, "Le Commandant, page du milieu", 28, 20, mur=False, theme="abysses", decor="AaarrG")
mer3 = C("capitaine_salon", 7, "Le Commandant, dernière page", 26, 18, mur=False, theme="abysses", decor="Aaal")
galerie = C("galerie_echelles", 8, "La Galerie des échelles", 28, 20, decor="ppppAa")
scriptorium = C("scriptorium", 9, "Le Scriptorium", 24, 18, decor="}}al")
reliure = C("atelier_reliure", 10, "L'Atelier de reliure", 26, 18, decor="A}ap")
contes = C("rayon_contes", 11, "Le Rayon des Contes", 26, 18, decor="ZAal")
geant1 = C("geant_tapis", 12, "Le Géant, première page", 28, 18, mur=False, theme="geant", decor="aarrl")
geant2 = C("geant_bureau", 13, "Le Géant, page du milieu", 28, 20, mur=False, theme="geant", decor="arnGv")
geant3 = C("geant_poche", 14, "Le Géant, dernière page", 26, 18, mur=False, theme="geant", decor="aarl")
silence = C("salle_silence", 15, "La Salle du silence", 26, 18)
droit = C("rayon_droit", 16, "Le Rayon du Droit", 26, 18, decor="Anlp")
rencontres = C("rayon_rencontres", 17, "Le Rayon des Rencontres", 26, 18, decor="ZZlaW")
index = C("salle_index", 18, "La Salle des index", 26, 18, decor="W}Gl")
jardin = C("jardin_lecture", 19, "Le Jardin de lecture", 26, 20, mur=False, decor="ZZln")
passerelle = C("passerelle_papier", 20, "La Passerelle de papier", 30, 18, [(7, 9, 5, 6, True), (22, 9, 5, 6, False)], mur=False, decor="al")
saisons = C("rayon_saisons", 21, "Le Rayon des Saisons", 26, 18, decor="rAapl")
neige1 = C("neige_colline", 22, "Bonhomme de neige, première page", 28, 18, mur=False, theme="glace", decor="AAaar")
neige2 = C("neige_village", 23, "Bonhomme de neige, au milieu", 28, 20, mur=False, theme="glace", decor="AaalW")
neige3 = C("neige_cave", 24, "Bonhomme de neige, dernière page", 26, 18, mur=False, theme="glace", decor="aarl")
puits = C("puits_lettres", 25, "Le Puits aux lettres", 28, 20, decor="AaaG")
encrier = C("salle_encres", 26, "La Salle des encres", 24, 18, decor="}Wl")
reserve = C("reserve_interdite", 27, "La Réserve interdite", 28, 18)
porte_mots = C("porte_mots", 28, "La Porte des mots", 24, 18, decor="GGl")
coupole = C("coupole", 29, "La Coupole", 30, 22, decor="GG")
matin = C("salle_matin", 30, "La Salle de lecture du matin", 26, 20, mur=False, decor="Zlr")
LIVRES = (mer1, mer2, mer3, geant1, geant2, geant3, neige1, neige2, neige3)

relier(perron, "N", 12, hall, "S", 15)
relier(hall, "E", 11, prets, "O", 7)
relier(prets, "N", 11, scriptorium, "S", 11)
relier(scriptorium, "E", 8, reliure, "O", 8)
relier(hall, "O", 11, voyages, "E", 8)
relier(voyages, "N", 12, galerie, "S", 13)
relier(galerie, "N", 13, puits, "S", 13)
relier(puits, "E", 9, contes, "O", 8)
relier(contes, "N", 12, silence, "S", 12)
relier(silence, "E", 8, droit, "O", 8)
relier(droit, "N", 12, rencontres, "S", 12)
relier(silence, "O", 8, index, "E", 8)
relier(index, "O", 8, jardin, "E", 9)
relier(index, "N", 12, passerelle, "S", 6)
relier(passerelle, "N", 21, saisons, "S", 12)
relier(saisons, "E", 8, encrier, "O", 8)
relier(mer1, "N", 13, mer2, "S", 13); relier(mer2, "N", 13, mer3, "S", 12)
relier(geant1, "N", 13, geant2, "S", 13); relier(geant2, "N", 13, geant3, "S", 12)
relier(neige1, "N", 13, neige2, "S", 13); relier(neige2, "N", 13, neige3, "S", 12)
relier(hall, "N", 15, porte_mots, "S", 11)

gate(prets, "N", 11, "li_carte")                     # la carte de lecteur
gate(hall, "O", 11, "li_carte"); gate(hall, "N", 15, "li_carte")
gate(galerie, "N", 13, "provoc_lipv")
gate(puits, "E", 9, "ombre_liom")
gate(index, "N", 12, "choix_livide")
gate(mer2, "N", 13, "source_lisrc"); gate(geant2, "N", 13, "roc_liroc"); gate(neige2, "N", 13, "brasero_libr")
pont_cond(passerelle, (13, 9), (14, 9), "jamais_li", "=")


def salle_a_chouettes(c, murs, yeux):
    """Une salle ouverte avec des étagères pour se cacher ; les chouettes ferment les yeux une fois sur deux."""
    terrain_plein(c)
    for (x0, y0, x1, y1) in murs: c.rect(x0, y0, x1, y1, "#")
    for (x, y, per, dirs) in yeux:
        c[x, y] = "?"; c.l("oeil %d %d %d %s" % (x, y, per, dirs)); c.voir(x, y, "chouette")


def terrain_plein(c):
    c.rect(0, 0, c.w - 1, c.h - 1, "#"); c.rect(2, 2, c.w - 3, c.h - 3, "m")
    c.taillages = [t[:5] + ("m",) if t[0] == "passage" else t for t in c.taillages]
    c.exterieur = False; FIGEES.append(c); c.ponts_resolus = {}
    c.tailler()


for c in CARTES:
    c.exterieur = not c.mur
    if c.theme != "livres": c.ambiance = {"abysses": "poussiere", "geant": "poussiere", "glace": "neige"}[c.theme]
    if c in (silence, reserve): continue
    terrain(c)
    if c.mur:
        portes = {(x, y) for cases in c.ponts_resolus.values() for (x, y, _) in cases}
        for y in range(c.h):
            for x in range(c.w):
                if c[x, y] == "~" and (x, y) not in portes: c[x, y] = "#"
                elif c[x, y] in "=:,": c[x, y] = "m"
        c.sol_orne = "m"
        c.taillages = [t[:5] + ("m",) if t[0] == "passage" else t for t in c.taillages]

salle_a_chouettes(silence, ((5, 5, 5, 7), (8, 11, 11, 11), (9, 4, 9, 7), (16, 5, 16, 8), (15, 12, 18, 12), (20, 6, 20, 7), (4, 11, 5, 11), (21, 11, 21, 13)),
                  ((12, 3, 90, "B-"), (7, 9, 100, "D-G-"), (18, 9, 100, "G-B-")))
relier(encrier, "E", 8, reserve, "O", 8)
encrier.taillages[-2:] = [t[:5] + ("m",) for t in encrier.taillages[-2:]]
encrier.rect(encrier.w - 5, 8, encrier.w - 1, 9, "m")
salle_a_chouettes(reserve, ((5, 4, 5, 6), (5, 11, 5, 13), (9, 6, 9, 11), (13, 2, 13, 6), (13, 11, 13, 15), (17, 6, 17, 11), (21, 4, 21, 7), (21, 10, 21, 13)),
                  ((7, 3, 96, "B-"), (11, 14, 96, "H-"), (15, 3, 96, "B-"), (19, 14, 90, "H-G-")))
for (x, y) in ((3, 3), (7, 7), (13, 6), (18, 4), (23, 4), (3, 14), (10, 14), (23, 14)):
    if silence[x, y] == "m": silence[x, y] = "l" if x % 2 else "a"
for (x, y) in ((3, 3), (3, 13), (11, 4), (15, 13), (19, 4), (25, 3)):
    if reserve[x, y] == "m": reserve[x, y] = "A"


# ---------------------------------------------------------------------------
# Outils de placement
# ---------------------------------------------------------------------------
def une_fois(c, nom, avant=""):
    c.debut.append("au_chargement li_%s_ev" % nom)
    ev("== li_%s_ev\nsi_pas vu_li_%s\nattendre 10\n%sdialogue li_%s\ndrapeau vu_li_%s" % (nom, nom, avant, nom, nom))


def coffre(c, ident, x, y):
    c[x, y] = "c"; c.l("coffre li_c_%s %d %d li_coffre Biscuit de lecture" % (ident, x, y)); c.voir(x, y, "coffre")


def panneau(c, x, y, tuile, sc):
    c[x, y] = tuile; c.l("panneau %d %d %s" % (x, y, sc)); c.voir(x, y, sc)


def examiner(c, x, y, tuile, e):
    if tuile: c[x, y] = tuile
    c.l("examiner %d %d %s" % (x, y, e)); c.voir(x, y, e)


def pnj(c, ident, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s P_HABITANT %d %d %s %s %s" % (cond, ident, x, y, d, genre, sc))


def livre(rayon, x, y, n, pages, mot):
    """Un livre où l'on entre : la page de garde, trois feuilles à retrouver, l'histoire à ranger, un mot à rapporter."""
    a, b, z = pages
    for k in (0, 1): rayon[x + k, y + 1] = "m"
    examiner(rayon, x, y, "u", "li_livre%d_ev" % n); rayon.entree("livre%d" % n, x, y + 1, "bas")
    a.ouverture("S", 13, 2, rayon.nom, "livre%d" % n, "garde")
    for k in (13, 14):                                       # jusqu'à la terre
        q = a.h - 1
        while a[k, q] in "~#": a[k, q] = "="; q -= 1
    ev("""== li_livre%d_ev
dialogue_selon li_mot_%d li_livre%d_relu li_livre%d
choix lientre 1 Entrer dans le livre|Le laisser fermé
arreter_si_pas choix_lientre
page
flash
aller %s garde""" % (n, n, n, n, a.nom))
    for k, (c, px, py) in enumerate(((a, 7, 7), (b, 20, 8), (z, 7, 8)), 1):
        for (dx, dy) in ((0, 1), (1, 0), (-1, 0), (0, 0)):
            if c[px + dx, py + dy] in "~": c[px + dx, py + dy] = ","
        examiner(c, px, py, "{", "li_feuille_%d%d_ev" % (n, k))
        ev("""== li_feuille_%d%d_ev
dialogue_selon li_f_%d%d li_feuille_vide li_feuille_%d%d
arreter_si li_f_%d%d
page
drapeau li_f_%d%d
objet Feuille arrachée""" % ((n, k) * 5))
    examiner(z, 13, 6, "}", "li_ranger_%d_ev" % n)
    ev("""== li_ranger_%d_ev
arreter_si li_mot_%d
dialogue li_reliure_%d
arreter_si_pas li_f_%d1
arreter_si_pas li_f_%d2
arreter_si_pas li_f_%d3
dialogue li_ranger_aide
ranger li_histoire_%d
arreter_si_pas recit_li_histoire_%d
retirer_objet Feuille arrachée
retirer_objet Feuille arrachée
retirer_objet Feuille arrachée
flash
dialogue li_histoire_%d_fin
drapeau li_mot_%d
objet Mot « %s »
sauvegarder
page
flash
aller %s livre%d""" % (n, n, n, n, n, n, n, n, n, n, mot, rayon.nom, n))


livre(voyages, 8, 6, 1, (mer1, mer2, mer3), "était")
livre(contes, 17, 6, 2, (geant1, geant2, geant3), "une")
livre(saisons, 8, 6, 3, (neige1, neige2, neige3), "fois")


def ordre(c, noms, y, x0, pas, code, porte_, regle, ok, err, prefixe):
    for k, nom in enumerate(noms):
        x = x0 + pas * k
        for (a, b) in ((x - 1, y), (x + 1, y), (x - 1, y + 1), (x, y + 1), (x + 1, y + 1)): c[a, b] = "#"
        c[x, y] = str(k + 1); c[x, y - 1] = "m"; c.voir(x, y - 1, "dalle %d" % (k + 1))
        c[x, y - 3] = "W"; c.l("panneau %d %d %s_%s" % (x, y - 3, prefixe, nom)); c.voir(x, y - 2, nom)
        c[x, y - 2] = "m"
    c.l("enigme %s porte %d %d ok %s erreur %s" % (code, porte_[0], porte_[1], ok, err), "si enigme_%s tuile %d %d O" % (c.nom[:24], *porte_))
    c[porte_] = "D"; c.ouvrir.append((*porte_, "O"))
    panneau(c, regle[0], regle[1], "<", prefixe + "_regle")


# =============================================================================
# Placements
# =============================================================================
perron.entree("porte", 13, 11, "haut"); perron.depart = (13, 11)
perron.debut.append("au_chargement li_arrivee_ev")
panneau(perron, 17, 8, "<", "li_reglement"); panneau(perron, 9, 8, "n", "li_buste")

une_fois(hall, "hall")
hall.rect(14, 8, 17, 14, ":")
panneau(hall, 11, 9, "G", "li_colonne"); panneau(hall, 21, 14, "r", "li_globe")
pnj(hall, "lecteur", 9, 13, "droite", "li_lecteur", "si_pas li_fini "); pnj(hall, "lecteur2", 9, 13, "droite", "li_lecteur_fin", "si li_fini ")
pnj(hall, "lectrice", 21, 9, "gauche", "li_lectrice", "si_pas li_fini "); pnj(hall, "lectrice2", 21, 9, "gauche", "li_lectrice_fin", "si li_fini ")
examiner(hall, 25, 15, "<", "li_borne_ev"); hall.entree("borne", 24, 15, "gauche")

pnj(prets, "octavie", 12, 6, "bas", "li_octavie_ev", genre="evenement")
for x in (10, 11, 13, 14): prets[x, 7] = "}"
prets[12, 7] = "m"
prets.debut.append("au_chargement li_prets_ev")
panneau(prets, 7, 6, "A", "li_retours")

pnj(scriptorium, "anselme", 12, 7, "bas", "li_anselme_ev", genre="evenement")
panneau(scriptorium, 8, 7, "}", "li_encrier_vide"); examiner(scriptorium, 16, 7, "}", "li_lettre_ev"); une_fois(scriptorium, "scriptorium")

une_fois(reliure, "reliure"); reliure.l("si_pas li_relieur_vaincu rencontre 15 8 li_relieur li_apres_relieur"); coffre(reliure, "reliure", 20, 11)

une_fois(voyages, "voyages"); panneau(voyages, 17, 6, "r", "li_mappemonde"); voyages.l("rencontre 16 12 li_lettres")
pnj(mer1, "commandant", 16, 8, "bas", "li_commandant", "si_pas li_mot_1 "); une_fois(mer1, "mer1"); mer1.l("rencontre 20 11 li_taches")
pnj(mer1, "commandant2", 16, 8, "bas", "li_commandant_fin", "si li_mot_1 ")
epreuve(mer2, "source", "lisrc", 13, 8, "{", (13, 9)); panneau(mer2, 8, 12, "Z", "li_epave"); mer2.l("rencontre 18 13 li_mix")
une_fois(mer3, "mer3"); panneau(mer3, 18, 8, "n", "li_fauteuil")

epreuve(galerie, "provoc", "lipv", 13, 8, "Z", (13, 9), True); une_fois(galerie, "galerie"); galerie.l("rencontre 7 12 li_livres")
panneau(galerie, 20, 9, "p", "li_echelle")
epreuve(puits, "ombre", "liom", 19, 7, "v", (19, 8), True); une_fois(puits, "puits"); puits.l("rencontre 8 8 li_lettres"); coffre(puits, "puits", 7, 13)
panneau(puits, 13, 9, "{", "li_puits_bord")

une_fois(contes, "contes"); panneau(contes, 8, 6, "Z", "li_fauteuil_conte"); pnj(contes, "plumette", 10, 9, "droite", "li_plumette", "si_pas li_fini "); contes.l("rencontre 18 12 li_livres")
pnj(contes, "plumette2", 10, 9, "droite", "li_plumette_fin", "si li_fini ")
une_fois(geant1, "geant1"); pnj(geant1, "miette", 15, 8, "bas", "li_miette", "si_pas li_mot_2 "); pnj(geant1, "miette2", 15, 8, "bas", "li_miette_fin", "si li_mot_2 ")
geant1.l("rencontre 20 11 li_taches")
epreuve(geant2, "roc", "liroc", 13, 8, "v", (13, 9), True); panneau(geant2, 8, 12, "n", "li_tasse"); geant2.l("rencontre 18 13 li_mix")
une_fois(geant3, "geant3"); panneau(geant3, 18, 8, "Z", "li_cles")

une_fois(silence, "silence"); panneau(silence, 23, 7, "<", "li_silence_regle")
une_fois(droit, "droit"); panneau(droit, 8, 6, "}", "li_code"); panneau(droit, 17, 6, "p", "li_echelle_droit"); droit.l("rencontre 18 12 li_livres")
examiner(rencontres, 13, 7, "u", "li_rencontre_ev"); coffre(rencontres, "rencontres", 20, 9); panneau(rencontres, 7, 7, "W", "li_deux_plumes")
une_fois(index, "index")
for k, nom in enumerate(("rouge", "or", "vert", "bleu")): panneau(index, 7 + 4 * k, 6, "W", "li_tiroir_" + nom)
examiner(index, 13, 10, "}", "li_index_livre_ev")
epreuve(jardin, "source", "lisr2", 13, 8, "{", (13, 9)); une_fois(jardin, "jardin"); coffre(jardin, "jardin", 6, 11); panneau(jardin, 18, 8, "Z", "li_banc")
passerelle[8, 9] = "@"; passerelle[20, 9] = "@"
passerelle.l("portail lip 8 9", "portail lip 20 9", "si portail_lip tuile 8 9 &", "si portail_lip tuile 20 9 &", "rencontre 23 12 li_mix")
passerelle.voir(8, 10, "portail"); passerelle.voir(20, 10, "portail"); une_fois(passerelle, "passerelle")

une_fois(saisons, "saisons"); saisons.l("rencontre 17 12 li_lettres"); panneau(saisons, 17, 6, "W", "li_herbier")
une_fois(neige1, "neige1"); pnj(neige1, "jo", 15, 8, "bas", "li_jo", "si_pas li_mot_3 "); pnj(neige1, "lou", 17, 9, "gauche", "li_lou", "si_pas li_mot_3 ")
panneau(neige1, 11, 6, "Z", "li_bonhomme"); neige1.l("rencontre 21 12 li_taches")
pnj(neige1, "jo2", 15, 8, "bas", "li_jo_fin", "si li_mot_3 "); pnj(neige1, "lou2", 17, 9, "gauche", "li_lou_fin", "si li_mot_3 ")
epreuve(neige2, "brasero", "libr", 13, 8, "b", (13, 9)); neige2.l("rencontre 18 13 li_mix")
une_fois(neige3, "neige3"); panneau(neige3, 18, 8, "Z", "li_chapeau")

ordre(encrier, ("bleue", "noire", "rouge", "verte"), 13, 4, 5, "2413", (12, 2), (12, 7), "li_encres_ok", "li_encres_erreur", "li_encre")
for (a, b) in ((11, 0), (12, 0), (13, 0), (11, 1), (13, 1), (11, 2), (13, 2), (11, 3), (13, 3)): encrier[a, b] = "#"
encrier[12, 3] = "m"; encrier[12, 4] = "m"
encrier.l("coffre li_c_encres 12 1 li_coffre Biscuit de lecture"); encrier[12, 1] = "c"; encrier.voir(12, 1, "coffre")
encrier.debut.append("au_chargement li_encrier_ev")
ev("== li_encrier_ev\nsi_pas vu_li_encrier\nattendre 10\ndialogue li_encrier\ndrapeau vu_li_encrier")
une_fois(reserve, "reserve"); examiner(reserve, 24, 8, "{", "li_encre_ev")
# la réserve ne s'ouvre qu'après les encres
for (x, y) in ((22, 8), (22, 9), (21, 8), (21, 9)):
    encrier[x, y] = "#"; encrier.ouvrir.append((x, y, "m")); encrier.l("si enigme_%s tuile %d %d m" % (encrier.nom[:24], x, y))

une_fois(porte_mots, "porte_mots")
examiner(porte_mots, 12, 6, "{", "li_grande_porte_ev")
porte_mots.ouverture("N", 11, 2, coupole.nom, "porte", "coupole"); porte_mots.taillages[-2:] = [t[:5] + ("m",) for t in porte_mots.taillages[-2:]]
GRANDE = [(11, 1), (12, 1), (11, 2), (12, 2)]
for (x, y) in ((11, 3), (12, 3), (11, 4), (12, 4), (11, 5)): porte_mots[x, y] = "m"
for (x, y) in GRANDE: porte_mots[x, y] = "#"; porte_mots.ouvrir.append((x, y, "m")); porte_mots.l("si li_porte_ouverte tuile %d %d m" % (x, y))
coupole.ouverture("S", 14, 2, porte_mots.nom, "coupole", "porte"); coupole.taillages[-2:] = [t[:5] + ("m",) for t in coupole.taillages[-2:]]
for k in (14, 15):
    y = coupole.h - 1
    while coupole[k, y] == "#": coupole[k, y] = "m"; y -= 1
une_fois(coupole, "coupole"); coupole.l("si_pas li_rature_vaincue rencontre 15 10 li_rature li_apres_rature")
examiner(coupole, 15, 4, "{", "li_lutrin_ev")

matin.entree("coupole", 13, 13, "haut"); matin.depart = (13, 13)
matin[13, 5] = "Y"; matin.voir(13, 6, "porte de lumière")
matin.l("examiner 13 5 li_porte_suivante_ev"); examiner(matin, 7, 12, "<", "li_retour_ev")
pnj(matin, "octavie", 17, 9, "gauche", "li_octavie_matin"); pnj(matin, "anselme", 9, 9, "droite", "li_anselme_matin")
matin.debut.append("au_chargement li_matin_ev")

# =============================================================================
# Événements
# =============================================================================
ev("""== li_arrivee_ev
si_pas li_arrivee_vue
attendre 20
cinematique livres_vue
dialogue li_arrivee
fin_cinematique
dialogue li_arrivee_2
drapeau li_arrivee_vue
sauvegarder""")
ev("""== li_prets_ev
si_pas li_carte
attendre 10
dialogue li_octavie
drapeau li_carte
objet Carte de lecteur
dialogue li_octavie_2
sauvegarder""")
ev("== li_octavie_ev\ndialogue_selon li_fini li_octavie_fin li_octavie_rappel")
ev("== li_anselme_ev\ndialogue_selon li_fini li_anselme_fin li_anselme")
ev("""== li_lettre_ev
dialogue_selon vu_li_lettre li_lettre_encore li_lettre
drapeau vu_li_lettre""")
ev("""== li_apres_relieur
drapeau li_relieur_vaincu
dialogue li_relieur_vaincu
drapeau li_ficelle
objet Aiguille du relieur
sauvegarder""")
ev("""== li_index_livre_ev
arreter_si choix_livide
dialogue li_index_question
choix livide 2 Le Rouge|L'Or|Le Vert|Le Bleu
dialogue_selon choix_livide li_index_ok li_index_non
arreter_si_pas choix_livide
@@INDEX@@flash
sauvegarder""")
ev("""== li_rencontre_ev
musique angel
dialogue_selon vu_li_rencontre li_rencontre_encore li_rencontre
drapeau vu_li_rencontre
musique lieu""")
ev("""== li_encre_ev
dialogue_selon li_encre li_encre_deja li_encre_prise
arreter_si li_encre
drapeau li_encre
objet Dernière goutte d'encre
sauvegarder""")
ev("""== li_grande_porte_ev
arreter_si li_porte_ouverte
dialogue li_porte_lire
arreter_si_pas li_mot_1
arreter_si_pas li_mot_2
arreter_si_pas li_mot_3
arreter_si_pas li_encre
arreter_si_pas li_ficelle
drapeau li_porte_ouverte
page
%ssecousse 10
dialogue li_porte_ouverte_sc
sauvegarder""" % "".join("tuile %d %d m\n" % q for q in GRANDE))
ev("""== li_apres_rature
drapeau li_rature_vaincue
dialogue li_rature_vaincue
cinematique livres_mots
dialogue li_eclat
fin_cinematique
objet Éclat du Cœur d'Aube
drapeau eclat_aube_3
drapeau li_fini
dialogue li_apres
flash
sauvegarder
aller livres_salle_matin coupole""")
ev("== li_lutrin_ev\ndialogue_selon li_fini li_lutrin_apres li_lutrin")
ev("== li_matin_ev\nsi_pas vu_li_matin\nattendre 20\ndialogue li_matin\ndrapeau vu_li_matin\nsauvegarder")
ev("== li_retour_ev\ndialogue li_retour\nchoix lire 1 Redescendre au hall|Rester ici\narreter_si_pas choix_lire\nflash\naller livres_grand_hall borne")
ev("== li_borne_ev\ndialogue_selon li_fini li_borne li_borne_avant\narreter_si_pas li_fini\nchoix libo 1 Monter à la salle du matin|Rester ici\narreter_si_pas choix_libo\nflash\naller livres_salle_matin coupole")
ev("== li_porte_suivante_ev\ndialogue li_porte_suivante\nchoix lisu 1 Descendre dans la mine|Pas encore\narreter_si_pas choix_lisu\nflash\nsecousse 12\naller mine_descente porte")

if __name__ == "__main__":
    for (ev_id, drapeau, c, sc) in PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, sc))
    monde.EVENEMENTS[:] = [e.replace("@@INDEX@@", "".join("tuile %d %d %s\n" % q for q in index.ponts_resolus["choix_livide"])) for e in monde.EVENEMENTS]
    # dans la pièce de la bibliothécaire, la carte de lecteur ouvre aussitôt le passage du nord
    monde.EVENEMENTS[:] = [e.replace("objet Carte de lecteur\n", "objet Carte de lecteur\n" + "".join("tuile %d %d %s\n" % q for q in prets.ponts_resolus["li_carte"])) for e in monde.EVENEMENTS]
    for c in CARTES:
        if c in FIGEES: c.tailler()
        else: orner(c)
        if c in LIVRES: c.l("teinte 112 104 88")            # le papier donne à tout une couleur de vieille page
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(42, "Chapitre 4, Grande Bibliothèque", M["outil"])
    print("livres :", n, "cartes")
