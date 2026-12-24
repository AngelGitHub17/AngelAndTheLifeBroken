#include "ecran.h"
#include "son.h"
#include <string.h>
#include "gen/police.h"
#include "ui.h"

#ifndef __3DS__          // (version 3DS : voir 3ds/source/systeme3ds.c)
Surface ecran_haut;
Surface ecran_bas;

void ecran_init(void)
{
    // ---- Écran du haut (moteur principal) ----
    // Mode 5 : BG0 = carte en tuiles, BG2 = calque bitmap 16 bits (texte/HUD).
    videoSetMode(MODE_5_2D);
    vramSetBankA(VRAM_A_MAIN_BG);
    // v0.14 : banque D en plus (256 Ko de fond) -> 224 tuiles de décor possibles
    vramSetBankD(VRAM_D_MAIN_BG_0x06020000);
    vramSetBankB(VRAM_B_MAIN_SPRITE);

    // ---- Écran du bas (moteur secondaire) ----
    videoSetModeSub(MODE_5_2D);
    vramSetBankC(VRAM_C_SUB_BG);

    int bg2 = bgInit(2, BgType_Bmp16, BgSize_B16_256x256, 4, 0); // à 64 Ko
    bgSetPriority(bg2, 0);
    ecran_haut.pixels = bgGetGfxPtr(bg2);

    int sub3 = bgInitSub(3, BgType_Bmp16, BgSize_B16_256x256, 0, 0);
    ecran_bas.pixels = bgGetGfxPtr(sub3);

    surf_effacer(&ecran_haut, TRANSPARENT);
    surf_effacer(&ecran_bas, COUL(0, 0, 0));
}

#endif

void surf_effacer(Surface *s, u16 coul)
{
    u32 v = coul | ((u32)coul << 16);
    dmaFillWords(v, s->pixels, ECRAN_L * ECRAN_H * 2);
}

void surf_rect(Surface *s, int x, int y, int w, int h, u16 coul)
{
    if (x < 0) { w += x; x = 0; }
    if (y < 0) { h += y; y = 0; }
    if (x + w > ECRAN_L) w = ECRAN_L - x;
    if (y + h > ECRAN_H) h = ECRAN_H - y;
    if (w <= 0 || h <= 0)
        return;
    for (int j = 0; j < h; j++) {
        u16 *l = s->pixels + (y + j) * ECRAN_L + x;
        for (int i = 0; i < w; i++)
            l[i] = coul;
    }
}

void surf_cadre(Surface *s, int x, int y, int w, int h, u16 fond, u16 bord)
{
    surf_rect(s, x, y, w, h, bord);
    surf_rect(s, x + 2, y + 2, w - 4, h - 4, fond);
}

// ---------------------------------------------------------------------------
// Texte
// ---------------------------------------------------------------------------

int utf8_lire(const char *p, u32 *cp)
{
    const unsigned char *u = (const unsigned char *)p;
    if (u[0] < 0x80) { *cp = u[0]; return 1; }
    if ((u[0] & 0xE0) == 0xC0 && (u[1] & 0xC0) == 0x80) {
        *cp = ((u[0] & 0x1F) << 6) | (u[1] & 0x3F);
        return 2;
    }
    if ((u[0] & 0xF0) == 0xE0 && (u[1] & 0xC0) == 0x80 && (u[2] & 0xC0) == 0x80) {
        *cp = ((u[0] & 0x0F) << 12) | ((u[1] & 0x3F) << 6) | (u[2] & 0x3F);
        return 3;
    }
    if ((u[0] & 0xF8) == 0xF0 && (u[1] & 0xC0) == 0x80 && (u[2] & 0xC0) == 0x80
        && (u[3] & 0xC0) == 0x80) {
        *cp = ((u[0] & 0x07) << 18) | ((u[1] & 0x3F) << 12) | ((u[2] & 0x3F) << 6)
              | (u[3] & 0x3F);
        return 4;
    }
    *cp = '?';
    return 1;
}

static int glyphe(u32 cp)
{
    int bas = 0, haut = POLICE_NB - 1;
    while (bas <= haut) {
        int m = (bas + haut) / 2;
        if (police_cp[m] == cp) return m;
        if (police_cp[m] < cp) bas = m + 1; else haut = m - 1;
    }
    return -1;
}

static int glyphe_ou_defaut(u32 cp)
{
    int g = glyphe(cp);
    if (g < 0) g = glyphe('?');
    return g;
}

int texte_hauteur(void)
{
    return POLICE_HAUTEUR;
}

int texte_largeur(const char *utf8, int n)
{
    int w = 0;
    for (int i = 0; i < n && utf8[i];) {
        u32 cp;
        i += utf8_lire(utf8 + i, &cp);
        w += police_avance[glyphe_ou_defaut(cp)];
    }
    return w;
}

static inline u16 melange(u16 a, u16 b, int niveau) // niveau 0..3 de a sur b
{
    if (niveau >= 3) return a;
    int ra = a & 31, ga = (a >> 5) & 31, ba = (a >> 10) & 31;
    int rb = b & 31, gb = (b >> 5) & 31, bb = (b >> 10) & 31;
    int r = (ra * niveau + rb * (3 - niveau)) / 3;
    int g = (ga * niveau + gb * (3 - niveau)) / 3;
    int bl = (ba * niveau + bb * (3 - niveau)) / 3;
    return BIT(15) | r | (g << 5) | (bl << 10);
}

void texte(Surface *s, int x, int y, const char *utf8, int n,
           u16 coul, u16 fond, int echelle)
{
    if (n < 0) n = 1 << 30;
    for (int i = 0; i < n && utf8[i];) {
        u32 cp;
        i += utf8_lire(utf8 + i, &cp);
        int g = glyphe_ou_defaut(cp);
        int w = police_largeur[g];
        int octets_ligne = (w + 3) / 4;
        const u8 *bits = police_bits + police_offset[g];
        for (int gy = 0; gy < POLICE_HAUTEUR; gy++) {
            for (int gx = 0; gx < w; gx++) {
                int v = (bits[gy * octets_ligne + gx / 4] >> ((gx & 3) * 2)) & 3;
                if (!v) continue;
                u16 c = (fond == TRANSPARENT) ? (v >= 2 ? coul : 0)
                                              : melange(coul, fond, v);
                if (!c) continue;
                for (int ey = 0; ey < echelle; ey++) {
                    int py = y + gy * echelle + ey;
                    if (py < 0 || py >= ECRAN_H) continue;
                    for (int ex = 0; ex < echelle; ex++) {
                        int px = x + gx * echelle + ex;
                        if (px < 0 || px >= ECRAN_L) continue;
                        s->pixels[py * ECRAN_L + px] = c;
                    }
                }
            }
        }
        x += police_avance[g] * echelle;
    }
}

void texte_centre(Surface *s, int cx, int y, const char *utf8, u16 coul,
                  u16 fond, int echelle)
{
    int w = texte_largeur(utf8, 1 << 30) * echelle;
    texte(s, cx - w / 2, y, utf8, -1, coul, fond, echelle);
}

// ---------------------------------------------------------------------------
// Boutons
// ---------------------------------------------------------------------------

void bouton_dessiner(Surface *s, const Bouton *b, bool actif)
{
    u16 haut = actif ? COUL(255, 236, 150) : COUL(82, 98, 176);
    u16 bas = actif ? COUL(226, 166, 52) : COUL(40, 48, 102);
    u16 bord = actif ? COUL(255, 255, 230) : COUL(160, 176, 240);
    u16 txt = actif ? COUL(60, 34, 10) : COUL(244, 246, 255);
    ui_rect_arrondi(s, b->x + 2, b->y + 3, b->w, b->h, 5, COUL(4, 4, 12), COUL(4, 4, 12));
    ui_rect_arrondi(s, b->x, b->y, b->w, b->h, 5, COUL(10, 8, 18), COUL(10, 8, 18));
    ui_rect_arrondi(s, b->x + 1, b->y + 1, b->w - 2, b->h - 2, 4, bord, bord);
    ui_rect_arrondi(s, b->x + 2, b->y + 2, b->w - 4, b->h - 4, 4, haut, bas);
    surf_rect(s, b->x + 6, b->y + 3, b->w - 12, 1, ui_melange(haut, COUL(255, 255, 255), 1, 2));

    int lw = texte_largeur(b->libelle, 1 << 30);
    int iw = b->icone ? 16 : 0;
    int x0 = b->x + (b->w - lw - iw) / 2;
    int ty = b->y + (b->h - POLICE_HAUTEUR) / 2;
    if (b->icone)
        ui_icone(s, x0, b->y + (b->h - 12) / 2, (Icone)b->icone,
                 actif ? COUL(200, 90, 30) : UI_OR);
    u16 fond_txt = ui_melange(haut, bas, 1, 2);
    texte(s, x0 + iw, ty, b->libelle, -1, txt, fond_txt, 1);
}

bool bouton_touche(const Bouton *b, int tx, int ty)
{
    bool oui = tx >= b->x && tx < b->x + b->w && ty >= b->y && ty < b->y + b->h;
    if (oui && b->libelle && b->libelle[0])          // v0.45 : un petit son par bouton
        son_jouer(strstr("|Retour|Effacer|Annuler|Fuir|Passer »|", b->libelle) ? SFX_SFX_RETOUR : SFX_SFX_VALIDER);
    return oui;
}
