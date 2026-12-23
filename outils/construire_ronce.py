#!/usr/bin/env python3
"""Chapitre 4 — MONDE 7 : le Royaume des Ronces (cartes/ronce_*.txt), 30 cartes.

Validé par DidiKaria : le monde (un palais endormi sous les roses), sa place dans le chapitre, « ouvrir et refermer les ronces ».
PROPOSITION (le reste) : la reine Églantine, le village de Lisière, les quatre grands rosiers, les combats et toutes les paroles.

Nouveau : des roses en pot ; les pétales ouvrent les ronces de leur couleur, le pot referme celles de la sienne
(source/exploration.c, rose_toucher ; même fichier de carte que les colonnes du monde 6).
"""
import collections
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monde  # noqa: E402
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from dimension_commun import terrain, orner  # noqa: E402

M = {"prefixe": "ronce_", "titre": "Chapitre 4 — Monde 7", "lieu": "Royaume des Ronces",
     "outil": "construire_ronce.py", "ambiance": "petales"}
CARTES, PORTES, ROSIERS = [], [], {}


def C(court, num, titre, w=26, h=18, iles=None, decor="AAa.", genre="foret"):
    """genre : « vallee » (l'océan de ronces autour), « foret » (murs et jardins), « maison » (l'intérieur du palais)."""
    c = Carte(M, court, num, titre, titre, w, h, "ronce", fond=",", bord=None)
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
    c.l("%s %s %d %d ro_%s_ev ro_%s_fini" % (genre, ident, x, y, ident, ident))
    if enleve:
        c.l("si %s tuile %d %d ," % (d, x, y)); c.ouvrir.append((x, y, ","))
    c.voir(devant[0], devant[1], ident)
    PORTES.append(("ro_%s_ev" % ident, d, c, "ro_%s_ok" % ident))


porte = C("porte", 1, "La Lisière des roses", 26, 18, genre="vallee")
village = C("village", 2, "Lisière", 32, 24, genre="vallee", decor="Aa..")
herbo = C("herboristerie", 3, "Chez Nourrice Aubépine", 24, 16, genre="maison", decor="}Al")
relais = C("relais", 4, "Relais du Dormeur debout", 26, 16, genre="maison", decor="}{l")
roseraie = C("roseraie", 5, "La Vieille Roseraie", 26, 18, decor="AAA.")
allee = C("allee", 6, "L'Allée royale", 30, 22, decor="aarA")
labyrinthe = C("labyrinthe", 7, "Le Labyrinthe de buis", 30, 22, decor="aaaaA")
rosier1 = C("rosier_rouge", 8, "Le Rosier de l'Est", 28, 20, genre="maison")
statues = C("cour_statues", 9, "La Cour des statues", 26, 18, decor="rrA")
rosier2 = C("rosier_or", 10, "Le Rosier du Midi", 28, 20, genre="maison")
ecuries = C("ecuries", 11, "Les Écuries", 26, 16, genre="maison", decor="{l}")
voliere = C("voliere", 12, "La Volière", 24, 18, decor="Aa..")
pontlevis = C("pont_levis", 13, "Le Pont-levis", 28, 18, genre="vallee", decor="lA.")
hall = C("grand_escalier", 14, "Le Grand Escalier", 30, 20, genre="maison", decor="rGlW")
cuisines = C("cuisines", 15, "Les Cuisines", 26, 16, genre="maison", decor="}}{")
bal = C("salle_bal", 16, "La Salle de bal", 30, 20, genre="maison", decor="ll{W")
rosier3 = C("rosier_bleu", 17, "Le Rosier du Couchant", 28, 20, genre="maison")
portraits = C("galerie_portraits", 18, "La Galerie des portraits", 30, 18, genre="maison", decor="WWG")
couturier = C("atelier_couture", 19, "Le Cabinet du couturier", 24, 16, genre="maison", decor="nn}")
pages = C("chambre_pages", 20, "La Chambre des pages", 24, 16, genre="maison", decor="{{l")
armes = C("salle_armes", 21, "La Salle d'armes", 28, 20, genre="maison", decor="GGl")
hiver = C("jardin_hiver", 22, "Le Jardin d'hiver", 28, 20, decor="AaAr")
horloge = C("tour_horloge", 23, "La Tour de l'horloge", 24, 16, genre="maison", decor="lW")
balcon = C("balcon", 24, "Le Balcon de la reine", 24, 16, genre="vallee", decor="A.")
rosier4 = C("rosier_nuit", 25, "Le Rosier de la Nuit", 28, 20, genre="maison")
anti = C("antichambre", 26, "L'Antichambre", 26, 18, genre="maison", decor="lWG")
coeur = C("coeur", 27, "La Chambre close", 30, 22, genre="maison", decor="AAA")
reveil = C("grand_reveil", 28, "Le Grand Réveil", 30, 22, genre="maison", decor="llr")
jardin = C("jardin_ouvert", 29, "Les Jardins ouverts", 28, 20, genre="vallee", decor="Aa..")
suite = C("plaine_grise", 30, "La Plaine grise", 24, 16, genre="vallee", decor="..")
LES_ROSIERS = (rosier1, rosier2, rosier3, rosier4)

relier(porte, "N", 12, village, "S", 15)
relier(village, "O", 11, herbo, "E", 7)
relier(village, "E", 11, relais, "O", 7)
relier(relais, "N", 12, roseraie, "S", 12)
relier(village, "N", 15, allee, "S", 14)
relier(allee, "E", 10, labyrinthe, "O", 10)
relier(labyrinthe, "E", 10, rosier1, "O", 9)
relier(labyrinthe, "N", 14, statues, "S", 12)
relier(statues, "N", 12, rosier2, "S", 13)
relier(allee, "O", 10, ecuries, "E", 7)
relier(ecuries, "N", 12, voliere, "S", 11)
relier(allee, "N", 14, pontlevis, "S", 13)
relier(pontlevis, "N", 13, hall, "S", 14)
relier(hall, "O", 9, cuisines, "E", 7)
relier(hall, "E", 9, bal, "O", 9)
relier(bal, "N", 14, rosier3, "S", 13)
relier(hall, "N", 14, portraits, "S", 14)
relier(portraits, "O", 8, couturier, "E", 7)
relier(portraits, "E", 8, pages, "O", 7)
relier(portraits, "N", 14, armes, "S", 13)
relier(armes, "N", 13, hiver, "S", 13)
relier(hiver, "O", 9, horloge, "E", 7)
relier(hiver, "E", 9, balcon, "O", 7)
relier(hiver, "N", 13, rosier4, "S", 13)
relier(rosier4, "N", 13, anti, "S", 12)

gate(village, "N", 15, "ro_menthe")
gate(labyrinthe, "N", 14, "roc_roroc")
gate(statues, "N", 12, "choix_rocinq")
gate(allee, "N", 14, "ro_deux")
gate(bal, "N", 14, "ombre_roomb")
gate(hall, "N", 14, "ro_rosier_3")
gate(portraits, "N", 14, "provoc_ropv")
gate(armes, "N", 13, "ro_chevalier_vaincu")
gate(hiver, "N", 13, "brasero_rofeu")
gate(rosier4, "N", 13, "ro_rosier_4")

for c in CARTES:
    c.exterieur = False
    if c in LES_ROSIERS: c.taillages = [t[:5] + ("m",) if t[0] == "passage" else t for t in c.taillages]; continue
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
    c.debut.append("au_chargement ro_%s_ev" % nom)
    ev("== ro_%s_ev\nsi_pas vu_ro_%s\nattendre 10\n%sdialogue ro_%s\n%sdrapeau vu_ro_%s" % (nom, nom, avant, nom, apres, nom))


def coffre(c, ident, x, y):
    c[x, y] = "c"; c.l("coffre ro_c_%s %d %d ro_coffre Brioche à la rose" % (ident, x, y)); c.voir(x, y, "coffre")


def panneau(c, x, y, tuile, sc):
    c[x, y] = tuile; c.l("panneau %d %d %s" % (x, y, sc)); c.voir(x, y, sc)


def examiner(c, x, y, tuile, e):
    if tuile: c[x, y] = tuile
    c.l("examiner %d %d %s" % (x, y, e)); c.voir(x, y, e)


def pnj(c, ident, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s P_HABITANT %d %d %s %s %s" % (cond, ident, x, y, d, genre, sc))


# ---------------------------------------------------------------------------
# Les salles des rosiers : des pièces, des ronces de trois couleurs, des roses en pot
# ---------------------------------------------------------------------------
NC, NL = 4, 3


def rosier(c, n, nb_g, nb_p, graine):
    W, H = c.w, c.h; X0, Y0 = 2, 1                                              # pièces de 5 x 5, murs d'une case
    centre = lambda r: (X0 + r[0] * 6 + 2, Y0 + r[1] * 6 + 2)                    # noqa: E731
    passages = {}
    for t in c.taillages:
        if t[0] == "passage":
            x, y = t[1], t[2]; cote = "N" if y == 0 else "S" if y == H - 1 else "O" if x == 0 else "E"
            passages.setdefault(cote, []).append((x, y))
    def piece(cote):
        x, y = passages[cote][0]
        return (min(NC - 1, max(0, (x - X0) // 6)), 0) if cote == "N" else (min(NC - 1, max(0, (x - X0) // 6)), NL - 1) if cote == "S" else (0 if cote == "O" else NC - 1, min(NL - 1, max(0, (y - Y0) // 6)))
    depart = piece("O" if "O" in passages else "S"); mieux = None
    pieces = [(i, j) for i in range(NC) for j in range(NL)]
    for essai in range(6000):
        r = random.Random(graine * 100000 + essai)
        buts = [p for p in pieces if abs(p[0] - depart[0]) + abs(p[1] - depart[1]) >= 3]
        but = piece("N") if "N" in passages else r.choice(buts)
        aretes = [((i, j), (i + 1, j)) for i in range(NC - 1) for j in range(NL)] + [((i, j), (i, j + 1)) for i in range(NC) for j in range(NL - 1)]
        r.shuffle(aretes); rep = {p: p for p in pieces}
        def racine(p):
            while rep[p] != p: p = rep[p]
            return p
        E = {}
        for a, b in aretes:
            A, B = racine(a), racine(b)
            if A != B: rep[A] = B
            elif r.random() < .55: continue
            E[a, b] = None if r.random() < .2 else r.randrange(nb_g)
        P = {}; paires = [(o, f) for o in range(nb_g) for f in range(nb_g) if o != f]
        for p in r.sample([p for p in pieces if p != but], nb_p): P[p] = r.choice(paires)
        if len({o for o, _ in P.values()}) < nb_g: continue
        ouvert0 = 0 if nb_g < 3 or r.random() < .5 else 1 << r.randrange(nb_g)          # une couleur peut être ouverte au départ
        V = collections.defaultdict(list)
        for (a, b), k in E.items(): V[a].append((b, k)); V[b].append((a, k))
        deb = (depart, ouvert0); vu = {deb: None}; f = collections.deque([deb]); arr = collections.defaultdict(list); fin = None
        while f:
            e = f.popleft(); p, et = e
            if p == but and fin is None: fin = e
            S = [((p, (et | 1 << P[p][0]) & ~(1 << P[p][1])), "sonner")] if p in P else []
            S += [((b, et), "marcher") for b, k in V[p] if k is None or et >> k & 1]
            for s, g in S:
                arr[s].append(e)
                if s not in vu: vu[s] = (e, g); f.append(s)
        if fin is None: continue
        ok = {e for e in vu if e[0] == but}; f = list(ok)
        while f:
            for q in arr[f.pop()]:
                if q in vu and q not in ok: ok.add(q); f.append(q)
        if len(ok) != len(vu): continue                                          # jamais coincé
        sol, e = [], fin
        while vu[e]:
            if vu[e][1] == "sonner": sol.append(e[0])
            e = vu[e][0]
        sol = sol[::-1]; suite = [P[p] for p in sol]
        note = 4 * len(sol) + 2 * len(set(sol)) + 2 * len(set(suite)) - (3 * (len(sol) - 7) if len(sol) > 7 else 0) + .2 * len(E)
        if mieux is None or note > mieux[0]: mieux = (note, but, E, P, sol, ouvert0)
    _, but, E, P, sol, ouvert0 = mieux
    r = random.Random(graine)
    c.rect(0, 0, W - 1, H - 1, "#")
    for p in pieces:
        x, y = centre(p); c.rect(x - 2, y - 2, x + 2, y + 2, "m")
    for (a, b), k in E.items():
        (x, y), t = centre(a), "m" if k is None else ("+CP" if ouvert0 >> k & 1 else "();")[k]
        cases = [(x + 3, y + d) for d in (-1, 0, 1)] if b[0] > a[0] else [(x + d, y + 3) for d in (-1, 0, 1)]
        for q in cases: c[q] = t
    for p, g in P.items():
        x, y = centre(p); c[x, y] = {(0, 1): "_", (0, 2): "$", (1, 0): "*", (1, 2): "&", (2, 0): "@", (2, 1): "^"}[g]; c.voir(x, y, "rose")
    for cote, l in passages.items():                                             # le passage rejoint sa pièce
        X, Y = centre(piece(cote))
        for (x, y) in l:
            dx, dy = {"N": (0, 1), "S": (0, -1), "O": (1, 0), "E": (-1, 0)}[cote]
            while c[x, y] == "#": c[x, y] = "m"; x += dx; y += dy
    x, y = centre(but); examiner(c, x, y, "Z", "ro_rosier_%d_ev" % n)
    for p in pieces:                                                             # un peu de décor, dans les coins
        X, Y = centre(p)
        for (a, b) in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
            libre = all(c[X + a + dx, Y + b + dy] in "m#" for dx in (-1, 0, 1) for dy in (-1, 0, 1)) and not any(abs(X + a - x) + abs(Y + b - y) < 4 for l in passages.values() for x, y in l)
            if libre and r.random() < .55: c[X + a, Y + b] = r.choice("rlWGAa")
    c.ponts_resolus = {}
    for (cases, d, ch, _) in c.ponts_cond:
        for (x, y) in cases: c[x, y] = "#"; c.ouvrir.append((x, y, ch)); c.l("si %s tuile %d %d %s" % (d, x, y, ch))
        c.ponts_resolus.setdefault(d, []).extend((x, y, ch) for (x, y) in cases)
    for y in range(H):
        for x in range(W):
            if c[x, y] in "();": c.ouvrir.append((x, y, "m"))
    c.l("colonnes ro%d" % n)
    ROSIERS[c.nom] = (c, [(centre(p), P[p]) for p in sol])
    ev("""== ro_rosier_%d_ev
arreter_si ro_rosier_%d
dialogue ro_rosier_%d
colonnes_baisser ro%d
drapeau ro_rosier_%d
%sflash
dialogue ro_rosier_%d_fin
sauvegarder
@@SUITE%d@@""" % (n, n, n, n, n, "".join("tuile %d %d %s\n" % q for q in c.ponts_resolus.get("ro_rosier_%d" % n, [])), n, n))


rosier(rosier1, 1, 2, 3, 1)
rosier(rosier2, 2, 3, 4, 2)
rosier(rosier3, 3, 3, 5, 3)
rosier(rosier4, 4, 3, 6, 4)
for c, nom in ((rosier1, "salle_1"), (rosier2, "salle_2"), (rosier3, "salle_3"), (rosier4, "salle_4")): une_fois(c, nom)

# =============================================================================
# Placements
# =============================================================================
porte.entree("porte", 13, 11, "haut"); porte.depart = (13, 11); porte.debut.append("au_chargement ro_arrivee_ev")
panneau(porte, 17, 8, "<", "ro_bienvenue"); panneau(porte, 9, 9, "A", "ro_premier_rosier")
MAISONS = [(8, 6), (11, 6), (20, 6), (23, 7), (6, 14), (8, 17), (20, 18), (24, 17), (26, 14)]
une_fois(village, "village"); examiner(village, 25, 15, "<", "ro_borne_ev"); village.entree("borne", 24, 15, "gauche")
for (x, y) in MAISONS:
    if village[x, y] in ",.:": village[x, y] = "I"; village.voir(x, y + 1, "maison")
pnj(village, "jardinier", 15, 9, "bas", "ro_jardinier"); pnj(village, "pivoine", 11, 14, "droite", "ro_pivoine"); pnj(village, "valet", 21, 10, "gauche", "ro_valet"); panneau(village, 13, 7, "r", "ro_fontaine")
pnj(herbo, "aubepine", 12, 6, "bas", "ro_aubepine_ev", genre="evenement"); une_fois(herbo, "herbo"); panneau(herbo, 8, 6, "}", "ro_bocaux"); panneau(herbo, 16, 6, "A", "ro_menthe_pot")
une_fois(relais, "relais"); panneau(relais, 13, 6, "{", "ro_aubergiste_dort"); panneau(relais, 18, 7, "}", "ro_menu"); pnj(relais, "client", 8, 9, "droite", "ro_client")
une_fois(roseraie, "roseraie"); coffre(roseraie, "roseraie", 18, 10); panneau(roseraie, 13, 8, "A", "ro_rose_sauvage"); roseraie.l("rencontre 8 9 ro_guepes")
une_fois(allee, "allee"); allee.l("rencontre 21 14 ro_herissons"); panneau(allee, 17, 9, "<", "ro_carrefour"); allee[15, 8] = "S"; allee.voir(15, 9, "cristal")
une_fois(labyrinthe, "labyrinthe"); epreuve(labyrinthe, "roc", "roroc", 15, 7, "v", (15, 8), True); labyrinthe.l("rencontre 8 14 ro_guepes", "rencontre 22 13 ro_mix"); panneau(labyrinthe, 9, 7, "a", "ro_buis_lapin")
une_fois(statues, "statues"); examiner(statues, 13, 7, "r", "ro_cinq_ev"); panneau(statues, 8, 8, "r", "ro_statue_roi"); panneau(statues, 18, 8, "r", "ro_statue_chien")
une_fois(ecuries, "ecuries"); pnj(ecuries, "palefrenier", 12, 7, "bas", "ro_palefrenier"); panneau(ecuries, 8, 6, "{", "ro_cheval"); coffre(ecuries, "ecuries", 18, 9)
une_fois(voliere, "voliere"); panneau(voliere, 12, 7, "a", "ro_oiseaux"); coffre(voliere, "voliere", 17, 11); voliere.l("rencontre 8 10 ro_guepes")
une_fois(pontlevis, "pontlevis"); pontlevis.l("rencontre 19 11 ro_herissons"); panneau(pontlevis, 10, 8, "G", "ro_garde_pont")
une_fois(hall, "hall"); hall[15, 8] = "S"; hall.voir(15, 9, "cristal"); panneau(hall, 9, 7, "{", "ro_garde_hall"); panneau(hall, 20, 7, "W", "ro_tapis_hall")
une_fois(cuisines, "cuisines"); panneau(cuisines, 12, 6, "{", "ro_cuisiniere_dort"); panneau(cuisines, 17, 7, "}", "ro_gateau"); coffre(cuisines, "cuisines", 7, 9)
une_fois(bal, "bal"); epreuve(bal, "ombre", "roomb", 15, 6, "v", (15, 7), True); panneau(bal, 9, 8, "{", "ro_danseurs"); panneau(bal, 21, 8, "}", "ro_orchestre"); bal.l("rencontre 21 13 ro_roses")
une_fois(portraits, "portraits"); epreuve(portraits, "provoc", "ropv", 15, 5, "v", (15, 6), True); panneau(portraits, 9, 6, "W", "ro_portrait_1"); panneau(portraits, 21, 6, "W", "ro_portrait_2"); portraits.l("rencontre 22 11 ro_mix")
une_fois(couturier, "couturier"); panneau(couturier, 12, 6, "{", "ro_couturier_dort"); examiner(couturier, 16, 7, "n", "ro_robe_ev"); panneau(couturier, 8, 7, "}", "ro_epingles")
une_fois(pages, "pages"); panneau(pages, 8, 6, "{", "ro_page_1"); panneau(pages, 12, 6, "{", "ro_page_2"); panneau(pages, 16, 6, "{", "ro_page_3"); coffre(pages, "pages", 18, 10)
une_fois(armes, "armes"); armes.l("si_pas ro_chevalier_vaincu rencontre 14 9 ro_chevalier ro_apres_chevalier"); panneau(armes, 19, 9, "G", "ro_rateliers")
une_fois(hiver, "hiver"); epreuve(hiver, "brasero", "rofeu", 14, 6, "v", (14, 7), True); hiver.l("rencontre 20 12 ro_roses", "rencontre 8 12 ro_mix"); hiver[9, 8] = "S"; hiver.voir(9, 9, "cristal")
une_fois(horloge, "horloge"); panneau(horloge, 12, 6, "W", "ro_cadran"); coffre(horloge, "horloge", 7, 9)
une_fois(balcon, "balcon"); panneau(balcon, 13, 7, "A", "ro_vue"); coffre(balcon, "balcon", 17, 9)
une_fois(anti, "anti"); examiner(anti, 13, 5, "W", "ro_tapisserie_ev"); anti[18, 10] = "S"; anti.voir(18, 11, "cristal"); panneau(anti, 8, 8, "{", "ro_dame_dort")
# --- la Chambre close ---
coeur.entree("antichambre", 15, 17, "haut"); coeur.depart = (15, 17)
for y in range(8, 18): coeur[15, y] = "m"; coeur[14, y] = "m"
coeur.debut.append("au_chargement ro_coeur_ev"); coeur.l("si_pas ro_mere_vaincue rencontre 15 9 ro_mere ro_apres_mere"); coeur.voir(15, 10, "boss"); examiner(coeur, 14, 6, "{", "ro_lit_reine_ev")
# --- le réveil, les jardins, le départ ---
reveil.entree("coeur", 15, 9, "bas"); reveil.depart = (15, 9); reveil.debut.append("au_chargement ro_reveil_ev")
relier(reveil, "S", 14, jardin, "N", 13); relier(jardin, "S", 13, suite, "N", 11)
for t in reveil.taillages[-2:]: reveil.taillages[reveil.taillages.index(t)] = t[:5] + ("m",)
for (c, cotes) in ((jardin, (("N", 13), ("S", 13))), (suite, (("N", 11),))):
    for cote, p in cotes:
        for k in (p, p + 1):
            y, d = (0, 1) if cote == "N" else (c.h - 1, -1)
            while c[k, y] == "~": c[k, y] = "="; y += d
for k in (14, 15):
    y = reveil.h - 1
    while reveil[k, y] == "#": reveil[k, y] = "m"; y -= 1
for (i, x, y, d, sc) in (("reine", 14, 6, "bas", "ro_r_reine"), ("cuisiniere", 9, 9, "droite", "ro_r_cuisiniere"), ("couturier", 20, 9, "gauche", "ro_r_couturier"), ("florimond", 11, 13, "droite", "ro_r_florimond"), ("garde", 19, 14, "gauche", "ro_r_garde"), ("aubepine", 22, 11, "gauche", "ro_r_aubepine")): pnj(reveil, i, x, y, d, sc)
jardin.debut.append("au_chargement ro_jardin_ev"); panneau(jardin, 18, 8, "A", "ro_derniere_rose")
SORTIE_J = [(13, jardin.h - 2), (14, jardin.h - 2), (13, jardin.h - 3), (14, jardin.h - 3)]
for q in SORTIE_J: jardin[q] = "~"; jardin.ouvrir.append((*q, "=")); jardin.l("si ro_fini tuile %d %d =" % q)
une_fois(suite, "suite"); suite[12, 10] = "Y"; suite.voir(12, 9, "porte de lumière"); suite.l("examiner 12 10 ro_porte_suivante_ev")

# =============================================================================
# Événements
# =============================================================================
ev("== ro_arrivee_ev\nsi_pas ro_arrivee_vue\nattendre 20\ncinematique ronce_vue\ndialogue ro_arrivee\nfin_cinematique\ndialogue ro_arrivee_2\ndrapeau ro_arrivee_vue\nsauvegarder")
ev("""== ro_aubepine_ev
dialogue_selon ro_menthe ro_aubepine_rappel ro_aubepine
arreter_si ro_menthe
drapeau ro_menthe
objet Sachets de menthe
dialogue ro_aubepine_2
sauvegarder""")
ev("""== ro_cinq_ev
arreter_si choix_rocinq
dialogue ro_cinq_question
choix rocinq 1 Sept|Cinq|Douze|Aucune
dialogue_selon choix_rocinq ro_cinq_ok ro_cinq_non
arreter_si_pas choix_rocinq
@@CINQ@@flash
sauvegarder""")
ev("== ro_robe_ev\ndialogue_selon vu_ro_robe ro_robe_encore ro_robe\ndrapeau vu_ro_robe")
ev("== ro_apres_chevalier\ndrapeau ro_chevalier_vaincu\n@@CHEV@@dialogue ro_chevalier_vaincu\nsauvegarder")
ev("""== ro_tapisserie_ev
dialogue_selon ro_mere_vaincue ro_tapisserie_apres ro_tapisserie
arreter_si ro_mere_vaincue
ranger ro_conte
arreter_si_pas recit_ro_conte
flash
dialogue ro_conte_fin
sauvegarder
aller ronce_coeur antichambre""")
ev("== ro_coeur_ev\nsi_pas vu_ro_coeur\nattendre 20\ncinematique ronce_reine\ndialogue ro_coeur\nfin_cinematique\ndialogue ro_coeur_2\ndrapeau vu_ro_coeur")
ev("== ro_lit_reine_ev\narreter_si_pas ro_mere_vaincue\naller ronce_grand_reveil coeur")
ev("""== ro_apres_mere
drapeau ro_mere_vaincue
dialogue ro_mere_vaincue
objet Éclat du Cœur d'Aube
drapeau eclat_aube_7
flash
dialogue ro_eclat
sauvegarder
aller ronce_grand_reveil coeur""")
ev("== ro_reveil_ev\nsi_pas vu_ro_reveil\nattendre 20\ncinematique ronce_reveil\ndialogue ro_reveil\nfin_cinematique\ndialogue ro_reveil_2\ndrapeau vu_ro_reveil\nsauvegarder")
ev("""== ro_jardin_ev
si_pas ro_fini
attendre 20
dialogue ro_jardin
drapeau ro_fini
%ssauvegarder""" % "".join("tuile %d %d =\n" % q for q in SORTIE_J))
ev("== ro_borne_ev\ndialogue ro_borne")
ev("== ro_porte_suivante_ev\ndialogue ro_porte_suivante\nchoix rosu 1 Passer la porte|Pas encore\narreter_si_pas choix_rosu\nflash\naller lame_porte porte")


if __name__ == "__main__":
    for (ev_id, drapeau, c, sc) in PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, sc))
    ouvre = lambda c, d: "".join("tuile %d %d %s\n" % q for q in c.ponts_resolus.get(d, []))                                    # noqa: E731
    deux = "arreter_si_pas ro_rosier_%d\ndrapeau ro_deux\ndialogue ro_deux\nsauvegarder"
    S = {"@@CINQ@@": ouvre(statues, "choix_rocinq"), "@@CHEV@@": ouvre(armes, "ro_chevalier_vaincu"), "@@SUITE1@@": deux % 2, "@@SUITE2@@": deux % 1, "@@SUITE3@@": "", "@@SUITE4@@": ""}
    for a, b in S.items(): monde.EVENEMENTS[:] = [e.replace(a, b) for e in monde.EVENEMENTS]
    for c in CARTES:
        if c in LES_ROSIERS: c.tailler()
        else: orner(c)
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(46, "Chapitre 4, le Royaume des Ronces", M["outil"])
    N = ("rouge", "jaune", "bleue")
    for c, sol in ROSIERS.values():
        print("  %s : roses %s" % (c.lieu, ", ".join("%s sur pot %s (%d, %d)" % (N[g[0]], N[g[1]].replace("bleue", "bleu"), *q) for q, g in sol)))
    print("ronce :", n, "cartes")
