#!/usr/bin/env python3
"""Outils communs aux grands mondes (v0.23 : mondes 7 et 8, 30 à 35 cartes chacun).

Une carte se décrit par sa grille et ses objets ; les passages entre cartes
(sorties d'un côté, entrées de l'autre) sont posés automatiquement par `relier`
et `relier_porte`. À l'écriture, on vérifie :
  - que chaque entrée, sortie et objet listé est accessible depuis l'arrivée
    (en ouvrant les cases que le jeu ouvre plus tard : portes, herses...) ;
  - les limites du moteur (sorties, entrées, personnages, objets, rencontres).
"""
import os
import sys
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from construire_prison import Grille, CARTES  # noqa: E402

# cases infranchissables (même règle que bloquant() dans source/exploration.c,
# pour les thèmes à rochers : la plaque libre « 9 » se traverse)
BLOQUANT = set("#tqhjJiyQbBp~DcSeXsKHdgGAaFLlTnrzvuo") | set("_%@&$*^-ZIUWV{}();<>?|][") | set("/\\!0'\"")
D4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
LIMITES = {"sortie": 32, "entree": 16, "pnj": 12, "rencontre": 6, "declencheur": 24}
OBJETS = ("examiner", "egide", "sceau", "provoc", "roc", "source", "ombre", "brasero", "portail",
          "moulin", "coffre", "panneau", "porte_heure", "porte_code", "cachette")
EVENEMENTS = []


def atteignables(gr, depart):
    vus = {depart}
    f = deque([depart])
    while f:
        x, y = f.popleft()
        for dx, dy in D4:
            nx, ny = x + dx, y + dy
            if 0 <= nx < gr.w and 0 <= ny < gr.h and (nx, ny) not in vus and gr[nx, ny] not in BLOQUANT:
                vus.add((nx, ny))
                f.append((nx, ny))
    return vus


def maison(gr, x, y, w, porte=None, toit="U"):
    """Toit sur deux rangs, puis le mur (fenêtres, porte ouverte « O »). Renvoie x de la porte."""
    gr.rect(x, y, x + w - 1, y + 1, toit)
    for i in range(w):
        gr[x + i, y + 2] = "I" if i in (1, w - 2) else "Z"
    p = porte if porte is not None else x + w // 2
    gr[p, y + 2] = "O"
    return p


class Carte:
    """Une carte d'un grand monde. prefixe : « remparts_ » ; court : « faubourg »."""
    TOUTES = {}

    def __init__(self, monde, court, num, titre, lieu, w, h, theme, fond=",", interieur=False,
                 bord="#", ambiance=None, exterieur=None):
        self.monde, self.court = monde, court
        self.nom = monde["prefixe"] + court
        self.num, self.titre, self.lieu, self.theme = num, titre, lieu, theme
        self.w, self.h = w, h
        self.interieur = interieur
        self.exterieur = (not interieur) if exterieur is None else exterieur
        self.ambiance = ambiance or ("poussiere" if interieur else monde.get("ambiance", "poussiere"))
        if interieur:
            self.gr = Grille(w, h, fond)
        else:
            self.gr = Grille(w, h, fond)
            self.gr.rect(0, 0, w - 1, h - 1, fond)
            if bord:
                self.gr.rect(0, 0, w - 1, 0, bord); self.gr.rect(0, h - 1, w - 1, h - 1, bord)
                self.gr.rect(0, 0, 0, h - 1, bord); self.gr.rect(w - 1, 0, w - 1, h - 1, bord)
        self.fond = fond
        self.L = []            # lignes d'objets
        self.debut = []        # lignes placées avant (au_chargement...)
        self.pieces = []
        self.depart = None
        self.cibles = []       # (x, y, quoi) à vérifier
        self.ouvrir = []       # (x, y, c) : cases ouvertes plus tard par le jeu
        self.taillages = []    # passages et portes, re-taillés à l'écriture (après le décor)
        self.garnitures = []   # décor semé au hasard (gardé seulement s'il ne bloque rien)
        Carte.TOUTES[self.nom] = self

    # --- outils ---------------------------------------------------------
    def __setitem__(self, xy, c):
        self.gr[xy] = c

    def __getitem__(self, xy):
        return self.gr[xy]

    def rect(self, x0, y0, x1, y1, c):
        self.gr.rect(x0, y0, x1, y1, c)

    def l(self, *lignes):
        for t in lignes:
            self.L.extend(x for x in t.strip("\n").split("\n") if x.strip())

    def piece(self, nom, x, y):
        self.pieces.append((nom, x, y))

    def voir(self, x, y, quoi="objet"):
        self.cibles.append((x, y, quoi))

    def entree(self, nom, x, y, d):
        self.l("entree %s %d %d %s" % (nom, x, y, d))
        if self.depart is None:
            self.depart = (x, y)
        self.cibles.append((x, y, "entrée " + nom))

    # --- passages ---------------------------------------------------------
    def ouverture(self, cote, pos, larg, dest, entree_dest, nom_entree, condition=""):
        """Ouvre le bord (cote : N S O E) sur `larg` cases à partir de `pos`."""
        cases = []
        for k in range(larg):
            if cote == "N": x, y, ix, iy = pos + k, 0, pos + k, 1
            elif cote == "S": x, y, ix, iy = pos + k, self.h - 1, pos + k, self.h - 2
            elif cote == "O": x, y, ix, iy = 0, pos + k, 1, pos + k
            else: x, y, ix, iy = self.w - 1, pos + k, self.w - 2, pos + k
            sol = self.fond if self.fond not in "mM" else ","
            self.taillages.append(("passage", x, y, ix, iy, sol))
            cases.append((x, y, ix, iy))
        x, y, ix, iy = cases[larg // 2]
        d = {"N": "bas", "S": "haut", "O": "droite", "E": "gauche"}[cote]
        self.entree(nom_entree, ix, iy, d)
        for (x, y, _, _) in cases:
            self.l("%ssortie %d %d %s %s" % (condition, x, y, dest, entree_dest))
            self.cibles.append((x, y, "sortie vers " + dest))

    def porte(self, x, y, dest, entree_dest, nom_entree, d="bas", tuile="O", condition=""):
        """Une porte (case x, y) ; on arrive devant elle, en (x, y+1) par défaut."""
        self.gr[x, y] = tuile
        self.taillages.append(("case", x, y, tuile))
        dx, dy = {"bas": (0, 1), "haut": (0, -1), "gauche": (-1, 0), "droite": (1, 0)}[d]
        self.entree(nom_entree, x + dx, y + dy, d)
        self.l("%ssortie %d %d %s %s" % (condition, x, y, dest, entree_dest))
        self.cibles.append((x, y, "porte vers " + dest))

    # --- écriture ---------------------------------------------------------
    def texte(self):
        t = "\n# %s — %s : %d. %s\n# PROPOSITION de Claude (détails à valider). Généré par outils/%s.\n" % (
            self.monde["titre"], self.lieu, self.num, self.titre, self.monde["outil"])
        for p in self.pieces or [(self.lieu, self.w // 2, self.h - 1)]:
            t += "# piece: %s ; %d ; %d\n" % p
        t += "lieu: %s — %s\ntheme %s\n" % (self.monde["lieu"], self.lieu, self.theme)
        if self.exterieur:
            t += "exterieur\n"
        t += "ambiance %s\n" % self.ambiance
        return t + "\n".join(self.debut + self.L) + "\n"

    def tailler(self):
        for t in self.taillages:
            if t[0] == "case":
                self.gr[t[1], t[2]] = t[3]
            else:
                _, x, y, ix, iy, sol = t
                self.gr[x, y] = sol
                # on creuse vers l'intérieur jusqu'à une case libre (3 cases au plus)
                dx, dy = ix - x, iy - y
                gardees = {(a, b) for (a, b, _) in self.ouvrir}   # rideaux, herses : on n'y touche pas
                for k in range(1, 4):
                    if (x + dx * k, y + dy * k) in gardees:
                        break
                    cx, cy = x + dx * k, y + dy * k
                    if not (0 < cx < self.w - 1 and 0 < cy < self.h - 1) or self.gr[cx, cy] not in BLOQUANT:
                        break
                    self.gr[cx, cy] = sol

    def garnir(self, cars, n, graine=1, zone=None, sur=None):
        """Sème `n` éléments de décor (caractères de `cars`) sur les cases libres de `zone`."""
        self.garnitures.append((cars, n, graine, zone, sur))

    def _semer(self):
        import random
        for (cars, n, graine, zone, sur) in self.garnitures:
            rnd = random.Random(sum(map(ord, self.nom)) * 7 + graine)
            x0, y0, x1, y1 = zone or (1, 1, self.w - 2, self.h - 2)
            sur = sur or self.fond
            interdit = {(x, y) for (x, y, _) in self.cibles}
            rocs = [(x, y) for y in range(self.h) for x in range(self.w) if self.gr[x, y] in "09!"]
            if rocs:                          # jamais dans la zone des rochers à pousser
                interdit |= {(x, y) for x in range(min(a for a, _ in rocs) - 3, max(a for a, _ in rocs) + 4)
                             for y in range(min(b for _, b in rocs) - 3, max(b for _, b in rocs) + 4)}
            for (x, y, _) in self.cibles:
                interdit |= {(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
            essais = 0
            posees = 0
            while posees < n and essais < n * 30:
                essais += 1
                x, y = rnd.randint(x0, x1), rnd.randint(y0, y1)
                if (x, y) in interdit or self.gr[x, y] != sur:
                    continue
                if any(self.gr[x + dx, y + dy] != sur for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                       if 0 <= x + dx < self.w and 0 <= y + dy < self.h):
                    continue
                self.gr[x, y] = rnd.choice(cars)
                if self._accessible():
                    posees += 1
                    interdit.add((x, y))
                else:
                    self.gr[x, y] = sur

    def _accessible(self):
        v = Grille(self.w, self.h)
        v.g = [l[:] for l in self.gr.g]
        if any(l.startswith("ombres ") for l in self.L): v.g = [["," if t == "v" else t for t in l] for l in v.g]      # v0.65 : les ombres feront le chemin
        for (x, y, c) in self.ouvrir:
            v[x, y] = c
        acc = atteignables(v, self.depart)
        return all((x, y) in acc or any((x + dx, y + dy) in acc for dx, dy in D4) for (x, y, _) in self.cibles)

    def verifier(self):
        self.tailler()
        if self.depart and self.garnitures:
            self._semer()
        assert self.depart, (self.nom, "aucune entrée")
        def mot(l):
            m = l.split()
            while m and m[0] in ("si", "si_pas"):
                m = m[2:]
            return m[0] if m else ""
        compte = {}
        for l in self.L:
            k = mot(l)
            compte[k] = compte.get(k, 0) + 1
        for k, lim in LIMITES.items():
            assert compte.get(k, 0) <= lim, (self.nom, k, compte.get(k), lim)
        assert sum(compte.get(k, 0) for k in OBJETS) <= 40, (self.nom, "trop d'objets")
        assert self.w <= 32 and self.h <= 32, (self.nom, "trop grande")
        v = Grille(self.w, self.h)
        v.g = [l[:] for l in self.gr.g]
        if any(l.startswith("ombres ") for l in self.L): v.g = [["," if t == "v" else t for t in l] for l in v.g]      # v0.65 : les ombres feront le chemin
        for (x, y, c) in self.ouvrir:
            v[x, y] = c
        acc = atteignables(v, self.depart)
        for (x, y, quoi) in self.cibles:
            ok = (x, y) in acc or any((x + dx, y + dy) in acc for dx, dy in D4)
            assert ok, "%s : %s en (%d,%d) inaccessible" % (self.nom, quoi, x, y)

    def ecrire(self):
        self.verifier()
        with open(os.path.join(CARTES, self.nom + ".txt"), "w", encoding="utf-8") as f:
            f.write(self.texte().strip("\n") + "\n\n== grille\n" + self.gr.texte() + "\n")


def relier(a, cote_a, pos_a, b, cote_b, pos_b, larg=2, cond_a="", cond_b=""):
    """Passage entre deux cartes extérieures : bord de a <-> bord de b."""
    a.ouverture(cote_a, pos_a, larg, b.nom, a.court, b.court, cond_a)
    b.ouverture(cote_b, pos_b, larg, a.nom, b.court, a.court, cond_b)


def relier_porte(dehors, x, y, dedans):
    """Une porte de maison (x, y) de `dehors` vers l'intérieur `dedans` (porte en bas)."""
    dehors.porte(x, y, dedans.nom, "dehors", dedans.court)
    px = dedans.w // 2
    dedans.gr[px, dedans.h - 1] = "O"
    dedans.taillages.append(("case", px, dedans.h - 1, "O"))
    dedans.entree("dehors", px, dedans.h - 2, "haut")
    dedans.l("sortie %d %d %s %s" % (px, dedans.h - 1, dehors.nom, dedans.court))


def relier_escalier(bas, xb, yb, haut, xh, yh):
    """Un escalier « Y » : de la case (xb, yb) de `bas` vers (xh, yh) de `haut` (et retour)."""
    bas.gr[xb, yb] = "Y"
    haut.gr[xh, yh] = "Y"
    bas.taillages.append(("case", xb, yb, "Y")); haut.taillages.append(("case", xh, yh, "Y"))
    bas.entree(haut.court, xb, yb + 1, "bas")
    haut.entree(bas.court, xh, yh + 1, "bas")
    bas.l("sortie %d %d %s %s" % (xb, yb, haut.nom, bas.court))
    haut.l("sortie %d %d %s %s" % (xh, yh, bas.nom, haut.court))
    bas.cibles.append((xb, yb, "escalier")); haut.cibles.append((xh, yh, "escalier"))


def ecrire_evenements(numero, titre, outil):
    p = os.path.join(os.path.dirname(CARTES), "cartes", "evenements.txt")
    s = open(p, encoding="utf-8").read()
    debut = "# === Monde %d : %s (généré par outils/%s) ===" % (numero, titre, outil)
    fin = "# === fin du monde %d (généré) ===" % numero
    if debut in s:
        s = s[:s.index(debut)] + s[s.index(fin) + len(fin):].lstrip("\n")
    s = s.rstrip("\n") + "\n\n" + debut + "\n" + "\n".join(e.strip("\n") + "\n" for e in EVENEMENTS) + fin + "\n"
    open(p, "w", encoding="utf-8").write(s)


def ev(texte):
    EVENEMENTS.append(texte.strip("\n") + "\n")


def tout_ecrire(prefixe):
    n = 0
    for c in Carte.TOUTES.values():
        if c.nom.startswith(prefixe):
            for cases, *_ in getattr(c, "ponts_cond", []):             # v0.63 : une porte à ouvrir est fermée au départ, même dans les salles faites à la main
                for x, y in cases:
                    if c[x, y] not in BLOQUANT: c[x, y] = "#" if getattr(c, "genre", "") in ("maison", "foret") else "~"
            c.ecrire()
            n += 1
    return n
