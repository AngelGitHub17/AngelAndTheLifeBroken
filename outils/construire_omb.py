#!/usr/bin/env python3
"""Chapitre 5 — MONDE 3 : le Quartier des Ombres volées (cartes/omb_*.txt), 30 cartes.

De DidiKaria : Élina est blessée dans ce chapitre ; en protégeant quelqu'un, et elle ne combat plus pendant un moment (validé).
PROPOSITION (le reste) : le quartier, ses habitants, les ombres, les témoignages, les combats et toutes les paroles.

Nouveau : l'ombre jumelle (ligne « jumelle », source/exploration.c) : elle fait les mêmes pas que nous, en miroir.
"""
import array
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monde  # noqa: E402
from monde import Carte, relier, ev, ecrire_evenements, tout_ecrire  # noqa: E402
from dimension_commun import terrain, orner  # noqa: E402

M = {"prefixe": "omb_", "titre": "Chapitre 5 — Monde 3", "lieu": "Quartier des Ombres volées",
     "outil": "construire_omb.py", "ambiance": "poussiere"}
CARTES, PORTES = [], []


def C(court, num, titre, w=26, h=18, iles=None, theme="midi", decor="AAa.", genre="foret"):
    """genre : « vallee » (la mer autour), « foret » (murs et jardins), « maison » (les salles)."""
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
    c.l("%s %s %d %d qo_%s_ev qo_%s_fini" % (genre, ident, x, y, ident, ident))
    if enleve:
        c.l("si %s tuile %d %d ," % (d, x, y)); c.ouvrir.append((x, y, ","))
    c.voir(devant[0], devant[1], ident)
    PORTES.append(("qo_%s_ev" % ident, d, c, "qo_%s_ok" % ident))


quai = C("quai_blanc", 1, "Le Quai blanc", 26, 18, genre="vallee", decor="r{.")
place = C("place_midi", 2, "La Place de Midi", 32, 22, genre="vallee", decor="AaGl")
cafe = C("cafe", 3, "Le Café sans terrasse", 26, 16, genre="maison", decor="}}a")
ruelle = C("ruelle_volets", 4, "La Ruelle des volets", 28, 18, decor="nar.")
atelier = C("atelier_nuitee", 5, "L'Atelier de Nuitée", 24, 16, genre="maison", decor="n{l")
lavoir = C("lavoir", 6, "Le Lavoir", 28, 18, genre="vallee", decor="nnr")
marche = C("marche_parasols", 7, "Le Marché aux parasols", 30, 20, genre="vallee", decor="GG{")
cadran = C("cadran", 8, "La Cour du cadran", 28, 20, genre="vallee", decor="AW.")
lampes = C("rue_lampes", 9, "La Rue des cent lampes", 30, 18, decor="lll")
ecole = C("ecole", 10, "La Petite École", 24, 16, genre="maison", decor="}W")
infirmerie = C("infirmerie", 11, "L'Infirmerie du docteur Vesper", 26, 16, genre="maison", decor="Wal")
puits = C("puits_clair", 12, "Le Puits clair", 26, 18, genre="vallee", decor="r.l")
dessous = C("dessous", 13, "Les Dessous", 30, 20, decor="r{")
jumelle1 = C("jumelle_1", 14, "Les Jumelles, premier palier", 17, 20, genre="maison")
talons = C("talons", 15, "Le Couloir des talons", 28, 18, genre="maison", decor="rG")
garderobe = C("garde_robe", 16, "La Garde-robe oubliée", 24, 16, genre="maison", decor="nn{")
refuge = C("refuge", 17, "Le Refuge des ombres", 32, 22, decor="r.a")
theatre = C("theatre", 18, "Le Théâtre d'ombres", 28, 18, genre="maison", decor="WW")
jumelle2 = C("jumelle_2", 19, "Les Jumelles, deuxième palier", 17, 20, genre="maison")
gouffre = C("gouffre", 20, "Le Gouffre", 30, 20, genre="vallee", decor="vr")
remontee = C("remontee", 21, "La Remontée", 26, 18, decor="r.")
toits = C("toits", 22, "Les Toits de tuiles", 30, 20, genre="vallee", decor="an.")
terrasse = C("terrasse_lazare", 23, "La Terrasse de Lazare", 26, 18, genre="vallee", decor="lAa")
jumelle3 = C("jumelle_3", 24, "La Grande Jumelle", 17, 20, genre="maison")
beffroi = C("beffroi", 25, "Le Beffroi sans heure", 26, 18, genre="maison", decor="rl")
lampe = C("grande_lampe", 26, "La Lampe de midi", 28, 18, genre="vallee", decor="l.")
rue_noyee = C("rue_noyee", 27, "La Rue noyée", 30, 20, genre="vallee", decor="n{v")
fond = C("fond_du_puits", 28, "Le Fond du puits", 30, 22, genre="vallee", decor=".v")
soir = C("place_soir", 29, "La Place au crépuscule", 32, 22, genre="vallee", decor="AaG}")
passerelle = C("passerelle", 30, "La Passerelle du soir", 26, 18, genre="vallee", decor="r.a")

relier(quai, "N", 12, place, "S", 15)
relier(place, "O", 10, cafe, "E", 7)
relier(place, "E", 10, ruelle, "O", 8)
relier(ruelle, "N", 13, atelier, "S", 11)
relier(ruelle, "E", 8, lavoir, "O", 8)
relier(lavoir, "N", 13, marche, "S", 14)
relier(place, "N", 15, cadran, "S", 13)
relier(cadran, "N", 13, lampes, "S", 14)
relier(lampes, "O", 8, ecole, "E", 7)
relier(lampes, "E", 8, infirmerie, "O", 7)
relier(lampes, "N", 14, puits, "S", 12)
relier(puits, "N", 12, dessous, "S", 14)
relier(dessous, "N", 14, jumelle1, "S", 3)
relier(jumelle1, "N", 3, talons, "S", 13)
relier(talons, "O", 8, garderobe, "E", 7)
relier(talons, "N", 13, refuge, "S", 15)
relier(refuge, "O", 10, theatre, "E", 8)
relier(refuge, "N", 15, jumelle2, "S", 3)
relier(jumelle2, "N", 3, gouffre, "S", 14)
relier(gouffre, "N", 14, remontee, "S", 12)
relier(remontee, "N", 12, lavoir, "S", 13)
relier(infirmerie, "N", 12, toits, "S", 14)
relier(toits, "N", 14, terrasse, "S", 12)
relier(terrasse, "N", 12, jumelle3, "S", 3)
relier(jumelle3, "N", 3, beffroi, "S", 12)
relier(beffroi, "N", 12, lampe, "S", 13)
relier(lampe, "O", 8, rue_noyee, "E", 9)
relier(soir, "N", 15, passerelle, "S", 12)

gate(place, "N", 15, "qo_aiguille")
gate(cadran, "N", 13, "qo_innocent")
gate(puits, "N", 12, "source_qosrc")
gate(jumelle1, "N", 3, "jumelle_qo1")
gate(talons, "N", 13, "roc_qoroc")
gate(refuge, "N", 15, "qo_ombre_parle")
gate(jumelle2, "N", 3, "jumelle_qo2")
gate(gouffre, "N", 14, "elina_blessee")
gate(lavoir, "S", 13, "elina_blessee")
gate(infirmerie, "N", 12, "elina_blessee")
gate(toits, "N", 14, "provoc_qopv")
gate(jumelle3, "N", 3, "jumelle_qo3")
gate(beffroi, "N", 12, "egide_qoeg")
gate(lampe, "O", 8, "qo_lampe")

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
    c.debut.append("au_chargement qo_%s_ev" % nom)
    ev("== qo_%s_ev\nsi_pas vu_qo_%s\nattendre 10\n%sdialogue qo_%s\n%sdrapeau vu_qo_%s" % (nom, nom, avant, nom, apres, nom))


def coffre(c, ident, x, y):
    c[x, y] = "c"; c.l("coffre qo_c_%s %d %d qo_coffre Limonade bien fraîche" % (ident, x, y)); c.voir(x, y, "coffre")


def panneau(c, x, y, tuile, sc):
    c[x, y] = tuile; c.l("panneau %d %d %s" % (x, y, sc)); c.voir(x, y, sc)


def examiner(c, x, y, tuile, e):
    if tuile: c[x, y] = tuile
    c.l("examiner %d %d %s" % (x, y, e)); c.voir(x, y, e)


def pnj(c, ident, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s P_HABITANT %d %d %s %s %s" % (cond, ident, x, y, d, genre, sc))


def proces(c, x, y, n, tid, phrase, preuve, avant, apres):
    """La barre d'une chambre : on écoute, on trouve la contradiction (temoin_ID)."""
    examiner(c, x, y, "Z", "qo_barre_%s_ev" % tid)
    ev("== qo_barre_%s_ev\ndialogue_selon %s %s_deja %s\narreter_si %s\ntemoignage %s %d %d\narreter_si_pas temoin_%s\n%s" % (tid, n, avant, avant, n, tid, phrase, preuve, tid, apres))


def ombre(c, ident, x, y, d, sc, cond="", genre="parler"):
    c.l("%spnj %s P_OMBRE %d %d %s %s %s" % (cond, ident, x, y, d, genre, sc))


# ---------------------------------------------------------------------------
# Les jumelles : à gauche, nous ; à droite, l'ombre, en miroir. Lui sur « P », elle sur « C ».
# ---------------------------------------------------------------------------
JUMELLES = {}


def jumelle(c, n, but, graine, essais=500):
    W, H = c.w, c.h; X0, X1, Y0, Y1 = 1, W // 2 - 1, 2, H - 3                             # la moitié de gauche ; celle de droite est W - 1 - x
    passages = [(t[1], t[2]) for t in c.taillages if t[0] == "passage"]
    libres = [(x, y) for y in range(Y0, Y1 + 1) for x in range(X0, X1 + 1)]
    entree = (max(x for x, y in passages if y == H - 1), Y1); mieux = None
    for essai in range(essais):
        r = random.Random(graine * 10000 + essai)
        def murs(proteges):
            m = set()
            for _ in range(8):
                x, y = r.randrange(X0, X1 + 1), r.randrange(Y0, Y1 + 1); dx, dy = r.choice(((1, 0), (0, 1)))
                for k in range(r.randrange(2, 4)):
                    q = (x + k * dx, y + k * dy)
                    if q not in proteges and X0 <= q[0] <= X1 and Y0 <= q[1] <= Y1: m.add(q)
            return m
        prot = {(x + a, b) for x, y in passages for a in (-1, 0, 1) for b in ((Y0, Y0 + 1) if y == 0 else (Y1, Y1 - 1))}
        A = set(libres) - murs(prot) - {(x, Y0) for x, y in passages if y == 0};      # la porte du nord est encore fermée
        B = set(libres) - murs({entree})            # B est déjà vue dans le miroir : mêmes pas, mêmes sens
        ia, ib = {q: k for k, q in enumerate(sorted(A))}, {q: k for k, q in enumerate(sorted(B))}
        la, lb = sorted(A), sorted(B); nb = len(lb); d4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
        va = [[ia.get((x + dx, y + dy), -1) for dx, dy in d4] for x, y in la]; vb = [[ib.get((x + dx, y + dy), k) for dx, dy in d4] for k, (x, y) in enumerate(lb)]
        dist = array.array("h", [-1]) * (len(la) * nb); prec = {}
        e = ia[entree] * nb + ib[entree]; dist[e] = 0; file = [e]
        for e in file:
            a, b = divmod(e, nb); v = dist[e] + 1; na, nb_ = va[a], vb[b]
            for k in range(4):
                if na[k] < 0: continue
                s = na[k] * nb + nb_[k]
                if dist[s] < 0: dist[s] = v; prec[s] = (e, k); file.append(s)
        atteints = {e // nb for e in file}
        if len(atteints) < 66 or any((x, Y0 + 1) not in {la[a] for a in atteints} for x, y in passages if y == 0): continue
        cand = [e for e in file if dist[e] == but and la[e // nb] not in prot and lb[e % nb][1] < Y1 - 2 and la[e // nb][1] < Y1 - 2]
        if not cand: continue
        e = r.choice(cand); sol = []; q = e
        while q in prec: q, k = prec[q]; sol.append(k)
        sol = sol[::-1]; virages = sum(a != b for a, b in zip(sol, sol[1:])); ecart = abs(la[e // nb][0] - lb[e % nb][0]) + abs(la[e // nb][1] - lb[e % nb][1])
        note = ecart * 1.2 - abs(virages - but * .4)
        if mieux is None or note > mieux[0]: mieux = (note, A, B, la[e // nb], lb[e % nb], sol)
    _, A, B, pa, pb, sol = mieux
    c.rect(0, 0, W - 1, H - 1, "#")
    for (x, y) in libres:
        c[x, y] = "m" if (x, y) in A or (y == Y0 and (x, 0) in passages) else "r"; c[W - 1 - x, y] = "m" if (x, y) in B else "r"
    c.taillages = [t for t in c.taillages if t[0] != "passage"] if False else c.taillages
    for (x, y) in passages:
        dy = 1 if y == 0 else -1
        while c[x, y] == "#": c[x, y] = "m"; y += dy
    c[pa] = "P"; c[W - 1 - pb[0], pb[1]] = "C"; c.voir(pa[0], pa[1], "plaque")
    c.ponts_resolus = {}
    for (cases, d, ch, _) in c.ponts_cond:
        for (x, y) in cases: c[x, y] = "#"; c.ouvrir.append((x, y, ch)); c.l("si %s tuile %d %d %s" % (d, x, y, ch))
        c.ponts_resolus.setdefault(d, []).extend((x, y, ch) for (x, y) in cases)
    c.l("jumelle qo%d %d %d qo_deux_%d_ev" % (n, W - 1 - entree[0], entree[1] + 1, n)); c[W - 1 - entree[0], entree[1] + 1] = "m"; JUMELLES[c.nom] = sol
    ev("== qo_deux_%d_ev\nflash\n%sdialogue qo_jumelle_%d_fin\nsauvegarder" % (n, "".join("tuile %d %d %s\n" % q for q in c.ponts_resolus.get("jumelle_qo%d" % n, [])), n))


jumelle(jumelle1, 1, 14, 31)
jumelle(jumelle2, 2, 21, 32)
jumelle(jumelle3, 3, 28, 33)
for k, c in enumerate((jumelle1, jumelle2, jumelle3), 1): une_fois(c, "jumelle_%d" % k)

# =============================================================================
# Placements
# =============================================================================
quai.entree("quai", 13, 11, "haut"); quai.depart = (13, 11); quai.debut.append("au_chargement qo_arrivee_ev")
panneau(quai, 17, 8, "<", "qo_plaque"); examiner(quai, 9, 9, "Y", "qo_retour_ev")
une_fois(place, "place")
for (x, y) in [(8, 6), (12, 5), (20, 5), (24, 7), (7, 15), (12, 16), (21, 16), (25, 14)]:
    if place[x, y] in ",.:": place[x, y] = "I"; place.voir(x, y + 1, "maison")
pnj(place, "fanette", 12, 12, "droite", "qo_fanette"); pnj(place, "rosalba", 21, 9, "gauche", "qo_rosalba"); examiner(place, 23, 12, "<", "qo_borne_ev"); place.entree("borne", 22, 12, "gauche"); place[18, 13] = "S"; place.voir(18, 14, "cristal"); panneau(place, 14, 8, "Z", "qo_cadran_place")
une_fois(cafe, "cafe"); pnj(cafe, "simeon", 13, 6, "bas", "qo_simeon"); panneau(cafe, 18, 8, "}", "qo_table_vide"); coffre(cafe, "cafe", 7, 10)
une_fois(ruelle, "ruelle"); panneau(ruelle, 9, 7, "<", "qo_volet_mot"); ruelle.l("rencontre 18 11 qo_volets")
une_fois(atelier, "atelier"); pnj(atelier, "nuitee", 12, 6, "bas", "qo_nuitee_ev", genre="evenement"); panneau(atelier, 16, 7, "n", "qo_bobines")
une_fois(lavoir, "lavoir"); pnj(lavoir, "crepine", 14, 7, "bas", "qo_crepine"); lavoir.l("rencontre 21 11 qo_parasols"); panneau(lavoir, 9, 8, "n", "qo_drap")
une_fois(marche, "marche"); panneau(marche, 11, 8, "G", "qo_parasol_1"); panneau(marche, 19, 8, "{", "qo_oranges"); coffre(marche, "marche", 22, 13); marche.l("rencontre 9 13 qo_parasols")
cadran.debut.append("au_chargement qo_cadran_ev"); pnj(cadran, "helio", 17, 7, "gauche", "qo_helio"); pnj(cadran, "zenobie", 9, 10, "droite", "qo_foule"); pnj(cadran, "rosalba2", 19, 12, "gauche", "qo_foule_2"); proces(cadran, 14, 8, "qo_innocent", "helio", 3, 1, "qo_proces_1", "drapeau qo_innocent\nflash\n@@CADRAN@@dialogue qo_proces_1_fin\nsauvegarder")
une_fois(lampes, "lampes"); panneau(lampes, 9, 7, "l", "qo_lampe_1"); panneau(lampes, 20, 7, "l", "qo_lampe_99"); lampes[21, 11] = "S"; lampes.voir(21, 12, "cristal"); lampes.l("rencontre 10 12 qo_volets")
une_fois(ecole, "ecole"); pnj(ecole, "zenobie2", 12, 6, "bas", "qo_zenobie"); panneau(ecole, 16, 7, "}", "qo_cahiers")
une_fois(infirmerie, "infirmerie"); infirmerie.entree("lit", 13, 10, "haut"); pnj(infirmerie, "vesper", 10, 6, "bas", "qo_vesper"); infirmerie[15, 6] = "W"; infirmerie.voir(15, 7, "lit")
infirmerie.l("si elina_blessee si_pas qo_fini pnj elina P_ELINA 15 5 bas parler qo_elina_lit"); infirmerie.debut.insert(0, "si elina_blessee si_pas qo_reveil au_chargement qo_reveil_ev")
une_fois(puits, "puits", apres="drapeau qo_cahier\nobjet Cahier de Lazare\n"); epreuve(puits, "source", "qosrc", 13, 7, "v", (13, 8)); panneau(puits, 18, 8, "r", "qo_margelle"); pnj(puits, "lazare", 9, 9, "droite", "qo_lazare_rappel", cond="si_pas elina_blessee ")
une_fois(dessous, "dessous"); dessous.l("rencontre 21 12 qo_silhouettes"); panneau(dessous, 10, 8, "r", "qo_plafond"); coffre(dessous, "dessous", 7, 13)
une_fois(talons, "talons"); epreuve(talons, "roc", "qoroc", 14, 7, "v", (14, 8)); talons.l("rencontre 20 11 qo_silhouettes"); panneau(talons, 9, 8, "G", "qo_talon")
une_fois(garderobe, "garderobe"); panneau(garderobe, 12, 6, "n", "qo_manteaux"); coffre(garderobe, "garderobe", 16, 10)
une_fois(refuge, "refuge"); ombre(refuge, "o_petite", 12, 9, "droite", "qo_o_petite"); ombre(refuge, "o_grande", 19, 8, "bas", "qo_o_grande"); ombre(refuge, "o_chat", 22, 14, "gauche", "qo_o_chat"); refuge[17, 13] = "S"; refuge.voir(17, 14, "cristal"); panneau(refuge, 9, 13, "r", "qo_nid")
une_fois(theatre, "theatre"); ombre(theatre, "o_lazare", 16, 7, "gauche", "qo_o_lazare", cond="si_pas qo_ombre_parle "); proces(theatre, 13, 7, "qo_ombre_parle", "ombre", 3, 1, "qo_proces_2", "drapeau qo_ombre_parle\nflash\ndialogue qo_proces_2_fin\nsauvegarder")
une_fois(gouffre, "gouffre"); gouffre.l("si_pas qo_gueule_vaincue rencontre 15 9 qo_gueule qo_apres_gueule"); panneau(gouffre, 20, 9, "r", "qo_bord_gouffre")
une_fois(remontee, "remontee"); remontee.l("rencontre 17 10 qo_silhouettes"); panneau(remontee, 9, 8, "r", "qo_marches"); coffre(remontee, "remontee", 19, 12)
une_fois(toits, "toits"); epreuve(toits, "provoc", "qopv", 15, 7, "v", (15, 8)); toits.l("rencontre 21 12 qo_parasols"); panneau(toits, 9, 9, "n", "qo_corde")
une_fois(terrasse, "terrasse"); pnj(terrasse, "lazare", 13, 8, "bas", "qo_lazare_2"); panneau(terrasse, 17, 8, "l", "qo_lampes_lazare"); terrasse[8, 11] = "S"; terrasse.voir(8, 12, "cristal")
une_fois(beffroi, "beffroi"); epreuve(beffroi, "egide", "qoeg", 13, 7, "v", (13, 8)); beffroi.l("rencontre 18 11 qo_mix"); panneau(beffroi, 8, 9, "Z", "qo_cloche")
une_fois(lampe, "lampe"); examiner(lampe, 14, 7, "Z", "qo_roue_ev"); pnj(lampe, "helio", 17, 9, "gauche", "qo_helio_lampe", cond="si_pas qo_fini ")
une_fois(rue_noyee, "rue_noyee"); epreuve(rue_noyee, "ombre", "qoom", 15, 7, "v", (15, 8)); rue_noyee.l("rencontre 8 12 qo_mix"); examiner(rue_noyee, 15, 4, "Z", "qo_descendre_ev"); rue_noyee[21, 7] = "S"; rue_noyee.voir(21, 8, "cristal")
# --- le fond du puits ---
fond.entree("rue", 15, 17, "haut"); fond.depart = (15, 17)
for y in range(8, 18):
    for x in (14, 15): fond[x, y] = ":" if fond[x, y] != "~" else "="
fond.debut.append("au_chargement qo_fond_ev"); fond.l("si_pas qo_trop_vaincu rencontre 15 9 qo_trop qo_apres_trop"); fond.voir(15, 10, "boss"); examiner(fond, 14, 6, "Z", "qo_remonter_ev")
# --- la place, le soir ---
soir.entree("fond", 16, 12, "bas"); soir.depart = (16, 12); soir.debut.append("au_chargement qo_soir_ev")
for (x, y) in [(8, 6), (12, 5), (20, 5), (24, 7), (7, 15), (25, 14)]:
    if soir[x, y] in ",.:": soir[x, y] = "I"; soir.voir(x, y + 1, "maison")
for (i, x, y, d, sc) in (("lazare", 12, 10, "bas", "qo_s_lazare"), ("helio", 20, 11, "gauche", "qo_s_helio"), ("nuitee", 10, 14, "droite", "qo_s_nuitee"), ("fanette", 22, 14, "gauche", "qo_s_fanette"), ("simeon", 19, 16, "haut", "qo_s_simeon")): pnj(soir, i, x, y, d, sc)
ombre(soir, "o_lazare", 13, 10, "bas", "qo_s_ombre")
une_fois(passerelle, "passerelle"); examiner(passerelle, 13, 6, "Y", "qo_porte_suivante_ev"); panneau(passerelle, 17, 8, "<", "qo_plaque_soir")

# =============================================================================
# Événements
# =============================================================================
ev("== qo_arrivee_ev\nsi_pas qo_arrivee_vue\nattendre 20\ncinematique omb_vue\ndialogue qo_arrivee\nfin_cinematique\ndialogue qo_arrivee_2\ndrapeau qo_arrivee_vue\nsauvegarder")
ev("== qo_retour_ev\ndialogue qo_retour\nchoix qoret 1 Retourner à la prison|Rester\narreter_si_pas choix_qoret\nflash\naller ame_sortie grand_registre")
ev("== qo_borne_ev\ndialogue qo_borne")
ev("== qo_nuitee_ev\ndialogue_selon qo_aiguille qo_nuitee_rappel qo_nuitee\narreter_si qo_aiguille\ndrapeau qo_aiguille\nobjet Aiguille de lune\nsauvegarder")
ev("== qo_cadran_ev\nsi_pas vu_qo_cadran\nattendre 10\nsecousse 10\ndialogue qo_cadran\ndrapeau vu_qo_cadran")
ev("""== qo_apres_gueule
drapeau qo_gueule_vaincue
dialogue qo_gueule_1
secousse 40
cinematique omb_elina
dialogue qo_elina_cine
fin_cinematique
dialogue qo_gueule_2
groupe_retirer P_ELINA
drapeau elina_blessee
sauvegarder
flash
aller omb_infirmerie lit""")
ev("== qo_reveil_ev\nsi_pas qo_reveil\nattendre 40\ndialogue qo_reveil\ndrapeau qo_reveil\ndrapeau vu_qo_infirmerie\nsauvegarder")
ev("""== qo_roue_ev
dialogue_selon qo_lampe qo_lampe_deja qo_lampe_avant
arreter_si qo_lampe
choix qoeteindre 1 L'éteindre|Attendre encore
arreter_si_pas choix_qoeteindre
drapeau qo_lampe
flash
@@LAMPE@@dialogue qo_lampe_apres
secousse 40
dialogue qo_lampe_apres_2
sauvegarder""")
ev("== qo_descendre_ev\ndialogue_selon ombre_qoom qo_descendre qo_descendre_non\narreter_si_pas ombre_qoom\naller omb_fond_du_puits rue")
ev("== qo_fond_ev\nsi_pas vu_qo_fond\nattendre 20\ndialogue qo_fond\ndrapeau vu_qo_fond")
ev("== qo_remonter_ev\narreter_si_pas qo_trop_vaincu\naller omb_place_soir fond")
ev("== qo_apres_trop\ndrapeau qo_trop_vaincu\ndialogue qo_trop_vaincu\nsauvegarder\naller omb_place_soir fond")
ev("== qo_soir_ev\nsi_pas qo_fini\nattendre 20\ncinematique omb_soir\ndialogue qo_soir\nfin_cinematique\ndrapeau qo_fini\ndialogue qo_soir_2\ngroupe_ajouter P_ELINA\ndialogue qo_soir_3\nsauvegarder")
ev("== qo_porte_suivante_ev\ndialogue qo_porte_suivante\nchoix qoso 1 On y va|Pas encore\narreter_si_pas choix_qoso\nsauvegarder\nflash\naller sng_allee allee")


if __name__ == "__main__":
    for (ev_id, drapeau, c, sc) in PORTES:
        ouvre = "".join("tuile %d %d %s\n" % xyc for xyc in c.ponts_resolus.get(drapeau, []))
        ev("== %s\nflash\n%sdialogue %s" % (ev_id, ouvre, sc))
    ouvre = lambda c, d: "".join("tuile %d %d %s\n" % q for q in c.ponts_resolus.get(d, []))                                    # noqa: E731
    S = {"@@CADRAN@@": ouvre(cadran, "qo_innocent"), "@@LAMPE@@": ouvre(lampe, "qo_lampe")}
    for a, b in S.items(): monde.EVENEMENTS[:] = [e.replace(a, b) for e in monde.EVENEMENTS]
    for c in CARTES:
        if c.nom not in JUMELLES: orner(c)
    n = tout_ecrire(M["prefixe"])
    ecrire_evenements(52, "Chapitre 5, le Quartier des Ombres volées", M["outil"])
    print("omb :", n, "cartes ;", " ; ".join("%s : %d pas" % (k, len(s)) for k, s in JUMELLES.items()))
