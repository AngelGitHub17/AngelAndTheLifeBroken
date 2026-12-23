#!/usr/bin/env python3
"""Chapitre 5 — MONDE 2 : la Prison des âmes, côté magistrats (cartes/ame_*.txt), 30 cartes.

De DidiKaria : la prison, l'évasion de Nox devant la classe, Seth libéré, le procès de Nox ; ce monde et sa place sont validés.
PROPOSITION (le reste) : ces ailes de la prison, leurs habitants, les témoignages, les combats et toutes les paroles.

Nouveau : la Lanterne des âmes (ligne « epoques », source/exploration.c) : chaque salle existe aujourd'hui et le jour de l'évasion.
"""
import collections
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monde  # noqa: E402
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from dimension_commun import terrain, orner  # noqa: E402

M = {"prefixe": "ame_", "titre": "Chapitre 5 — Monde 2", "lieu": "Prison des âmes",
     "outil": "construire_ame.py", "ambiance": "poussiere"}
CARTES, PORTES = [], []


def C(court, num, titre, w=26, h=18, iles=None, theme="ames", decor="AAa.", genre="foret"):
    """genre : « vallee » (l'abîme autour), « foret » (murs et jardins), « maison » (les salles)."""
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
    c.l("%s %s %d %d pa_%s_ev pa_%s_fini" % (genre, ident, x, y, ident, ident))
    if enleve:
        c.l("si %s tuile %d %d ," % (d, x, y)); c.ouvrir.append((x, y, ","))
    c.voir(devant[0], devant[1], ident)
    PORTES.append(("pa_%s_ev" % ident, d, c, "pa_%s_ok" % ident))


porte = C("porte", 1, "La Porte des magistrats", 26, 18, genre="vallee", decor="l.r")
cour = C("cour", 2, "La Cour d'honneur", 30, 20, genre="vallee", decor="Ar.l")
guichet = C("guichet", 3, "Le Guichet", 26, 16, genre="maison", decor="n}{")
parloir = C("parloir", 4, "Le Parloir", 24, 16, genre="maison", decor="}}l")
directrice = C("bureau_directrice", 5, "Le Bureau de la directrice", 26, 16, genre="maison", decor="nnG")
bourg = C("bourg", 6, "Le Bourg des gardiens", 32, 22, genre="vallee", decor="Aa.l")
refectoire = C("refectoire", 7, "Le Réfectoire", 28, 18, genre="maison", decor="}}{")
blanchisserie = C("blanchisserie", 8, "La Blanchisserie", 26, 16, genre="maison", decor="{Wl")
potager = C("potager", 9, "Le Potager sous cloche", 28, 18, genre="vallee", decor="aa.A")
galerie = C("galerie", 10, "La Galerie des barrières", 30, 20, genre="maison", decor="GGl")
peines = C("petites_peines", 11, "Le Quartier des petites peines", 28, 18, genre="maison", decor="WWl")
atelier = C("atelier", 12, "L'Atelier des lampes", 26, 18, genre="maison", decor="ll}{")
biblio = C("bibliotheque", 13, "La Bibliothèque des peines", 28, 18, genre="maison", decor="nnn}")
reserve = C("reserve_muree", 14, "La Réserve murée", 24, 16, genre="maison", decor="n{n")
puits = C("puits", 15, "Le Puits des soupirs", 28, 20, genre="vallee", decor=".r")
ronde1 = C("ronde_1", 16, "La Première Ronde", 28, 20, genre="maison")
isolement = C("isolement", 17, "Le Quartier d'isolement", 30, 18, genre="maison", decor="GWl")
seth = C("cellule_seth", 18, "La Cellule de Seth", 24, 16, genre="maison", decor="W.")
promenoir = C("promenoir", 19, "Le Promenoir", 26, 18, genre="vallee", decor="A.a")
ronde2 = C("ronde_2", 20, "La Deuxième Ronde", 28, 20, genre="maison")
tour = C("tour_guet", 21, "La Tour du guet", 26, 18, genre="maison", decor="lG")
chemin = C("chemin_ronde", 22, "Le Chemin de ronde", 30, 18, genre="vallee", decor="lr")
gardien = C("cellule_gardien", 23, "La Cellule du gardien", 24, 16, genre="maison", decor="Wl")
vestibule = C("vestibule", 24, "Le Vestibule de haute sécurité", 30, 20, genre="maison", decor="GrG")
ronde3 = C("ronde_3", 25, "La Troisième Ronde", 28, 20, genre="maison")
muet = C("couloir_muet", 26, "Le Couloir muet", 26, 18, genre="maison", decor="GG")
nox = C("cellule_nox", 27, "La Cellule de haute sécurité", 28, 18, genre="maison", decor="GlG")
derriere = C("derriere", 28, "Derrière la barrière", 30, 22, genre="vallee", decor=".v")
registre = C("grand_registre", 29, "La Salle du Grand Registre", 30, 20, genre="maison", decor="nnGl")
sortie = C("sortie", 30, "La Porte de sortie", 26, 18, genre="vallee", decor="A.al")

relier(porte, "N", 12, cour, "S", 14)
relier(cour, "O", 9, bourg, "E", 10)
relier(cour, "E", 9, potager, "O", 8)
relier(cour, "N", 14, guichet, "S", 12)
relier(bourg, "N", 15, refectoire, "S", 13)
relier(bourg, "O", 10, blanchisserie, "E", 7)
relier(guichet, "O", 7, parloir, "E", 7)
relier(guichet, "E", 7, directrice, "O", 7)
relier(guichet, "N", 12, galerie, "S", 14)
relier(galerie, "O", 9, peines, "E", 8)
relier(peines, "N", 13, atelier, "S", 12)
relier(galerie, "E", 9, biblio, "O", 8)
relier(biblio, "N", 13, reserve, "S", 11)
relier(galerie, "N", 14, puits, "S", 13)
relier(puits, "N", 13, ronde1, "S", 13)
relier(ronde1, "N", 13, isolement, "S", 14)
relier(isolement, "O", 8, seth, "E", 7)
relier(isolement, "E", 8, promenoir, "O", 8)
relier(isolement, "N", 14, ronde2, "S", 13)
relier(ronde2, "N", 13, tour, "S", 12)
relier(tour, "N", 12, chemin, "S", 14)
relier(chemin, "O", 8, gardien, "E", 7)
relier(chemin, "N", 14, vestibule, "S", 14)
relier(vestibule, "N", 14, ronde3, "S", 13)
relier(ronde3, "N", 13, muet, "S", 12)
relier(muet, "N", 12, nox, "S", 13)
relier(registre, "N", 14, sortie, "S", 12)

gate(guichet, "N", 12, "pa_permis")
gate(peines, "N", 13, "source_pasrc")
gate(galerie, "N", 14, "pa_lanterne")
gate(isolement, "N", 14, "roc_paroc")
gate(tour, "N", 12, "pa_ronde_vaincue")
gate(chemin, "O", 8, "provoc_papv")
gate(chemin, "N", 14, "pa_confession")
gate(vestibule, "N", 14, "pa_xavier")
gate(muet, "N", 12, "ombre_paom")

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
    c.debut.append("au_chargement pa_%s_ev" % nom)
    ev("== pa_%s_ev\nsi_pas vu_pa_%s\nattendre 10\n%sdialogue pa_%s\n%sdrapeau vu_pa_%s" % (nom, nom, avant, nom, apres, nom))


def coffre(c, ident, x, y):
    c[x, y] = "c"; c.l("coffre pa_c_%s %d %d pa_coffre Pain de la veille" % (ident, x, y)); c.voir(x, y, "coffre")


def panneau(c, x, y, tuile, sc):
    c[x, y] = tuile; c.l("panneau %d %d %s" % (x, y, sc)); c.voir(x, y, sc)


def examiner(c, x, y, tuile, e):
    if tuile: c[x, y] = tuile
    c.l("examiner %d %d %s" % (x, y, e)); c.voir(x, y, e)


def pnj(c, ident, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s P_HABITANT %d %d %s %s %s" % (cond, ident, x, y, d, genre, sc))


def proces(c, x, y, n, tid, phrase, preuve, avant, apres):
    """La barre d'une chambre : on écoute, on trouve la contradiction (temoin_ID)."""
    examiner(c, x, y, "Z", "pa_barre_%s_ev" % tid)
    ev("== pa_barre_%s_ev\ndialogue_selon %s %s_deja %s\narreter_si %s\ntemoignage %s %d %d\narreter_si_pas temoin_%s\n%s" % (tid, n, avant, avant, n, tid, phrase, preuve, tid, apres))


def lanterne(c, ident, cote=None, pos=0):
    """La salle existe à deux époques ; un passage fermé aujourd'hui, ouvert ce jour-là."""
    c.l("epoques %s" % ident)
    if cote:
        for k in (pos, pos + 1):
            q = {"N": (k, 2), "S": (k, c.h - 3), "O": (2, k), "E": (c.w - 3, k)}[cote]
            c[q] = "("; c.ouvrir.append((q[0], q[1], "m"))
            for z in ((q[0] - 1, q[1]), (q[0] + 1, q[1])) if cote in "NS" else ((q[0], q[1] - 1), (q[0], q[1] + 1)):
                if c[z] != "(": c[z] = "#" if c.genre == "maison" else "~"


def echo(c, ident, perso, x, y, d, sc, genre="parler"):
    """Quelqu'un de ce jour-là : on ne le voit qu'à la lumière de la lanterne."""
    c.l("pnj ec_%s %s %d %d %s %s %s" % (ident, perso, x, y, d, genre, sc))


# ---------------------------------------------------------------------------
# Les rondes : des pièces de 5 x 5 ; « ( » fermé aujourd'hui, « C » fermé ce jour-là, « P » sol muet
# ---------------------------------------------------------------------------
NC, NL = 4, 3
RONDES = {}


def ronde(c, n, muettes, graine):
    W, H = c.w, c.h; X0, Y0 = 2, 1
    centre = lambda r: (X0 + r[0] * 6 + 2, Y0 + r[1] * 6 + 2)                    # noqa: E731
    passages = {}
    for t in c.taillages:
        if t[0] == "passage":
            x, y = t[1], t[2]; passages.setdefault("N" if y == 0 else "S", []).append((x, y))
    piece = lambda cote: (min(NC - 1, max(0, (passages[cote][0][0] - X0) // 6)), 0 if cote == "N" else NL - 1)      # noqa: E731
    depart, but = piece("S"), piece("N"); mieux = None
    pieces = [(i, j) for i in range(NC) for j in range(NL)]
    for essai in range(40000):
        r = random.Random(graine * 100000 + essai)
        aretes = [((i, j), (i + 1, j)) for i in range(NC - 1) for j in range(NL)] + [((i, j), (i, j + 1)) for i in range(NC) for j in range(NL - 1)]
        E = {a: r.choice((None, 1, 1, 0, 0)) for a in aretes if r.random() < .8}
        M_ = set(r.sample([p for p in pieces if p != depart], muettes))
        V = collections.defaultdict(list)
        for (a, b), k in E.items(): V[a].append((b, k)); V[b].append((a, k))
        deb = (depart, 0); vu = {deb: None}; f = collections.deque([deb]); arr = collections.defaultdict(list); fin = None
        while f:
            e = f.popleft(); p, t = e
            if p == but and fin is None: fin = e
            S = ([(p, 1 - t)] if p not in M_ else []) + [(b, t) for b, k in V[p] if k is None or k == t]
            for s in S:
                arr[s].append(e)
                if s not in vu: vu[s] = e; f.append(s)
        if fin is None or len({p for p, _ in vu}) < 11: continue
        if any(len([1 for e in vu if e[0] == p]) == 0 for p in pieces): continue
        coince = False
        for cible in (but, depart):                                              # d'où que l'on soit, on peut toujours finir, ou repartir
            ok = {e for e in vu if e[0] == cible}; f = list(ok)
            while f:
                for q in arr[f.pop()]:
                    if q in vu and q not in ok: ok.add(q); f.append(q)
            coince |= len(ok) != len(vu)
        if coince: continue
        sol, e = [fin], fin
        while vu[e]: e = vu[e]; sol.append(e)
        sol = sol[::-1]; bascules = sum(a[0] == b[0] for a, b in zip(sol, sol[1:]))
        note = 5 * bascules + len(sol) + 2 * len({p for p, _ in sol}) - .3 * len(E)
        if mieux is None or note > mieux[0]: mieux = (note, E, M_, sol, bascules)
    _, E, M_, sol, bascules = mieux
    r = random.Random(graine); c.rect(0, 0, W - 1, H - 1, "#")
    for p in pieces:
        x, y = centre(p); c.rect(x - 2, y - 2, x + 2, y + 2, "P" if p in M_ else "m")
    for (a, b), k in E.items():
        (x, y), t = centre(a), "m" if k is None else "(" if k == 1 else "C"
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
            if p not in M_ and not any(abs(X + a - x) + abs(Y + b - y) < 4 for l in passages.values() for x, y in l) and all(c[X + a + dx, Y + b + dy] in "m#" for dx in (-1, 0, 1) for dy in (-1, 0, 1)) and r.random() < .5: c[X + a, Y + b] = r.choice("GlWr")
    x, y = centre(but)
    c.l("epoques ronde%d" % n); RONDES[c.nom] = (sol, bascules)
    for k in range(-1, 2): c.l("si_pas epoques_ronde%d declencheur %d %d pa_ronde%d_ev" % (n, x + k, y, n))
    ev("== pa_ronde%d_ev\narreter_si epoques_ronde%d\ndrapeau epoques_ronde%d\ndialogue pa_ronde_fin_%d\nsauvegarder" % (n, n, n, n))


ronde(ronde1, 1, 7, 25)
ronde(ronde2, 2, 6, 24)
ronde(ronde3, 3, 5, 26)
for k, c in enumerate((ronde1, ronde2, ronde3), 1): une_fois(c, "ronde_%d" % k)

# =============================================================================
# Placements
# =============================================================================
porte.entree("porte", 13, 11, "haut"); porte.depart = (13, 11); porte.debut.append("au_chargement pa_arrivee_ev")
panneau(porte, 17, 8, "<", "pa_plaque"); examiner(porte, 9, 9, "Y", "pa_retour_ev")
une_fois(cour, "cour"); panneau(cour, 11, 8, "r", "pa_statue"); panneau(cour, 19, 8, "<", "pa_directions"); examiner(cour, 9, 7, "Y", "pa_visiteurs_ev"); cour.entree("visiteurs", 9, 8, "bas"); cour[21, 12] = "S"; cour.voir(21, 13, "cristal"); cour.l("rencontre 9 13 pa_cles")
une_fois(guichet, "guichet"); pnj(guichet, "isaure", 13, 6, "bas", "pa_isaure"); panneau(guichet, 17, 7, "{", "pa_consigne")
une_fois(parloir, "parloir"); pnj(parloir, "goupil", 11, 6, "bas", "pa_goupil"); panneau(parloir, 15, 7, "}", "pa_table_parloir"); coffre(parloir, "parloir", 7, 10)
une_fois(directrice, "directrice"); pnj(directrice, "ferrane", 15, 6, "bas", "pa_ferrane"); proces(directrice, 13, 7, "pa_permis", "directrice", 3, 1, "pa_proces_1", "drapeau pa_permis\nflash\ndialogue pa_proces_1_fin\nobjet Permis de la directrice\nsauvegarder"); panneau(directrice, 19, 7, "n", "pa_tableau")
une_fois(bourg, "bourg")
for (x, y) in [(8, 6), (12, 6), (20, 6), (24, 7), (7, 15), (12, 16), (21, 16), (25, 14)]:
    if bourg[x, y] in ",.:": bourg[x, y] = "I"; bourg.voir(x, y + 1, "maison")
pnj(bourg, "clavette", 17, 9, "bas", "pa_clavette_ev", genre="evenement"); panneau(bourg, 10, 12, "<", "pa_bourg_panneau"); examiner(bourg, 23, 12, "<", "pa_borne_ev"); bourg.entree("borne", 22, 12, "gauche")
une_fois(refectoire, "refectoire"); pnj(refectoire, "marmite", 14, 6, "bas", "pa_marmite"); panneau(refectoire, 9, 8, "}", "pa_gamelle"); coffre(refectoire, "refectoire", 21, 12)
une_fois(blanchisserie, "blanchisserie"); pnj(blanchisserie, "savine", 13, 6, "bas", "pa_savine"); panneau(blanchisserie, 8, 8, "{", "pa_linge")
une_fois(potager, "potager"); epreuve(potager, "egide", "paeg", 15, 7, "v", (15, 8)); coffre(potager, "potager", 22, 11); panneau(potager, 10, 10, "a", "pa_salade")
une_fois(galerie, "galerie"); panneau(galerie, 10, 7, "G", "pa_barriere"); galerie[20, 11] = "S"; galerie.voir(20, 12, "cristal"); lanterne(galerie, "galerie"); echo(galerie, "garde", "P_GARDIEN", 18, 7, "bas", "pa_ec_garde"); echo(galerie, "garde2", "P_GARDIEN", 9, 12, "droite", "pa_ec_garde2"); galerie.l("rencontre 21 14 pa_lampes")
une_fois(peines, "peines"); epreuve(peines, "source", "pasrc", 14, 7, "v", (14, 8)); pnj(peines, "celestine", 9, 7, "bas", "pa_celestine"); pnj(peines, "ragot", 20, 7, "bas", "pa_ragot")
une_fois(atelier, "atelier"); pnj(atelier, "sixcoups", 13, 7, "bas", "pa_sixcoups_ev", genre="evenement"); panneau(atelier, 18, 8, "l", "pa_lampes_texte"); coffre(atelier, "atelier", 7, 12)
une_fois(biblio, "biblio"); pnj(biblio, "ombrine", 11, 7, "bas", "pa_ombrine"); panneau(biblio, 18, 8, "n", "pa_livre"); lanterne(biblio, "biblio", "N", 13); biblio.l("rencontre 20 13 pa_cles")
une_fois(reserve, "reserve"); examiner(reserve, 12, 6, "Z", "pa_pages_ev"); coffre(reserve, "reserve", 17, 9)
une_fois(puits, "puits"); panneau(puits, 18, 9, "<", "pa_puits_panneau"); lanterne(puits, "puits", "N", 13); echo(puits, "visiteur", "P_HOMME", 10, 9, "droite", "pa_ec_visiteur"); puits.l("rencontre 18 14 pa_boulets")
une_fois(isolement, "isolement"); epreuve(isolement, "roc", "paroc", 15, 7, "v", (15, 8)); panneau(isolement, 10, 7, "G", "pa_isole"); isolement[20, 11] = "S"; isolement.voir(20, 12, "cristal"); isolement.l("rencontre 22 7 pa_lampes")
une_fois(seth, "seth"); panneau(seth, 11, 5, "W", "pa_lit_seth"); panneau(seth, 15, 6, "G", "pa_mur_seth"); lanterne(seth, "seth"); echo(seth, "seth", "P_SETH", 9, 8, "gauche", "pa_ec_seth_ev", genre="evenement")
une_fois(promenoir, "promenoir"); panneau(promenoir, 13, 8, "r", "pa_cercle"); coffre(promenoir, "promenoir", 19, 11); promenoir.l("rencontre 9 12 pa_cles")
une_fois(tour, "tour"); tour.l("si_pas pa_ronde_vaincue rencontre 13 8 pa_ronde pa_apres_ronde"); panneau(tour, 18, 7, "l", "pa_guet")
une_fois(chemin, "chemin"); epreuve(chemin, "provoc", "papv", 10, 7, "v", (10, 8)); chemin.l("rencontre 21 12 pa_mix"); panneau(chemin, 18, 8, "r", "pa_vue"); chemin[24, 9] = "S"; chemin.voir(24, 10, "cristal")
une_fois(gardien, "gardien"); pnj(gardien, "theodule", 12, 6, "bas", "pa_theodule", cond="si_pas pa_confession "); pnj(gardien, "theodule2", 12, 6, "bas", "pa_theodule_2", cond="si pa_confession ")
examiner(gardien, 11, 8, "Z", "pa_barre_gardien_ev")
une_fois(vestibule, "vestibule"); lanterne(vestibule, "vest"); panneau(vestibule, 20, 8, "<", "pa_consigne_vest")
for (i, p, x, y, d) in (("kael", "P_KAEL", 13, 11, "haut"), ("leo", "P_LEO", 16, 11, "haut"), ("noam", "P_NOAM", 12, 12, "haut"), ("elina", "P_ELINA", 17, 12, "haut"), ("soren", "P_SOREN", 18, 11, "haut")): echo(vestibule, i, p, x, y, d, "pa_ec_" + i)
echo(vestibule, "xavier", "P_XAVIER", 14, 9, "bas", "pa_ec_xavier_ev", genre="evenement"); echo(vestibule, "theo", "P_GARDIEN", 10, 8, "droite", "pa_ec_theo")
une_fois(muet, "muet"); epreuve(muet, "ombre", "paom", 13, 7, "v", (13, 8)); panneau(muet, 9, 9, "G", "pa_silence"); muet.l("rencontre 18 11 pa_mix"); muet[18, 7] = "S"; muet.voir(18, 8, "cristal")
une_fois(nox, "nox"); examiner(nox, 14, 8, "Z", "pa_barre_voix_ev"); lanterne(nox, "nox"); panneau(nox, 13, 5, "v", "pa_forme"); echo(nox, "nox", "P_NOX", 15, 5, "bas", "pa_ec_nox"); panneau(nox, 19, 7, "<", "pa_reglement")
# --- derrière la barrière ---
derriere.entree("cellule", 15, 17, "haut"); derriere.depart = (15, 17)
for y in range(8, 18):
    for x in (14, 15): derriere[x, y] = ":" if derriere[x, y] != "~" else "="
derriere.debut.append("au_chargement pa_derriere_ev"); derriere.l("si_pas pa_effigie_vaincue rencontre 15 9 pa_effigie pa_apres_effigie"); derriere.voir(15, 10, "boss"); examiner(derriere, 14, 6, "Z", "pa_revenir_ev")
# --- le Grand Registre ---
registre.entree("cellule", 15, 13, "haut"); registre.depart = (15, 13); registre.debut.append("au_chargement pa_registre_ev"); panneau(registre, 15, 8, "Z", "pa_grand_registre")
for (i, x, y, d, sc) in (("ferrane", 12, 8, "droite", "pa_r_ferrane"), ("theodule", 19, 9, "gauche", "pa_r_theodule"), ("clavette", 20, 9, "gauche", "pa_r_clavette"), ("isaure", 10, 12, "droite", "pa_r_isaure"), ("sixcoups", 21, 13, "gauche", "pa_r_sixcoups"), ("ombrine", 9, 8, "bas", "pa_r_ombrine")): pnj(registre, i, x, y, d, sc)
une_fois(sortie, "sortie"); examiner(sortie, 13, 6, "Y", "pa_porte_suivante_ev"); panneau(sortie, 17, 8, "<", "pa_plaque_sortie")

# =============================================================================
# Événements
# =============================================================================
ev("== pa_arrivee_ev\nsi_pas pa_arrivee_vue\nattendre 20\ncinematique ame_vue\ndialogue pa_arrivee\nfin_cinematique\ndialogue pa_arrivee_2\ndrapeau pa_arrivee_vue\nsauvegarder")
ev("== pa_retour_ev\ndialogue pa_retour\nchoix paret 1 Retourner à la Cité|Rester\narreter_si_pas choix_paret\nflash\naller loi_embarcadere grande_balance")
ev("== pa_borne_ev\ndialogue pa_borne")
ev("== pa_clavette_ev\ndialogue_selon pa_dessin pa_clavette_rappel pa_clavette\narreter_si pa_dessin\ndrapeau pa_dessin\nobjet Dessin de Clavette\nsauvegarder")
ev("""== pa_sixcoups_ev
dialogue_selon pa_lanterne pa_sixcoups_rappel pa_sixcoups
arreter_si pa_lanterne
choix pasix 2 Cinq|Six|Sept
dialogue_selon choix_pasix pa_sixcoups_oui pa_sixcoups_non
arreter_si_pas choix_pasix
drapeau pa_lanterne
objet Lanterne des âmes
flash
dialogue pa_lanterne_mode
sauvegarder""")
ev("== pa_pages_ev\ndialogue_selon pa_pages pa_pages_encore pa_pages\narreter_si pa_pages\ndrapeau pa_pages\nobjet Pages arrachées\nsauvegarder")
ev("== pa_ec_seth_ev\ndialogue pa_ec_seth\ndrapeau pa_vu_seth")
ev("== pa_apres_ronde\ndrapeau pa_ronde_vaincue\n@@TOUR@@dialogue pa_ronde_vaincue\nsauvegarder")
ev("""== pa_barre_gardien_ev
dialogue_selon pa_confession pa_gardien_deja pa_gardien_avant
arreter_si pa_confession
dialogue_selon pa_dessin pa_gardien_dessin pa_gardien_sourd
arreter_si_pas pa_dessin
temoignage gardien 3 1
arreter_si_pas temoin_gardien
drapeau pa_confession
flash
dialogue pa_gardien_fin
objet Parole de Théodule
sauvegarder""")
ev("== pa_ec_xavier_ev\ndialogue_selon pa_xavier pa_ec_xavier pa_ec_xavier_0\narreter_si pa_xavier\ncinematique ame_xavier\ndialogue pa_xavier_cine\nfin_cinematique\ndrapeau pa_xavier\n@@VEST@@dialogue pa_xavier_apres\nsauvegarder")
ev("""== pa_barre_voix_ev
dialogue_selon pa_effigie_vaincue pa_voix_deja pa_voix_avant
arreter_si pa_effigie_vaincue
dialogue_selon pa_pages pa_voix_pages pa_voix_manque
arreter_si_pas pa_pages
temoignage voix 3 1
arreter_si_pas temoin_voix
secousse 20
dialogue pa_voix_fin
sauvegarder
aller ame_derriere cellule""")
ev("== pa_derriere_ev\nsi_pas vu_pa_derriere\nattendre 20\ndialogue pa_derriere\ndrapeau vu_pa_derriere")
ev("== pa_revenir_ev\narreter_si_pas pa_effigie_vaincue\naller ame_grand_registre cellule")
ev("== pa_apres_effigie\ndrapeau pa_effigie_vaincue\ndialogue pa_effigie_vaincue\nsauvegarder\naller ame_grand_registre cellule")
ev("== pa_registre_ev\nsi_pas pa_registre\nattendre 20\ndialogue pa_registre_avant\ncinematique ame_registre\ndialogue pa_registre_cine\nfin_cinematique\ndialogue pa_registre_apres\ndrapeau pa_registre\nsauvegarder")
ev("== pa_porte_suivante_ev\ndialogue pa_porte_suivante\nchoix paqo 1 On y va|Pas encore\narreter_si_pas choix_paqo\nsauvegarder\nflash\naller omb_quai_blanc quai")
ev("== pa_visiteurs_ev\ndialogue_selon pa_visiteurs pa_visiteurs_2 pa_visiteurs\ndrapeau pa_visiteurs\nchoix pavis 1 Entrer|Rester\narreter_si_pas choix_pavis\naller prison_2_hall magistrats")


ev("== pa_hall_ev\nsi_pas vu_pa_hall\nattendre 10\ndialogue pa_hall\ndrapeau vu_pa_hall")


def preparer_ancienne_prison():
    """v0.56 : le côté des visiteurs (chapitre 1) et le côté des magistrats sont une seule prison (lignes « # c5p »)."""
    def poser(nom, lignes):
        p = os.path.join(monde.CARTES, nom + ".txt")
        s = "\n".join(l for l in open(p, encoding="utf-8").read().split("\n") if not l.endswith("# c5p"))
        i = s.index("\n\n== grille"); open(p, "w", encoding="utf-8").write(s[:i] + "\n" + "\n".join(l + " # c5p" for l in lignes) + s[i:])
    poser("prison_2_hall", ["entree magistrats 21 2 bas", "si pa_arrivee_vue tuile 21 1 O", "si pa_arrivee_vue sortie 21 1 ame_cour visiteurs", "si pa_arrivee_vue au_chargement pa_hall_ev"])
    # la barrière de Nox a été rallumée le soir même ; elle s'éteint pour de bon avec l'Effigie
    poser("prison_5_haute_securite", ["si pa_arrivee_vue si_pas pa_effigie_vaincue tuile 9 4 B", "si pa_arrivee_vue si_pas pa_effigie_vaincue tuile 10 4 B"])


if __name__ == "__main__":
    for (ev_id, drapeau, c, sc) in PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, sc))
    ouvre = lambda c, d: "".join("tuile %d %d %s\n" % q for q in c.ponts_resolus.get(d, []))                                    # noqa: E731
    S = {"@@TOUR@@": ouvre(tour, "pa_ronde_vaincue"), "@@VEST@@": ouvre(vestibule, "pa_xavier")}
    for a, b in S.items(): monde.EVENEMENTS[:] = [e.replace(a, b) for e in monde.EVENEMENTS]
    for c in CARTES:
        if c.nom not in RONDES: orner(c)
    n = tout_ecrire(M["prefixe"])
    preparer_ancienne_prison()
    ecrire_evenements(51, "Chapitre 5, la Prison des âmes", M["outil"])
    print("ame :", n, "cartes ;", " ; ".join("%s : %d bascules, %d pas" % (k, b, len(s)) for k, (s, b) in RONDES.items()))
