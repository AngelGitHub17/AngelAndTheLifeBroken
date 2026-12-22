#include <nds.h>
#include <stdio.h>
#include <string.h>
#include "inversion.h"
#include "ecran.h"
#include "entrees.h"
#include "ui.h"

#define MOTS_MAX 10
static struct {
    bool actif;
    char phrase[96];
    char mots[MOTS_MAX][20];
    int nb, dits, numero, total;
    int place[MOTS_MAX];       // place[i] : quel mot se trouve sur le bouton i
    bool pris[MOTS_MAX];
    int erreur, fini, t;
} I;

static Bouton bouton_mot(int i)
{
    int col = I.nb > 6 ? 3 : 2, l = col == 3 ? 78 : 118;
    Bouton b = { 8 + (i % col) * (l + 4), 92 + (i / col) * 32, l, 28, "", 0 };
    return b;
}

static void dessiner(void)
{
    Surface *s = &ecran_bas;
    ui_degrade(s, 0, 0, ECRAN_L, ECRAN_H, COUL(14, 8, 24), COUL(2, 2, 6));
    char titre[40];
    snprintf(titre, sizeof(titre), "Le sort interdit — phrase %d sur %d", I.numero, I.total);
    ui_texte_contour_centre(s, 128, 6, titre, COUL(190, 150, 240), COUL(4, 2, 8), 1);
    texte_centre(s, 128, 24, I.phrase, COUL(236, 232, 246), COUL(12, 7, 21), 1);
    texte_centre(s, 128, 40, "Répète-la à l'envers, mot à mot.", COUL(150, 140, 176), COUL(11, 6, 19), 1);
    // ce qui a déjà été dit
    char dit[112] = "";
    for (int k = 0; k < I.dits; k++) {
        if (k) strncat(dit, " ", sizeof(dit) - strlen(dit) - 1);
        strncat(dit, I.mots[I.nb - 1 - k], sizeof(dit) - strlen(dit) - 1);
    }
    surf_rect(s, 6, 60, 244, 22, I.erreur > 0 ? COUL(90, 14, 30) : COUL(24, 16, 40));
    surf_rect(s, 6, 60, 244, 1, COUL(120, 80, 180)); surf_rect(s, 6, 81, 244, 1, COUL(120, 80, 180));
    texte_centre(s, 128, 65, I.erreur > 0 ? "Non… Recommence cette phrase." : dit[0] ? dit : "…",
                 COUL(250, 240, 255), I.erreur > 0 ? COUL(90, 14, 30) : COUL(24, 16, 40), 1);
    for (int i = 0; i < I.nb; i++) {
        Bouton b = bouton_mot(i);
        if (I.pris[i]) { surf_rect(s, b.x + 10, b.y + 13, b.w - 20, 1, COUL(60, 44, 90)); continue; }
        ui_rect_arrondi(s, b.x, b.y, b.w, b.h, 4, COUL(70, 44, 110), COUL(30, 18, 54));
        surf_rect(s, b.x + 4, b.y + 1, b.w - 8, 1, COUL(170, 130, 230));
        texte_centre(s, b.x + b.w / 2, b.y + 8, I.mots[I.place[i]], COUL(248, 240, 255), COUL(50, 31, 82), 1);
    }
}

void inversion_lancer(const char *phrase, int numero, int total)
{
    memset(&I, 0, sizeof(I));
    if (!phrase || !phrase[0]) return;          // phrase absente du fichier d'histoire : on ne bloque pas
    I.actif = true;
    I.numero = numero; I.total = total;
    snprintf(I.phrase, sizeof(I.phrase), "%s", phrase);
    const char *p = phrase;
    while (*p && I.nb < MOTS_MAX) {
        while (*p == ' ') p++;
        int l = 0;
        while (p[l] && p[l] != ' ') l++;
        if (!l) break;
        int c = l < 19 ? l : 19;
        memcpy(I.mots[I.nb], p, c);
        while (c && strchr(".,;!?", I.mots[I.nb][c - 1])) c--;      // sans la ponctuation
        I.mots[I.nb][c] = 0;
        if (c) I.nb++;
        p += l;
    }
    // mélange toujours différent de l'ordre de la phrase
    static const int SAUT[11] = { 1, 1, 1, 2, 3, 2, 5, 3, 3, 4, 3 };
    for (int i = 0; i < I.nb; i++) I.place[i] = (i * SAUT[I.nb] + 1 + numero) % I.nb;
    dessiner();
}

bool inversion_active(void) { return I.actif; }

bool inversion_maj(void)
{
    if (!I.actif) return false;
    I.t++;
    if (I.fini > 0) {
        if (--I.fini == 0) { I.actif = false; return true; }
        return false;
    }
    if (I.erreur > 0) {
        if (--I.erreur == 0) { I.dits = 0; memset(I.pris, 0, sizeof(I.pris)); dessiner(); }
        return false;
    }
    if (!entrees.touche) return false;
    for (int i = 0; i < I.nb; i++) {
        Bouton b = bouton_mot(i);
        if (I.pris[i] || !bouton_touche(&b, entrees.tx, entrees.ty)) continue;
        // un mot répété deux fois dans la phrase compte dans les deux sens
        if (!strcmp(I.mots[I.place[i]], I.mots[I.nb - 1 - I.dits])) {
            I.pris[i] = true;
            I.dits++;
            if (I.dits == I.nb) I.fini = 45;
        } else {
            I.erreur = 50;
        }
        dessiner();
        break;
    }
    return false;
}
