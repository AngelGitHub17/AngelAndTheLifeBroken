#!/usr/bin/env python3
"""Version 3DS : la petite musique de la bannière (moins de 3 secondes, la limite du menu HOME) : le début du thème d'Angel, qui se résout.
PROPOSITION de Claude. Jouée par les mêmes instruments que le reste du jeu ; écrit 3ds/banniere.wav."""
import os

import numpy as np

import musiques
import orchestre

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
x = musiques.Morceau("banniere", 134, 62, "majeur", "I V I I", "5,:2 1 5:4 4:2 3 2 5 | 1':16 | r:16 | r:16", tours=1, salle=(1.6, .3), niveau=.2)
x.chant("flute", 58).chant("violon", 56).chant("celesta", 40).chant("cor", 46, -1).arpege("harpe", "0 2 3 4 5 4 3 2", 2, 44).nappe("cordes", 38).nappe("choeur", 34)
x.basse("contrebasse", "0:16", 48)
for p in x.parties: p["notes"] = [n for n in p["notes"] if n[0] < 32 and not (16 < n[0] and p["ins"] == "harpe" and n[0] > 24)]
y = orchestre.rendre(x, np.random.default_rng(5)); f = orchestre.TAUX; n = int(2.95 * f); y = y[:n].copy(); q = int(.55 * f)
y[-q:] *= (np.cos(np.linspace(0, np.pi, q)) * .5 + .5)[:, None]; y[:int(.004 * f)] *= np.linspace(0, 1, int(.004 * f))[:, None]; y *= .82 / np.abs(y).max()
y = y[:int(2.9 * f)].mean(1, keepdims=True); y[-6000:] *= np.linspace(1, 0, 6000)[:, None]      # v0.74 : mono, 2,9 s, le format déjà essayé sur console
orchestre.ecrire_wav(R + "/3ds/banniere.wav", y); print("banniere.wav : %.2f s, crête %.2f" % (len(y) / f, np.abs(y).max()))
