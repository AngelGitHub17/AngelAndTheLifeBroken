#!/usr/bin/env python3
"""Prépare les ressources avant la compilation (appelé automatiquement par make).

1. histoire/*.txt et cartes/*.txt -> source/gen/textes.c (copie OCTET POUR OCTET :
   le texte de l'histoire n'est jamais modifié, reformaté ni corrigé)
2. graphismes/*.png -> source/gen/gfx_<nom>.c/.h (tuiles 4 bits + palette)
3. police DejaVu Sans -> source/gen/police.c/.h  (accents français inclus)
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, ".."))
GEN = os.path.join(RACINE, "source", "gen")
DATA = os.path.join(RACINE, "data")


def ecrire_si_change(chemin, contenu):
    """N'écrit que si le contenu change (évite de tout recompiler)."""
    if isinstance(contenu, str):
        contenu = contenu.encode("utf-8")
    if os.path.exists(chemin):
        with open(chemin, "rb") as f:
            if f.read() == contenu:
                return
    with open(chemin, "wb") as f:
        f.write(contenu)
    print("  généré :", os.path.relpath(chemin, RACINE), file=sys.stderr)


# --------------------------------------------------------------------------
# 1. Histoire
# --------------------------------------------------------------------------
def histoire():
    """v0.20 : histoire/*.txt et cartes/*.txt sont copiés TELS QUELS (octet pour
    octet) dans nitrofs/histoire/ et nitrofs/cartes/ : le jeu les lit dans NitroFS.
    Le programme ne garde que la liste des noms (source/gen/textes.c)."""
    lignes_c = ["// Généré automatiquement — liste des fichiers texte (lus dans NitroFS). Ne pas modifier.",
                '#include "textes.h"', ""]
    for dossier, tableau in (("histoire", "textes_histoire"), ("cartes", "textes_cartes")):
        chemin = os.path.join(RACINE, dossier)
        dest = os.path.join(RACINE, "nitrofs", dossier)
        os.makedirs(dest, exist_ok=True)
        noms = sorted(n for n in os.listdir(chemin) if n.endswith(".txt")) \
            if os.path.isdir(chemin) else []
        for vieux in os.listdir(dest):          # fichiers supprimés de la source
            if vieux.endswith(".txt") and vieux not in noms:
                os.remove(os.path.join(dest, vieux))
        entrees = []
        for nom in noms:
            with open(os.path.join(chemin, nom), "rb") as f:
                octets = f.read()
            octets.decode("utf-8")  # erreur claire si le fichier n'est pas en UTF-8
            ecrire_si_change(os.path.join(dest, nom), octets)
            entrees.append('    { "%s", 0, %d },' % (nom[:-4], len(octets)))
        lignes_c.append("const FichierTexte %s[] = {" % tableau)
        lignes_c += entrees or ["    { 0, 0, 0 },"]
        lignes_c.append("};")
        lignes_c.append("const int %s_nb = %d;" % (tableau, len(entrees)))
        lignes_c.append("")
    h = ["// Généré automatiquement — ne pas modifier", "#pragma once", "",
         "typedef struct {", "    const char *nom;      // nom du fichier sans .txt",
         "    const char *contenu;  // v0.20 : toujours NULL (le texte est dans NitroFS)",
         "    unsigned taille;", "} FichierTexte;", "",
         "extern const FichierTexte textes_histoire[];", "extern const int textes_histoire_nb;",
         "extern const FichierTexte textes_cartes[];", "extern const int textes_cartes_nb;"]
    ecrire_si_change(os.path.join(GEN, "textes.c"), "\n".join(lignes_c) + "\n")
    ecrire_si_change(os.path.join(GEN, "textes.h"), "\n".join(h) + "\n")


# --------------------------------------------------------------------------
# 2. Graphismes
# --------------------------------------------------------------------------
def rgb15(r, g, b):
    return (r >> 3) | ((g >> 3) << 5) | ((b >> 3) << 10)


def tuiles_8x8(img, x0, y0, taille):
    """Découpe un bloc taille x taille en tuiles 8x8 (ordre ligne par ligne)."""
    px = img.load()
    out = bytearray()
    for ty in range(taille // 8):
        for tx in range(taille // 8):
            for y in range(8):
                for x in range(0, 8, 2):
                    a = px[x0 + tx * 8 + x, y0 + ty * 8 + y]
                    b = px[x0 + tx * 8 + x + 1, y0 + ty * 8 + y]
                    if a > 15 or b > 15:
                        raise SystemExit("Couleur > 15 dans l'image (16 couleurs max)")
                    out.append(a | (b << 4))
    return out


def convertir_png(nom, taille):
    chemin = os.path.join(RACINE, "graphismes", nom + ".png")
    img = Image.open(chemin)
    if img.mode != "P":
        raise SystemExit("%s doit être en mode palette (indexé)" % chemin)
    if img.width % taille or img.height != taille:
        raise SystemExit("%s : bande de blocs %dx%d attendue" % (chemin, taille, taille))
    pal = img.getpalette()[:48]
    pal += [0] * (48 - len(pal))
    couleurs = [rgb15(pal[i * 3], pal[i * 3 + 1], pal[i * 3 + 2]) for i in range(16)]
    donnees = bytearray()
    n = img.width // taille
    for i in range(n):
        donnees += tuiles_8x8(img, i * taille, 0, taille)
    sym = "gfx_" + nom
    c = ["// Généré automatiquement depuis graphismes/%s.png — ne pas modifier" % nom,
         '#include "%s.h"' % sym, "",
         "const unsigned short %s_pal[16] = {" % sym,
         "    " + ", ".join("0x%04X" % v for v in couleurs), "};", "",
         "const unsigned char %s_tiles[%d] __attribute__((aligned(4))) = {" % (sym, len(donnees))]
    for k in range(0, len(donnees), 16):
        c.append("    " + ", ".join("0x%02X" % b for b in donnees[k:k + 16]) + ",")
    c.append("};")
    h = ["// Généré automatiquement — ne pas modifier", "#pragma once",
         "#define %s_COUNT %d   // nombre de blocs %dx%d" % (sym.upper(), n, taille, taille),
         "#define %s_TILES_PER_BLOCK %d" % (sym.upper(), (taille // 8) ** 2),
         "extern const unsigned short %s_pal[16];" % sym,
         "extern const unsigned char %s_tiles[%d];" % (sym, len(donnees))]
    ecrire_si_change(os.path.join(GEN, sym + ".c"), "\n".join(c) + "\n")
    ecrire_si_change(os.path.join(GEN, sym + ".h"), "\n".join(h) + "\n")


def convertir_decors():
    """graphismes/decors.png (couleurs réelles) -> tuiles 8x8 en 256 couleurs.
    L'index 0 est réservé (fond), les couleurs commencent à 1."""
    img = Image.open(os.path.join(RACINE, "graphismes", "decors.png")).convert("RGB")
    noms = open(os.path.join(RACINE, "graphismes", "decors.txt")).read().split()
    couleurs = []
    index = {}
    for y in range(img.height):
        for x in range(img.width):
            c = img.getpixel((x, y))
            if c not in index:
                index[c] = len(couleurs) + 1
                couleurs.append(c)
    if len(couleurs) > 255:
        raise SystemExit("decors.png : %d couleurs (255 maximum)" % len(couleurs))
    n = img.width // 16

    def bloc(b):
        d = bytearray()
        for ty in range(2):
            for tx in range(2):
                for y in range(8):
                    for x in range(8):
                        d.append(index[img.getpixel((b * 16 + tx * 8 + x, ty * 8 + y))])
        return d
    # v0.23 : banques par thème (graphismes/decors_banques.txt)
    banques = []
    chemin_bq = os.path.join(RACINE, "graphismes", "decors_banques.txt")
    if os.path.exists(chemin_bq):
        for l in open(chemin_bq).read().splitlines():
            if l.strip():
                banques.append((l.split()[0], l.split()[1:]))
    dans_banque = {t for _, v in banques for t in v}
    communes = [nm for nm in noms if nm not in dans_banque]
    valeur = {nm: i for i, nm in enumerate(communes)}
    nc = len(communes)
    donnees = bytearray()
    for nm in communes:
        donnees += bloc(noms.index(nm))
    donnees_bq = []
    for _, v in banques:
        d = bytearray()
        for k, nm in enumerate(v):
            valeur[nm] = nc + k
            d += bloc(noms.index(nm))
        donnees_bq.append(d)
    taille_bq = max([len(v) for _, v in banques] or [0])
    pal = [0] + [rgb15(*c) for c in couleurs]
    c = ["// Généré automatiquement depuis graphismes/decors.png — ne pas modifier",
         '#include "gfx_decors.h"', '#include "carte.h"', "",
         "const unsigned short gfx_decors_pal[%d] = {" % len(pal)]
    for k in range(0, len(pal), 12):
        c.append("    " + ", ".join("0x%04X" % v for v in pal[k:k + 12]) + ",")
    c += ["};", "const unsigned char gfx_decors_tiles[%d] __attribute__((aligned(4))) = {"
          % len(donnees)]
    for k in range(0, len(donnees), 16):
        c.append("    " + ", ".join("0x%02X" % v for v in donnees[k:k + 16]) + ",")
    c.append("};")
    for i, d in enumerate(donnees_bq):
        c.append("static const unsigned char banque_%d[%d] __attribute__((aligned(4))) = {" % (i, max(1, len(d))))
        for k in range(0, len(d), 16):
            c.append("    " + ", ".join("0x%02X" % v for v in d[k:k + 16]) + ",")
        c.append("};")
    c.append("const unsigned char *const gfx_decors_banques[%d] = { %s };"
             % (max(1, len(banques)), ", ".join("banque_%d" % i for i in range(len(banques))) or "0"))
    c.append("const unsigned short gfx_decors_banques_taille[%d] = { %s };"
             % (max(1, len(banques)), ", ".join(str(len(d)) for d in donnees_bq) or "0"))
    c.append("const signed char gfx_decors_banque_theme[%d] = { %s };"
             % (max(1, len(banques)), ", ".join(t for t, _ in banques) or "0"))
    # couleurs animées (torches, barrières, runes, cristaux) : index dans la palette
    anim = []
    groupes = ["flamme", "barriere", "rune", "cristal", "eau", "nuage", "pales", "vent", "ombre"]
    chemin_anim = os.path.join(RACINE, "graphismes", "decors_anim.txt")
    if os.path.exists(chemin_anim):
        for l in open(chemin_anim).read().split("\n"):
            if not l.strip():
                continue
            g, rgb = l.split()
            cc = tuple(int(v) for v in rgb.split(","))
            if cc in index:
                anim.append((index[cc], groupes.index(g)))
    c += ["", "const unsigned char gfx_decors_anim[%d][2] = {" % max(1, len(anim))]
    c += ["    { %d, %d }," % a for a in anim] or ["    { 0, 0 },"]
    c += ["};", "const int gfx_decors_anim_nb = %d;" % len(anim)]
    h = ["// Généré automatiquement — ne pas modifier", "#pragma once", "",
         "// Tuiles 16x16 de graphismes/decors.png (même ordre)", "enum {"]
    h += ["    %s = %d," % (nm, valeur[nm]) for nm in noms]
    h += ["    T_NB = %d" % (nc + taille_bq), "};", "",
          "#define T_COMMUNES %d   // tuiles toujours en mémoire vidéo ; ensuite, la banque du thème" % nc,
          "#define GFX_DECORS_NB_BANQUES %d" % len(banques),
          "extern const unsigned char *const gfx_decors_banques[];",
          "extern const unsigned short gfx_decors_banques_taille[];",
          "extern const signed char gfx_decors_banque_theme[];   // THEME_xxx de chaque banque",
          "#define GFX_DECORS_COULEURS %d" % len(pal),
          "extern const unsigned short gfx_decors_pal[%d];" % len(pal),
          "extern const unsigned char gfx_decors_tiles[%d];" % len(donnees),
          "// couleurs animées : { index de palette, groupe }",
          "enum { ANIM_FLAMME, ANIM_BARRIERE, ANIM_RUNE, ANIM_CRISTAL, ANIM_EAU, ANIM_NUAGE, ANIM_PALES,"
          " ANIM_VENT, ANIM_OMBRE };",
          "extern const unsigned char gfx_decors_anim[][2];",
          "extern const int gfx_decors_anim_nb;"]
    ecrire_si_change(os.path.join(GEN, "gfx_decors.c"), "\n".join(c) + "\n")
    ecrire_si_change(os.path.join(GEN, "gfx_decors.h"), "\n".join(h) + "\n")
    print("  décors : %d tuiles, %d couleurs" % (n, len(couleurs)), file=sys.stderr)


def convertir_personnages():
    """graphismes/personnages_vues.png : une ligne de 21 images 24x48 par personnage.
    Chaque image est placée dans un sprite DS 32x64 en 256 couleurs (palette étendue :
    une palette de 256 couleurs par personnage, aucune couleur n'est perdue)."""
    chemin = os.path.join(RACINE, "graphismes", "personnages_vues.png")
    lignes = [l.split() for l in open(os.path.join(
        RACINE, "graphismes", "personnages_vues.txt")).read().splitlines() if l.strip()]
    ids = [l[0] for l in lignes]
    feuille = Image.open(chemin).convert("RGBA")
    nb_images = feuille.width // 24
    palettes, donnees = [], bytearray()
    hauteurs, yeux = [], []
    for i, ident in enumerate(ids):
        ligne = feuille.crop((0, i * 48, 24 * nb_images, i * 48 + 48))
        couleurs, index = [], {}
        for y in range(ligne.height):
            for x in range(ligne.width):
                c = ligne.getpixel((x, y))
                if c[3] >= 128 and c[:3] not in index:
                    index[c[:3]] = len(couleurs) + 1
                    couleurs.append(c[:3])
        if len(couleurs) > 255:
            raise SystemExit("%s : %d couleurs (255 au maximum)" % (ident, len(couleurs)))
        palettes.append([0] + [rgb15(*c) for c in couleurs] + [0] * (255 - len(couleurs)))
        # hauteur visible (image immobile de face) et couleur des yeux (règle des sorts)
        haut = next(y for y in range(48) if any(ligne.getpixel((x, y))[3] >= 128 for x in range(24)))
        hauteurs.append(48 - haut)
        oeil = tuple(int(v) for v in lignes[i][1].split(","))
        yeux.append(index.get(oeil, 0))
        for k in range(nb_images):
            grand = [[0] * 32 for _ in range(64)]
            for y in range(48):
                for x in range(24):
                    c = ligne.getpixel((k * 24 + x, y))
                    if c[3] >= 128:
                        grand[16 + y][4 + x] = index[c[:3]]
            for ty in range(8):          # tuiles 8x8 rangées ligne par ligne (4 x 8)
                for tx in range(4):
                    for y in range(8):
                        for x in range(8):
                            donnees.append(grand[ty * 8 + y][tx * 8 + x])
    c = ["// Généré automatiquement depuis graphismes/personnages_vues.png — ne pas modifier",
         '#include "gfx_personnages.h"', "",
         "const unsigned short gfx_personnages_pal[PERSO_NB][256] = {"]
    for pal in palettes:
        c.append("    {")
        for k in range(0, 256, 16):
            c.append("        " + ", ".join("0x%04X" % v for v in pal[k:k + 16]) + ",")
        c.append("    },")
    c += ["};", "",
          "const unsigned char gfx_personnages_hauteur[PERSO_NB] = { %s };" % ", ".join(map(str, hauteurs)),
          "const unsigned char gfx_personnages_yeux[PERSO_NB] = { %s };" % ", ".join(map(str, yeux)),
          "const unsigned char gfx_personnages_tiles[%d] __attribute__((aligned(4))) = {"
          % len(donnees)]
    for k in range(0, len(donnees), 32):
        c.append("    " + ",".join(str(v) for v in donnees[k:k + 32]) + ",")
    c.append("};")
    h = ["// Généré automatiquement — ne pas modifier", "#pragma once", "",
         "// Personnages (même ordre que graphismes/personnages_vues.png)",
         "typedef enum {"]
    h += ["    %s," % ident for ident in ids]
    h += ["    PERSO_NB", "} Personnage;", "",
          "// %d images par personnage : 3 vues (face, dos, profil droite) de 7 images" % nb_images,
          "// (immobile, respire, cligne, marche 1 à 4)",
          "#define PERSO_IMAGES %d" % nb_images,
          "#define PERSO_OCTETS_IMAGE 2048 // sprite 32x64 en 256 couleurs",
          "extern const unsigned short gfx_personnages_pal[PERSO_NB][256];",
          "extern const unsigned char gfx_personnages_hauteur[PERSO_NB]; // pixels visibles",
          "extern const unsigned char gfx_personnages_yeux[PERSO_NB];    // index de la couleur des yeux",
          "extern const unsigned char gfx_personnages_tiles[%d];" % len(donnees)]
    ecrire_si_change(os.path.join(GEN, "gfx_personnages.c"), "\n".join(c) + "\n")
    ecrire_si_change(os.path.join(GEN, "gfx_personnages.h"), "\n".join(h) + "\n")
    print("  personnages : %d x %d images, jusqu'à %d couleurs chacun" % (
        len(ids), nb_images, max(sum(1 for v in pal[1:] if v) for pal in palettes)),
        file=sys.stderr)


# --------------------------------------------------------------------------
# 3. Police
# --------------------------------------------------------------------------
POLICE_TTF = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
POLICE_TAILLE = 12


def jeu_de_caracteres():
    cps = list(range(0x20, 0x7F)) + list(range(0xA0, 0x100))
    cps += [0x152, 0x153, 0x178, 0x2013, 0x2014, 0x2018, 0x2019, 0x201C,
            0x201D, 0x2026, 0x20AC, 0x25BC, 0x25B6, 0x2665, 0x2605]
    return sorted(set(cps))


def police():
    font = ImageFont.truetype(POLICE_TTF, POLICE_TAILLE)
    asc, desc = font.getmetrics()
    hauteur = asc + desc
    cps = jeu_de_caracteres()
    largeurs, avances, offsets = [], [], []
    bits = bytearray()
    for cp in cps:
        ch = chr(cp)
        adv = max(1, int(round(font.getlength(ch))))
        bbox = font.getbbox(ch)
        w = max(adv, bbox[2]) if bbox else adv
        w = min(w, 16)
        img = Image.new("L", (w, hauteur), 0)
        ImageDraw.Draw(img).text((0, 0), ch, font=font, fill=255)
        px = img.load()
        offsets.append(len(bits))
        # 2 bits par pixel (4 niveaux d'opacité), lignes alignées sur l'octet
        for y in range(hauteur):
            octet, n = 0, 0
            ligne = bytearray()
            for x in range(w):
                v = px[x, y]
                q = 0 if v < 40 else 1 if v < 110 else 2 if v < 190 else 3
                octet |= q << (n * 2)
                n += 1
                if n == 4:
                    ligne.append(octet)
                    octet, n = 0, 0
            if n:
                ligne.append(octet)
            bits += ligne
        largeurs.append(w)
        avances.append(adv)
    c = ["// Généré automatiquement depuis %s (%d px) — ne pas modifier"
         % (os.path.basename(POLICE_TTF), POLICE_TAILLE),
         '#include "police.h"', "",
         "const unsigned short police_cp[POLICE_NB] = {"]
    for k in range(0, len(cps), 12):
        c.append("    " + ", ".join("0x%04X" % v for v in cps[k:k + 12]) + ",")
    c += ["};", "const unsigned char police_largeur[POLICE_NB] = {"]
    for k in range(0, len(cps), 24):
        c.append("    " + ", ".join(str(v) for v in largeurs[k:k + 24]) + ",")
    c += ["};", "const unsigned char police_avance[POLICE_NB] = {"]
    for k in range(0, len(cps), 24):
        c.append("    " + ", ".join(str(v) for v in avances[k:k + 24]) + ",")
    c += ["};", "const unsigned short police_offset[POLICE_NB] = {"]
    for k in range(0, len(cps), 16):
        c.append("    " + ", ".join(str(v) for v in offsets[k:k + 16]) + ",")
    c += ["};", "const unsigned char police_bits[%d] = {" % len(bits)]
    for k in range(0, len(bits), 16):
        c.append("    " + ", ".join("0x%02X" % b for b in bits[k:k + 16]) + ",")
    c.append("};")
    h = ["// Généré automatiquement — ne pas modifier", "#pragma once",
         "#define POLICE_NB %d" % len(cps),
         "#define POLICE_HAUTEUR %d" % hauteur,
         "extern const unsigned short police_cp[POLICE_NB];",
         "extern const unsigned char police_largeur[POLICE_NB];",
         "extern const unsigned char police_avance[POLICE_NB];",
         "extern const unsigned short police_offset[POLICE_NB];",
         "extern const unsigned char police_bits[%d];" % len(bits)]
    ecrire_si_change(os.path.join(GEN, "police.c"), "\n".join(c) + "\n")
    ecrire_si_change(os.path.join(GEN, "police.h"), "\n".join(h) + "\n")


def main():
    os.makedirs(GEN, exist_ok=True)
    histoire()
    convertir_decors()
    convertir_png("sprites16", 16)
    convertir_png("sprites32", 32)
    convertir_png("bulles16", 16)
    convertir_personnages()
    police()


if __name__ == "__main__":
    main()
