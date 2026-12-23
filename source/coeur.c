#include <nds.h>
#include <stdio.h>
#include <string.h>
#include "coeur.h"
#include "ecran.h"
#include "entrees.h"
#include "jeu.h"
#include "son.h"
#include "ui.h"

#define BUT 24
#define FENETRE 12                                  // images de tolérance, avant et après le battement
static struct { bool actif, fait; int t, periode, bons, flash, rate; } C;

static const char *const VOIX[] = { "Karia tient sa main. Il compte.", "« Kaël ? » « Présent. »", "« Soren ? » « Présent. »", "« Élina ? » « Présente. »", "« Noam ? » « Présent. »", "« Léo ? » …", "« Léo. »" };

bool coeur_actif(void) { return C.actif; }

static void jauge(void)
{
    Surface *s = &ecran_bas;
    ui_rect_arrondi(s, 28, 170, 200, 12, 5, COUL(60, 20, 30), COUL(60, 20, 30));
    if (C.bons > 0) ui_rect_arrondi(s, 30, 172, 196 * C.bons / BUT, 8, 3, COUL(255, 120, 110), COUL(210, 50, 70));
    surf_rect(s, 0, 18, 256, 16, COUL(16, 8, 18));
    ui_texte_contour_centre(s, 128, 18, VOIX[C.bons * 6 / BUT], COUL(255, 236, 224), COUL(16, 8, 18), 1);
}

static void rond(Surface *s, int r, u16 c)          // un cercle de points
{
    for (int k = 0; k < 72; k++) { int a = k * 455; surf_rect(s, 127 + ((sinLerp((a + 8192) & 32767) * r) >> 12), 99 + ((sinLerp(a) * r) >> 12), 2, 2, c); }
}

static void centre(void)
{
    Surface *s = &ecran_bas;
    surf_rect(s, 54, 35, 148, 131, COUL(16, 8, 18));
    static const s8 L[48][2] = { { 10, 16 }, { 6, 19 }, { 4, 21 }, { 2, 23 }, { 1, 24 }, { 0, 25 }, { 0, 26 }, { 0, 26 }, { 0, 27 }, { 0, 27 }, { 0, 27 }, { 0, 28 }, { 0, 28 }, { 0, 28 }, { 0, 28 }, { 0, 28 }, { 0, 28 }, { 0, 28 }, { 0, 28 }, { 0, 27 }, { 0, 27 }, { 0, 27 }, { 0, 26 }, { 0, 26 }, { 0, 25 }, { 0, 25 }, { 0, 24 }, { 0, 24 }, { 0, 23 }, { 0, 22 }, { 0, 21 }, { 0, 20 }, { 0, 20 }, { 0, 19 }, { 0, 17 }, { 0, 16 }, { 0, 15 }, { 0, 14 }, { 0, 12 }, { 0, 11 }, { 0, 9 }, { 0, 8 }, { 0, 6 }, { 0, 4 }, { 0, 3 }, { 0, 1 }, { 0, 0 }, { 0, -1 } };      // le cœur, ligne par ligne (du bord intérieur au bord extérieur)
    int e = 100 + (C.flash > 0 ? C.flash * 2 : 0);
    u16 c = C.flash > 0 ? COUL(255, 130, 110) : C.rate > 0 ? COUL(84, 50, 66) : COUL(176, 34, 56);
    for (int y = 0; y < 48 * e / 100; y++) {
        const s8 *l = L[y * 100 / e]; int Y = 102 - 24 * e / 100 + y, a = l[0] * e / 100, w = (l[1] - l[0] + 1) * e / 100;
        if (l[1] < 0) continue;
        surf_rect(s, 128 + a, Y, w, 1, c); surf_rect(s, 128 - a - w, Y, w, 1, c);
    }
    if (C.rate <= 0) { surf_rect(s, 114, 86, 6, 4, COUL(255, 190, 180)); surf_rect(s, 112, 90, 3, 5, COUL(255, 190, 180)); }
    rond(s, 38, COUL(255, 226, 170));
    int r = 38 + (C.periode - C.t) * 26 / C.periode;
    rond(s, r, COUL(120, 190, 255));
}

void coeur_dessiner(void)
{
    Surface *s = &ecran_bas;
    surf_rect(s, 0, 0, 256, 192, COUL(16, 8, 18));
    ui_texte_contour_centre(s, 128, 1, "Touche quand les cercles se rejoignent", COUL(200, 190, 210), COUL(16, 8, 18), 1);
    jauge(); centre();
}

void coeur_lancer(void)
{
    memset(&C, 0, sizeof(C));
    C.actif = true; C.periode = 64;
    coeur_dessiner();
}

int coeur_maj(void)
{
    if (!C.actif) return 0;
    if (C.flash > 0) C.flash--;
    if (C.rate > 0) C.rate--;
    bool appui = entrees.touche || (entrees.appuis & KEY_A);
    C.t++;
    if (appui && !C.fait) {
        C.fait = true;
        if (C.t >= C.periode - FENETRE) {
            C.bons++; C.flash = 12;
            son_jouer_ex(SFX_SFX_GRONDEMENT, 1700, 255);
            if (C.bons >= BUT) { C.actif = false; SON(PARFAIT); return 1; }
        } else { C.rate = 20; if (C.bons > 0 && C.bons % 4) C.bons--; son_jouer_ex(SFX_SFX_GRONDEMENT, 800, 90); }
        jauge();
    }
    if (C.t == C.periode + FENETRE) {               // le battement est passé
        if (!C.fait) { C.rate = 20; if (C.bons > 0 && C.bons % 4) C.bons--; jauge(); }
        C.t = FENETRE; C.fait = false;
        C.periode = 64 - C.bons / 3;                // il reprend, petit à petit
    }
    if (C.t % 2 == 0) centre();
    return 0;
}
