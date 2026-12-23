#!/usr/bin/env python3
"""Chapitre 4 — LA FORGE DES ÉTOILES, deuxième moitié (cartes/forge_*.txt), 35 cartes, et la fin du chapitre.

De DidiKaria : Seth meurt à la fin (proposition A : la foudre de la forge), le mot de son sceau, ses derniers mots,
et l'arrivée de Karia dans la maison d'Angel (proposition validée). PROPOSITION : le reste.

Nouveau : frapper le métal au bon moment (source/forger.c) ; des vannes et des jets de vapeur (mêmes règles que les colonnes du monde 6).
"""
import collections
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monde  # noqa: E402
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from dimension_commun import terrain, orner  # noqa: E402

M = {"prefixe": "forge_", "titre": "Chapitre 4 — La Forge", "lieu": "Forge des Étoiles",
     "outil": "construire_forge.py", "ambiance": "poussiere"}
CARTES, PORTES, VANNES = [], [], {}


def C(court, num, titre, w=26, h=18, iles=None, theme="forge", decor="AAa.", genre="foret"):
    """genre : « vallee » (le métal en fusion autour), « foret » (murs et métal), « maison » (les salles)."""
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
    c.l("%s %s %d %d fg_%s_ev fg_%s_fini" % (genre, ident, x, y, ident, ident))
    if enleve:
        c.l("si %s tuile %d %d ," % (d, x, y)); c.ouvrir.append((x, y, ","))
    c.voir(devant[0], devant[1], ident)
    PORTES.append(("fg_%s_ev" % ident, d, c, "fg_%s_ok" % ident))


seuil = C("seuil", 1, "Le Seuil de la Forge", 26, 18, genre="vallee", decor="l.a")
halle = C("grande_halle", 2, "La Grande Halle", 32, 24, decor="AGl{")
chambre = C("chambre_forgeronne", 3, "La Chambre de la Forgeronne", 24, 16, genre="maison", decor="{lG")
braises = C("table_braises", 4, "La Table des braises", 26, 16, genre="maison", decor="}}l")
moules = C("salle_moules", 5, "La Salle des moules", 30, 20, decor="Aaal")
essais = C("galerie_essais", 6, "La Galerie des essais", 26, 18, genre="maison", decor="{aGl")
reserve = C("reserve_nuit", 7, "La Réserve de charbon de nuit", 26, 18, decor="rrr{")
vents = C("couloir_vents", 8, "Le Couloir des vents", 30, 18, genre="vallee", decor="al.")
conduits = C("conduits", 9, "Les Conduits", 28, 20, genre="maison")
orgue = C("orgue_air", 10, "Les Grandes Soupapes", 28, 20, decor="lGA")
voliere = C("nid_braises", 11, "Le Nid des étincelles", 24, 16, genre="vallee", decor="..l")
soufflet = C("grand_soufflet", 12, "Le Grand Soufflet", 28, 20, decor="lA")
trempe = C("escalier_trempe", 13, "L'Escalier de la Trempe", 28, 18, genre="vallee", decor="l.r")
bassins = C("bassins", 14, "Les Bassins", 30, 20, genre="maison", decor="Anl")
siphon = C("siphon", 15, "Le Siphon", 28, 20, genre="maison")
rosee = C("grotte_rosee", 16, "La Grotte de la rosée", 28, 18, genre="vallee", decor="rrl")
source = C("source_aube", 17, "La Source de l'aube", 24, 16, genre="vallee", decor="..")
monte = C("monte_charge", 18, "Le Monte-charge", 26, 18, decor="{{a")
enclumes = C("salle_enclumes", 19, "La Salle des enclumes", 30, 20, genre="maison", decor="nnG")
engrenages = C("engrenages", 20, "La Chambre des pistons", 28, 20, genre="maison")
magasin = C("magasin_marteaux", 21, "Le Magasin de marteaux", 24, 16, genre="maison", decor="GG{")
poing = C("atelier_poing", 22, "L'Atelier du poing", 28, 20, decor="nlG")
passerelle = C("passerelle_haute", 23, "La Passerelle haute", 30, 18, genre="vallee", decor="l.")
balcon = C("balcon_etincelles", 24, "Le Balcon des étincelles", 24, 16, genre="vallee", decor="..l")
couronne = C("couronne_feu", 25, "La Couronne de feu", 30, 20, genre="vallee", decor="Al")
vestibule = C("vestibule_feu", 26, "Devant le premier feu", 26, 18, genre="maison", decor="lA")
coeur = C("coeur_forge", 27, "Le Cœur de la Forge", 30, 22, decor="Al")
froide = C("forge_froide", 28, "La Forge, sans marteau", 26, 18, decor="nG")
etabli = C("etabli", 29, "L'Établi", 24, 16, genre="maison", decor="}{G")
galerie = C("galerie_silence", 30, "La Galerie", 30, 18, genre="maison", decor="aG")
terrasse = C("terrasse_orage", 31, "La Terrasse de l'orage", 28, 18, genre="vallee", decor="r", theme="ciel")
ciel = C("ciel_fourchette", 32, "Le Dernier Crochet du ciel", 24, 16, genre="vallee", decor=".", theme="ciel")
matin = C("escalier_matin", 33, "L'Escalier du matin", 28, 20, genre="vallee", decor=".", theme="ciel")
palier = C("dernier_palier", 34, "Le Dernier Palier", 24, 16, genre="vallee", decor=".l", theme="ciel")
bois = C("porte_bois", 35, "Une porte en bois", 24, 16, genre="vallee", decor=".l", theme="ciel")
LES_VANNES = (conduits, siphon, engrenages)

relier(seuil, "N", 12, halle, "S", 15)
relier(halle, "O", 11, chambre, "E", 7)
relier(chambre, "N", 11, essais, "S", 12)
relier(halle, "E", 11, braises, "O", 7)
relier(braises, "N", 12, reserve, "S", 12)
relier(halle, "N", 15, moules, "S", 14)
relier(moules, "O", 9, vents, "E", 8)
relier(vents, "N", 14, conduits, "S", 13)
relier(conduits, "N", 13, orgue, "S", 13)
relier(orgue, "O", 9, voliere, "E", 7)
relier(orgue, "N", 13, soufflet, "S", 13)
relier(moules, "E", 9, trempe, "O", 8)
relier(trempe, "N", 13, bassins, "S", 14)
relier(bassins, "N", 14, siphon, "S", 13)
relier(siphon, "N", 13, rosee, "S", 13)
relier(rosee, "N", 13, source, "S", 11)
relier(moules, "N", 14, monte, "S", 12)
relier(monte, "N", 12, enclumes, "S", 14)
relier(enclumes, "O", 9, magasin, "E", 7)
relier(enclumes, "N", 14, engrenages, "S", 13)
relier(engrenages, "N", 13, poing, "S", 13)
relier(poing, "N", 13, passerelle, "S", 14)
relier(passerelle, "E", 8, balcon, "O", 7)
relier(passerelle, "N", 14, couronne, "S", 14)
relier(couronne, "N", 14, vestibule, "S", 12)
relier(froide, "N", 12, etabli, "S", 11)
relier(etabli, "O", 7, galerie, "E", 8)
relier(galerie, "N", 14, terrasse, "S", 13)
relier(terrasse, "N", 13, ciel, "S", 11)
relier(ciel, "N", 11, matin, "S", 13)
relier(matin, "N", 13, palier, "S", 11)
relier(palier, "N", 11, bois, "S", 11)

gate(halle, "N", 15, "forge_clou")
gate(moules, "N", 14, "fg_deux")
gate(conduits, "N", 13, "fg_vanne_1")
gate(orgue, "N", 13, "brasero_fgfeu")
gate(bassins, "N", 14, "ombre_fgom")
gate(siphon, "N", 13, "fg_vanne_2")
gate(rosee, "N", 13, "source_fgsrc")
gate(enclumes, "N", 14, "roc_fgroc")
gate(engrenages, "N", 13, "fg_vanne_3")
gate(poing, "N", 13, "forge_marteau")
gate(passerelle, "N", 14, "provoc_fgpv")
gate(couronne, "N", 14, "egide_fgeg")
gate(froide, "N", 12, "fg_epee")
gate(etabli, "O", 7, "fg_fourreau")
gate(ciel, "N", 11, "fg_fourchette")

for c in CARTES:
    c.exterieur = False
    if c in LES_VANNES: c.taillages = [t[:5] + ("m",) if t[0] == "passage" else t for t in c.taillages]; continue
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
    c.debut.append("au_chargement fg_%s_ev" % nom)
    ev("== fg_%s_ev\nsi_pas vu_fg_%s\nattendre 10\n%sdialogue fg_%s\n%sdrapeau vu_fg_%s" % (nom, nom, avant, nom, apres, nom))


def coffre(c, ident, x, y):
    c[x, y] = "c"; c.l("coffre fg_c_%s %d %d fg_coffre Braise sucrée" % (ident, x, y)); c.voir(x, y, "coffre")


def panneau(c, x, y, tuile, sc):
    c[x, y] = tuile; c.l("panneau %d %d %s" % (x, y, sc)); c.voir(x, y, sc)


def examiner(c, x, y, tuile, e):
    if tuile: c[x, y] = tuile
    c.l("examiner %d %d %s" % (x, y, e)); c.voir(x, y, e)


def pnj(c, ident, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s P_HABITANT %d %d %s %s %s" % (cond, ident, x, y, d, genre, sc))


# ---------------------------------------------------------------------------
# Les salles à vannes : des pièces, des jets de vapeur de trois couleurs, des vannes à tourner
# ---------------------------------------------------------------------------
NC, NL = 4, 3
NOMS_G = ("rouge", "jaune", "bleue")


def vannes(c, n, nb_g, nb_p, graine):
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
            E[a, b] = None if r.random() < .24 else (r.randrange(nb_g), r.random() < .62)      # (couleur, levée au départ)
        P = {}
        for p in r.sample([p for p in pieces if p != but], nb_p): P[p] = r.randrange(nb_g)
        if len(set(P.values())) < nb_g: continue
        V = collections.defaultdict(list)
        for (a, b), k in E.items(): V[a].append((b, k)); V[b].append((a, k))
        deb = (depart, 0); vu = {deb: None}; f = collections.deque([deb]); arr = collections.defaultdict(list); fin = None
        while f:
            e = f.popleft(); p, et = e
            if p == but and fin is None: fin = e
            S = [((p, et ^ 1 << P[p]), "sonner")] if p in P else []
            S += [((b, et), "marcher") for b, k in V[p] if k is None or (et >> k[0] & 1) == k[1]]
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
        if mieux is None or note > mieux[0]: mieux = (note, but, E, P, sol)
    _, but, E, P, sol = mieux
    r = random.Random(graine)
    c.rect(0, 0, W - 1, H - 1, "#")
    for p in pieces:
        x, y = centre(p); c.rect(x - 2, y - 2, x + 2, y + 2, "m")
    for (a, b), k in E.items():
        (x, y), t = centre(a), "m" if k is None else ("();" if k[1] else "+CP")[k[0]]
        cases = [(x + 3, y + d) for d in (-1, 0, 1)] if b[0] > a[0] else [(x + d, y + 3) for d in (-1, 0, 1)]
        for q in cases: c[q] = t
    for p, g in P.items():
        x, y = centre(p); c[x, y] = "_$*"[g]; c.voir(x, y, "vanne")
    for cote, l in passages.items():                                             # le passage rejoint sa pièce
        X, Y = centre(piece(cote))
        for (x, y) in l:
            dx, dy = {"N": (0, 1), "S": (0, -1), "O": (1, 0), "E": (-1, 0)}[cote]
            while c[x, y] == "#": c[x, y] = "m"; x += dx; y += dy
    x, y = centre(but); examiner(c, x, y, "Z", "fg_vanne_%d_ev" % n)
    for p in pieces:                                                             # un peu de décor, dans les coins
        X, Y = centre(p)
        for (a, b) in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
            libre = all(c[X + a + dx, Y + b + dy] in "m#" for dx in (-1, 0, 1) for dy in (-1, 0, 1)) and not any(abs(X + a - x) + abs(Y + b - y) < 4 for l in passages.values() for x, y in l)
            if libre and r.random() < .55: c[X + a, Y + b] = r.choice("GlanAr")
    c.ponts_resolus = {}
    for (cases, d, ch, _) in c.ponts_cond:
        for (x, y) in cases: c[x, y] = "#"; c.ouvrir.append((x, y, ch)); c.l("si %s tuile %d %d %s" % (d, x, y, ch))
        c.ponts_resolus.setdefault(d, []).extend((x, y, ch) for (x, y) in cases)
    for y in range(H):
        for x in range(W):
            if c[x, y] in "();": c.ouvrir.append((x, y, "m"))
    c.l("colonnes fg%d" % n)
    VANNES[c.nom] = (c, [(centre(p), P[p]) for p in sol])
    ev("== fg_vanne_%d_ev\narreter_si fg_vanne_%d\ndialogue fg_vanne_%d\ncolonnes_baisser fg%d\ndrapeau fg_vanne_%d\nsecousse 14\n%sflash\ndialogue fg_vanne_%d_fin\nsauvegarder" % (n, n, n, n, n, "".join("tuile %d %d %s\n" % q for q in c.ponts_resolus.get("fg_vanne_%d" % n, [])), n))


vannes(conduits, 1, 2, 3, 11)
vannes(siphon, 2, 3, 4, 12)
vannes(engrenages, 3, 3, 5, 13)
for c, nom in ((conduits, "conduits"), (siphon, "siphon"), (engrenages, "pistons")): une_fois(c, nom)


def seul(c, nom, apres=""):
    """Après Seth : une scène à l'arrivée, sans que rien d'autre ne bouge."""
    c.debut.append("au_chargement fg_%s_ev" % nom)
    ev("== fg_%s_ev\nsi_pas vu_fg_%s\nattendre 40\ndialogue fg_%s\n%sdrapeau vu_fg_%s\nsauvegarder" % (nom, nom, nom, apres, nom))


# =============================================================================
# Placements
# =============================================================================
seuil.entree("porte", 13, 11, "haut"); seuil.depart = (13, 11); seuil.debut.append("au_chargement fg_arrivee_ev")
panneau(seuil, 17, 8, "<", "fg_ecriteau"); panneau(seuil, 9, 9, "a", "fg_lingots")
une_fois(halle, "halle"); pnj(halle, "forgeronne", 16, 8, "bas", "fg_forgeronne_ev", genre="evenement"); examiner(halle, 14, 8, "n", "fg_enclume_ev"); pnj(halle, "escarbille", 10, 14, "droite", "fg_escarbille"); pnj(halle, "tison", 22, 13, "gauche", "fg_tison"); halle[20, 9] = "S"; halle.voir(20, 10, "cristal")
une_fois(chambre, "chambre"); panneau(chambre, 9, 6, "W", "fg_lit"); panneau(chambre, 15, 6, "}", "fg_tablier")
une_fois(braises, "braises"); pnj(braises, "cendrine", 13, 6, "bas", "fg_cendrine"); panneau(braises, 18, 7, "}", "fg_menu"); coffre(braises, "braises", 7, 10)
une_fois(moules, "moules"); moules.entree("retour", 15, 12, "bas"); panneau(moules, 18, 9, "<", "fg_poteau"); panneau(moules, 10, 7, "A", "fg_moule"); moules[20, 12] = "S"; moules.voir(20, 13, "cristal")
une_fois(essais, "essais"); panneau(essais, 9, 7, "a", "fg_rate_1"); panneau(essais, 17, 7, "a", "fg_rate_2"); examiner(essais, 13, 8, "n", "fg_petite_ev")
une_fois(reserve, "reserve"); panneau(reserve, 13, 7, "r", "fg_charbon"); coffre(reserve, "reserve", 18, 11); reserve.l("rencontre 8 12 fg_scories")
une_fois(vents, "vents"); vents.l("rencontre 8 11 fg_eteignoirs"); panneau(vents, 20, 7, "l", "fg_courant")
une_fois(orgue, "orgue"); epreuve(orgue, "brasero", "fgfeu", 14, 7, "v", (14, 8)); orgue.l("rencontre 20 13 fg_tenailles"); panneau(orgue, 8, 8, "G", "fg_soupapes")
une_fois(voliere, "voliere"); pnj(voliere, "flammeche", 12, 7, "bas", "fg_flammeche"); coffre(voliere, "voliere", 7, 9)
une_fois(soufflet, "soufflet"); soufflet.l("si_pas fg_soufflet_vaincu rencontre 14 9 fg_soufflet fg_apres_soufflet"); examiner(soufflet, 14, 5, "A", "fg_tuyere_ev")
une_fois(trempe, "trempe"); trempe.l("rencontre 19 11 fg_scories"); panneau(trempe, 9, 8, "<", "fg_marches")
une_fois(bassins, "bassins"); epreuve(bassins, "ombre", "fgom", 15, 7, "v", (15, 8)); bassins.l("rencontre 21 13 fg_eteignoirs"); panneau(bassins, 9, 8, "A", "fg_bassin")
une_fois(rosee, "rosee"); epreuve(rosee, "source", "fgsrc", 14, 7, "v", (14, 8)); rosee.l("rencontre 8 11 fg_mix"); coffre(rosee, "rosee", 21, 8)
une_fois(source, "source"); examiner(source, 12, 6, "A", "fg_puiser_ev")
une_fois(monte, "monte"); pnj(monte, "laiton", 13, 7, "bas", "fg_laiton"); panneau(monte, 18, 8, "{", "fg_charge")
une_fois(enclumes, "enclumes"); epreuve(enclumes, "roc", "fgroc", 15, 7, "v", (15, 8)); enclumes.l("rencontre 21 13 fg_tenailles", "rencontre 9 13 fg_scories"); enclumes[11, 9] = "S"; enclumes.voir(11, 10, "cristal")
une_fois(magasin, "magasin"); panneau(magasin, 9, 6, "G", "fg_marteaux"); panneau(magasin, 14, 6, "G", "fg_marteau_mou"); coffre(magasin, "magasin", 7, 10)
une_fois(poing, "poing"); poing.l("si_pas fg_enclume_vaincue rencontre 14 10 fg_enclume fg_apres_enclume"); examiner(poing, 14, 6, "n", "fg_marteau_ev")
une_fois(passerelle, "passerelle"); epreuve(passerelle, "provoc", "fgpv", 15, 7, "v", (15, 8)); passerelle.l("rencontre 21 11 fg_mix"); panneau(passerelle, 9, 7, "<", "fg_vertige")
une_fois(balcon, "balcon"); panneau(balcon, 12, 6, "l", "fg_etincelles"); coffre(balcon, "balcon", 17, 9)
une_fois(couronne, "couronne"); epreuve(couronne, "egide", "fgeg", 15, 8, "v", (15, 9)); couronne.l("rencontre 8 12 fg_eteignoirs", "rencontre 22 12 fg_mix")
une_fois(vestibule, "vestibule"); examiner(vestibule, 13, 6, "Z", "fg_premier_feu_ev"); vestibule[18, 10] = "S"; vestibule.voir(18, 11, "cristal")
# --- le Cœur de la Forge : on forge, Nox arrive, la Nuit vivante ; puis la scène ---
coeur.entree("vestibule", 15, 15, "haut"); coeur.depart = (15, 15)
for y in range(8, 16):
    for x in (13, 14, 15, 16): coeur[x, y] = "m"
coeur.debut.append("si_pas forge_epee au_chargement fg_coeur_ev"); coeur.debut.append("si forge_epee si_pas fg_nuit_la au_chargement fg_nox_ev"); coeur.l("si fg_nuit_la si_pas fg_nuit_vaincue rencontre 15 10 fg_nuit fg_apres_nuit"); coeur.voir(15, 11, "boss")
examiner(coeur, 14, 6, "Z", "fg_foyer_ev"); examiner(coeur, 16, 6, "n", "fg_ouvrage_ev")
# --- après ---
froide.entree("coeur", 13, 14, "haut"); froide.depart = (13, 14); froide.debut.append("au_chargement fg_froide_ev"); examiner(froide, 13, 7, "n", "fg_epee_ev"); pnj(froide, "forgeronne", 16, 8, "gauche", "fg_f_forgeronne"); panneau(froide, 9, 8, "Z", "fg_cendres")
seul(etabli, "etabli"); examiner(etabli, 12, 6, "}", "fg_fourreau_ev")
seul(galerie, "galerie"); panneau(galerie, 9, 6, "a", "fg_fenetre")
seul(terrasse, "terrasse"); panneau(terrasse, 14, 7, "r", "fg_loin")
seul(ciel, "ciel"); pnj(ciel, "forgeronne", 14, 7, "gauche", "fg_c_forgeronne"); examiner(ciel, 12, 6, "Z", "fg_crochet_ev")
seul(matin, "matin"); seul(palier, "palier"); panneau(palier, 8, 7, "<", "fg_flechage"); seul(bois, "bois"); bois[12, 6] = "Y"; bois.voir(12, 7, "la porte en bois"); bois.l("examiner 12 6 fg_porte_bois_ev")
for c in (froide, etabli, galerie, terrasse, ciel, matin, palier, bois): c.ambiance = "poussiere"

# =============================================================================
# Événements
# =============================================================================
ev("== fg_arrivee_ev\nsi_pas fg_arrivee_vue\nattendre 20\ncinematique forge_vue\ndialogue fg_arrivee\nfin_cinematique\ndialogue fg_arrivee_2\ndrapeau fg_arrivee_vue\nsauvegarder")
ev("== fg_forgeronne_ev\ndialogue_selon forge_clou fg_forgeronne_rappel fg_forgeronne\ndrapeau fg_accueil")
ev("== fg_enclume_ev\ndialogue_selon forge_clou fg_clou_encore fg_clou_avant\narreter_si forge_clou\narreter_si_pas fg_accueil\nforger clou\narreter_si_pas forge_clou\n@@HALLE@@flash\ndialogue fg_clou\nsauvegarder")
ev("== fg_petite_ev\ndialogue_selon forge_etoile fg_petite_encore fg_petite\narreter_si forge_etoile\nforger etoile\narreter_si_pas forge_etoile\nflash\ndialogue fg_petite_fin\nsauvegarder")
ev("== fg_apres_soufflet\ndrapeau fg_soufflet_vaincu\ndialogue fg_soufflet_vaincu\nsauvegarder")
ev("== fg_tuyere_ev\ndialogue_selon fg_soufflet_vaincu fg_tuyere fg_tuyere_avant\narreter_si_pas fg_soufflet_vaincu\narreter_si fg_air\ndrapeau fg_air\nflash\ndialogue fg_air\naller forge_salle_moules retour")
ev("== fg_puiser_ev\ndialogue_selon fg_eau fg_source_encore fg_eau_1\narreter_si fg_eau\ndrapeau fg_eau\nflash\ndialogue fg_eau_2\naller forge_salle_moules retour")
moules.debut.append("si fg_air si fg_eau si_pas fg_deux au_chargement fg_deux_ev")
ev("== fg_deux_ev\nsi fg_air\nsi fg_eau\nsi_pas fg_deux\nattendre 20\ndrapeau fg_deux\n@@MOULES@@flash\ndialogue fg_deux\nsauvegarder")
ev("== fg_apres_enclume\ndrapeau fg_enclume_vaincue\ndialogue fg_enclume_vaincue\nsauvegarder")
ev("== fg_marteau_ev\ndialogue_selon fg_enclume_vaincue fg_marteau_1 fg_marteau_0\narreter_si_pas fg_enclume_vaincue\narreter_si forge_marteau\nforger marteau\narreter_si_pas forge_marteau\n@@POING@@flash\ndialogue fg_marteau_fin\nsauvegarder")
ev("== fg_premier_feu_ev\ndialogue fg_premier_feu\nchoix fgpf 1 Entrer|Pas encore\narreter_si_pas choix_fgpf\nsauvegarder\naller forge_coeur_forge vestibule")
# Le cœur de la Forge
ev("""== fg_coeur_ev
attendre 20
dialogue_selon vu_fg_coeur fg_coeur_encore fg_coeur
drapeau vu_fg_coeur
forger epee
arreter_si_pas forge_epee
aller forge_coeur_forge vestibule""")
ev("""== fg_nox_ev
si forge_epee
si_pas fg_nuit_la
attendre 10
flash
dialogue fg_epee_presque
musique rien
secousse 20
dialogue fg_nox_1
cinematique nox_menace
dialogue fg_nox_2
fin_cinematique
drapeau fg_nuit_la
dialogue fg_nox_3
sauvegarder
aller forge_coeur_forge vestibule""")
ev("== fg_ouvrage_ev\narreter_si fg_nuit_la\narreter_si forge_epee\nforger epee\narreter_si_pas forge_epee\naller forge_coeur_forge vestibule")
ev("== fg_foyer_ev\ndialogue fg_foyer")
# La mort de Seth (DidiKaria : la foudre de la forge ; le mot ; les derniers mots)
ev("""== fg_apres_nuit
drapeau fg_nuit_vaincue
dialogue fg_nuit_vaincue
musique rien
cinematique forge_main
dialogue fg_main
fin_cinematique
dialogue fg_demande
attendre 40
dialogue fg_mot
flash
cinematique forge_mot
dialogue fg_mot_2
fin_cinematique
secousse 20
dialogue fg_seconde
cinematique forge_foudre
dialogue fg_foudre
fin_cinematique
@@FOUDRE@@flash
secousse 40
musique rien
dialogue fg_forgee
cinematique forge_adieu
dialogue fg_adieu
attendre 90
dialogue fg_silence
groupe_retirer P_SETH
drapeau seth_mort
fin_cinematique
sauvegarder
aller forge_forge_froide coeur""".replace("@@FOUDRE@@", "forger foudre\n"))
ev("== fg_froide_ev\nsi_pas vu_fg_froide\nattendre 80\ndialogue fg_froide\ndrapeau vu_fg_froide\nsauvegarder")
ev("== fg_epee_ev\ndialogue_selon fg_epee fg_epee_encore fg_epee\narreter_si fg_epee\ndrapeau fg_epee\nobjet Épée de l'Aube\n@@FROIDE@@dialogue fg_epee_2\nsauvegarder")
ev("== fg_fourreau_ev\ndialogue_selon fg_fourreau fg_fourreau_encore fg_fourreau\narreter_si fg_fourreau\ndrapeau fg_fourreau\n@@ETABLI@@dialogue fg_fourreau_2\nsauvegarder")
ev("== fg_crochet_ev\ndialogue_selon fg_fourchette fg_crochet_encore fg_crochet\narreter_si fg_fourchette\ncinematique forge_fourchette\ndialogue fg_fourchette\nfin_cinematique\ndrapeau fg_fourchette\n@@CIEL@@dialogue fg_fourchette_2\nsauvegarder")
ev("== fg_porte_bois_ev\ndialogue fg_porte_bois\ndrapeau fg_retour\nsauvegarder\nflash\naller manoir_hall forge")
# La maison d'Angel : Nox, puis Karia (arrivée validée par DidiKaria)
ev("""== fg_maison_ev
si fg_retour
si_pas c4_fini
attendre 30
dialogue fg_maison
musique rien
attendre 40
secousse 16
dialogue fg_maison_nuit
cinematique maison_nox
dialogue fg_maison_nox
flash
cinematique karia_objection
dialogue fg_objection
fin_cinematique
apparaitre karia
dialogue fg_karia
dialogue fg_karia_2
drapeau c4_fini
cinematique fin_chapitre_4
dialogue fg_fin_chapitre
fin_cinematique
sauvegarder
aller manoir_hall forge""")


def preparer_maison():
    """Le grand hall de la maison d'Angel : le retour, et ce qu'on y trouve après (lignes « # c4fin »)."""
    p = os.path.join(monde.CARTES, "manoir_hall.txt")
    s = "\n".join(l for l in open(p, encoding="utf-8").read().split("\n") if not l.endswith("# c4fin"))
    ajout = ["entree forge 15 17 haut # c4fin", "si fg_retour si_pas c4_fini au_chargement fg_maison_ev # c4fin", "si fg_retour pnj karia P_KARIA 15 14 bas parler fg_apres_karia # c4fin",
             "si fg_retour si_pas c4_fini cacher karia # c4fin", "si fg_retour pnj leofrere P_LEO_FRERE 12 15 droite parler fg_apres_leo # c4fin"]
    i = s.index("\n\n== grille")
    open(p, "w", encoding="utf-8").write(s[:i] + "\n" + "\n".join(ajout) + s[i:])


if __name__ == "__main__":
    for (ev_id, drapeau, c, sc) in PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, sc))
    ouvre = lambda c, d: "".join("tuile %d %d %s\n" % q for q in c.ponts_resolus.get(d, []))                                    # noqa: E731
    S = {"@@HALLE@@": ouvre(halle, "forge_clou"), "@@MOULES@@": ouvre(moules, "fg_deux"), "@@POING@@": ouvre(poing, "forge_marteau"), "@@FROIDE@@": ouvre(froide, "fg_epee"), "@@ETABLI@@": ouvre(etabli, "fg_fourreau"), "@@CIEL@@": ouvre(ciel, "fg_fourchette")}
    for a, b in S.items(): monde.EVENEMENTS[:] = [e.replace(a, b) for e in monde.EVENEMENTS]
    for c in CARTES:
        if c in LES_VANNES: c.tailler()
        else: orner(c)
    n = tout_ecrire(M["prefixe"])
    preparer_maison()
    ecrire_evenements(49, "Chapitre 4, la Forge des Étoiles et la fin du chapitre", M["outil"])
    for c, sol in VANNES.values(): print("  %s : vannes %s" % (c.lieu, ", ".join("%s (%d, %d)" % (NOMS_G[g], *q) for q, g in sol)))
    print("forge :", n, "cartes")
