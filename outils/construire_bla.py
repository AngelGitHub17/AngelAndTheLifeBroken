#!/usr/bin/env python3
"""Chapitre 6 — MONDE 4 : la Forêt Blanche (cartes/bla_*.txt), 30 cartes.

De DidiKaria : la Forêt Blanche, son remède déjà mangé, et ce que Noam y fait (validés).
PROPOSITION (le reste) : la forêt sans ombres, ses habitants, le fil, la chaussette, les combats et toutes les paroles.

Nouveau : marcher sur l'ombre des arbres (ligne « ombres », source/exploration.c et outils/ombres.py).
"""
import collections
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monde  # noqa: E402
import ombres  # noqa: E402
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from dimension_commun import terrain, orner  # noqa: E402

M = {"prefixe": "bla_", "titre": "Chapitre 6", "lieu": "Forêt Blanche",
     "outil": "construire_bla.py", "ambiance": "poussiere"}
CARTES, PORTES = [], []


def C(court, num, titre, w=26, h=18, iles=None, theme="blanche", decor="AAa.", genre="foret"):
    """genre : « vallee » (le vide autour), « foret » (murs et jardins), « maison » (les salles)."""
    c = Carte(M, court, num, titre, titre, w, h, theme, fond=",", bord=None)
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
    c.l("%s %s %d %d bl_%s_ev bl_%s_fini" % (genre, ident, x, y, ident, ident))
    if enleve:
        c.l("si %s tuile %d %d ," % (d, x, y)); c.ouvrir.append((x, y, ","))
    c.voir(devant[0], devant[1], ident)
    PORTES.append(("bl_%s_ev" % ident, d, c, "bl_%s_ok" % ident))



CH = []


def K(court, titre, w, h, genre="vallee", decor="Aa"):
    c = C(court, len(CH) + 1, titre, w, h, genre=genre, decor=decor); CH.append(c); return c


oree = K("oree", "L'Orée", 28, 18, decor="AAa")
chemin = K("chemin", "Le Chemin sans ombre", 28, 18, decor="AAV")
hameau = K("hameau", "Le Hameau des Convalescents", 32, 24, decor="IGl")
dortoir = K("dortoir", "La Maison des Rhumes", 28, 16, "maison", "ZZ}")
etang = K("etang", "L'Étang gelé", 30, 20, decor="AaV")
ombres1 = K("ombres_1", "La Première Tache", 24, 18, decor="A")
source = K("source", "La Source tiède", 26, 18, decor="aaA")
serre = K("serre", "La Serre d'Achillée", 28, 16, "maison", "nnl")
ruches = K("ruches", "Les Ruches", 28, 18, decor="VVa")
bouleaux = K("bouleaux", "Le Bois des Bouleaux", 30, 20, decor="AAA")
taniere = K("taniere", "L'Écorce d'argent", 30, 20, decor="Aar")
lisiere = K("lisiere", "Le Grand Blanc", 30, 18, decor="AV")
ombres2 = K("ombres_2", "Le Lac de blanc", 26, 19, decor="A")
pont = K("pont", "Le Pont de givre", 28, 20, decor="lA")
combe = K("combe", "La Combe", 28, 18, decor="AAr")
cabane = K("cabane", "La Cabane vide", 24, 16, "maison", "r}l")
muet = K("muet", "Le Bois muet", 30, 20, decor="AAv")
crete = K("crete", "La Crête", 30, 18, decor="AvV")
ombres3 = K("ombres_3", "La Dernière Tache", 28, 19, decor="A")
ronces = K("ronces", "La Grille aux cinq pétales", 28, 18, decor="aaG")
clairiere = K("clairiere", "La Clairière", 26, 18, decor="Aa")
coeur = K("coeur", "Le Cœur", 30, 20, decor="vvA")
bord = K("bord", "Le Bord", 24, 18, decor="A")
dedans1 = K("dedans_1", "Dedans", 24, 18, decor="A")
dedans2 = K("dedans_2", "Dedans", 28, 20, decor="A")
dedans3 = K("dedans_3", "Le Fond", 24, 18, decor="A")
neige = K("neige", "La Neige, avec des ombres", 30, 18, decor="AAa")
hameau_soir = K("hameau_soir", "Le Hameau, le soir", 32, 22, decor="IGl")
soir = K("soir", "Le Feu", 26, 18, decor="AAr")
sortie = K("sortie", "L'Autre Lisière", 32, 18, decor="Aa.")
assert len(CH) == 30, len(CH)


def suite(*cs):
    for a, b in zip(cs, cs[1:]): relier(a, "N", a.w // 2 - 1, b, "S", b.w // 2 - 1)


suite(oree, chemin, hameau, lisiere, ombres2, pont, combe, cabane, muet, crete, ombres3, ronces, clairiere, coeur, bord, neige, hameau_soir, soir, sortie)
relier(hameau, "O", 11, dortoir, "E", 7); suite(dortoir, etang, ombres1, source)
relier(hameau, "E", 11, serre, "O", 7); suite(serre, ruches, bouleaux, taniere)
suite(dedans1, dedans2, dedans3)
for c, d in ((hameau, "bl_nord"), (ombres1, "ombres_bl1"), (serre, "brasero_blbr"), (lisiere, "provoc_blpv"), (ombres2, "ombres_bl2"), (pont, "egide_bleg"), (ombres3, "ombres_bl3"), (coeur, "bl_harfang"), (bord, "bl_apres")):
    gate(c, "N", c.w // 2 - 1, d)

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
    c.debut.append("au_chargement bl_%s_ev" % nom)
    ev("== bl_%s_ev\nsi_pas vu_bl_%s\nattendre 10\n%sdialogue bl_%s\n%sdrapeau vu_bl_%s" % (nom, nom, avant, nom, apres, nom))


def coffre(c, ident, x, y):
    c[x, y] = "c"; c.l("coffre bl_c_%s %d %d bl_coffre Miel de sapin" % (ident, x, y)); c.voir(x, y, "coffre")


def panneau(c, x, y, tuile, sc):
    c[x, y] = tuile; c.l("panneau %d %d %s" % (x, y, sc)); c.voir(x, y, sc)


def examiner(c, x, y, tuile, e):
    if tuile: c[x, y] = tuile
    c.l("examiner %d %d %s" % (x, y, e)); c.voir(x, y, e)


def pnj(c, ident, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s P_HABITANT %d %d %s %s %s" % (cond, ident, x, y, d, genre, sc))


def proces(c, x, y, n, tid, phrase, preuve, avant, apres):
    """La barre d'une chambre : on écoute, on trouve la contradiction (temoin_ID)."""
    examiner(c, x, y, "Z", "bl_barre_%s_ev" % tid)
    ev("== bl_barre_%s_ev\ndialogue_selon %s %s_deja %s\narreter_si %s\ntemoignage %s %d %d\narreter_si_pas temoin_%s\n%s" % (tid, n, avant, avant, n, tid, phrase, preuve, tid, apres))


def quelquun(c, ident, perso, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s %s %d %d %s %s %s" % (cond, ident, perso, x, y, d, genre, sc))


def cristal(c, x, y):
    c[x, y] = "S"; c.voir(x, y + 1, "cristal")



FIGEES, SOLUTIONS = [], {}
SENS = ("haut", "à droite", "en bas", "à gauche")


# ---------------------------------------------------------------------------
# Les taches de blanc : des îles, des arbres, des cadrans (outils/ombres.py)
# ---------------------------------------------------------------------------
def tache(c, n, w, h, iles, arbres, cadrans, long, graine, vise):
    FIGEES.append(c.nom); W, H = c.w, c.h; X, Y = W // 2 - w // 2, 3; g, sens, sol = ombres.inventer(w, h, iles, arbres, cadrans, long, graine, 6000, vise)
    c.rect(0, 0, W - 1, H - 1, "~")
    for (x, y), t in g.items(): c[X + x, Y + y] = t
    for t in c.taillages:
        if t[0] == "passage":
            _, x, y = t[:3]; dy = 1 if y == 0 else -1
            while c[x, y] == "~": c[x, y] = ":"; y += dy
    c.l("ombres bl%d bl_ombres%d_ev %d %d" % (n, n, sens, long)); une_fois(c, "ombres_%d" % n)
    ev("== bl_ombres%d_ev\nflash\n@@O%d@@dialogue bl_ombres_ok_%d\nsauvegarder" % (n, n, n))
    noms = {}; txt = []
    for (q, s) in sol[1]: noms.setdefault(q, "ABCDEF"[len(noms)]); txt.append((noms[q], SENS[s]))
    SOLUTIONS[c.nom] = "cadrans : %s ; tours : %s" % (", ".join("%s (%d, %d)" % (v, X + q[0], Y + q[1]) for q, v in noms.items()), ", ".join("%s %s" % t for t in txt))


tache(ombres1, 1, 16, 12, 5, 7, 2, 4, 1, 4); tache(ombres2, 2, 18, 13, 7, 8, 3, 4, 2, 6); tache(ombres3, 3, 20, 13, 8, 8, 4, 4, 3, 8)

# Le bord, et dedans : faits à la main
FIGEES += [bord.nom, dedans1.nom, dedans2.nom, dedans3.nom]
bord.rect(0, 0, 23, 17, "~"); bord.rect(5, 3, 18, 14, ","); bord.rect(11, 0, 12, 17, ":")
for x, y in ((5, 3), (6, 3), (17, 3), (18, 3), (5, 6), (18, 6), (5, 13), (18, 13), (7, 14), (16, 14)): bord[x, y] = "A"
for x in range(14, 18):
    for y in range(8, 12): bord[x, y] = "v"
bord[13, 9] = "v"; bord[8, 9] = "r"; bord.l("si noam_mort remplacer v ,")
for c, cases in ((dedans1, [(11, 13, 12, 16), (7, 12, 12, 13), (7, 8, 8, 13), (7, 8, 16, 9), (15, 4, 16, 9), (11, 4, 16, 5), (11, 0, 12, 5)]),
                 (dedans2, [(13, 15, 14, 19), (4, 14, 23, 15), (4, 8, 5, 15), (22, 8, 23, 15), (4, 8, 23, 9), (13, 0, 14, 9)]),
                 (dedans3, [(11, 8, 12, 17), (8, 5, 15, 9)])):
    c.rect(0, 0, c.w - 1, c.h - 1, "~")
    for a, b, d, e in cases: c.rect(a, b, d, e, "m")
for x, y in ((3, 7), (7, 7), (9, 10), (12, 10), (15, 10), (19, 10), (24, 9), (24, 13), (3, 12), (9, 13), (17, 13), (20, 16), (8, 16), (11, 4), (16, 5)): dedans2[x, y] = "a"
for x, y in ((9, 10), (14, 10), (7, 6), (16, 7), (7, 8), (16, 5)): dedans3[x, y] = "a"

# =============================================================================
# Placements
# =============================================================================
oree.entree("perron", 13, 14, "haut"); oree.depart = (13, 14); oree.debut.append("au_chargement bl_arrivee_ev"); panneau(oree, 17, 9, "<", "bl_ecriteau"); examiner(oree, 9, 13, "<", "bl_retour_ev"); cristal(oree, 18, 12)
une_fois(chemin, "chemin"); pnj(chemin, "perce", 15, 6, "bas", "bl_perce"); panneau(chemin, 10, 8, "V", "bl_borne"); chemin.l("rencontre 20 11 bl_lievres")
une_fois(hameau, "hameau"); pnj(hameau, "achillee", 16, 9, "bas", "bl_achillee_ev", genre="evenement"); panneau(hameau, 12, 7, "I", "bl_puits"); cristal(hameau, 21, 14); quelquun(hameau, "angel_h", "P_ANGEL_ANGE", 18, 9, "gauche", "bl_achillee_rappel", cond="si bl_garde si_pas bl_nord ")
une_fois(dortoir, "dortoir"); pnj(dortoir, "atchoum", 11, 6, "droite", "bl_atchoum"); pnj(dortoir, "tilleul", 17, 7, "gauche", "bl_tilleul"); panneau(dortoir, 14, 5, "Z", "bl_lit"); coffre(dortoir, "dortoir", 8, 10)
une_fois(etang, "etang"); pnj(etang, "hoquet", 12, 8, "droite", "bl_hoquet"); panneau(etang, 18, 9, "V", "bl_glace"); etang.l("rencontre 21 13 bl_flocons"); cristal(etang, 8, 13)
source.debut.append("au_chargement bl_source_ev"); epreuve(source, "source", "blsrc", 12, 6, "V", (12, 7)); panneau(source, 16, 9, "a", "bl_mousse"); coffre(source, "source", 8, 11); cristal(source, 17, 12)
une_fois(serre, "serre"); epreuve(serre, "brasero", "blbr", 13, 5, "{", (13, 6)); pnj(serre, "migraine", 17, 8, "gauche", "bl_migraine"); panneau(serre, 9, 7, "n", "bl_pots"); cristal(serre, 8, 10)
une_fois(ruches, "ruches"); panneau(ruches, 17, 8, "V", "bl_ruche"); ruches.l("rencontre 9 11 bl_lievres"); coffre(ruches, "ruches", 20, 12)
une_fois(bouleaux, "bouleaux"); pnj(bouleaux, "copeau", 12, 8, "droite", "bl_bucheron"); panneau(bouleaux, 18, 7, "A", "bl_coeurs"); bouleaux.l("rencontre 21 13 bl_souches"); cristal(bouleaux, 8, 13)
une_fois(taniere, "taniere"); taniere.l("si_pas bl_ecorce rencontre 14 8 bl_bonhomme bl_apres_bonhomme"); taniere.voir(14, 9, "boss"); panneau(taniere, 19, 12, "W", "bl_echarpe"); cristal(taniere, 9, 13)
une_fois(lisiere, "lisiere"); epreuve(lisiere, "provoc", "blpv", 14, 5, "V", (14, 6)); panneau(lisiere, 18, 10, "V", "bl_traces"); lisiere.l("rencontre 8 11 bl_flocons"); cristal(lisiere, 21, 12)
une_fois(pont, "pont"); epreuve(pont, "egide", "bleg", 13, 7, "l", (13, 8)); pont.l("rencontre 20 12 bl_lievres"); cristal(pont, 8, 13)
une_fois(combe, "combe"); panneau(combe, 17, 8, "W", "bl_banc"); combe.l("rencontre 9 11 bl_mix"); coffre(combe, "combe", 20, 12)
cabane.debut.append("au_chargement bl_cabane_ev"); panneau(cabane, 11, 5, "{", "bl_feu"); quelquun(cabane, "leo_c", "P_LEO", 8, 7, "droite", "bl_l_leo"); quelquun(cabane, "elina_c", "P_ELINA", 15, 7, "gauche", "bl_l_elina"); cristal(cabane, 15, 10)
une_fois(muet, "muet"); panneau(muet, 18, 8, "A", "bl_ruban"); muet.l("rencontre 9 12 bl_souches"); muet.l("rencontre 21 13 bl_flocons"); cristal(muet, 8, 7)
une_fois(crete, "crete"); panneau(crete, 18, 7, "V", "bl_vue"); crete.l("rencontre 9 10 bl_mix"); coffre(crete, "crete", 21, 11)
une_fois(ronces, "ronces"); panneau(ronces, 16, 6, "G", "bl_grille"); cristal(ronces, 9, 11)
clairiere.debut.append("au_chargement bl_clairiere_ev"); panneau(clairiere, 13, 7, "V", "bl_socle"); cristal(clairiere, 8, 12)
coeur.debut.append("au_chargement bl_harfang_ev"); coeur.l("si_pas bl_harfang rencontre 14 8 bl_harfang bl_apres_harfang"); coeur.voir(14, 9, "boss"); cristal(coeur, 9, 14)
bord.entree("dedans", 12, 9, "droite"); bord.debut.append("si_pas noam_dedans au_chargement bl_bord_ev"); bord.debut.append("si noam_mort si_pas bl_apres au_chargement bl_apres_ev"); panneau(bord, 9, 6, "V", "bl_socle_2"); cristal(bord, 8, 12)

dedans1.entree("bord", 12, 15, "haut"); dedans1.depart = (12, 15); une_fois(dedans1, "dedans_1", apres="sauvegarder\n"); panneau(dedans1, 6, 10, "Z", "bl_porte_perdue"); panneau(dedans1, 17, 6, "}", "bl_ballon"); dedans1.l("declencheur 11 2 bl_un_coup_ev"); dedans1.l("declencheur 12 2 bl_un_coup_ev")
une_fois(dedans2, "dedans_2"); panneau(dedans2, 12, 16, "Z", "bl_page_perdue"); panneau(dedans2, 24, 11, "Z", "bl_horloge"); panneau(dedans2, 6, 10, "a", "bl_d_herisson")
une_fois(dedans3, "dedans_3"); dedans3[11, 5] = "W"; examiner(dedans3, 11, 5, "W", "bl_fond_ev")

une_fois(neige, "neige"); neige.l("rencontre 21 11 bl_souches"); cristal(neige, 9, 11)
une_fois(hameau_soir, "hameau_soir"); pnj(hameau_soir, "achillee_s", 16, 9, "bas", "bl_tisane_ev", genre="evenement"); pnj(hameau_soir, "atchoum_s", 11, 11, "droite", "bl_h_atchoum"); pnj(hameau_soir, "hoquet_s", 20, 12, "gauche", "bl_h_hoquet"); pnj(hameau_soir, "perce_s", 20, 6, "bas", "bl_h_perce"); cristal(hameau_soir, 10, 15)
soir.debut.append("au_chargement bl_soir_ev"); panneau(soir, 12, 8, "{", "bl_s_feu"); cristal(soir, 8, 12)
une_fois(sortie, "sortie", apres="drapeau bl_fini\nsauvegarder\n"); sortie.entree("maison", 15, 12, "bas"); sortie.entree("rivage", 15, 7, "bas"); panneau(sortie, 18, 8, "<", "bl_liste"); examiner(sortie, 9, 12, "<", "bl_ruelle_ev"); examiner(sortie, 15, 5, "G", "bl_porte_suivante_ev"); cristal(sortie, 21, 12)

# =============================================================================
# Événements
# =============================================================================
ev("== bl_arrivee_ev\nsi_pas bl_arrivee_vue\nattendre 20\ncinematique bla_vue\ndialogue bl_arrivee\nfin_cinematique\ndialogue bl_arrivee_2\ndrapeau bl_arrivee_vue\nsauvegarder")
ev("== bl_retour_ev\ndialogue bl_retour\nchoix blret 1 Redescendre|Rester\narreter_si_pas choix_blret\nflash\naller thc_perron foret")
ev("== bl_achillee_ev\narreter_si bl_nord\ndialogue_selon bl_garde bl_achillee_rappel bl_achillee\nsi_pas bl_garde\nflash\nperdre P_ANGEL_ANGE P_KAEL\ndrapeau bl_garde\nsauvegarder")
E_OK = "arreter_si bl_nord\narreter_si_pas bl_eau\narreter_si_pas bl_ecorce\n"
ev("== bl_achillee_ok_ev\n" + E_OK + "attendre 10\ndialogue bl_achillee_ok\nobjet Flacon\ngroupe_ajouter P_ANGEL_ANGE\ndrapeau bl_nord\n@@NORD@@sauvegarder")
hameau.debut.append("si bl_eau si bl_ecorce si_pas bl_nord au_chargement bl_achillee_ok_ev")
ev("== bl_source_ev\nsi_pas vu_bl_source\nattendre 10\ndialogue bl_source\ndrapeau vu_bl_source")
ev("== bl_apres_bonhomme\ndialogue bl_bonhomme_vaincu\ndrapeau bl_ecorce\nobjet Écorce d'argent\nsauvegarder")
ev("== bl_cabane_ev\nsi_pas vu_bl_cabane\nattendre 20\ndialogue bl_cabane\ndialogue bl_veillee\ncinematique bla_veillee\ndialogue bl_veillee_cine\nattendre 40\ndialogue bl_nuit\nattendre 40\nfin_cinematique\ndrapeau vu_bl_cabane\nsauvegarder")
ev("== bl_clairiere_ev\nsi_pas vu_bl_clairiere\nattendre 20\ndialogue bl_clairiere\ncinematique bla_clairiere\ndialogue bl_clairiere_cine\nattendre 30\nfin_cinematique\ndrapeau vu_bl_clairiere\nsauvegarder")
ev("== bl_harfang_ev\nsi_pas vu_bl_harfang\nattendre 20\nsecousse 30\ndialogue bl_harfang_avant\ndrapeau vu_bl_harfang")
ev("== bl_apres_harfang\nmusique rien\ndialogue bl_harfang_vaincu\ndrapeau bl_harfang\n@@HARFANG@@sauvegarder")
# Noam entre dans l'ombre (DidiKaria)
ev("== bl_bord_ev\nattendre 20\ndialogue bl_bord\ndialogue bl_fil\ncinematique bla_bord\ndialogue bl_bord_cine\nattendre 40\ndrapeau noam_dedans\nseul P_NOAM\nfin_cinematique\naller bla_dedans_1 bord")
ev("== bl_un_coup_ev\nsi_pas vu_bl_un_coup\ndialogue bl_un_coup\ndrapeau vu_bl_un_coup")
RETOUR = "".join("groupe_ajouter %s\n" % p for p in ("P_LEO", "P_CHAOS", "P_ELIOR", "P_KARIA", "P_ELINA", "P_ANGEL_ANGE"))
ev("== bl_fond_ev\nmusique rien\ncinematique bla_dedans\ndialogue bl_dedans_cine\ncinematique bla_choix\ndialogue bl_choix\nattendre 20\ndialogue bl_sienne\ncinematique bla_ferme\ndialogue bl_ferme_cine\nattendre 80\ndrapeau noam_mort\nseul P_KAEL\n" + RETOUR + "perdre P_NOAM P_KAEL\nfin_cinematique\naller bla_bord dedans")
ev("== bl_apres_ev\nattendre 30\ndialogue bl_apres\ncinematique bla_papier\ndialogue bl_papier_cine\nattendre 60\nfin_cinematique\ndialogue bl_apres_2\ndrapeau bl_apres\n@@APRES@@sauvegarder")
ev("== bl_tisane_ev\ndialogue bl_h_achillee\narreter_si bl_tisane\ndrapeau bl_tisane\nobjet Tisane d'Achillée\nsauvegarder")
ev("== bl_soir_ev\nsi_pas vu_bl_soir\nattendre 20\ndialogue bl_soir\ncinematique bla_soir\ndialogue bl_soir_cine\nattendre 60\nfin_cinematique\ndrapeau vu_bl_soir\nsauvegarder")
ev("== bl_ruelle_ev\ndialogue bl_ruelle\nchoix blrue 1 Rentrer à la maison|Rester ici\narreter_si_pas choix_blrue\nflash\naller gtr_maison fete")
ev("== bl_porte_suivante_ev\ndialogue bl_porte_suivante\nchoix bliriv 1 Vers la mer|Pas encore\narreter_si_pas choix_bliriv\nflash\naller riv_dune perron")
for k, ou in ((7, "bla_sortie maison"),): ev("== c6_repartir_%d_ev\ndialogue c6_repartir\nchoix c6rep 1 On repart|On reste un peu\narreter_si_pas choix_c6rep\nflash\naller %s" % (k, ou))


if __name__ == "__main__":
    for (ev_id, drapeau, c, sc) in PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s%s" % (ev_id, ouvre, sc, "\ndrapeau bl_eau\nobjet Eau tiède\nsauvegarder" if ev_id == "bl_blsrc_ev" else ""))
    ouvre = lambda c, d: "".join("tuile %d %d %s\n" % q for q in c.ponts_resolus.get(d, []))                                    # noqa: E731
    S = {"@@NORD@@": ouvre(hameau, "bl_nord"), "@@HARFANG@@": ouvre(coeur, "bl_harfang"), "@@APRES@@": ouvre(bord, "bl_apres")}
    S.update({"@@O%d@@" % k: ouvre(c, "ombres_bl%d" % k) for k, c in enumerate((ombres1, ombres2, ombres3), 1)})
    for a, b in S.items(): monde.EVENEMENTS[:] = [e.replace(a, b) for e in monde.EVENEMENTS]
    for c in CARTES:
        if c.nom not in FIGEES: orner(c)
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(61, "Chapitre 6, la Forêt Blanche", M["outil"])
    print("bla :", n, "cartes")
    if "solutions" in sys.argv:
        for k, s in SOLUTIONS.items(): print("  -", k, ":", s)
