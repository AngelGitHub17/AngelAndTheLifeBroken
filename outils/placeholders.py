#!/usr/bin/env python3
"""Crée les graphismes PROVISOIRES (carrés et formes simples).

Ces images ne sont que des repères techniques : elles seront remplacées par
les vrais personnages et décors une fois que DidiKaria les aura validés.
Le script n'écrase jamais une image existante (sauf avec --force).

Règles des images (pour quiconque les redessine) :
  - PNG en mode palette (indexé), 16 couleurs maximum ;
  - la couleur n°0 de la palette = transparent ;
  - tuiles.png   : bande de blocs 16x16 (une tuile par bloc, de gauche à droite) ;
  - sprites16.png: bande de sprites 16x16 ;
  - sprites32.png: bande de sprites 32x32 (combat).
"""
import os
import sys
from PIL import Image, ImageDraw

ICI = os.path.dirname(os.path.abspath(__file__))
GFX = os.path.join(ICI, "..", "graphismes")

# Palette commune (index: (r, g, b)). 0 = transparent (magenta par convention).
PAL = [
    (255, 0, 255),   # 0 transparent
    (16, 16, 24),    # 1 contour
    (72, 160, 64),   # 2 herbe
    (96, 192, 80),   # 3 herbe claire
    (120, 112, 104), # 4 pierre
    (168, 160, 150), # 5 pierre claire
    (200, 176, 128), # 6 sol
    (224, 204, 160), # 7 sol clair
    (200, 48, 48),   # 8 rouge
    (240, 208, 64),  # 9 jaune
    (64, 96, 200),   # 10 bleu
    (120, 72, 40),   # 11 bois
    (240, 240, 240), # 12 blanc
    (232, 184, 152), # 13 peau
    (120, 56, 152),  # 14 violet
    (56, 40, 72),    # 15 violet sombre
]


def nouvelle(w, h):
    img = Image.new("P", (w, h), 0)
    flat = []
    for c in PAL:
        flat.extend(c)
    img.putpalette(flat + [0] * (768 - len(flat)))
    return img


def tuiles():
    # 0 herbe, 1 mur, 2 sol, 3 interrupteur éteint, 4 interrupteur allumé,
    # 5 porte fermée, 6 porte ouverte, 7 sol d'arène
    n = 8
    img = nouvelle(16 * n, 16)
    d = ImageDraw.Draw(img)

    def bloc(i):
        return i * 16

    # herbe
    x = bloc(0)
    d.rectangle([x, 0, x + 15, 15], fill=2)
    for (a, b) in [(3, 4), (10, 2), (6, 11), (13, 9), (1, 13)]:
        d.point([(x + a, b), (x + a + 1, b - 1)], fill=3)
    # mur
    x = bloc(1)
    d.rectangle([x, 0, x + 15, 15], fill=4)
    for y in (0, 8):
        d.line([x, y, x + 15, y], fill=1)
    d.line([x + 8, 0, x + 8, 7], fill=1)
    d.line([x + 3, 8, x + 3, 15], fill=1)
    d.line([x + 12, 8, x + 12, 15], fill=1)
    d.line([x, 1, x + 7, 1], fill=5)
    d.line([x + 9, 1, x + 15, 1], fill=5)
    d.line([x, 9, x + 15, 9], fill=5)
    # sol
    x = bloc(2)
    d.rectangle([x, 0, x + 15, 15], fill=6)
    d.point([(x + 4, 4), (x + 11, 7), (x + 7, 12)], fill=7)
    # interrupteurs (sur herbe)
    for i, coul in ((3, 8), (4, 9)):
        x = bloc(i)
        d.rectangle([x, 0, x + 15, 15], fill=2)
        d.rectangle([x + 2, 2, x + 13, 13], fill=1)
        d.rectangle([x + 3, 3, x + 12, 12], fill=5)
        d.ellipse([x + 5, 5, x + 10, 10], fill=coul)
    # porte fermée
    x = bloc(5)
    d.rectangle([x, 0, x + 15, 15], fill=4)
    d.rectangle([x + 1, 0, x + 14, 15], fill=11)
    d.line([x + 7, 0, x + 7, 15], fill=1)
    d.point([(x + 5, 8), (x + 10, 8)], fill=9)
    # porte ouverte
    x = bloc(6)
    d.rectangle([x, 0, x + 15, 15], fill=6)
    d.line([x, 0, x, 15], fill=11)
    d.line([x + 15, 0, x + 15, 15], fill=11)
    # sol d'arène
    x = bloc(7)
    d.rectangle([x, 0, x + 15, 15], fill=15)
    d.line([x, 15, x + 15, 15], fill=14)
    d.line([x + 15, 0, x + 15, 15], fill=14)
    img.save(os.path.join(GFX, "tuiles.png"))


def bonhomme(d, x, corps, dos=False, profil=False):
    # tête
    d.rectangle([x + 4, 1, x + 11, 7], fill=1)
    d.rectangle([x + 5, 2, x + 10, 6], fill=13 if not dos else 11)
    if not dos:
        if profil:
            d.point([(x + 9, 4)], fill=1)
        else:
            d.point([(x + 6, 4), (x + 9, 4)], fill=1)
    # corps
    d.rectangle([x + 3, 8, x + 12, 13], fill=1)
    d.rectangle([x + 4, 9, x + 11, 12], fill=corps)
    # pieds
    d.rectangle([x + 4, 14, x + 6, 15], fill=1)
    d.rectangle([x + 9, 14, x + 11, 15], fill=1)


def sprites16():
    # 0 héros face, 1 héros dos, 2 héros profil (droite), 3 PNJ, 4 ennemi
    img = nouvelle(16 * 5, 16)
    d = ImageDraw.Draw(img)
    bonhomme(d, 0, 10)
    bonhomme(d, 16, 10, dos=True)
    bonhomme(d, 32, 10, profil=True)
    bonhomme(d, 48, 9)
    x = 64
    d.ellipse([x + 1, 3, x + 14, 15], fill=1)
    d.ellipse([x + 2, 4, x + 13, 14], fill=14)
    d.point([(x + 5, 8), (x + 10, 8)], fill=12)
    img.save(os.path.join(GFX, "sprites16.png"))


def sprites32():
    # 0 héros (combat), 1 ennemi (combat)
    img = nouvelle(64, 32)
    d = ImageDraw.Draw(img)
    # héros : version agrandie du bonhomme
    petit = nouvelle(16, 16)
    bonhomme(ImageDraw.Draw(petit), 0, 10, profil=True)
    img.paste(petit.resize((32, 32), Image.NEAREST), (0, 0))
    x = 32
    d.ellipse([x + 2, 6, x + 29, 31], fill=1)
    d.ellipse([x + 4, 8, x + 27, 29], fill=14)
    d.ellipse([x + 8, 14, x + 13, 19], fill=12)
    d.ellipse([x + 18, 14, x + 23, 19], fill=12)
    d.point([(x + 10, 16), (x + 20, 16)], fill=1)
    img.save(os.path.join(GFX, "sprites32.png"))


def main():
    os.makedirs(GFX, exist_ok=True)
    force = "--force" in sys.argv
    for nom, f in (("sprites16.png", sprites16),
                   ("sprites32.png", sprites32)):
        if force or not os.path.exists(os.path.join(GFX, nom)):
            f()
            print("créé :", nom)
        else:
            print("conservé (déjà existant) :", nom)


if __name__ == "__main__":
    main()
