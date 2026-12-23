#include <nds.h>
#include <stdio.h>
#include <string.h>
#include "constel.h"
#include "ecran.h"
#include "entrees.h"
#include "son.h"
#include "ui.h"

#define MAX_E 16
#define MAX_T 24
// Les figures : le nom, le titre, les étoiles (x, y), les traits (deux lettres : « AB »), un bon départ.
// outils/verifier_jeu.py vérifie que chacune peut se tracer d'un seul geste.
typedef struct { const char *nom, *titre; u8 nb; u8 e[MAX_E][2]; const char *traits; char depart; } Figure;
static const Figure FIGURES[] = {
    { "cabane", "La Cabane", 5, { { 86, 140 }, { 170, 140 }, { 170, 92 }, { 86, 92 }, { 128, 50 } }, "AB BC CD DA DE EC", 'C' },
    { "lanterne", "La Lanterne", 7, { { 128, 40 }, { 92, 68 }, { 164, 68 }, { 92, 120 }, { 164, 120 }, { 128, 150 }, { 128, 94 } }, "AB AC BC BD CE DE DF EF GB GC GD GE", 'A' },
    { "cerfvolant", "Le Cerf-volant", 8, { { 120, 38 }, { 78, 74 }, { 162, 74 }, { 120, 74 }, { 120, 116 }, { 142, 134 }, { 182, 126 }, { 176, 152 } }, "AB AC BE CE AD DE EF FG GH HF", 'A' },
    { "cle", "La Clé", 12, { { 58, 58 }, { 88, 58 }, { 104, 88 }, { 88, 118 }, { 58, 118 }, { 42, 88 }, { 140, 88 }, { 172, 88 }, { 212, 88 }, { 140, 122 }, { 172, 122 }, { 192, 122 } },
      "AB BC CD DE EF FA CG GH GJ JK KH HI IL LH BD DF FB", 'G' },
    { "livre", "Le Grand Livre", 9, { { 128, 62 }, { 128, 146 }, { 54, 46 }, { 54, 88 }, { 54, 130 }, { 202, 46 }, { 202, 88 }, { 202, 130 }, { 128, 104 } }, "AC CD DE EB AF FG GH HB AI IB DI IG DA GA", 'B' },
    { "epee", "L'Épée", 11, { { 40, 80 }, { 40, 104 }, { 62, 92 }, { 86, 56 }, { 86, 128 }, { 104, 92 }, { 140, 76 }, { 140, 108 }, { 172, 92 }, { 222, 92 }, { 196, 70 } }, "AB AC BC CD CE DF EF FG FH GI HI GK KJ HJ", 'H' },
};
#define NB_FIGURES (int)(sizeof(FIGURES) / sizeof(FIGURES[0]))

static struct {
    bool actif, gagne, bouge;
    const Figure *f;
    int nb_t, faits, ici, essais, t, alerte;       // ici : l'étoile où l'on est (-1 : pas encore partie)
    u8 a[MAX_T], b[MAX_T];
    bool fait[MAX_T];
    u8 pile[MAX_T]; int depart;                    // l'ordre des traits, pour pouvoir revenir en arrière
    char message[48];
} K;

static const Bouton b_retour = { 6, 166, 78, 24, "Retour", ICONE_AUCUNE };
static const Bouton b_annuler = { 89, 166, 78, 24, "Défaire", ICONE_AUCUNE };
static const Bouton b_effacer = { 172, 166, 78, 24, "Effacer", ICONE_AUCUNE };
#define NUIT COUL(16, 16, 44)

bool constel_active(void) { return K.actif; }

static void trait(Surface *s, int x0, int y0, int x1, int y1, int ep, u16 c, int pointille)
{
    int dx = x1 - x0, dy = y1 - y0, n = abs(dx) > abs(dy) ? abs(dx) : abs(dy);
    for (int i = 0; i <= n; i++) {
        if (pointille && i % (pointille * 2) >= pointille) continue;
        surf_rect(s, x0 + dx * i / n - ep / 2, y0 + dy * i / n - ep / 2, ep, ep, c);
    }
}

static void etoile(Surface *s, int k)
{
    int x = K.f->e[k][0], y = K.f->e[k][1], reste = 0;
    for (int i = 0; i < K.nb_t; i++) if (!K.fait[i] && (K.a[i] == k || K.b[i] == k)) reste++;
    bool ici = k == K.ici && !K.gagne, indice = K.ici < 0 && K.essais >= 3 && k == K.f->depart - 'A';
    u16 c = K.gagne || !reste ? COUL(255, 214, 110) : ici ? COUL(255, 255, 255) : COUL(176, 190, 240);
    if (ici || indice) ui_rect_arrondi(s, x - 10, y - 10, 21, 21, 10, indice ? COUL(90, 150, 110) : COUL(120, 92, 40), indice ? COUL(60, 110, 90) : COUL(90, 60, 40));
    int r = ici ? 7 : 6;
    for (int i = 0; i <= r; i++) {                 // une étoile à quatre branches
        int l = (r - i) * (r - i) / r / 2;
        surf_rect(s, x - l, y - i, 2 * l + 1, 1, c); surf_rect(s, x - l, y + i, 2 * l + 1, 1, c);
        surf_rect(s, x - i, y - l, 1, 2 * l + 1, c); surf_rect(s, x + i, y - l, 1, 2 * l + 1, c);
    }
    surf_rect(s, x - 1, y - 1, 3, 3, COUL(255, 255, 255));
}

static void entete(void)
{
    ui_entete(&ecran_bas, K.gagne ? K.f->titre : K.message[0] ? K.message : "Relie les étoiles d'un seul geste", COUL(58, 62, 140), COUL(26, 24, 74), false);
}

static void compteur(void)
{
    char m[24]; snprintf(m, sizeof(m), "%d / %d", K.faits, K.nb_t);
    surf_rect(&ecran_bas, 200, 146, 54, 16, NUIT);
    texte(&ecran_bas, 206, 147, m, strlen(m), COUL(255, 224, 140), NUIT, 1);
}

static void ciel(void)
{
    Surface *s = &ecran_bas;
    surf_rect(s, 0, 28, 256, 136, NUIT);
    unsigned r = 77;
    for (int k = 0; k < 60; k++) { r = r * 1103515245 + 12345; int x = (r >> 16) % 254, y = 30 + (r >> 8) % 130; surf_rect(s, x, y, 1, 1, k % 3 ? COUL(80, 84, 140) : COUL(150, 150, 200)); }
    for (int i = 0; i < K.nb_t; i++) if (!K.fait[i]) trait(s, K.f->e[K.a[i]][0], K.f->e[K.a[i]][1], K.f->e[K.b[i]][0], K.f->e[K.b[i]][1], 1, COUL(104, 110, 180), 3);
    for (int i = 0; i < K.nb_t; i++) if (K.fait[i]) {
        trait(s, K.f->e[K.a[i]][0], K.f->e[K.a[i]][1], K.f->e[K.b[i]][0], K.f->e[K.b[i]][1], 5, COUL(120, 84, 60), 0);
        trait(s, K.f->e[K.a[i]][0], K.f->e[K.a[i]][1], K.f->e[K.b[i]][0], K.f->e[K.b[i]][1], 3, K.gagne ? COUL(255, 244, 200) : COUL(255, 206, 104), 0);
    }
    for (int k = 0; k < K.f->nb; k++) etoile(s, k);
    if (!K.gagne) compteur();
}

void constel_dessiner(void)
{
    Surface *s = &ecran_bas;
    surf_rect(s, 0, 0, 256, 192, NUIT);
    entete(); ciel();
    if (!K.gagne) { bouton_dessiner(s, &b_retour, false); bouton_dessiner(s, &b_annuler, false); bouton_dessiner(s, &b_effacer, false); }
}

void constel_lancer(const char *nom)
{
    memset(&K, 0, sizeof(K));
    for (int i = 0; i < NB_FIGURES; i++) if (!strcmp(FIGURES[i].nom, nom)) K.f = &FIGURES[i];
    if (!K.f) return;
    for (const char *p = K.f->traits; *p && K.nb_t < MAX_T; p += p[2] ? 3 : 2) { K.a[K.nb_t] = p[0] - 'A'; K.b[K.nb_t++] = p[1] - 'A'; }
    K.actif = true; K.ici = -1;
    constel_dessiner();
}

static int sous_le_stylet(int rayon)
{
    int m = -1, d = rayon * rayon;
    for (int k = 0; k < K.f->nb; k++) {
        int x = entrees.tx - K.f->e[k][0], y = entrees.ty - K.f->e[k][1];
        if (x * x + y * y < d) { d = x * x + y * y; m = k; }
    }
    return m;
}

static void bloque(void)
{
    if (K.ici < 0 || K.faits == K.nb_t) return;
    for (int i = 0; i < K.nb_t; i++) if (!K.fait[i] && (K.a[i] == K.ici || K.b[i] == K.ici)) return;
    snprintf(K.message, sizeof(K.message), "Plus de chemin par ici !");
    SON(ERREUR); entete();
}

static void effacer(void)
{
    if (K.faits) K.essais++;
    memset(K.fait, 0, sizeof(K.fait)); K.faits = 0; K.ici = -1;
    snprintf(K.message, sizeof(K.message), "%s", K.essais >= 3 ? "L'étoile verte est un bon départ" : "");
    entete(); ciel();
}

int constel_maj(void)
{
    if (!K.actif) return 0;
    if (K.gagne) {
        if (--K.t <= 0) { K.actif = false; return 1; }
        if (K.t % 14 == 0 && K.t > 40) son_jouer_ex(SFX_SFX_CLOCHE, 1024 + (110 - K.t) * 10, 200);
        return 0;
    }
    if (entrees.touche) {
        if (bouton_touche(&b_retour, entrees.tx, entrees.ty)) { K.actif = false; return -1; }
        if (bouton_touche(&b_effacer, entrees.tx, entrees.ty)) { SON(CLIC); effacer(); return 0; }
        if (bouton_touche(&b_annuler, entrees.tx, entrees.ty)) {
            if (K.faits) {
                int i = K.pile[--K.faits];
                K.fait[i] = false; K.ici = K.a[i] == K.ici ? K.b[i] : K.a[i];
            } else K.ici = -1;
            K.message[0] = 0; SON(CLIC); entete(); ciel();
            return 0;
        }
    }
    if (!entrees.stylet || entrees.ty > 162) return 0;
    // un premier appui vise large ; en glissant, il faut passer près de l'étoile
    int k = sous_le_stylet(entrees.touche ? 18 : 12);
    if (k < 0 || k == K.ici) return 0;
    if (K.ici < 0 || (!K.faits && entrees.touche)) {
        bool voisine = false;
        if (K.ici >= 0) for (int i = 0; i < K.nb_t; i++) voisine |= (K.a[i] == K.ici && K.b[i] == k) || (K.b[i] == K.ici && K.a[i] == k);
        if (!voisine) { int v = K.ici; K.ici = k; K.message[0] = 0; entete(); SON(CLIC); if (v >= 0 || K.essais >= 3) ciel(); else etoile(&ecran_bas, k); return 0; }
    }
    for (int i = 0; i < K.nb_t; i++) {
        if (K.fait[i] || !((K.a[i] == K.ici && K.b[i] == k) || (K.b[i] == K.ici && K.a[i] == k))) continue;
        K.fait[i] = true; K.pile[K.faits++] = i; K.ici = k;
        son_jouer_ex(SFX_SFX_CLOCHE, 1024 + K.faits * 50, 190);
        if (K.faits == K.nb_t) { K.gagne = true; K.t = 110; constel_dessiner(); return 0; }
        if (K.message[0]) { K.message[0] = 0; entete(); }
        ciel(); bloque();
        return 0;
    }
    return 0;
}
