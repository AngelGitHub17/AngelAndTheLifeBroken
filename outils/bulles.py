#!/usr/bin/env python3
"""Bulles d'émotion au-dessus des personnages (sprites 16x16, 16 couleurs).

0 « ! »  1 « ? »  2 « … »  3 « ♪ »  4 colère (veine)  5 goutte de sueur
6 et 7 : « ! » et « ? » légèrement plus grands (image d'apparition, effet de rebond)
8 poussière  9 luciole  10 pétale  11 petite lumière d'âme  (particules d'ambiance)
Produit graphismes/bulles16.png (mode palette).
"""
import os
from PIL import Image, ImageDraw

RACINE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
PAL = [(0, 0, 0), (30, 24, 40), (255, 255, 255), (206, 210, 226), (226, 40, 52),
       (52, 110, 230), (90, 90, 104), (250, 196, 60), (140, 200, 255), (255, 150, 170),
       (60, 60, 70), (230, 255, 150), (150, 210, 90), (255, 190, 214), (200, 236, 255),
       (120, 170, 236)]
N = 12


def bulle(d, x, grand=False):
    """Bulle blanche arrondie avec une petite queue en bas à gauche."""
    g = 1 if grand else 0
    d.rounded_rectangle([x + 1 - g, 1 - g, x + 14 + g, 11 + g], radius=4, fill=1)
    d.rounded_rectangle([x + 2 - g, 2 - g, x + 13 + g, 10 + g], radius=3, fill=2)
    d.line([x + 3, 10 + g, x + 12, 10 + g], fill=3)            # ombre douce en bas
    d.polygon([(x + 4, 11 + g), (x + 7, 11 + g), (x + 3, 15)], fill=1)
    d.polygon([(x + 5, 11 + g), (x + 6, 11 + g), (x + 4, 13)], fill=2)


def main():
    img = Image.new("P", (16 * N, 16), 0)
    flat = []
    for c in PAL:
        flat += list(c)
    img.putpalette(flat)
    d = ImageDraw.Draw(img)
    for k, grand in ((0, False), (6, True)):        # « ! »
        x = k * 16
        bulle(d, x, grand)
        d.rectangle([x + 7, 3, x + 8, 7], fill=4)
        d.rectangle([x + 7, 9 - (0 if grand else 0), x + 8, 9], fill=4)
    for k, grand in ((1, False), (7, True)):        # « ? »
        x = k * 16
        bulle(d, x, grand)
        d.line([x + 6, 4, x + 7, 3], fill=5)
        d.line([x + 7, 3, x + 9, 3], fill=5)
        d.point([(x + 10, 4), (x + 10, 5), (x + 9, 6), (x + 8, 7)], fill=5)
        d.point([(x + 8, 9)], fill=5)
    x = 2 * 16                                       # « … »
    bulle(d, x)
    for i in range(3):
        d.rectangle([x + 4 + i * 3, 6, x + 5 + i * 3, 7], fill=6)
    x = 3 * 16                                       # « ♪ »
    bulle(d, x)
    d.rectangle([x + 9, 3, x + 9, 7], fill=7)
    d.line([x + 9, 3, x + 11, 4], fill=7)
    d.rectangle([x + 6, 7, x + 8, 8], fill=7)
    d.point([(x + 7, 6)], fill=7)
    x = 4 * 16                                       # colère : veine en croix
    for (a, b) in (((x + 4, 3), (x + 7, 6)), ((x + 12, 3), (x + 9, 6)),
                   ((x + 4, 12), (x + 7, 9)), ((x + 12, 12), (x + 9, 9))):
        d.line([a, b], fill=1, width=3)
        d.line([a, b], fill=4, width=1)
    x = 5 * 16                                       # goutte de sueur
    d.polygon([(x + 8, 2), (x + 12, 9), (x + 11, 12), (x + 8, 13), (x + 5, 12), (x + 4, 9)], fill=1)
    d.polygon([(x + 8, 4), (x + 11, 9), (x + 10, 11), (x + 8, 12), (x + 6, 11), (x + 5, 9)], fill=8)
    d.point([(x + 7, 9), (x + 7, 10)], fill=2)
    # particules d'ambiance (dessinées au centre de la case 16x16)
    x = 8 * 16                                       # poussière
    d.point([(x + 7, 7), (x + 8, 7), (x + 7, 8)], fill=3)
    d.point([(x + 8, 8)], fill=2)
    x = 9 * 16                                       # luciole
    d.point([(x + 7, 6), (x + 6, 7), (x + 8, 7), (x + 7, 8)], fill=12)
    d.point([(x + 7, 7)], fill=11)
    x = 10 * 16                                      # pétale
    d.point([(x + 6, 7), (x + 7, 7), (x + 7, 8), (x + 8, 8)], fill=13)
    d.point([(x + 6, 8)], fill=9)
    x = 11 * 16                                      # lumière d'âme
    d.point([(x + 7, 6), (x + 6, 7), (x + 8, 7), (x + 7, 8)], fill=15)
    d.point([(x + 7, 7)], fill=14)
    img.save(os.path.join(RACINE, "graphismes", "bulles16.png"))


if __name__ == "__main__":
    main()
