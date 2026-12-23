#!/usr/bin/env python3
"""Chapitre 5 — MONDE 4 : la Maison des Songes (cartes/sng_*.txt), 30 cartes.

De DidiKaria : Kaël est blessé dans ce chapitre ; dans le cauchemar de Chaos, et Soren prend la tête du groupe (validé).
PROPOSITION (le reste) : la maison, ses habitants, le rêve, les témoignages, les combats et toutes les paroles.

Nouveau : « Se rendormir » (ligne « reves », source/exploration.c) : celui qu'on était refait ses pas pendant qu'on recommence.
"""
import collections
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monde  # noqa: E402
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from dimension_commun import terrain, orner  # noqa: E402

M = {"prefixe": "sng_", "titre": "Chapitre 5 — Monde 4", "lieu": "Maison des Songes",
     "outil": "construire_sng.py", "ambiance": "poussiere"}
CARTES, PORTES = [], []


def C(court, num, titre, w=26, h=18, iles=None, theme="songe", decor="AAa.", genre="foret"):
    """genre : « vallee » (la nuit autour), « foret » (murs et jardins), « maison » (les salles)."""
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
    c.l("%s %s %d %d so_%s_ev so_%s_fini" % (genre, ident, x, y, ident, ident))
    if enleve:
        c.l("si %s tuile %d %d ," % (d, x, y)); c.ouvrir.append((x, y, ","))
    c.voir(devant[0], devant[1], ident)
    PORTES.append(("so_%s_ev" % ident, d, c, "so_%s_ok" % ident))


allee = C("allee", 1, "L'Allée des oreillers", 26, 18, genre="vallee", decor="Aal")
hameau = C("hameau", 2, "Le Hameau des dormeurs", 32, 22, genre="vallee", decor="Aa.l")
hall = C("hall", 3, "Le Hall aux cent lits", 30, 18, genre="maison", decor="WWl")
cuisine = C("cuisine", 4, "La Cuisine de minuit", 26, 16, genre="maison", decor="}}{")
salon = C("salon", 5, "Le Salon des somnambules", 26, 16, genre="maison", decor="Gnr")
moutons = C("jardin_moutons", 6, "Le Jardin des moutons", 30, 20, genre="vallee", decor="a..A")
sablerie = C("sablerie", 7, "La Sablerie", 26, 16, genre="maison", decor="l{n")
dortoir = C("dortoir", 8, "Le Grand Dortoir", 28, 18, genre="maison", decor="WWG")
chambre = C("chambre", 9, "La Chambre de Chaos", 24, 16, genre="maison", decor="}nl")
seuil = C("seuil", 10, "Le Seuil du rêve", 26, 18, genre="vallee", decor=".vl")
couloir = C("cinq_portes", 11, "Le Couloir des cinq portes", 30, 18, genre="maison", decor="GGr")
reve1 = C("reve_1", 12, "Le Rêve qui recommence", 28, 20, genre="maison")
ile = C("ile", 13, "L'Île qu'on connaît", 26, 18, genre="vallee", decor="A.a")
verre = C("clochettes", 14, "Le Jardin des clochettes", 26, 18, genre="vallee", decor="l.A")
plage = C("plage", 15, "La Plage des mots effacés", 30, 20, genre="vallee", decor="..r")
geant = C("chambre_geante", 16, "La Chambre trop grande", 28, 18, genre="maison", decor="{rn")
tribunal = C("tribunal", 17, "Le Tribunal sans juge", 28, 18, genre="maison", decor="WG")
reve2 = C("reve_2", 18, "Le Rêve dans le rêve", 28, 20, genre="maison")
blanc = C("couloir_blanc", 19, "Le Couloir blanc", 28, 18, genre="maison", decor="GGl")
grenier = C("grenier", 20, "Le Grenier", 26, 18, genre="maison", decor="{{r")
escalier = C("escalier", 21, "L'Escalier qui recule", 26, 18, decor="Z.a")
horloge = C("horloge", 22, "La Salle du Grand Réveil", 28, 18, genre="maison", decor="ZZl")
porte = C("porte_ferme", 23, "La Porte qui se ferme", 28, 18, genre="vallee", decor="v.")
reve3 = C("reve_3", 24, "Le Rêve le plus profond", 28, 20, genre="maison")
voix = C("chambre_voix", 25, "La Chambre de la Voix", 28, 18, genre="maison", decor="Gv")
ciel = C("ciel_cousu", 26, "Le Ciel cousu", 30, 20, genre="vallee", decor="Aa.")
fil = C("grand_fil", 27, "Le Grand Fil", 28, 18, genre="vallee", decor="v.r")
fond = C("fond_reve", 28, "Le Fond du rêve", 30, 22, genre="vallee", decor=".v")
matin = C("matin", 29, "Le Matin", 30, 18, genre="maison", decor="WWl")
chemin = C("chemin_reveil", 30, "Le Chemin du réveil", 26, 18, genre="vallee", decor="Aa.")

relier(allee, "N", 12, hameau, "S", 15)
relier(hameau, "N", 15, hall, "S", 14)
relier(hameau, "O", 10, moutons, "E", 9)
relier(moutons, "N", 14, sablerie, "S", 12)
relier(hall, "O", 8, cuisine, "E", 7)
relier(hall, "E", 8, salon, "O", 7)
relier(hall, "N", 14, dortoir, "S", 13)
relier(dortoir, "N", 13, chambre, "S", 11)
relier(seuil, "N", 12, couloir, "S", 14)
relier(couloir, "O", 8, ile, "E", 8)
relier(couloir, "E", 8, verre, "O", 8)
relier(couloir, "N", 14, reve1, "S", 13)
relier(reve1, "N", 13, plage, "S", 14)
relier(plage, "O", 9, geant, "E", 8)
relier(plage, "N", 14, tribunal, "S", 13)
relier(tribunal, "N", 13, reve2, "S", 13)
relier(reve2, "N", 13, blanc, "S", 13)
relier(blanc, "N", 13, grenier, "S", 12)
relier(grenier, "N", 12, escalier, "S", 12)
relier(escalier, "N", 12, horloge, "S", 13)
relier(horloge, "N", 13, porte, "S", 13)
relier(porte, "N", 13, reve3, "S", 13)
relier(reve3, "N", 13, voix, "S", 13)
relier(voix, "N", 13, ciel, "S", 14)
relier(ciel, "N", 14, fil, "S", 13)
relier(matin, "N", 14, chemin, "S", 12)

gate(moutons, "N", 14, "roc_soroc")
gate(hall, "N", 14, "so_sable")
gate(couloir, "N", 14, "so_bague")
gate(plage, "N", 14, "so_mots")
gate(tribunal, "N", 13, "so_innocent")
gate(blanc, "N", 13, "ombre_soom")
gate(grenier, "N", 12, "so_cerf")
gate(escalier, "N", 12, "egide_soeg")
gate(horloge, "N", 13, "so_reveil_vaincu")
gate(porte, "N", 13, "kael_blesse")
gate(voix, "N", 13, "so_voix_tue")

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
    c.debut.append("au_chargement so_%s_ev" % nom)
    ev("== so_%s_ev\nsi_pas vu_so_%s\nattendre 10\n%sdialogue so_%s\n%sdrapeau vu_so_%s" % (nom, nom, avant, nom, apres, nom))


def coffre(c, ident, x, y):
    c[x, y] = "c"; c.l("coffre so_c_%s %d %d so_coffre Lait chaud au miel" % (ident, x, y)); c.voir(x, y, "coffre")


def panneau(c, x, y, tuile, sc):
    c[x, y] = tuile; c.l("panneau %d %d %s" % (x, y, sc)); c.voir(x, y, sc)


def examiner(c, x, y, tuile, e):
    if tuile: c[x, y] = tuile
    c.l("examiner %d %d %s" % (x, y, e)); c.voir(x, y, e)


def pnj(c, ident, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s P_HABITANT %d %d %s %s %s" % (cond, ident, x, y, d, genre, sc))


def proces(c, x, y, n, tid, phrase, preuve, avant, apres):
    """La barre d'une chambre : on écoute, on trouve la contradiction (temoin_ID)."""
    examiner(c, x, y, "Z", "so_barre_%s_ev" % tid)
    ev("== so_barre_%s_ev\ndialogue_selon %s %s_deja %s\narreter_si %s\ntemoignage %s %d %d\narreter_si_pas temoin_%s\n%s" % (tid, n, avant, avant, n, tid, phrase, preuve, tid, apres))


# ---------------------------------------------------------------------------
# Les rêves : des pièces de 5 x 5, des rideaux de trois couleurs, des coussins ; celui d'avant reste sur le sien
# ---------------------------------------------------------------------------
NC, NL = 4, 3
REVES = {}


def reve(c, n, dormeurs, couleurs, graine):
    W, H = c.w, c.h; X0, Y0 = 2, 1
    centre = lambda r: (X0 + r[0] * 6 + 2, Y0 + r[1] * 6 + 2)                    # noqa: E731
    passages = {}
    for t in c.taillages:
        if t[0] == "passage":
            x, y = t[1], t[2]; passages.setdefault("N" if y == 0 else "S", []).append((x, y))
    piece = lambda cote: (min(NC - 1, max(0, (passages[cote][0][0] - X0) // 6)), 0 if cote == "N" else NL - 1)      # noqa: E731
    depart, but = piece("S"), piece("N"); mieux = None
    pieces = [(i, j) for i in range(NC) for j in range(NL)]
    for essai in range(30000):
        r = random.Random(graine * 100000 + essai)
        aretes = [((i, j), (i + 1, j)) for i in range(NC - 1) for j in range(NL)] + [((i, j), (i, j + 1)) for i in range(NC) for j in range(NL - 1)]
        E = {a: r.choice([None, None] + list(range(couleurs))) for a in aretes if r.random() < .78}
        if len({k for k in E.values() if k is not None}) < couleurs: continue
        P = dict(zip(r.sample([p for p in pieces if p not in (depart, but)], couleurs), range(couleurs)))
        V = collections.defaultdict(list)
        for (a, b), k in E.items(): V[a].append((b, k)); V[b].append((a, k))
        def portee(tenus):
            d = {depart: 0}; f = collections.deque([depart])
            while f:
                p = f.popleft()
                for q, k in V[p]:
                    if q not in d and (k is None or k in tenus): d[q] = d[p] + 1; f.append(q)
            return d
        f = collections.deque([()]); vus = {()}; sol = None
        while f and sol is None:
            h = f.popleft(); d = portee(set(h))
            if but in d: sol = h; break
            for p, k in P.items():
                if p in d and k not in h and tuple(sorted(h + (k,))) not in {tuple(sorted(v)) for v in vus}: vus.add(h + (k,)); f.append(h + (k,))
        if sol is None or len(sol) != dormeurs: continue
        if len(portee(set(range(couleurs)))) < 12: continue
        longueur = sum(portee(set(sol[:i]))[next(p for p, k in P.items() if k == sol[i])] for i in range(len(sol))) + portee(set(sol))[but]
        note = longueur + 3 * sum(k is not None for k in E.values()) - 1.5 * len(portee(set()))
        if mieux is None or note > mieux[0]: mieux = (note, E, P, sol)
    _, E, P, sol = mieux
    r = random.Random(graine); c.rect(0, 0, W - 1, H - 1, "#")
    for p in pieces: x, y = centre(p); c.rect(x - 2, y - 2, x + 2, y + 2, "m")
    for (a, b), k in E.items():
        (x, y), t = centre(a), "m" if k is None else "();"[k]
        for q in [(x + 3, y + d) for d in (-1, 0, 1)] if b[0] > a[0] else [(x + d, y + 3) for d in (-1, 0, 1)]:
            c[q] = t
            if t != "m": c.ouvrir.append((q[0], q[1], "m"))
    for cote, l in passages.items():
        for (x, y) in l:
            dy = 1 if cote == "N" else -1
            while c[x, y] == "#": c[x, y] = "m"; y += dy
    for p in pieces:
        X, Y = centre(p)
        for (a, b) in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
            if not any(abs(X + a - x) + abs(Y + b - y) < 4 for l in passages.values() for x, y in l) and r.random() < .5: c[X + a, Y + b] = r.choice("arlnW")
    for p, k in P.items(): c[centre(p)] = "123"[k]
    x, y = centre(but); ex = max(x for x, _ in passages["S"])
    c.l("reves so%d %d %d %d" % (n, dormeurs, ex, H - 2)); REVES[c.nom] = [("rouge", "jaune", "bleu")[k] for k in sol]
    for k in range(-1, 2): c.l("si_pas reves_so%d declencheur %d %d so_reve%d_ev" % (n, x + k, y, n))
    ev("== so_reve%d_ev\narreter_si reves_so%d\ndrapeau reves_so%d\ndialogue so_reve_fin_%d\nsauvegarder" % (n, n, n, n))


reve(reve1, 1, 1, 2, 41)
reve(reve2, 2, 2, 3, 42)
reve(reve3, 3, 3, 3, 43)
for k, c in enumerate((reve1, reve2, reve3), 1): une_fois(c, "reve_%d" % k)

# =============================================================================
# Placements
# =============================================================================
allee.entree("allee", 13, 11, "haut"); allee.depart = (13, 11); allee.debut.append("au_chargement so_arrivee_ev")
panneau(allee, 17, 8, "<", "so_plaque"); examiner(allee, 9, 9, "Y", "so_retour_ev")
une_fois(hameau, "hameau")
for (x, y) in [(8, 6), (12, 5), (20, 5), (24, 7), (7, 15), (12, 16), (21, 16), (25, 14)]:
    if hameau[x, y] in ",.:": hameau[x, y] = "I"; hameau.voir(x, y + 1, "maison")
pnj(hameau, "insomnie", 12, 11, "droite", "so_insomnie"); pnj(hameau, "placide", 21, 9, "gauche", "so_placide"); examiner(hameau, 23, 12, "<", "so_borne_ev"); hameau.entree("borne", 22, 12, "gauche"); hameau[18, 13] = "S"; hameau.voir(18, 14, "cristal")
hall.debut.append("au_chargement so_hall_ev"); pnj(hall, "plumeau", 15, 6, "bas", "so_plumeau"); panneau(hall, 20, 7, "Z", "so_reveils"); panneau(hall, 9, 7, "W", "so_lit_libre");
une_fois(cuisine, "cuisine"); pnj(cuisine, "ninon", 13, 6, "bas", "so_ninon"); panneau(cuisine, 18, 8, "}", "so_tasses"); coffre(cuisine, "cuisine", 7, 10)
une_fois(salon, "salon"); pnj(salon, "gustave", 14, 7, "gauche", "so_gustave"); panneau(salon, 9, 7, "n", "so_livre")
une_fois(moutons, "moutons"); epreuve(moutons, "roc", "soroc", 15, 7, "v", (15, 8)); pnj(moutons, "traversin", 9, 9, "droite", "so_berger"); moutons.l("rencontre 21 13 so_moutons"); panneau(moutons, 20, 7, "<", "so_compte")
une_fois(sablerie, "sablerie"); pnj(sablerie, "sable", 13, 6, "bas", "so_sable_ev", genre="evenement"); panneau(sablerie, 18, 7, "{", "so_sables")
une_fois(dortoir, "dortoir"); panneau(dortoir, 9, 7, "W", "so_dormeur"); dortoir.l("rencontre 20 11 so_draps"); dortoir[7, 12] = "S"; dortoir.voir(7, 13, "cristal")
une_fois(chambre, "chambre"); chambre[12, 5] = "W"; chambre.voir(12, 6, "lit"); chambre.l("si_pas so_fini pnj chaos P_CHAOS 12 4 bas evenement so_lit_ev"); chambre.l("examiner 12 5 so_lit_ev"); panneau(chambre, 16, 7, "}", "so_bougie")
# --- le rêve ---
seuil.entree("lit", 13, 11, "haut"); seuil.depart = (13, 11); une_fois(seuil, "seuil"); panneau(seuil, 17, 8, "<", "so_seuil_mot")
une_fois(couloir, "couloir"); panneau(couloir, 10, 6, "G", "so_porte_noire"); panneau(couloir, 20, 6, "G", "so_porte_geante"); couloir.l("rencontre 21 12 so_draps"); couloir[8, 11] = "S"; couloir.voir(8, 12, "cristal")
une_fois(ile, "ile"); panneau(ile, 13, 8, "l", "so_ile_souvenir"); coffre(ile, "ile", 8, 11); ile.l("rencontre 18 11 so_moutons")
une_fois(verre, "verre"); examiner(verre, 13, 7, "l", "so_bague_ev"); verre.l("rencontre 18 12 so_draps")
une_fois(plage, "plage"); examiner(plage, 15, 8, "<", "so_mots_ev"); plage.l("rencontre 21 13 so_traversins"); panneau(plage, 9, 13, "r", "so_vague")
une_fois(geant, "geant"); panneau(geant, 13, 7, "{", "so_geante"); coffre(geant, "geant", 8, 12); geant.l("rencontre 19 11 so_moutons")
une_fois(tribunal, "tribunal"); tribunal.l("si_pas so_innocent pnj reve_chaos P_CHAOS 16 7 gauche parler so_reve_chaos"); proces(tribunal, 13, 7, "so_innocent", "chaos", 3, 1, "so_proces_1", "drapeau so_innocent\nflash\n@@TRIB@@cacher reve_chaos\ndialogue so_proces_1_fin\nsauvegarder"); panneau(tribunal, 9, 7, "W", "so_bancs")
une_fois(blanc, "blanc"); epreuve(blanc, "ombre", "soom", 14, 7, "v", (14, 8)); blanc.l("rencontre 20 11 so_mix"); panneau(blanc, 8, 8, "G", "so_blanc_mur"); blanc[20, 6] = "S"; blanc.voir(20, 7, "cristal")
une_fois(grenier, "grenier"); examiner(grenier, 13, 7, "{", "so_cerf_ev"); coffre(grenier, "grenier", 18, 11); panneau(grenier, 9, 8, "r", "so_ficelle")
une_fois(escalier, "escalier"); epreuve(escalier, "egide", "soeg", 13, 7, "v", (13, 8)); escalier.l("rencontre 18 11 so_traversins"); panneau(escalier, 8, 9, "Z", "so_marche")
une_fois(horloge, "horloge"); horloge.l("si_pas so_reveil_vaincu rencontre 14 8 so_reveil so_apres_reveil"); panneau(horloge, 20, 8, "Z", "so_heure"); horloge[7, 11] = "S"; horloge.voir(7, 12, "cristal")
porte.debut.append("au_chargement so_porte_ev"); panneau(porte, 18, 8, "v", "so_porte_reste")
une_fois(voix, "voix"); examiner(voix, 14, 7, "Z", "so_lavoix_ev"); voix[20, 10] = "S"; voix.voir(20, 11, "cristal"); voix.l("si_pas so_voix_tue pnj reve_chaos P_CHAOS 14 5 bas parler so_chaos_fils")
une_fois(ciel, "ciel"); panneau(ciel, 15, 8, "A", "so_couture"); ciel.l("rencontre 21 13 so_mix"); coffre(ciel, "ciel", 8, 13)
une_fois(fil, "fil"); epreuve(fil, "provoc", "sopv", 14, 7, "v", (14, 8)); examiner(fil, 14, 4, "Z", "so_descendre_ev")
fond.entree("fil", 15, 17, "haut"); fond.depart = (15, 17)
for y in range(8, 18):
    for x in (14, 15): fond[x, y] = ":" if fond[x, y] != "~" else "="
fond.debut.append("au_chargement so_fond_ev"); fond.l("si_pas so_fils_vaincu rencontre 15 9 so_fils so_apres_fils"); fond.voir(15, 10, "boss"); examiner(fond, 14, 6, "Z", "so_reveiller_ev")
# --- le matin ---
matin.entree("reve", 15, 11, "bas"); matin.depart = (15, 11); matin.debut.append("au_chargement so_matin_ev")
for (i, x, y, d, sc) in (("plumeau", 11, 8, "droite", "so_m_plumeau"), ("sable", 20, 9, "gauche", "so_m_sable"), ("ninon", 9, 11, "droite", "so_m_ninon"), ("gustave", 21, 12, "gauche", "so_m_gustave"), ("insomnie", 17, 7, "bas", "so_m_insomnie")): pnj(matin, i, x, y, d, sc)
chemin.entree("ecole", 13, 8, "bas"); une_fois(chemin, "chemin"); examiner(chemin, 13, 6, "Y", "so_porte_suivante_ev"); panneau(chemin, 17, 8, "<", "so_plaque_reveil")

# =============================================================================
# Événements
# =============================================================================
ev("== so_arrivee_ev\nsi_pas so_arrivee_vue\nattendre 20\ncinematique sng_vue\ndialogue so_arrivee\nfin_cinematique\ndialogue so_arrivee_2\ndrapeau so_arrivee_vue\nsauvegarder")
ev("== so_retour_ev\ndialogue so_retour\nchoix soret 1 Retourner au Quartier|Rester\narreter_si_pas choix_soret\nflash\naller omb_passerelle place_soir")
ev("== so_borne_ev\ndialogue so_borne")
ev("""== so_hall_ev
si_pas so_nuit
attendre 10
dialogue so_hall
groupe_retirer P_CHAOS
flash
attendre 40
secousse 20
dialogue so_nuit
drapeau so_nuit
sauvegarder""")
ev("== so_sable_ev\ndialogue_selon so_sable so_sable_rappel so_sable\narreter_si so_sable\ndrapeau so_sable\nobjet Sable de minuit\nsauvegarder")
ev("""== so_lit_ev
arreter_si so_fini
dialogue so_lit
choix sodo 1 Entrer dans le rêve|Attendre
arreter_si_pas choix_sodo
dialogue so_lit_2
groupe_retirer P_ELINA
sauvegarder
flash
aller sng_seuil lit""")
ev("== so_bague_ev\ndialogue_selon so_bague so_bague_deja so_bague\narreter_si so_bague\ndrapeau so_bague\n@@COULOIR@@sauvegarder")
ev("== so_mots_ev\ndialogue_selon so_mots so_mots_deja so_mots\narreter_si so_mots\ndrapeau so_mots\n@@PLAGE@@objet Mots dans le sable\nsauvegarder")
ev("== so_cerf_ev\ndialogue_selon so_cerf so_cerf_deja so_cerf\narreter_si so_cerf\ndrapeau so_cerf\n@@GRENIER@@objet Cerf-volant de Chaos\nsauvegarder")
ev("== so_apres_reveil\ndrapeau so_reveil_vaincu\n@@HORLOGE@@dialogue so_reveil_vaincu\nsauvegarder")
ev("""== so_porte_ev
si_pas kael_blesse
attendre 20
secousse 30
dialogue so_porte_1
cinematique sng_porte
dialogue so_porte_cine
fin_cinematique
secousse 40
chef P_SOREN
drapeau kael_blesse
@@PORTE@@dialogue so_porte_2
sauvegarder""")
ev("""== so_lavoix_ev
dialogue_selon so_voix_tue so_voix_deja so_voix_avant
arreter_si so_voix_tue
temoignage lavoix 3 1
arreter_si_pas temoin_lavoix
drapeau so_voix_tue
flash
secousse 30
cacher reve_chaos
@@VOIX@@dialogue so_voix_fin
groupe_ajouter P_CHAOS
dialogue so_voix_fin_2
sauvegarder""")
ev("== so_descendre_ev\ndialogue_selon provoc_sopv so_descendre so_descendre_non\narreter_si_pas provoc_sopv\naller sng_fond_reve fil")
ev("== so_fond_ev\nsi_pas vu_so_fond\nattendre 20\ndialogue so_fond\ndrapeau vu_so_fond")
ev("== so_reveiller_ev\narreter_si_pas so_fils_vaincu\naller sng_matin reve")
ev("== so_apres_fils\ndrapeau so_fils_vaincu\ndialogue so_fils_vaincu\nsauvegarder\naller sng_matin reve")
ev("== so_matin_ev\nsi_pas so_fini\nattendre 20\ncinematique sng_matin\ndialogue so_matin\nfin_cinematique\ndialogue so_matin_2\ngroupe_ajouter P_KAEL\ngroupe_ajouter P_ELINA\ndrapeau so_fini\ndialogue so_matin_3\nsauvegarder")
ev("== so_porte_suivante_ev\ndialogue so_porte_suivante\nchoix soec 1 On y va|Pas encore\narreter_si_pas choix_soec\nsauvegarder\nflash\naller jad_grille reveil")


if __name__ == "__main__":
    for (ev_id, drapeau, c, sc) in PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, sc))
    ouvre = lambda c, d: "".join("tuile %d %d %s\n" % q for q in c.ponts_resolus.get(d, []))                                    # noqa: E731
    # (le couloir est une autre carte que les clochettes : sa porte s'ouvrira en y revenant)
    S = {"@@COULOIR@@": "", "@@PLAGE@@": ouvre(plage, "so_mots"), "@@TRIB@@": ouvre(tribunal, "so_innocent"), "@@GRENIER@@": ouvre(grenier, "so_cerf"), "@@HORLOGE@@": ouvre(horloge, "so_reveil_vaincu"), "@@PORTE@@": ouvre(porte, "kael_blesse"), "@@VOIX@@": ouvre(voix, "so_voix_tue")}
    for a, b in S.items(): monde.EVENEMENTS[:] = [e.replace(a, b) for e in monde.EVENEMENTS]
    for c in CARTES:
        if c.nom not in REVES: orner(c)
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(53, "Chapitre 5, la Maison des Songes", M["outil"])
    print("sng :", n, "cartes ;", " ; ".join("%s : %s" % (k, ", ".join(s)) for k, s in REVES.items()))
