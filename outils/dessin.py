#!/usr/bin/env python3
"""Petite bibliothèque de dessin « vectoriel » pour les portraits et les cinématiques.

Tout est dessiné en grand (sur-échantillonné) puis réduit, ce qui donne des traits
lisses et des dégradés fins une fois sur l'écran de la DS. Les coordonnées sont
données en « unités » ; une unité vaut `k` pixels sur la grande toile.
"""
import math
import random
from PIL import Image, ImageDraw, ImageFilter, ImageChops

CONTOUR = (34, 24, 36)


def melange(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def assombrir(c, k=0.75):
    return tuple(int(v * k) for v in c[:3])


def eclaircir(c, k=0.35):
    return tuple(int(v + (255 - v) * k) for v in c[:3])


def teinter(c, t, k):
    """Rapproche la couleur c de la teinte t (ombres colorées)."""
    return melange(c, t, k)


# --------------------------------------------------------------------------
# Courbes
# --------------------------------------------------------------------------
def bez(p0, p1, p2, p3, n=16):
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        x = u * u * u * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t * t * t * p3[0]
        y = u * u * u * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t * t * t * p3[1]
        pts.append((x, y))
    return pts


def chemin(*segments, n=16):
    """Suite de segments de Bézier cubiques : chemin((p0,c1,c2,p1), (p1,c3,c4,p2), ...)."""
    pts = []
    for s in segments:
        b = bez(*s, n=n)
        pts += b if not pts else b[1:]
    return pts


def lisse(points, n=8, tension=0.5):
    """Courbe lisse passant par tous les points (Catmull-Rom), fermée."""
    pts = []
    m = len(points)
    for i in range(m):
        p0, p1, p2, p3 = points[i - 1], points[i], points[(i + 1) % m], points[(i + 2) % m]
        c1 = (p1[0] + (p2[0] - p0[0]) * tension / 3, p1[1] + (p2[1] - p0[1]) * tension / 3)
        c2 = (p2[0] - (p3[0] - p1[0]) * tension / 3, p2[1] - (p3[1] - p1[1]) * tension / 3)
        pts += bez(p1, c1, c2, p2, n)[:-1]
    return pts


def lisse_ouvert(points, n=8, tension=0.5):
    pts = []
    m = len(points)
    for i in range(m - 1):
        p0 = points[max(i - 1, 0)]
        p1, p2 = points[i], points[i + 1]
        p3 = points[min(i + 2, m - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) * tension / 3, p1[1] + (p2[1] - p0[1]) * tension / 3)
        c2 = (p2[0] - (p3[0] - p1[0]) * tension / 3, p2[1] - (p3[1] - p1[1]) * tension / 3)
        b = bez(p1, c1, c2, p2, n)
        pts += b if not pts else b[1:]
    return pts


def ellipse_pts(cx, cy, rx, ry, n=40, a0=0.0, a1=2 * math.pi, rot=0.0):
    pts = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        x, y = rx * math.cos(a), ry * math.sin(a)
        pts.append((cx + x * math.cos(rot) - y * math.sin(rot),
                    cy + x * math.sin(rot) + y * math.cos(rot)))
    return pts


def meche(rx, ry, tx, ty, largeur, courbe=0.0, n=10):
    """Polygone d'une mèche de cheveux : racine (rx, ry) large, pointe (tx, ty) fine.
    courbe : décalage latéral du milieu (mèche arquée)."""
    dx, dy = tx - rx, ty - ry
    lg = math.hypot(dx, dy) or 1
    nx, ny = -dy / lg, dx / lg
    mx, my = (rx + tx) / 2 + nx * courbe, (ry + ty) / 2 + ny * courbe
    w = largeur / 2
    g = [(rx + nx * w, ry + ny * w), (mx + nx * w * 0.7, my + ny * w * 0.7), (tx, ty)]
    d = [(tx, ty), (mx - nx * w * 0.6, my - ny * w * 0.6), (rx - nx * w, ry - ny * w)]
    return lisse_ouvert(g, n) + lisse_ouvert(d, n)[1:]


# --------------------------------------------------------------------------
# Toile
# --------------------------------------------------------------------------
class Toile:
    def __init__(self, w, h, k=4, fond=(0, 0, 0, 0)):
        self.w, self.h, self.k = w, h, k
        self.img = Image.new("RGBA", (int(w * k), int(h * k)), fond)

    def P(self, pts):
        return [(x * self.k, y * self.k) for (x, y) in pts]

    # ---- masques ----
    def masque(self, pts):
        m = Image.new("L", self.img.size, 0)
        ImageDraw.Draw(m).polygon(self.P(pts), fill=255)
        return m

    def masque_vide(self):
        return Image.new("L", self.img.size, 0)

    @staticmethod
    def union(*ms):
        r = ms[0]
        for m in ms[1:]:
            r = ImageChops.lighter(r, m)
        return r

    @staticmethod
    def inter(a, b):
        return ImageChops.multiply(a, b)

    @staticmethod
    def moins(a, b):
        return ImageChops.subtract(a, b)

    # ---- couches de couleur ----
    def couche_unie(self, c):
        return Image.new("RGBA", self.img.size, tuple(c[:3]) + (255,))

    def couche_degrade(self, c0, c1, y0, y1, x0=None, x1=None):
        """Dégradé vertical (ou oblique si x0/x1 donnés) de c0 à c1."""
        W, H = self.img.size
        g = Image.new("RGBA", (W, H))
        if x0 is None:
            col = Image.new("RGBA", (1, H))
            for y in range(H):
                t = (y / self.k - y0) / ((y1 - y0) or 1)
                col.putpixel((0, y), melange(c0, c1, t) + (255,))
            return col.resize((W, H))
        # oblique : on calcule sur une petite grille puis on agrandit
        sw, sh = max(2, W // 8), max(2, H // 8)
        petit = Image.new("RGBA", (sw, sh))
        ax, ay, bx, by = x0, y0, x1, y1
        L2 = (bx - ax) ** 2 + (by - ay) ** 2 or 1
        for j in range(sh):
            for i in range(sw):
                px, py = (i + 0.5) * W / sw / self.k, (j + 0.5) * H / sh / self.k
                t = ((px - ax) * (bx - ax) + (py - ay) * (by - ay)) / L2
                petit.putpixel((i, j), melange(c0, c1, t) + (255,))
        return petit.resize((W, H), Image.BILINEAR)

    def couche_radiale(self, c0, c1, cx, cy, r):
        W, H = self.img.size
        sw, sh = max(2, W // 6), max(2, H // 6)
        petit = Image.new("RGBA", (sw, sh))
        for j in range(sh):
            for i in range(sw):
                px, py = (i + 0.5) * W / sw / self.k, (j + 0.5) * H / sh / self.k
                t = math.hypot(px - cx, py - cy) / r
                petit.putpixel((i, j), melange(c0, c1, t) + (255,))
        return petit.resize((W, H), Image.BILINEAR)

    def poser(self, couche, masque, opacite=1.0):
        if opacite < 1:
            masque = masque.point(lambda v: int(v * opacite))
        self.img.paste(couche, (0, 0), masque)

    # ---- formes ----
    def forme(self, pts, couleur=None, couche=None, contour=CONTOUR, ep=1.0, clip=None,
              opacite=1.0):
        m = self.masque(pts)
        if clip is not None:
            m = self.inter(m, clip)
        if couche is None and couleur is not None:
            couche = self.couche_unie(couleur)
        if couche is not None:
            self.poser(couche, m, opacite)
        if contour is not None and ep > 0:
            self.trait(pts + [pts[0]], contour, ep, clip=clip)
        return m

    def trait(self, pts, couleur, ep=1.0, clip=None, opacite=1.0):
        if clip is None and opacite >= 1:
            d = ImageDraw.Draw(self.img)
            d.line(self.P(pts), fill=tuple(couleur[:3]) + (255,), width=max(1, int(ep * self.k)),
                   joint="curve")
            r = ep * self.k / 2
            for (x, y) in (self.P(pts)[0], self.P(pts)[-1]):
                d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(couleur[:3]) + (255,))
            return
        m = self.masque_vide()
        ImageDraw.Draw(m).line(self.P(pts), fill=255, width=max(1, int(ep * self.k)), joint="curve")
        if clip is not None:
            m = self.inter(m, clip)
        self.poser(self.couche_unie(couleur), m, opacite)

    def trait_effile(self, pts, couleur, ep0, ep1, clip=None, opacite=1.0):
        """Trait dont l'épaisseur varie de ep0 à ep1 (cils, mèches, plis)."""
        g, d = [], []
        n = len(pts)
        for i, (x, y) in enumerate(pts):
            a = pts[max(i - 1, 0)]
            b = pts[min(i + 1, n - 1)]
            dx, dy = b[0] - a[0], b[1] - a[1]
            lg = math.hypot(dx, dy) or 1
            e = (ep0 + (ep1 - ep0) * i / max(1, n - 1)) / 2
            g.append((x - dy / lg * e, y + dx / lg * e))
            d.append((x + dy / lg * e, y - dx / lg * e))
        self.forme(g + d[::-1], couleur, contour=None, clip=clip, opacite=opacite)

    def ellipse(self, cx, cy, rx, ry, couleur=None, couche=None, contour=CONTOUR, ep=1.0,
                clip=None, rot=0.0, opacite=1.0):
        return self.forme(ellipse_pts(cx, cy, rx, ry, 48, rot=rot)[:-1], couleur, couche,
                          contour, ep, clip, opacite)

    def lueur(self, pts_ou_masque, couleur, rayon, force=1.0):
        """Halo lumineux additif (magie, éclat des yeux, lumière)."""
        m = pts_ou_masque if isinstance(pts_ou_masque, Image.Image) else self.masque(pts_ou_masque)
        m = m.filter(ImageFilter.GaussianBlur(rayon * self.k))
        if force != 1.0:
            m = m.point(lambda v: min(255, int(v * force)))
        c = Image.new("RGB", self.img.size, tuple(couleur[:3]))
        add = Image.composite(c, Image.new("RGB", self.img.size, (0, 0, 0)), m)
        rgb = ImageChops.add(self.img.convert("RGB"), add)
        a = self.img.getchannel("A")
        self.img = rgb.convert("RGBA")
        self.img.putalpha(a)

    def contour_masque(self, m, couleur=CONTOUR, ep=1.0, opacite=1.0):
        """Trace le bord extérieur d'une forme quelconque (masque) : contour net d'une
        masse de cheveux faite de nombreuses mèches qui se chevauchent."""
        n = max(3, int(ep * self.k) | 1)
        bord = ImageChops.subtract(m.filter(ImageFilter.MaxFilter(n)), m)
        self.poser(self.couche_unie(couleur), bord, opacite)

    def flou_couche(self, pts, couleur, rayon, opacite=1.0, clip=None):
        """Tache douce (joues, ombres portées, brume)."""
        m = self.masque(pts).filter(ImageFilter.GaussianBlur(rayon * self.k))
        if clip is not None:
            m = self.inter(m, clip)
        self.poser(self.couche_unie(couleur), m, opacite)

    def grain(self, force=6, graine=1, masque=None):
        """Léger grain de texture (pierre, tissu), déterministe."""
        rnd = random.Random(graine)
        W, H = self.img.size
        sw, sh = W // self.k, H // self.k
        n = Image.new("L", (sw, sh))
        n.putdata([128 + rnd.randint(-force, force) for _ in range(sw * sh)])
        n = n.resize((W, H), Image.NEAREST).convert("RGB")
        base = self.img.convert("RGB")
        r = ImageChops.add(ImageChops.subtract(base, Image.new("RGB", (W, H), (128,) * 3)), n) \
            if False else Image.blend(base, ImageChops.overlay(base, n), 0.5)
        a = self.img.getchannel("A")
        if masque is not None:
            base.paste(r, (0, 0), masque)
            r = base
        self.img = r.convert("RGBA")
        self.img.putalpha(a)

    def reduire(self, w=None, h=None):
        w = w or self.w
        h = h or self.h
        return self.img.resize((int(w), int(h)), Image.LANCZOS)
