#include <string.h>
#include "portrait.h"
#include "fichiers.h"
#include <string.h>
#include "ui.h"

int portrait_expression(const char *n)
{
    static const struct { const char *nom; int e; } T[] = {
        { "neutre", EXPR_NEUTRE }, { "sourire", EXPR_SOURIRE }, { "joie", EXPR_SOURIRE },
        { "surpris", EXPR_SURPRIS }, { "surprise", EXPR_SURPRIS },
        { "colere", EXPR_COLERE }, { "colère", EXPR_COLERE },
        { "inquiet", EXPR_INQUIET }, { "inquiète", EXPR_INQUIET }, { "triste", EXPR_INQUIET },
        { "peur", EXPR_INQUIET },
    };
    for (unsigned i = 0; i < sizeof(T) / sizeof(T[0]); i++)
        if (!strcmp(n, T[i].nom))
            return T[i].e;
    return EXPR_NEUTRE;
}

// Copie un rectangle d'image 8 bits (palette du personnage) vers l'écran.
static void blit(Surface *s, int x, int y, const unsigned char *src, int w, int h,
                 const unsigned short *pal)
{
    for (int j = 0; j < h; j++) {
        int yy = y + j;
        if (yy < 0 || yy >= ECRAN_H)
            continue;
        u16 *d = s->pixels + yy * ECRAN_L + x;
        const unsigned char *l = src + j * w;
        for (int i = 0; i < w; i++)
            d[i] = pal[l[i]] | 0x8000;
    }
}

// v0.20 : les images de base sont lues dans NitroFS ; on en garde 4 en mémoire
// (les dialogues alternent souvent entre deux ou trois personnages)
static const unsigned char *portrait_base(Personnage p, int expr)
{
    enum { NB_CACHE = 4, TAILLE = PORTRAIT_T * PORTRAIT_T };
    static unsigned char cache[NB_CACHE][TAILLE];
    static int cle[NB_CACHE] = { -1, -1, -1, -1 }, age[NB_CACHE], horloge;
    int k = (int)p * PORTRAIT_EXPR + expr, vieux = 0;
    for (int i = 0; i < NB_CACHE; i++) {
        if (cle[i] == k) { age[i] = ++horloge; return cache[i]; }
        if (age[i] < age[vieux]) vieux = i;
    }
    if (!fichier_lire_morceau("nitro:/portraits.bin", (long)k * TAILLE, cache[vieux], TAILLE))
        memset(cache[vieux], 0, TAILLE);
    cle[vieux] = k;
    age[vieux] = ++horloge;
    return cache[vieux];
}

void portrait_dessiner(Surface *s, int x, int y, Personnage p, int expr, int yeux,
                       int bouche, int dy)
{
    const int c = PORTRAIT_CADRE, T = PORTRAIT_T;
    // cadre doré arrondi
    ui_rect_arrondi(s, x - c, y - c, T + 2 * c, T + 2 * c, 4, COUL(10, 8, 18), COUL(10, 8, 18));
    ui_rect_arrondi(s, x - c + 1, y - c + 1, T + 2 * c - 2, T + 2 * c - 2, 3,
                    COUL(255, 226, 140), COUL(170, 120, 50));
    // respiration : l'image monte d'un pixel, la ligne du bas se répète
    const unsigned short *pal = portraits_pal[p];
    const unsigned char *b = portrait_base(p, expr);
    blit(s, x, y, b + dy * T, T, T - dy, pal);
    if (dy)
        blit(s, x, y + T - 1, b + (T - 1) * T, T, 1, pal);
    if (yeux)
        portrait_yeux(s, x, y, p, expr, yeux, dy);
    if (bouche)
        portrait_bouche(s, x, y, p, expr, bouche, dy);
}

static void morceau(Surface *s, int x, int y, Personnage p, const PortraitRect *r,
                    const unsigned char *src, int dy)
{
    int yy = r->y - dy;
    blit(s, x + r->x, y + yy, src, r->w, r->h, portraits_pal[p]);
}

void portrait_yeux(Surface *s, int x, int y, Personnage p, int expr, int etat, int dy)
{
    morceau(s, x, y, p, &portraits_rects[p][expr].yeux, portraits_yeux[p][expr][etat], dy);
}

void portrait_bouche(Surface *s, int x, int y, Personnage p, int expr, int etat, int dy)
{
    morceau(s, x, y, p, &portraits_rects[p][expr].bouche, portraits_bouche[p][expr][etat], dy);
}
