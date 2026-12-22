#!/usr/bin/env python3
"""Sons du jeu, synthétisés (aucun enregistrement extérieur).

cloche : cloche d'église (partiels d'une vraie cloche : bourdon, fondamentale,
tierce mineure, quinte, nominal...), 8 bits signés, 11 025 Hz.
Produit sons/cloche.wav. Les musiques et les bruitages : outils/musiques.py.
"""
import math
import os
import struct
import wave

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, ".."))
FREQ = 11025


def cloche(fond=196.0, duree=3.6):
    # (rapport de fréquence, amplitude, durée de vie en secondes)
    partiels = [(0.5, 0.55, 3.2), (1.0, 0.75, 2.4), (1.19, 0.45, 1.8), (1.5, 0.30, 1.3),
                (2.0, 0.55, 1.4), (2.51, 0.22, 0.8), (2.66, 0.18, 0.7), (3.01, 0.15, 0.5),
                (4.07, 0.10, 0.35), (5.1, 0.06, 0.25)]
    n = int(duree * FREQ)
    ech = []
    for i in range(n):
        t = i / FREQ
        v = 0.0
        for (r, a, vie) in partiels:
            # léger battement (la cloche n'est jamais parfaitement symétrique)
            f = fond * r
            v += a * math.exp(-t / vie) * (math.sin(2 * math.pi * f * t)
                                           + 0.3 * math.sin(2 * math.pi * (f * 1.003) * t))
        # frappe du battant : bruit bref
        if t < 0.012:
            v += 0.6 * math.sin(2 * math.pi * 1800 * t) * (1 - t / 0.012)
        ech.append(v)
    m = max(abs(x) for x in ech)
    return [int(max(-127, min(127, 120 * x / m))) for x in ech]


def ecrire(nom, ech):
    with wave.open(os.path.join(RACINE, "sons", nom + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(1)
        w.setframerate(FREQ)
        w.writeframes(bytes((x + 128) & 255 for x in ech))


def main():
    os.makedirs(os.path.join(RACINE, "sons"), exist_ok=True)
    if not os.path.exists(os.path.join(RACINE, "sons", "cloche.wav")):    # v0.45 : jouée par Maxmod
        ecrire("cloche", cloche())
        print("  cloche générée")


if __name__ == "__main__":
    main()
