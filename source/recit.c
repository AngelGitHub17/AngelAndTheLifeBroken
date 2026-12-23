#include <nds.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "recit.h"
#include "ecran.h"
#include "entrees.h"
#include "histoire.h"
#include "son.h"
#include "ui.h"

#define MAX 5
static struct {
    bool actif;
    const Replique *r;
    int nb, ordre[MAX], choisie, essais, fin;     // fin : images avant de fermer, une fois réussi
    char message[48];
} R;

static const Bouton b_valider = { 134, 166, 116, 24, "Relire", ICONE_AUCUNE };
static const Bouton b_retour = { 6, 166, 116, 24, "Retour", ICONE_AUCUNE };

static int carte_h(void) { return R.nb <= 4 ? 33 : 26; }
static int carte_y(int i) { return 31 + i * (carte_h() + 1); }

bool recit_actif(void) { return R.actif; }

// Le texte sur une ou deux lignes, coupé à une espace
static void phrase(Surface *s, int x, int y, int w, int h, const char *t, u16 c, u16 fond)
{
    int len = strlen(t), coupe = len;
    if (texte_largeur(t, len) > w) {
        int milieu = -1;
        for (int i = 0; i < len; i++)
            if (t[i] == ' ' && texte_largeur(t, i) <= w && !strchr("!?:;", t[i + 1]) && (unsigned char)t[i + 1] != 0xC2) milieu = i;
        if (milieu > 0) coupe = milieu;
    }
    if (coupe == len) { texte(s, x, y + (h - 13) / 2, t, len, c, fond, 1); return; }
    texte(s, x, y + h / 2 - 13, t, coupe, c, fond, 1);
    texte(s, x, y + h / 2 - 1, t + coupe + 1, len - coupe - 1, c, fond, 1);
}

void recit_dessiner(void)
{
    Surface *s = &ecran_bas;
    ui_fond(s);
    ui_entete(s, R.fin ? "L'histoire est remise en ordre" : R.message[0] ? R.message : "Remets l'histoire dans l'ordre", COUL(60, 120, 84), COUL(28, 62, 46), false);
    for (int i = 0; i < R.nb; i++) {
        int y = carte_y(i), h = carte_h();
        bool c = i == R.choisie;
        u16 a = R.fin ? COUL(255, 250, 214) : c ? COUL(255, 226, 140) : COUL(250, 244, 226), b = R.fin ? COUL(250, 232, 170) : c ? COUL(246, 200, 96) : COUL(232, 220, 190);
        ui_rect_arrondi(s, 4, y, 248, h, 4, COUL(96, 66, 44), COUL(70, 46, 30));
        ui_rect_arrondi(s, 5, y + 1, 246, h - 2, 3, a, b);
        char n[4];
        snprintf(n, sizeof(n), "%d", i + 1);
        texte(s, 11, y + (h - 13) / 2, n, -1, COUL(170, 90, 40), ui_melange(a, b, 1, 2), 1);
        phrase(s, 24, y, 222, h, R.r[R.ordre[i]].texte, COUL(46, 32, 26), ui_melange(a, b, 1, 2));
    }
    if (!R.fin) {
        bouton_dessiner(s, &b_retour, false);
        bouton_dessiner(s, &b_valider, false);
    }
}

void recit_lancer(const char *scene)
{
    memset(&R, 0, sizeof(R));
    R.nb = histoire_scene(scene, &R.r);
    if (R.nb > MAX) R.nb = MAX;
    if (R.nb < 2) return;
    R.actif = true;
    R.choisie = -1;
    int places;
    do {                                   // jamais plus d'une page déjà à sa place
        places = 0;
        for (int i = 0; i < R.nb; i++) R.ordre[i] = i;
        for (int i = R.nb - 1; i > 0; i--) {
            int j = rand() % (i + 1), t = R.ordre[i];
            R.ordre[i] = R.ordre[j]; R.ordre[j] = t;
        }
        for (int i = 0; i < R.nb; i++) places += R.ordre[i] == i;
    } while (places > (R.nb > 2));
    recit_dessiner();
}

int recit_maj(void)
{
    if (!R.actif) return 0;
    if (R.fin) {
        if (--R.fin > 0) return 0;
        R.actif = false;
        return 1;
    }
    if (!entrees.touche) return 0;
    int x = entrees.tx, y = entrees.ty;
    if (bouton_touche(&b_retour, x, y)) { R.actif = false; return -1; }
    if (bouton_touche(&b_valider, x, y)) {
        int places = 0;
        for (int i = 0; i < R.nb; i++) places += R.ordre[i] == i;
        R.choisie = -1;
        if (places == R.nb) { R.fin = 70; SON(REUSSI); }
        else {
            SON(ERREUR);
            snprintf(R.message, sizeof(R.message), places ? places > 1 ? "%d pages à leur place" : "%d page à sa place" : "Aucune page à sa place", places);
        }
        recit_dessiner();
        return 0;
    }
    for (int i = 0; i < R.nb; i++)
        if (y >= carte_y(i) && y < carte_y(i) + carte_h()) {      // toucher deux pages les échange
            if (R.choisie < 0) { R.choisie = i; SON(CURSEUR); }
            else {
                int t = R.ordre[i];
                R.ordre[i] = R.ordre[R.choisie]; R.ordre[R.choisie] = t;
                if (i != R.choisie) { SON(PAGE); R.message[0] = 0; }
                R.choisie = -1;
            }
            recit_dessiner();
            break;
        }
    return 0;
}
