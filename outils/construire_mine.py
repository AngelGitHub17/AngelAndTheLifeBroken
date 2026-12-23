#!/usr/bin/env python3
"""Chapitre 4 — MONDE 4 : Profonde-Veine, la ville de la mine (cartes/mine_*.txt), 30 cartes.

De DidiKaria (22/12/2026) : une ville souterraine, dans une mine ; Xavier y meurt, au milieu du
chapitre : Nox désactive le pacte qui le rend immortel, et Xavier sauve tout le groupe d'un éboulement.
PROPOSITION (le reste) : le nom de la ville, ses habitants, les trois grandes lampes, la Foreuse, la
mise en scène de l'éboulement et toutes les paroles.

Nouveau : des rails (« T »), un wagonnet et des aiguillages (source/exploration.c) ; « chef PERSO ».
"""
import collections
import itertools
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monde  # noqa: E402
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire, BLOQUANT  # noqa: E402
from dimension_commun import terrain, orner, pont_cond  # noqa: E402

M = {"prefixe": "mine_", "titre": "Chapitre 4 — Monde 4", "lieu": "Profonde-Veine",
     "outil": "construire_mine.py", "ambiance": "poussiere"}
CARTES, PORTES, FIGEES = [], [], []


def C(court, num, titre, w=26, h=18, iles=None, decor="aarWl", mur=True):
    c = Carte(M, court, num, titre, titre, w, h, "mine", fond=",", bord=None)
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
    c.l("%s %s %d %d mi_%s_ev mi_%s_fini" % (genre, ident, x, y, ident, ident))
    if enleve:
        c.l("si %s tuile %d %d ," % (d, x, y)); c.ouvrir.append((x, y, ","))
    c.voir(devant[0], devant[1], ident)
    PORTES.append(("mi_%s_ev" % ident, d, c, "mi_%s_ok" % ident))


descente = C("descente", 1, "Le Grand Ascenseur", 26, 18, mur=False, decor="lrW")
place = C("place", 2, "La Place des Lampes", 32, 24, mur=False, decor="llrWG")
lampisterie = C("lampisterie", 3, "La Lampisterie", 24, 16, decor="}lr")
bureau = C("bureau", 4, "Le Bureau du puits", 24, 16, decor="}Wr")
auberge = C("auberge", 5, "Auberge « Au Dernier Wagon »", 26, 16, decor="}rrl")
ecole = C("petite_ecole", 6, "La Petite École", 24, 16, decor="}l")
gare1 = C("gare_basse", 7, "La Gare basse", 28, 20)
galerie = C("galerie_nord", 8, "La Galerie du Nord", 28, 20, decor="GaaWl")
etais = C("grands_etais", 9, "Les Grands Étais", 26, 20, decor="GGGa")
lac = C("lac_noir", 10, "Le Lac noir", 28, 20, mur=False, decor="Aaz")
champi = C("jardin_bleu", 11, "Le Jardin bleu", 26, 20, decor="zzzA")
cristaux = C("cristaux", 12, "La Salle des cristaux", 28, 20, decor="AAAa")
triage = C("triage", 13, "La Gare de triage", 30, 22)
fonderie = C("fonderie", 14, "La Fonderie", 26, 18, decor="Wr}l")
atelier = C("atelier_wagons", 15, "L'Atelier des wagonnets", 26, 18, decor="ZZ}W")
viaduc = C("viaduc", 16, "Le Viaduc", 30, 18, mur=False)
marche = C("marche_bas", 17, "Le Marché du bas", 28, 20, decor="rWl}")
vieille = C("vieille_ville", 18, "La Vieille Ville", 28, 20, decor="GarA")
murmures = C("galerie_murmures", 19, "La Galerie aux murmures", 26, 18, decor="GaA")
canaris = C("salle_canaris", 20, "La Salle des canaris", 24, 18, decor="lr")
puits = C("puits_vertige", 21, "Le Puits du Vertige", 30, 20, [(7, 10, 5, 7, True), (22, 10, 5, 7, False)], mur=False, decor="al")
gare3 = C("gare_profonde", 22, "La Gare profonde", 32, 24)
veine = C("veine_or", 23, "La Veine d'or", 28, 20, decor="WAaG")
gemmes = C("cour_gemmes", 24, "La Cour des gemmes", 24, 18, decor="AAz")
portail = C("dernier_etai", 25, "Le Dernier Étai", 24, 18, decor="GGl")
coeur = C("coeur_veine", 26, "Le Cœur de la Veine", 30, 22, decor="Aa")
longue = C("galerie_longue", 27, "La Longue Galerie", 30, 16, decor="GG")
eboulis = C("eboulis", 28, "Derrière l'éboulement", 28, 16, decor="aaa")
veillee = C("veillee", 29, "La Place des Lampes, le soir", 30, 22, mur=False, decor="ll")
jour = C("porte_jour", 30, "La Porte du jour", 24, 16, mur=False, decor="al")
GARES = (gare1, triage, gare3, viaduc)

relier(descente, "N", 12, place, "S", 15)
relier(place, "O", 11, lampisterie, "E", 7)
relier(lampisterie, "N", 11, bureau, "S", 11)
relier(place, "E", 11, auberge, "O", 7)
relier(auberge, "N", 12, ecole, "S", 11)
relier(galerie, "E", 9, etais, "O", 9)
relier(etais, "N", 12, cristaux, "S", 13)
relier(galerie, "O", 9, lac, "E", 9)
relier(lac, "N", 13, champi, "S", 12)
relier(fonderie, "E", 8, atelier, "O", 8)
relier(marche, "N", 13, vieille, "S", 13)
relier(vieille, "O", 9, murmures, "E", 8)
relier(vieille, "E", 9, canaris, "O", 8)
relier(canaris, "N", 11, puits, "S", 7)
relier(veine, "O", 9, gemmes, "E", 8)
relier(veine, "N", 13, portail, "S", 11)

gate(place, "N", 15, "mi_jeton")
gate(etais, "N", 12, "roc_miroc")
gate(canaris, "N", 11, "choix_micage")
gate(vieille, "E", 9, "egide_mieg")
pont_cond(puits, (13, 10), (14, 10), "jamais_mi", "=")

# =============================================================================
# Les gares : des îlots, des rails, des aiguillages et des leviers
# =============================================================================
NOMS_D = {(0, 1): "bas", (0, -1): "haut", (-1, 0): "gauche", (1, 0): "droite"}


class Gare:
    """Un arbre de voies. Le wagonnet va du quai de départ au bout de voie que dessinent les aiguillages ;
    d'un bout de voie, il revient toujours au départ."""
    def __init__(self, c, ilots, voies, aiguilles, depart, sortie):
        self.c, self.voies, self.aig, self.depart, self.sortie = c, voies, aiguilles, depart, sortie
        c.rect(0, 0, c.w - 1, c.h - 1, "~")
        for (x0, y0, x1, y1) in ilots:
            c.rect(x0, y0, x1, y1, "m")
            for (x, y) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)): c[x, y] = "~"
        for v in voies:
            for (ax, ay), (bx, by) in zip(v, v[1:]):
                for k in range(max(abs(bx - ax), abs(by - ay)) + 1):
                    c[ax + (bx > ax) * k - (bx < ax) * k, ay + (by > ay) * k - (by < ay) * k] = "T"
        for (x, y, t, d0, d1) in aiguilles: c.l("aiguillage %d %d %s %s %s" % (x, y, t, d0, d1))
        self.leviers = []
        c.exterieur = False; FIGEES.append(c); c.ponts_resolus = {}

    def rouler(self, pos, etats):
        """Le bout de voie atteint depuis pos."""
        c = self.c; A = {(a[0], a[1]): k for k, a in enumerate(self.aig)}
        D = {v: k for k, v in NOMS_D.items()}
        x, y = pos; d = next(d for d in NOMS_D if c[x + d[0], y + d[1]] == "T")
        while True:
            x, y = x + d[0], y + d[1]; venu = (-d[0], -d[1])
            if (x, y) in A:
                a = self.aig[A[x, y]]
                d = D[a[3 + etats[A[x, y]]]] if venu == D[a[2]] else D[a[2]]
                continue
            suite = [q for q in NOMS_D if q != venu and c[x + q[0], y + q[1]] == "T"]
            if not suite: return x, y
            assert len(suite) == 1, (c.nom, x, y, "fourche sans aiguillage")
            d = suite[0]

    def ilot(self, pos):
        """Les cases à pied depuis un bout de voie."""
        c = self.c; f = [(pos[0] + a, pos[1] + b) for a, b in NOMS_D if c[pos[0] + a, pos[1] + b] not in BLOQUANT]; vus = set(f)
        while f:
            x, y = f.pop()
            for a, b in NOMS_D:
                q = (x + a, y + b)
                if q not in vus and 0 <= q[0] < c.w and 0 <= q[1] < c.h and c[q] not in BLOQUANT: vus.add(q); f.append(q)
        return vus

    def resoudre(self, places, liens):
        """places : bout de voie de chaque levier ; liens : aiguillages changés. Renvoie (nombre de gestes, solution) ou None."""
        n = len(self.aig); debut = (self.depart, (0,) * n); vu = {debut: None}; f = collections.deque([debut]); arr = collections.defaultdict(set); fin = None
        while f:
            e = f.popleft(); pos, et = e; suites = []
            for k, (p, l) in enumerate(zip(places, liens)):
                if p == pos: suites.append(((pos, tuple(v ^ (i in l) for i, v in enumerate(et))), "levier %d" % (k + 1)))
            suites.append(((self.rouler(pos, et), et), "rouler"))
            if pos == self.sortie and fin is None: fin = e
            for s, g in suites:
                arr[s].add(e)
                if s not in vu: vu[s] = (e, g); f.append(s)
        if fin is None: return None
        # de partout, on peut encore sortir
        ok = {e for e in vu if e[0] == self.sortie}; f = list(ok)
        while f:
            for q in arr[f.pop()]:
                if q in vu and q not in ok: ok.add(q); f.append(q)
        if len(ok) != len(vu): return None
        sol = []; e = fin
        while vu[e]: sol.append(vu[e][1]); e = vu[e][0]
        return len(sol), sol[::-1]

    def installer(self, bouts, places_leviers, nb, doubles, graine):
        """Cherche la disposition de leviers la plus intéressante ; places_leviers : {bout: [cases possibles]}."""
        r = random.Random(graine); mieux = None; n = len(self.aig)
        choix = [tuple([k]) for k in range(n)] + (list(itertools.combinations(range(n), 2)) if doubles else [])
        for _ in range(4000):
            P = [r.choice(bouts) for _ in range(nb)]
            if any(P.count(b) > len(places_leviers[b]) for b in bouts): continue
            Lk = r.sample(choix, nb)
            s = self.resoudre(P, Lk)
            if s:
                utiles = len({g for g in s[1] if g != "rouler"})
                note = s[0] + 3 * utiles - (12 if s[0] > 18 else 0)
                if mieux is None or note > mieux[0]: mieux = (note, P, Lk, s)
        _, P, Lk, s = mieux; pris = collections.Counter()
        for k, (b, l) in enumerate(zip(P, Lk)):
            x, y = places_leviers[b][pris[b]]; pris[b] += 1
            self.c[x, y] = "u"; self.c.l("levier %d %d %s" % (x, y, " ".join(map(str, l)))); self.leviers.append((x, y))
        for (x, y) in {self.depart, self.sortie}: self.c.l("wagon %d %d" % (x, y))
        self.solution, self.nb = s[1], s[0]
        self.c.leviers_mq = [dict(x=x, y=y, l=l) for (x, y), l in zip(self.leviers, Lk)]


def bas(c, cote, pos, larg=2):
    """Prolonge le passage jusqu'à l'îlot."""
    for k in range(larg):
        for p in range(0, 4):
            q = {"S": (pos + k, c.h - 1 - p), "N": (pos + k, p), "E": (c.w - 1 - p, pos + k), "O": (p, pos + k)}[cote]
            if c[q] == "~": c[q] = "m"


g1 = Gare(gare1, [(10, 14, 17, 18), (3, 6, 8, 12), (20, 6, 25, 12), (15, 1, 22, 4)],
          [[(13, 14), (13, 9), (8, 9)], [(13, 9), (17, 9), (20, 9)], [(17, 9), (17, 4)]],
          [(13, 9, "bas", "gauche", "droite"), (17, 9, "gauche", "droite", "haut")], (13, 14), (17, 4))
g2 = Gare(triage, [(11, 16, 18, 20), (2, 3, 7, 7), (2, 14, 7, 18), (22, 14, 27, 18), (18, 1, 25, 5)],
          [[(14, 16), (14, 11), (5, 11), (5, 7)], [(5, 11), (5, 14)], [(14, 11), (24, 11), (24, 14)], [(24, 11), (24, 8), (21, 8), (21, 5)]],
          [(14, 11, "bas", "gauche", "droite"), (5, 11, "droite", "haut", "bas"), (24, 11, "gauche", "bas", "haut")], (14, 16), (21, 5))
g3 = Gare(gare3, [(12, 18, 19, 22), (2, 5, 7, 9), (2, 16, 7, 20), (24, 16, 29, 20), (25, 4, 30, 8), (13, 1, 20, 5)],
          [[(15, 18), (15, 13), (5, 13), (5, 9)], [(5, 13), (5, 16)], [(15, 13), (23, 13), (27, 13), (27, 16)], [(23, 13), (23, 10), (27, 10), (27, 8)], [(23, 10), (17, 10), (17, 5)]],
          [(15, 13, "bas", "gauche", "droite"), (5, 13, "droite", "haut", "bas"), (23, 13, "gauche", "droite", "haut"), (23, 10, "bas", "droite", "gauche")], (15, 18), (17, 5))
gv = Gare(viaduc, [(1, 5, 7, 12), (22, 5, 28, 12)], [[(7, 8), (11, 8), (11, 4), (18, 4), (18, 8), (22, 8)]], [], (7, 8), (22, 8))

relier(place, "N", 15, gare1, "S", 13); relier(gare1, "N", 18, galerie, "S", 13)
relier(cristaux, "N", 13, triage, "S", 14); relier(triage, "N", 21, fonderie, "S", 12)
relier(triage, "E", 16, viaduc, "O", 8)
relier(viaduc, "E", 8, marche, "O", 9)
relier(puits, "N", 21, gare3, "S", 15); relier(gare3, "N", 16, veine, "S", 13)
for c, q in ((gare1, (("S", 13), ("N", 18))), (triage, (("S", 14), ("N", 21), ("E", 16))), (viaduc, (("O", 8), ("E", 8))), (gare3, (("S", 15), ("N", 16)))):
    for cote, pos in q: bas(c, cote, pos)
# le quai du viaduc, au triage, se rejoint par la voie de l'est : la porte ne s'ouvre qu'avec la deuxième lampe
VIA = [(28, 16), (28, 17)]
for q in VIA: triage[q] = "#"; triage.ouvrir.append((*q, "m")); triage.l("si mi_lampe_2 tuile %d %d m" % q)

for c in CARTES:
    if c in GARES: continue
    c.exterieur = False
    terrain(c)
    if c.mur:
        portes = {(x, y) for cases in c.ponts_resolus.values() for (x, y, _) in cases}
        for y in range(c.h):
            for x in range(c.w):
                if c[x, y] == "~" and (x, y) not in portes: c[x, y] = "#"
                elif c[x, y] in "=:,": c[x, y] = "m"
        c.sol_orne = "m"
        c.taillages = [t[:5] + ("m",) if t[0] == "passage" else t for t in c.taillages]
for c in GARES: c.taillages = [t[:5] + ("m",) if t[0] == "passage" else t for t in c.taillages]


# ---------------------------------------------------------------------------
# Outils de placement
# ---------------------------------------------------------------------------
def une_fois(c, nom, avant=""):
    c.debut.append("au_chargement mi_%s_ev" % nom)
    ev("== mi_%s_ev\nsi_pas vu_mi_%s\nattendre 10\n%sdialogue mi_%s\ndrapeau vu_mi_%s" % (nom, nom, avant, nom, nom))


def coffre(c, ident, x, y):
    c[x, y] = "c"; c.l("coffre mi_c_%s %d %d mi_coffre Casse-croûte du mineur" % (ident, x, y)); c.voir(x, y, "coffre")


def panneau(c, x, y, tuile, sc):
    c[x, y] = tuile; c.l("panneau %d %d %s" % (x, y, sc)); c.voir(x, y, sc)


def examiner(c, x, y, tuile, e):
    if tuile: c[x, y] = tuile
    c.l("examiner %d %d %s" % (x, y, e)); c.voir(x, y, e)


def pnj(c, ident, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s P_HABITANT %d %d %s %s %s" % (cond, ident, x, y, d, genre, sc))


def lampe(c, n, x, y):
    c[x, y] = "{"; c.l("examiner %d %d mi_lampe_%d_ev" % (x, y, n), "si mi_lampe_%d tuile %d %d ^" % (n, x, y)); c.voir(x, y, "lampe")
    ouvre = ""
    ev("""== mi_lampe_%d_ev
dialogue_selon mi_lampe_%d mi_lampe_deja mi_lampe_%d
arreter_si mi_lampe_%d
%sdrapeau mi_lampe_%d
tuile %d %d ^
%sflash
dialogue mi_lampe_%d_ok
%ssauvegarder""" % (n, n, n, n, "musique angel\n" if n == 3 else "", n, x, y, ouvre, n, "musique lieu\n" if n == 3 else ""))


# =============================================================================
# Placements
# =============================================================================
descente.entree("porte", 13, 11, "haut"); descente.depart = (13, 11)
descente.debut.append("au_chargement mi_arrivee_ev")
panneau(descente, 17, 8, "<", "mi_bienvenue"); panneau(descente, 9, 8, "Z", "mi_cage")

une_fois(place, "place"); examiner(place, 25, 15, "<", "mi_borne_ev"); place.entree("borne", 24, 15, "gauche")
panneau(place, 11, 9, "n", "mi_colonel"); panneau(place, 21, 14, "l", "mi_lampes_place")
pnj(place, "mineuse", 9, 13, "droite", "mi_mineuse"); pnj(place, "mineur", 21, 9, "gauche", "mi_mineur"); pnj(place, "gamin", 13, 15, "haut", "mi_gamin")

pnj(lampisterie, "tobin", 12, 6, "bas", "mi_tobin_ev", genre="evenement"); une_fois(lampisterie, "lampisterie"); panneau(lampisterie, 8, 6, "}", "mi_etagere_lampes")
pnj(bureau, "hourque", 12, 6, "bas", "mi_hourque_ev", genre="evenement"); bureau.debut.append("au_chargement mi_bureau_ev"); panneau(bureau, 16, 6, "}", "mi_plan")
une_fois(auberge, "auberge"); pnj(auberge, "galine", 13, 6, "bas", "mi_galine"); pnj(auberge, "client", 8, 9, "droite", "mi_client"); panneau(auberge, 18, 6, "W", "mi_menu")
une_fois(ecole, "ecole"); pnj(ecole, "nino", 9, 9, "haut", "mi_nino"); pnj(ecole, "petite_bree", 14, 9, "haut", "mi_bree"); panneau(ecole, 12, 5, "}", "mi_bureau_maitre")

une_fois(gare1, "gare1"); panneau(gare1, 11, 16, "<", "mi_gare_regle")
une_fois(galerie, "galerie"); galerie.l("rencontre 18 12 mi_pioches"); panneau(galerie, 8, 8, "G", "mi_etai_grave")
epreuve(etais, "roc", "miroc", 12, 8, "v", (12, 9), True); une_fois(etais, "etais"); etais.l("rencontre 7 13 mi_wagons"); panneau(etais, 18, 9, "G", "mi_etai_ancien")
une_fois(lac, "lac"); panneau(lac, 9, 12, "A", "mi_lac_cristal"); coffre(lac, "lac", 19, 13); lac.l("rencontre 17 8 mi_gaz")
une_fois(champi, "champi"); pnj(champi, "jardiniere", 9, 9, "droite", "mi_jardiniere"); coffre(champi, "champi", 18, 8)
une_fois(cristaux, "cristaux"); lampe(cristaux, 1, 14, 7); cristaux.l("rencontre 20 12 mi_pioches"); panneau(cristaux, 7, 9, "A", "mi_cristal_chant")
une_fois(triage, "triage")
une_fois(fonderie, "fonderie"); lampe(fonderie, 2, 13, 6); fonderie.l("rencontre 7 11 mi_gaz"); panneau(fonderie, 18, 6, "W", "mi_moules")
une_fois(atelier, "atelier"); atelier.l("si_pas mi_wagon_vaincu rencontre 15 8 mi_locomotive mi_apres_loco"); coffre(atelier, "atelier", 20, 11)
une_fois(viaduc, "viaduc"); viaduc.l("rencontre 25 10 mi_mix")
une_fois(marche, "marche"); pnj(marche, "marchande", 9, 8, "bas", "mi_marchande"); pnj(marche, "vieux", 19, 9, "gauche", "mi_vieux"); panneau(marche, 14, 7, "W", "mi_etal")
epreuve(vieille, "egide", "mieg", 19, 8, "v", (19, 9), True); une_fois(vieille, "vieille"); vieille.l("rencontre 8 13 mi_wagons"); panneau(vieille, 8, 7, "G", "mi_porte_vieille")
une_fois(murmures, "murmures"); panneau(murmures, 8, 8, "A", "mi_murmure"); coffre(murmures, "murmures", 7, 12)
une_fois(canaris, "canaris")
for k, nom in enumerate(("jaune", "vert", "gris", "blanc")): panneau(canaris, 6 + 4 * k - (k > 1), 6, "n", "mi_cage_" + nom)
examiner(canaris, 12, 10, "}", "mi_cage_ev")
puits[8, 10] = "@"; puits[21, 10] = "@"
puits.l("portail mip 8 10", "portail mip 21 10", "si portail_mip tuile 8 10 &", "si portail_mip tuile 21 10 &", "rencontre 23 13 mi_mix")
puits.voir(8, 11, "portail"); puits.voir(21, 11, "portail"); une_fois(puits, "puits")
une_fois(gare3, "gare3")
une_fois(veine, "veine"); lampe(veine, 3, 14, 7); veine.l("rencontre 20 12 mi_mix"); panneau(veine, 8, 9, "W", "mi_or")
une_fois(gemmes, "gemmes"); coffre(gemmes, "gemmes", 7, 9); panneau(gemmes, 13, 6, "A", "mi_gemme")
une_fois(portail, "dernier_etai"); examiner(portail, 12, 6, "{", "mi_grande_porte_ev")
portail.ouverture("N", 11, 2, coeur.nom, "porte", "coeur"); portail.taillages[-2:] = [t[:5] + ("m",) for t in portail.taillages[-2:]]
GRANDE = [(11, 1), (12, 1), (11, 2), (12, 2)]
for q in ((11, 3), (12, 3), (11, 4), (12, 4), (11, 5)): portail[q] = "m"
for (x, y) in GRANDE: portail[x, y] = "#"; portail.ouvrir.append((x, y, "m")); portail.l("si mi_porte_ouverte tuile %d %d m" % (x, y))
coeur.ouverture("S", 14, 2, portail.nom, "coeur", "porte"); coeur.taillages[-2:] = [t[:5] + ("m",) for t in coeur.taillages[-2:]]
for k in (14, 15):
    y = coeur.h - 1
    while coeur[k, y] == "#": coeur[k, y] = "m"; y -= 1
une_fois(coeur, "coeur"); coeur.l("si_pas mi_foreuse_vaincue rencontre 15 10 mi_foreuse mi_apres_foreuse")

# --- la Longue Galerie : on marche vers la sortie, à l'est ---
longue.entree("coeur", 4, 8, "droite"); longue.depart = (4, 8)
for x in range(3, 27):
    for y in (7, 8, 9):
        longue[x, y] = "m"
longue.debut.append("au_chargement mi_longue_ev")
longue.l("declencheur 15 7 mi_nox_ev", "declencheur 15 8 mi_nox_ev", "declencheur 15 9 mi_nox_ev")
for y in range(longue.h):
    if y not in (7, 8, 9): longue[15, y] = "#"
longue.voir(26, 8, "bout")
# --- derrière l'éboulement ---
eboulis.entree("galerie", 5, 8, "droite"); eboulis.depart = (5, 8); eboulis.debut.append("au_chargement mi_eboulis_ev")
for x in range(4, 25):
    for y in (7, 8, 9): eboulis[x, y] = "m"
for y in range(4, 13): eboulis[3, y] = "a"; eboulis[2, y] = "a"
examiner(eboulis, 4, 8, "a", "mi_rochers_ev"); examiner(eboulis, 7, 7, "}", "mi_grimoire_ev"); eboulis[7, 7] = "<"
eboulis.l("si mi_grimoire tuile 7 7 m"); eboulis.ouvrir.append((7, 7, "m"))
eboulis.ouverture("E", 8, 2, veillee.nom, "eboulis", "eboulis"); eboulis.taillages[-2:] = [t[:5] + ("m",) for t in eboulis.taillages[-2:]]
SORTIE_E = [(26, 8), (26, 9), (25, 8), (25, 9)]
for q in SORTIE_E: eboulis[q] = "#"; eboulis.ouvrir.append((*q, "m")); eboulis.l("si mi_grimoire tuile %d %d m" % q)
# --- la veillée ---
veillee.entree("eboulis", 6, 11, "droite"); veillee.depart = (6, 11); veillee.debut.append("au_chargement mi_veillee_ev")
for (i, x, y, d, sc) in (("hourque", 14, 7, "bas", "mi_v_hourque"), ("tobin", 18, 8, "gauche", "mi_v_tobin"), ("galine", 10, 8, "droite", "mi_v_galine"), ("nino", 13, 13, "haut", "mi_v_nino"), ("bree", 17, 13, "haut", "mi_v_bree")):
    pnj(veillee, i, x, y, d, sc)
panneau(veillee, 15, 10, "^", "mi_v_lampe")
veillee.ouverture("N", 14, 2, jour.nom, "veillee", "jour")
for k in (14, 15):
    y = 0
    while veillee[k, y] == "~": veillee[k, y] = "="; y += 1
jour.ouverture("S", 11, 2, veillee.nom, "jour", "veillee")
for k in (11, 12):
    y = jour.h - 1
    while jour[k, y] == "~": jour[k, y] = "="; y -= 1
une_fois(jour, "jour"); jour[12, 5] = "Y"; jour.voir(12, 6, "porte de lumière"); jour.l("examiner 12 5 mi_porte_suivante_ev")

# --- les leviers des gares ---
g1.installer([g1.depart, (8, 9), (20, 9)], {g1.depart: [(16, 16)], (8, 9): [(5, 8)], (20, 9): [(23, 8)]}, 2, False, 1)
g2.installer([g2.depart, (5, 7), (5, 14), (24, 14)], {g2.depart: [(12, 18), (17, 18)], (5, 7): [(3, 5)], (5, 14): [(3, 16)], (24, 14): [(26, 16)]}, 4, True, 2)
g3.installer([g3.depart, (5, 9), (5, 16), (27, 16), (27, 8)], {g3.depart: [(13, 20), (18, 20)], (5, 9): [(3, 7)], (5, 16): [(3, 18)], (27, 16): [(28, 18)], (27, 8): [(28, 6)]}, 5, True, 3)
triage.l("wagon 24 14")
for q in (gv.depart, gv.sortie): viaduc.l("wagon %d %d" % q)
for c, cases in ((gare1, ((4, 10, "W"), (24, 10, "a"), (21, 2, "l"))), (triage, ((6, 4, "l"), (6, 17, "Z"), (23, 17, "W"), (24, 2, "l"), (12, 17, "l"))),
                 (gare3, ((6, 6, "a"), (6, 19, "W"), (25, 19, "l"), (26, 5, "A"), (14, 2, "l"), (13, 19, "l"))), (viaduc, ((3, 6, "l"), (3, 11, "r"), (26, 6, "l")))):
    for (x, y, t) in cases:
        assert c[x, y] == "m", (c.nom, x, y, c[x, y]); c[x, y] = t
panneau(triage, 16, 18, "<", "mi_triage_regle") if triage[16, 18] == "m" else None
coffre(gare3, "gare3", 4, 17); coffre(triage, "triage", 4, 17)

# =============================================================================
# Événements
# =============================================================================
ev("== mi_arrivee_ev\nsi_pas mi_arrivee_vue\nattendre 20\ncinematique mine_vue\ndialogue mi_arrivee\nfin_cinematique\ndialogue mi_arrivee_2\ndrapeau mi_arrivee_vue\nsauvegarder")
ev("== mi_tobin_ev\ndialogue_selon mi_jeton mi_tobin_rappel mi_tobin")
ev("""== mi_bureau_ev
si_pas mi_jeton
attendre 10
dialogue mi_hourque
drapeau mi_jeton
objet Jeton de mineur
dialogue mi_hourque_2
sauvegarder""")
ev("== mi_hourque_ev\ndialogue mi_hourque_rappel")
ev("""== mi_apres_loco
drapeau mi_wagon_vaincu
dialogue mi_loco_vaincue
sauvegarder""")
ev("""== mi_cage_ev
arreter_si choix_micage
dialogue mi_cage_question
choix micage 3 Le jaune|Le vert|Le gris|Le blanc
dialogue_selon choix_micage mi_cage_ok mi_cage_non
arreter_si_pas choix_micage
@@CAGE@@flash
sauvegarder""")
ev("""== mi_grande_porte_ev
arreter_si mi_porte_ouverte
dialogue mi_porte_lire
arreter_si_pas mi_lampe_1
arreter_si_pas mi_lampe_2
arreter_si_pas mi_lampe_3
drapeau mi_porte_ouverte
%ssecousse 14
dialogue mi_porte_ok
sauvegarder""" % "".join("tuile %d %d m\n" % q for q in GRANDE))
ev("""== mi_apres_foreuse
drapeau mi_foreuse_vaincue
dialogue mi_foreuse_vaincue
objet Éclat du Cœur d'Aube
drapeau eclat_aube_4
flash
dialogue mi_eclat
sauvegarder
aller mine_galerie_longue coeur""")
ev("== mi_longue_ev\nsi_pas vu_mi_longue\nattendre 20\ndialogue mi_longue\ndrapeau vu_mi_longue")
# La mort de Xavier (DidiKaria : le pacte désactivé par Nox, le groupe sauvé d'un éboulement)
ev("""== mi_nox_ev
si_pas xavier_mort
musique rien
secousse 20
dialogue mi_nox_0
cinematique nox_menace
dialogue mi_nox_1
cinematique mine_nox
dialogue mi_nox_2
fin_cinematique
secousse 50
dialogue mi_chute_1
cinematique mine_ailes
dialogue mi_appel
musique rien
secousse 60
cinematique mine_silence
attendre 90
dialogue mi_silence
drapeau xavier_mort
chef P_KAEL
fin_cinematique
sauvegarder
aller mine_eboulis galerie""")
ev("== mi_eboulis_ev\nsi_pas vu_mi_eboulis\nattendre 70\ndialogue mi_eboulis\ndrapeau vu_mi_eboulis\nsauvegarder")
ev("== mi_rochers_ev\ndialogue mi_rochers")
ev("""== mi_grimoire_ev
arreter_si mi_grimoire
dialogue mi_grimoire
drapeau mi_grimoire
objet Grimoire de Xavier
tuile 7 7 m
%sdialogue mi_grimoire_2
sauvegarder""" % "".join("tuile %d %d m\n" % q for q in SORTIE_E))
ev("""== mi_veillee_ev
si_pas mi_fini
attendre 30
dialogue mi_veillee
cinematique mine_veillee
dialogue mi_veillee_2
fin_cinematique
drapeau mi_fini
sauvegarder""")
ev("== mi_borne_ev\ndialogue mi_borne")
ev("== mi_porte_suivante_ev\ndialogue mi_porte_suivante\nchoix misu 1 Passer la porte|Pas encore\narreter_si_pas choix_misu\nflash\naller bambou_porte porte")


if __name__ == "__main__":
    for (ev_id, drapeau, c, sc) in PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, sc))
    rep = lambda a, b: [e.replace(a, b) for e in monde.EVENEMENTS]                                                              # noqa: E731
    monde.EVENEMENTS[:] = rep("@@CAGE@@", "".join("tuile %d %d %s\n" % q for q in canaris.ponts_resolus["choix_micage"]))
    for c in CARTES:
        if c in FIGEES: c._accessible = lambda: True; c.verifier = lambda: None; c.tailler()
        else: orner(c)
    n = tout_ecrire(M["prefixe"])
    for g in (g1, g2, g3, gv):                               # chaque passage donne sur le bon îlot
        A, B = g.ilot(g.depart), g.ilot(g.sortie)
        E = [tuple(map(int, l.split()[2:4])) for l in g.c.L if l.startswith("entree ")]
        tous = set().union(*(g.ilot(q) for q in {v[-1] for v in g.voies} | {g.depart})) | (set(VIA) if g is g2 else set())
        assert all(e in tous for e in E) and any(e in A for e in E) and any(e in B for e in E), (g.c.nom, E)
        assert all(any((x + a, y + b) in g.ilot(q) for a, b in NOMS_D for q in {v[-1] for v in g.voies} | {g.depart}) for (x, y) in g.leviers), g.c.nom
    ecrire_evenements(43, "Chapitre 4, Profonde-Veine", M["outil"])
    for nom, g in (("La Gare basse", g1), ("La Gare de triage", g2), ("La Gare profonde", g3)):
        lieux = {"levier %d" % (k + 1): "levier (%d, %d)" % q for k, q in enumerate(g.leviers)}
        print("  %s (%d gestes) : %s" % (nom, g.nb, ", ".join(lieux.get(s, "wagonnet") for s in g.solution)))
    print("mine :", n, "cartes")
