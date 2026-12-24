#!/usr/bin/env python3
"""v0.63 : une porte qui s'ouvre avec un drapeau (« si DRAPEAU tuile X Y C », près d'un bord) doit être FERMÉE au départ."""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monde import BLOQUANT  # noqa: E402

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
mauvais = {}
for f in sorted(glob.glob("cartes/*.txt")):
    s = open(f, encoding="utf-8").read()
    if "== grille\n" not in s: continue
    tete, g = s.split("== grille\n", 1); g = g.split("\n")
    for d, x, y, c in re.findall(r"^si (\w+) tuile (\d+) (\d+) (\S)$", tete, re.M):
        x, y = int(x), int(y)
        if c not in BLOQUANT and g[y][x] not in BLOQUANT and (y in (1, 2) or y >= len([l for l in g if l]) - 3 or x in (1, 2) or x >= len(g[y]) - 3): mauvais.setdefault((os.path.basename(f), d), []).append((x, y, g[y][x], c))
for k, v in mauvais.items(): print("  OUVERTE :", *k, v)
print("portes : %d ouvertes trop tôt" % len(mauvais))
