#!/usr/bin/env python3
"""Sème du décor dans les cartes existantes (v0.25 : « plus de décors dans l'ensemble
des mondes, même le prologue », demande de DidiKaria du 15/12/2026).

Règles de sécurité (le décor ne doit jamais gêner le jeu) :
  - on ne pose un élément que sur une case de sol entourée de sol (3 x 3) ;
  - jamais près d'une entrée, d'une sortie, d'un objet, d'un personnage, d'un combat,
    d'une case qu'un événement modifie (« tuile X Y ») ;
  - jamais dans la zone des rochers à pousser ni sur une carte à rayons de lumière ;
  - après chaque pose, tout ce qui était accessible doit le rester (portes et herses
    comptées comme ouvertes) ; sinon la pose est annulée.
Une carte déjà garnie porte la ligne « # décor semé » et n'est pas garnie deux fois.
Les constructeurs de mondes réécrivent leurs cartes : relancer cet outil après eux.

Utilisation : python3 outils/garnir_cartes.py [préfixes...]
"""
import glob
import os
import random
import re
import sys
from collections import deque

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARQUE = "# décor semé (outils/garnir_cartes.py)"
# murs et obstacles (les portes, herses, rideaux, rochers... comptent comme ouverts ici)
BLOQUE = set("#tqhjJiyQbBp~cSeXsKHdgGAaFLlTnrzvuo%@&$*^-ZIUWV{}()<>|]/\\")
# décor possible, par thème et par sol
DECOR = {
    None: {",": "oX", "m": "ov", "M": "v", ".": "fb"},
    "prison": {",": "oX", "m": "o", "M": "o", ".": "fb"},
    "ecole": {",": "vg", "m": "vo", "M": "v", ".": "fbA"},
    "manoir": {"m": "vo", "M": "v", ",": "vo", ".": "fbA"},
    "brumevent": {".": "fbA", ",": "oXv", "m": "o"},
    "cendrelune": {".": "bfA", ",": "oX", "m": "o"},
    "reflets": {",": "vgo", ".": "fb", "m": "vo", "M": "v"},
    "sources": {".": "fbA", ",": "ov", "m": "vo"},
    "basalte": {",": "oX", "m": "o"},
    "orages": {",": "oX", "m": "o"},
}
EXCLUS = ("remparts_", "sablier_", "chateau_", "evenements", "LISEZMOI")


def lire_evenements():
    s = open(os.path.join(RACINE, "cartes", "evenements.txt"), encoding="utf-8").read()
    ev = {}
    for bloc in re.split(r"^== ", s, flags=re.M)[1:]:
        nom, _, corps = bloc.partition("\n")
        ev[nom.strip()] = [(int(a), int(b)) for a, b in re.findall(r"^tuile (\d+) (\d+)", corps, re.M)]
    return ev


def garnir(chemin, evenements, densite=0.035):
    texte = open(chemin, encoding="utf-8").read()
    if MARQUE in texte or "== grille" not in texte:
        return 0
    tete, _, grille = texte.partition("== grille\n")
    lignes = grille.rstrip("\n").split("\n")
    g = [list(l) for l in lignes]
    h, w = len(g), max(len(l) for l in g)
    for l in g:
        l.extend(" " * (w - len(l)))
    theme = None
    if m := re.search(r"^theme (\w+)", tete, re.M):
        theme = m[1]
    nom = os.path.basename(chemin)
    if theme is None and nom.startswith("prison"):
        theme = "prison"
    if "labyrinthe" in nom or re.search(r"^prisme ", tete, re.M):
        return 0
    sols = DECOR.get(theme, DECOR[None])
    # cases interdites
    interdit = set()
    cibles = []
    depart = None
    for l in tete.split("\n"):
        if not l.strip() or l.startswith("#") or ":" in l.split()[0]:
            continue
        m = l.split()
        while m and m[0] in ("si", "si_pas"):
            m = m[2:]
        nombres = [i for i, t in enumerate(m) if re.fullmatch(r"-?\d+", t)]
        for i in nombres:
            if i + 1 in nombres:
                x, y = int(m[i]), int(m[i + 1])
                cibles.append((x, y))
                if m[0] == "entree" and depart is None:
                    depart = (x, y)
                break
        for t in m:                      # événements cités par la carte : leurs « tuile X Y »
            cibles.extend(evenements.get(t, []))
    for (x, y) in cibles:
        interdit |= {(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
    rocs = [(x, y) for y in range(h) for x in range(w) if g[y][x] in "09!"]
    if rocs:                               # la zone des rochers à pousser
        x0, x1 = min(x for x, _ in rocs) - 3, max(x for x, _ in rocs) + 3
        y0, y1 = min(y for _, y in rocs) - 3, max(y for _, y in rocs) + 3
        interdit |= {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
    if depart is None:
        return 0

    def accessibles():
        vus = {depart}
        f = deque([depart])
        while f:
            x, y = f.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in vus and g[ny][nx] not in BLOQUE:
                    vus.add((nx, ny))
                    f.append((nx, ny))
        return vus

    def atteintes(acc):
        return {c for c in cibles if c in acc or any((c[0] + a, c[1] + b) in acc
                                                       for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    avant = atteintes(accessibles())
    libres = [(x, y) for y in range(1, h - 1) for x in range(1, w - 1)
              if g[y][x] in sols and (x, y) not in interdit
              and all(g[y + b][x + a] == g[y][x] for a in (-1, 0, 1) for b in (-1, 0, 1))]
    rnd = random.Random(sum(map(ord, nom)) * 13 + 5)
    rnd.shuffle(libres)
    voulu = min(40, int(len(libres) * densite * 2.2))
    poses = 0
    for (x, y) in libres:
        if poses >= voulu:
            break
        sol = g[y][x]
        if not all(g[y + b][x + a] == sol for a in (-1, 0, 1) for b in (-1, 0, 1)):
            continue                     # un voisin vient d'être décoré
        g[y][x] = rnd.choice(sols[sol])
        if atteintes(accessibles()) >= avant:
            poses += 1
        else:
            g[y][x] = sol
    if poses:
        nouvelle = "\n".join("".join(l).rstrip() if False else "".join(l)[:len(lignes[i])] for i, l in enumerate(g))
        open(chemin, "w", encoding="utf-8").write(MARQUE + "\n" + tete + "== grille\n" + nouvelle + "\n")
    return poses


if __name__ == "__main__":
    prefixes = sys.argv[1:]
    ev = lire_evenements()
    total = 0
    for p in sorted(glob.glob(os.path.join(RACINE, "cartes", "*.txt"))):
        n = os.path.basename(p)
        if n.startswith(EXCLUS) or (prefixes and not n.startswith(tuple(prefixes))):
            continue
        k = garnir(p, ev)
        total += k
        if k:
            print("  %-32s +%d" % (n, k))
    print("décor semé :", total, "éléments")
