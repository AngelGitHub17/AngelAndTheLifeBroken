#!/usr/bin/env python3
"""Version 3DS : donne du volume aux tuiles de la version DS.

Chaque tuile 16x16 de graphismes/decors.png est classée d'après son nom : sol, eau (plus basse), mur (élevé), dessus de mur,
objet à redresser, bloc... Pour un objet, on retire le sol sur lequel il est dessiné (outils/decors.py part toujours d'une copie du sol) :
ce qui reste est l'objet, sur fond transparent. Les tuiles sont doublées (32x32) avec Scale2x, qui garde les traits nets.
Écrit 3ds/romfs/tuiles.bin et 3ds/source/gen/tuiles3d.[ch].
"""
import os
import re
import sys

import numpy as np
from PIL import Image

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CL = ["SOL", "BAS", "BORD", "MUR", "DESSUS", "OBJET", "BLOC", "PLAT", "HAUT", "PORTE", "MEUBLE", "RIEN"]
SOL = r"SOL|DALLES?|CHEMIN|HERBE|HERBES|PAVE|SABLE|TAPIS|PARQUET|MARBRE|PLANCHER|PLANCHES|CARRELAGE|GRAVIER|NEIGE|GLACE|MOUSSE|TERRE|ARENE|PONT|PASSERELLE|PASSAGE|R[VCM]_[HB][GD]|MARQUE|PLAQUE$|RUNE|INTER|RAIL|ZONE|FLEURS?$|FISSURE|OMBRE$|VENT|COURANT|VIOLET|BLANC$|CELLULE|PISTE|ALLEE|PAS_[EA]|PAS|CROIX|ESCALIER|TUYAU_SOL|PLEIN|SOMBRE|LUMIERE|NOIR$|REGARD|PETALES|CONFETTIS|CAILLOUX|ECLATS|MOUVANT|RAYON|LASER|ARC_|FELURE|DUNE|DAMIER$|FEUILLES|PRE$|CANAL_|PASSE$|PONTON$|TRAITS_|BULLES|TOILE|TOLE|LUCIOLES|ETINCELLES|CIBLE|FROID|LIGNE|LEV_|MUET|PAGES|OS$|FRESQUE|TRACES|TETE|BARQUE_OK|CABLES|ASSISE|MARAIS|FOSSE_|NID|ALLUMEE|ETEINTE|MIROIR_SOL|SOL_"
BAS = r"VIDE|EAU|MER|NUAGES?$|CIEL|LAVE|COULEE|ABIME|RAVIN|BRUME|FOSSE|CANAL|CASCADE|SOURCE_VIVE|PONTON_BAS|BARQUE_SEC|FALAISE_BAS|NENUPHAR"
MUR = r"MUR(?!_DESSUS)|FACE|BOIS$|BOIS_FENETRE|FENETRE|CRENEAU|HUBLOT|PORTILLON|TRAITS|TABLEAU_PEINT|CHEMINEE|HERSE|BRECHE|FRAGMENT_MUR|MAISON_FEN"
PORTE = r"PORTE(?!_)|PORTE_|PORTES|PORTAIL"
BLOC = r"CAISSE|CAISSES|BLOC|CASIERS|MALLE|COFFRE|ENCLUME|BAC$|CARTON|GLACON|BALLOT|DE_JEU|SUCRE"
MEUBLE = r"ETAGERE|ARMOIRE|LIVRES|VITRINE|BUFFET|REGISTRES|DOSSIERS|RATELIER|FOYER|FOUR$|FOURNEAU|COIFFEUSE|PORTANT|ORGUE|MACHINE|CONSOLE|FIOLES|PILE$|ETABLI|COMPTOIR|CHAUDIERE|PAILLASSE|DECOR$|HORLOGE|PENDULE"
PLAT = r"LIT|COUCHETTE|BAIGNOIRE|FONTAINE|COUSSIN|NAPPE|LIT_SOIN|PUITS_|DIVAN_|BASSIN|HAMAC|TISSU"
# v0.71 : les formes. Rond : un terrain aux coins arrondis. Planche : un pont, plat et mince. Cube : la même image sur toutes les faces.
ROND = r"SOL|DALLE|CHEMIN|HERBE|PAVE|SABLE|GRAVIER|NEIGE|GLACE|MOUSSE|TERRE|FLEUR|CAILLOUX|DUNE|FEUILLES|PRE$|PETALES|FISSURE|MARAIS|MOUVANT|BLANC|PAGES|CONFETTIS|OS$|TRACES"
PLANCHE = r"PONT|PLANCH|PASSERELLE|PASSAGE|RAIL|PONTON|LEV_"
CUBE = r"CAISSE(?!S)|BLOC$|DE_JEU|SUCRE|BALLOT"
ORGANIQUE = {"S", "L", "I", "BB", "RO", "LM", "MI", "O", "X", "A", "J", "W", "K", "F"}      # haies, roches, glace : des masses arrondies


# les noms trompeurs (vérifiés sur toutes les cartes : on marche dessus, ou au contraire c'est de l'eau)
FORCE = {**{x: "SOL" for x in "G_BOIS_1 G_BOIS_2 I_TEMPLE Y_GRILLE G_TISSU H_GRILLE L_VASE F_LAVE_FIGEE S_EAU_GRISE C_NENUPHAR BB_BRUME_1 BB_BRUME_2 C_BRUME".split()}, "C_MARAIS": "BAS", "BARRIERE_BRISEE": "SOL", "RO_TAPISSERIE_M": "OBJET"}


def classe(nom):
    if nom in FORCE: return FORCE[nom], re.sub(r"^[A-Z]{1,2}_", "", nom)
    m = re.match(r"^([A-Z][A-Z0-9]{0,2})_(.+)$", nom)
    r = m[2] if m and not re.match(r"^(SOL|MUR|LIT|PONT|PAS|LEV|ARC|POIDS|BAC|OS|DE)_", nom) else nom
    r = re.sub(r"_(M|N|\d+)$", "", r); r = re.sub(r"_(M|N|\d+)$", "", r)
    if r in ("VIDE",) and nom == "VIDE": return "RIEN", r
    if re.match(r"MUR_DESSUS$|DESSUS$|TOIT", r): return "DESSUS", r
    if re.match(r"(BORD|FALAISE)", r): return "BORD", r
    if re.match(r"(%s)" % BAS, r) and not re.match(r"CIEL_CARTE|VIDE_", r): return "BAS", r
    if re.search(r"_HAUT$|^HAUT$|MOULIN_H|MOULIN_T_H|_GH$|_DH$", r): return "HAUT", r
    if re.match(r"(%s)" % PORTE, r): return "PORTE", r
    if re.match(r"(%s)" % MUR, r): return "MUR", r
    if re.match(r"(%s)" % BLOC, r): return "BLOC", r
    if re.match(r"(%s)" % MEUBLE, r): return "MEUBLE", r
    if re.match(r"(%s)(_|$)" % PLAT, r): return "PLAT", r
    if re.match(r"(%s)" % SOL, r): return "SOL", r
    return "OBJET", r


LUEUR = r"TORCHE|LANTERNE|LAMPE|FANAL|LAMPION|BRASERO|FEU$|FOYER|FOUR|CRISTAL|BOUGIE|VEILLEUSE|LAMPADAIRE|REVERBERE|CHANDELIER|TORCHERE|FOURNEAU|FORGE|CHEMINEE|LAVE|LUCIOLES|CREUSET|MUR_TORCHE|MUR_LANTERNE|MUR_APPLIQUE|PORTAIL_ACTIF|ORBE|TESLA|ON$|ALLUME|GRANDE_LAMPE|COULEE|ETOILE_TOMBEE|MEDUSE"


# v0.72 : ces objets-là ont un vrai modèle en 3D (3ds/source/rendu.c) ; leur tuile ne donne plus que les couleurs
MODELES = ["AUCUN", "GEMME", "COLONNE", "TONNEAU", "COFFRE", "OUVERT", "CAISSE", "GRILLE", "JARRE"]


def modele(nom, r):
    if nom in ("CRISTAL", "Y_CRISTAL"): return 1
    if re.match(r"COLONNE|PILIER", r): return 2
    if r == "TONNEAU": return 3
    if r == "COFFRE_OUVERT": return 5
    if re.match(r"COFFRE|MALLE", r): return 4
    if re.match(r"CAISSE", r): return 6
    if nom in ("GRILLE", "AM_GRILLE", "AM_GRILLE_B", "GT_GRILLE", "GT_GRILLE_M", "BARRIERE", "AM_BARRIERE"): return 7
    return 8 if re.match(r"JARRE|URNE", r) else 0


def nettoyer(a, sol):
    """Retire ce qui reste du sol : depuis le bord ou un trou, on enlève les pixels aux couleurs du sol, puis les miettes isolées."""
    h, w = a.shape[:2]; pal = {tuple(c) for c in sol.reshape(-1, 3).tolist()}; op = a[..., 3] > 0; vu = np.zeros((h, w), bool); g = []
    for y in range(h):
        for x in range(w):
            if op[y, x] and not vu[y, x]:
                p = [(y, x)]; vu[y, x] = True; c = []
                while p:
                    j, i = p.pop(); c.append((j, i))
                    for q, r in ((j - 1, i), (j + 1, i), (j, i - 1), (j, i + 1)):
                        if 0 <= q < h and 0 <= r < w and op[q, r] and not vu[q, r]: vu[q, r] = True; p.append((q, r))
                g.append(c)
    m = max((len(c) for c in g), default=0)
    for c in g:
        if len(c) < m and len(c) <= 40 and all(tuple(a[j, i, :3].tolist()) in pal for j, i in c):
            for j, i in c: a[j, i] = 0


def du_bord(e):
    """Garde seulement les zones de e qui touchent le bord de la tuile."""
    h, w = e.shape; b = np.zeros_like(e); p = [(j, i) for j in range(h) for i in range(w) if e[j, i] and (j in (0, h - 1) or i in (0, w - 1))]
    for j, i in p: b[j, i] = True
    while p:
        j, i = p.pop()
        for q, r in ((j - 1, i), (j + 1, i), (j, i - 1), (j, i + 1)):
            if 0 <= q < h and 0 <= r < w and e[q, r] and not b[q, r]: b[q, r] = True; p.append((q, r))
    return b


def inonder(a, sol):
    """Quand le sol de la tuile n'existe pas tel quel : tout ce qui touche le bord avec les couleurs du sol s'en va."""
    h, w = a.shape[:2]; pal = {tuple(c) for c in sol.reshape(-1, 3).tolist()}; b = a.copy(); ok = lambda j, i: tuple(a[j, i, :3].tolist()) in pal      # noqa: E731
    p = [(j, i) for j in range(h) for i in range(w) if (j in (0, h - 1) or i in (0, w - 1)) and ok(j, i)]; vu = set(p)
    while p:
        j, i = p.pop(); b[j, i] = 0
        for q, r in ((j - 1, i), (j + 1, i), (j, i - 1), (j, i + 1)):
            if 0 <= q < h and 0 <= r < w and (q, r) not in vu and ok(q, r): vu.add((q, r)); p.append((q, r))
    return b


def scale2x(a):
    """a : (h, w, 4) ; EPX."""
    h, w = a.shape[:2]; p = np.pad(a, ((1, 1), (1, 1), (0, 0)), "edge"); C = p[1:-1, 1:-1]; A, B, L, D = p[:-2, 1:-1], p[1:-1, 2:], p[1:-1, :-2], p[2:, 1:-1]
    e = lambda x, y: (x == y).all(-1)                                              # noqa: E731
    o = np.zeros((h * 2, w * 2, 4), a.dtype)
    for (j, i), c, s in (((0, 0), e(L, A) & ~e(L, D) & ~e(A, B), A), ((0, 1), e(A, B) & ~e(A, L) & ~e(B, D), B), ((1, 0), e(D, L) & ~e(D, B) & ~e(L, A), L), ((1, 1), e(B, D) & ~e(B, A) & ~e(D, L), D)):
        o[j::2, i::2] = np.where(c[..., None], s, C)
    return o


def morton(n):
    r = [0] * 64
    for y in range(8):
        for x in range(8): r[sum(((x >> b & 1) << (2 * b)) | ((y >> b & 1) << (2 * b + 1)) for b in range(3))] = y * n + x
    return r


def main():
    noms = [l.strip()[2:] for l in open(R + "/graphismes/decors.txt") if l.strip()]
    im = np.array(Image.open(R + "/graphismes/decors.png").convert("RGB")); T = [im[:, 16 * i:16 * i + 16] for i in range(len(noms))]
    # l'ordre de la version 3DS : les tuiles communes, puis chaque banque à la suite (comme les numéros du jeu : 155 + rang dans la banque)
    B = [l.split() for l in open(R + "/graphismes/decors_banques.txt") if l.strip()]; de = {x[2:] for l in B for x in l[1:]}
    ordre_ = [i for i, x in enumerate(noms) if x not in de]; communes = len(ordre_); ou = {x: i for i, x in enumerate(noms)}; debuts = []
    for l in B: debuts.append(len(ordre_)); ordre_ += [ou[x[2:]] for x in l[1:]]
    noms = [noms[i] for i in ordre_]; T = [T[i] for i in ordre_]
    n = len(noms); C = [classe(x) for x in noms]; pre = [(re.match(r"^([A-Z][A-Z0-9]{0,2})_", x) or [None, ""])[1] for x in noms]
    vrai = {p for p in pre if sum(q == p for q in pre) >= 6}; pre = [p if p in vrai else "" for p in pre]
    sols = [i for i in range(n) if C[i][0] == "SOL" and re.match(r"SOL|DALLE|HERBE|PAVE|PARQUET|MARBRE|SABLE|CARRELAGE|NEIGE|TERRE|PLANCHER|GRAVIER|MOUSSE|GLACE|PRE|CHEMIN|EAU|TOLE", C[i][1])]
    bas = [i for i in range(n) if C[i][0] == "BAS"]; tops = {pre[i]: i for i in reversed(range(n)) if C[i][0] == "DESSUS"}
    out, info = [], []
    for i in range(n):
        c, r = C[i]; t = T[i]; a = np.dstack([t, np.full((16, 16), 255, np.uint8)]).copy(); comp = -1
        if c in ("OBJET", "HAUT", "PORTE", "BLOC", "MEUBLE", "PLAT", "BORD", "MUR", "DESSUS"):
            cand = [k for k in (sols + bas) if pre[k] in (pre[i], "") and k != i]; best = (0, -1)
            for k in cand:
                e = (T[k] == t).all(-1); s = int(e.sum()) + (3 if pre[k] == pre[i] else 0)
                if s > best[0]: best = (s, k)
            if c in ("OBJET", "HAUT", "PLAT", "BLOC", "MEUBLE", "PORTE") and best[0] >= 26:
                comp = best[1]; e = (T[comp] == t).all(-1)
                # le sol : ce qui touche le bord de la tuile par le sol, plus les trous à l'intérieur
                if c in ("MEUBLE", "BLOC", "PLAT"): e = du_bord(e)          # une étagère n'a pas de trous
                if re.match(r"ETAGERE|LIVRES|REGISTRES|ARMOIRE", r): e[:] = False
                a[e] = (0, 0, 0, 0)
                for q in range(4):                     # les restes du bord de la dalle : un trait d'un pixel qui ne touche rien
                    v = np.rot90(a, q); v[(v[:, 0, 3] > 0) & (v[:, 1, 3] == 0), 0] = 0
                if c in ("OBJET", "HAUT", "PORTE"): nettoyer(a, T[comp])
            elif best[1] >= 0: comp = best[1]
            if noms[i] == "STATUE":                                                  # posée sur des pavés de la même couleur qu'elle : on garde ce qui est clair, au milieu
                l = t.astype(int).sum(-1) > 390; l[:, :4] = l[:, 12:] = False; a = np.dstack([t, np.zeros((16, 16), np.uint8)]); k = [np.nonzero(q)[0] for q in l]
                for y, q in enumerate(k):
                    if len(q): a[y, q.min():q.max() + 1, 3] = 255
            elif r == "STATUE" and comp >= 0:
                b = inonder(np.where(a[..., 3:] > 0, a, np.dstack([T[comp], np.zeros((16, 16), np.uint8)])), T[comp]); nettoyer(b, T[comp]); a = b if (b[..., 3] > 0).sum() > 40 else a
            if c in ("OBJET", "HAUT") and (a[..., 3] == 0).sum() < 26 and comp >= 0:
                b = max((inonder(a, T[k]) for k in sorted(cand, key=lambda k: -int((T[k] == t).all(-1).sum()))[:6]), key=lambda b: int((b[..., 3] == 0).sum()))
                if 26 <= (b[..., 3] == 0).sum() < 190: a = b
            if c == "OBJET" and (a[..., 3] == 0).sum() < 26: c = "MEUBLE"
            if c == "OBJET" and (a[..., 3] > 0).any():                             # trois fois rien, ou tout plat : un dessin sur le sol
                yy = np.nonzero((a[..., 3] > 0).any(1))[0]
                if yy.max() - yy.min() < 4 or (a[..., 3] > 0).sum() < 14: c = "SOL"; a[..., :3] = t; a[..., 3] = 255
            if c in ("MEUBLE", "BLOC", "PLAT"):                                     # une vraie boîte, ou un objet découpé ?
                o = a[..., 3] > 0; yy, xx = np.nonzero(o); plein = o.sum() / max(1, (yy.max() - yy.min() + 1) * (xx.max() - xx.min() + 1))
                if plein < (.86 if c != "PLAT" else .7) and "FONTAINE" not in r: c = "OBJET"
        if c == "DESSUS":                                                         # le dessus d'un mur : presque uni, et jamais tout noir
            q = t.reshape(-1, 3).mean(0); raye = t.astype(float).mean((1, 2)).std() > 9; a[..., :3] = np.clip(q + (t - q) * (0 if raye and pre[i] not in ORGANIQUE else .55) + 10, 0, 255).astype(np.uint8)
        if c == "SOL": a[..., :3] = np.clip(t.reshape(-1, 3).mean(0) + (t - t.reshape(-1, 3).mean(0)) * (.62 if not re.match(r"RUNE|INTER|PLAQUE|MARQUE|CIBLE|ZONE|LEV|R[VCM]_|RAIL|FISSURE|CROIX|PAS|LASER|RAYON|FLEUR", r) else .9), 0, 255).astype(np.uint8)
        if c in ("MUR", "DESSUS"): comp = tops.get(pre[i], tops.get("", -1)) if c == "MUR" else i
        if c == "BORD": comp = next((k for k in bas if pre[k] == pre[i]), next((k for k in bas if pre[k] == ""), -1))
        if noms[i] == "BUREAU": a[:3] = 0; a[:, 0] = 0; a[:, 15] = 0          # le parquet du haut a les couleurs du bureau
        big = scale2x(a); info.append((c, comp, r)); out.append(big)
    # sommet des objets : première ligne pleine (pour ne pas flotter) et couleur de lueur
    familles = {}; nc = 0; ordre = morton(32); data = bytearray(); lignes = []
    for i, b in enumerate(out):
        v = ((b[..., 0].astype(np.uint16) >> 3) << 11) | ((b[..., 1].astype(np.uint16) >> 3) << 6) | ((b[..., 2].astype(np.uint16) >> 3) << 1) | (b[..., 3] > 127)
        for by in range(4):
            for bx in range(4): data += v[by * 8:by * 8 + 8, bx * 8:bx * 8 + 8].reshape(-1)[morton(8)].astype("<u2").tobytes()
        c, comp, r = info[i]; al = b[..., 3] > 0; pied = int(np.nonzero(al.any(1))[0].max()) + 1 if al.any() else 32
        px = b[al][:, :3].astype(int) if al.any() else np.zeros((1, 3), int); moy = px.mean(0).astype(int); lum = 0
        if re.search(LUEUR, r) and not re.search(r"ETEINTE|OFF", r):
            q = px[px.sum(1).argsort()[-max(8, len(px) // 12):]].mean(0); lum = (int(q[0]) >> 3) | (int(q[1]) >> 3) << 5 | (int(q[2]) >> 3) << 10 | 0x8000
        yy, xx = np.nonzero(al) if al.any() else (np.array([0, 31]), np.array([0, 31])); x0, x1, y0, y1 = xx.min(), xx.max() + 1, yy.min(), yy.max() + 1
        cad = b[y0:y1, x0:x1]; f3 = lambda z: z[z[..., 3] > 0][:, :3].astype(int).mean(0).astype(int) if (z[..., 3] > 0).any() else moy      # noqa: E731
        dessus, cote = f3(cad[:4]), f3(np.concatenate([cad[:, :4], cad[:, -4:]], 1))
        mo = modele(noms[i], r)
        if mo:                                                                  # les couleurs du modèle : la matière, et le détail (chapiteau, cerclage, ferrure)
            z = T[i].astype(int); m = z[3:13, 5:11].reshape(-1, 3); m = m[m.sum(1).argsort()[len(m) // 3:]]; moy = m.mean(0).astype(int); h = z[:2, 4:12].reshape(-1, 3) if mo == 2 else z[3:13, 3:13].reshape(-1, 3); coul = lambda p: z.reshape(-1, 3)[p(z.reshape(-1, 3))].mean(0).astype(int) if p(z.reshape(-1, 3)).any() else moy      # noqa: E731
            if mo in (4, 5): moy = coul(lambda q: (q[:, 0] > q[:, 2] + 25) & (q.sum(1) > 150) & (q.sum(1) < 400))
            if mo == 1: moy = coul(lambda q: (q[:, 2] > q[:, 0] + 50) & (q[:, 2] > 150)); lum = (int(moy[0]) >> 3) | (int(moy[1]) >> 3) << 5 | (int(moy[2]) >> 3) << 10 | 0x8000
            dessus = (h[h.sum(1).argsort()[-24:]] if mo != 3 else h[h.sum(1).argsort()[:20]]).mean(0).astype(int); cote = z.reshape(-1, 3)[z.reshape(-1, 3).sum(1).argsort()[:40]].mean(0).astype(int)
        forme = (1 if c == "SOL" and re.match(r"(%s)" % ROND, r) and not re.match(r"(%s)" % PLANCHE, r) else 0) | (2 if c in ("MUR", "DESSUS") and pre[i] in ORGANIQUE and not r.startswith("TOIT") else 0) | (4 if re.match(r"(%s)" % CUBE, r) else 0) | (8 if "FONTAINE" in r else 0) | (16 if re.match(r"(%s)" % PLANCHE, r) else 0)
        fam = familles.setdefault((pre[i], re.sub(r"_.*", "", r)), len(familles)); nc += c != C[i][0]
        lignes.append("{%d,%d,%d,0x%04X,{%d,%d,%d},{%d,%d,%d},{%d,%d,%d},{%d,%d,%d,%d},%d,%d,%d}" % (CL.index(c), comp, pied, lum, *moy, *dessus, *cote, x0, y0, x1, y1, forme, fam, mo))
    os.makedirs(R + "/3ds/romfs", exist_ok=True); os.makedirs(R + "/3ds/source/gen", exist_ok=True)
    open(R + "/3ds/romfs/tuiles.bin", "wb").write(data)
    open(R + "/3ds/source/gen/tuiles3d.h", "w").write("// Généré par outils/tuiles3d.py — ne pas modifier\n#pragma once\nenum { " + ", ".join("V_" + c for c in CL) + " };\ntypedef struct { unsigned char classe; short sous; unsigned char pied; unsigned short lueur; unsigned char moy[3], dessus[3], cote[3], cadre[4], forme; unsigned short famille; unsigned char modele; } Tuile3D;\nenum { F_ROND = 1, F_ORGANIQUE = 2, F_CUBE = 4, F_FONTAINE = 8, F_PLANCHE = 16 };\nenum { " + ", ".join("M3_" + x for x in MODELES) + " };\n#define TUILES3D_NB %d\nextern const Tuile3D tuiles3d[TUILES3D_NB];\n#define TUILES3D_COMMUNES %d\nextern const unsigned short banque_debut[%d];   // première tuile de chaque banque\n" % (n, communes, len(debuts)))
    open(R + "/3ds/source/gen/tuiles3d.c", "w").write('#include "tuiles3d.h"\nconst Tuile3D tuiles3d[TUILES3D_NB] = {\n' + ",\n".join(lignes) + "\n};\nconst unsigned short banque_debut[] = { %s };\n" % ", ".join(map(str, debuts)))
    import collections
    print("tuiles 3D :", n, dict(collections.Counter(c for c, _, _ in info)))
    if "planche" in sys.argv:
        q = sys.argv[sys.argv.index("planche") + 1]; L = [i for i in range(n) if info[i][0] == q]; W = 30; P = Image.new("RGB", (W * 34, (len(L) + W - 1) // W * 34), (255, 0, 255))
        for k, i in enumerate(L): m = Image.fromarray(out[i]); P.paste(m, (k % W * 34 + 1, k // W * 34 + 1), m)
        P.save("/tmp/r.png"); print(" ".join(sorted({info[i][2] for i in L})))


if __name__ == "__main__": main()
