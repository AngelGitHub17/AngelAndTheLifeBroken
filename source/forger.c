#include <nds.h>
#include <stdio.h>
#include <string.h>
#include "forger.h"
#include "ecran.h"
#include "entrees.h"
#include "son.h"
#include "ui.h"

#define MAX_P 10
// La pièce, son titre, le nombre de coups, la durée de l'anneau (images), la marge, les points à frapper.
typedef struct { const char *nom, *titre; u8 nb, duree, marge; u8 p[MAX_P][2]; } Piece;
static const Piece PIECES[] = {
    { "clou", "Un clou d'argent", 4, 74, 13, { { 96, 92 }, { 122, 92 }, { 148, 92 }, { 172, 92 } } },
    { "etoile", "Une petite étoile", 6, 68, 12, { { 128, 62 }, { 162, 86 }, { 150, 118 }, { 106, 118 }, { 94, 86 }, { 128, 92 } } },
    { "marteau", "Un marteau", 7, 62, 11, { { 92, 78 }, { 128, 78 }, { 164, 78 }, { 164, 100 }, { 128, 100 }, { 92, 100 }, { 128, 90 } } },
    { "epee", "L'Épée de l'Aube", 10, 60, 11, { { 70, 92 }, { 92, 92 }, { 114, 92 }, { 136, 92 }, { 158, 92 }, { 180, 92 }, { 204, 92 }, { 150, 92 }, { 104, 92 }, { 196, 92 } } },
    { "foudre", "L'Épée de l'Aube", 3, 92, 17, { { 90, 92 }, { 146, 92 }, { 200, 92 } } },
};
#define NB_PIECES (int)(sizeof(PIECES) / sizeof(PIECES[0]))

static struct {
    bool actif, gagne;
    const Piece *p;
    int i, t, fin, essais, eclat, ex, ey;          // i : le point en cours ; t : l'âge de l'anneau ; eclat : les étincelles
    unsigned graine;
    char message[40];
} G;

static const Bouton b_retour = { 6, 166, 90, 24, "Retour", ICONE_AUCUNE };
#define FOND COUL(30, 18, 26)
#define Y0 30
#define Y1 162

bool forger_active(void) { return G.actif; }

static bool foudre(void) { return G.p && !strcmp(G.p->nom, "foudre"); }
static int hasard(int n) { G.graine = G.graine * 1103515245u + 12345u; return (G.graine >> 16) % n; }

static void entete(void)
{
    ui_entete(&ecran_bas, G.gagne ? G.p->titre : G.message[0] ? G.message : "Frappe quand l'anneau se ferme", foudre() ? COUL(160, 60, 70) : COUL(190, 96, 44), foudre() ? COUL(70, 20, 50) : COUL(96, 34, 34), false);
}

static void disque(Surface *s, int cx, int cy, int r, u16 c)
{
    for (int y = -r; y <= r; y++) { int l = 0; while ((l + 1) * (l + 1) + y * y <= r * r) l++; surf_rect(s, cx - l, cy + y, 2 * l + 1, 1, c); }
}

static void anneau(Surface *s, int cx, int cy, int r, u16 c)
{
    for (int a = 0; a < 64; a++) {
        int x = cx + ((sinLerp((a * 512 + 8192) & 32767) * r) >> 12), y = cy + ((sinLerp(a * 512) * r) >> 12);
        if (y > Y0 && y < Y1 - 2) surf_rect(s, x - 1, y - 1, 3, 3, c);
    }
}

// La chaleur monte à chaque bon coup
static u16 chaleur(int plus)
{
    int k = G.gagne ? 10 : G.i * 10 / G.p->nb + plus;
    if (k > 10) k = 10;
    return k < 5 ? ui_melange(COUL(150, 60, 40), COUL(250, 130, 50), k, 5) : ui_melange(COUL(250, 130, 50), COUL(255, 240, 190), k - 5, 5);
}

static void piece(Surface *s)
{
    u16 c = chaleur(0), l = chaleur(4), o = COUL(90, 30, 30);
    const char *n = G.p->nom;
    if (!strcmp(n, "clou")) {
        surf_rect(s, 82, 86, 98, 13, o); surf_rect(s, 84, 88, 96, 9, c); surf_rect(s, 84, 88, 96, 3, l);
        surf_rect(s, 72, 76, 14, 33, o); surf_rect(s, 74, 78, 10, 29, c);
        for (int k = 0; k < 12; k++) surf_rect(s, 180 + k, 87 + k / 2, 1, 11 - k * 11 / 12, c);
    } else if (!strcmp(n, "etoile")) {
        for (int j = -44; j <= 44; j++) for (int k = -46; k <= 46; k += 2) {
            int a = abs(k), b = j;                 // cinq branches, à la main
            bool dans = (b < -6 && a < (b + 46) * 9 / 26) || (b >= -16 && b < 8 && a < 46 - (b + 16) * 26 / 24) || (b >= 4 && a > (b - 14) && a < 20 + (b - 4) / 3 && b < 42 && a >= (b - 20) * 28 / 22);
            if (dans) surf_rect(s, 128 + k, 94 + j, 2, 1, b < -14 ? l : c);
        }
    } else if (!strcmp(n, "marteau")) {
        surf_rect(s, 120, 104, 16, 44, COUL(96, 60, 42)); surf_rect(s, 122, 104, 4, 44, COUL(140, 94, 60));
        surf_rect(s, 74, 64, 108, 48, o); surf_rect(s, 77, 67, 102, 42, c); surf_rect(s, 77, 67, 102, 8, l); surf_rect(s, 92, 64, 4, 48, o); surf_rect(s, 160, 64, 4, 48, o);
    } else {                                       // l'épée, couchée : la garde à gauche, la pointe à droite
        surf_rect(s, 26, 87, 26, 11, COUL(80, 46, 52)); disque(s, 24, 92, 7, COUL(226, 184, 90));
        surf_rect(s, 52, 66, 9, 53, COUL(150, 104, 44)); surf_rect(s, 53, 67, 5, 51, COUL(236, 196, 96));
        surf_rect(s, 61, 82, 152, 21, o); surf_rect(s, 61, 84, 152, 17, c); surf_rect(s, 61, 84, 152, 5, l); surf_rect(s, 61, 92, 140, 1, o);
        for (int k = 0; k < 24; k++) { int h = 19 - k * 19 / 24; surf_rect(s, 213 + k, 92 - h / 2, 1, h + 1, k % 24 > 21 ? o : c); }
    }
}

static void scene(void)
{
    Surface *s = &ecran_bas;
    surf_rect(s, 0, 28, 256, Y1 - 28, FOND);
    for (int k = 0; k < 10; k++) surf_rect(s, 0, 28 + k * 3, 256, 1, ui_melange(FOND, COUL(90, 34, 30), 10 - k, 14));
    // l'enclume
    surf_rect(s, 34, 122, 188, 14, COUL(70, 68, 92)); surf_rect(s, 34, 122, 188, 3, COUL(130, 130, 160)); surf_rect(s, 92, 136, 72, 12, COUL(52, 50, 72)); surf_rect(s, 74, 148, 108, 14, COUL(62, 60, 84)); surf_rect(s, 74, 148, 108, 2, COUL(104, 102, 132));
    piece(s);
    if (foudre()) for (int k = 0; k < 4; k++) {    // la foudre court le long de la lame
        int x = 62 + hasard(150), y = 92;
        for (int j = 0; j < 9; j++) { int nx = x + hasard(13) - 6, ny = y - 7; for (int q = 0; q <= 7; q++) surf_rect(s, x + (nx - x) * q / 7, y - q, 2, 1, j < 2 ? COUL(255, 255, 240) : COUL(255, 110, 100)); x = nx; y = ny; if (y < Y0 + 8) break; }
    }
    for (int k = 0; k < G.p->nb; k++) ui_rect_arrondi(s, 128 - G.p->nb * 6 + k * 12 + 2, 150, 8, 8, 3, k < G.i ? COUL(255, 224, 120) : COUL(44, 36, 56), k < G.i ? COUL(236, 150, 60) : COUL(36, 28, 46));
    if (G.eclat > 0) for (int k = 0; k < 16; k++) {
        int a = k * 2048 + G.eclat * 90, r = (13 - G.eclat) * 4 + k % 3 * 3, x = G.ex + ((sinLerp((a + 8192) & 32767) * r) >> 12), y = G.ey + ((sinLerp(a & 32767) * r) >> 12);
        if (x > 2 && x < 252 && y > Y0 && y < Y1 - 3) surf_rect(s, x, y, 3, 3, k % 2 ? COUL(255, 236, 160) : foudre() ? COUL(255, 90, 90) : COUL(255, 160, 70));
    }
    if (G.gagne || G.t < 0) return;
    int x = G.p->p[G.i][0], y = G.p->p[G.i][1], d = G.p->duree, r = 9 + (d - G.t) * 34 / d;
    if (r < 5) r = 5;
    bool bon = abs(G.t - d) <= G.p->marge;
    disque(s, x, y, 8, COUL(80, 30, 40)); disque(s, x, y, 6, bon ? COUL(255, 255, 255) : COUL(255, 206, 110));
    anneau(s, x, y, r, bon ? COUL(255, 255, 255) : COUL(120, 220, 255));
}

void forger_dessiner(void)
{
    surf_rect(&ecran_bas, 0, 0, 256, 192, FOND);
    entete(); scene();
    if (!G.gagne && !foudre()) bouton_dessiner(&ecran_bas, &b_retour, false);
}

void forger_lancer(const char *nom)
{
    memset(&G, 0, sizeof(G));
    for (int i = 0; i < NB_PIECES; i++) if (!strcmp(PIECES[i].nom, nom)) G.p = &PIECES[i];
    if (!G.p) return;
    G.actif = true; G.t = -30; G.graine = 7919;
    forger_dessiner();
}

static void rate(const char *m) { snprintf(G.message, sizeof(G.message), "%s", m); SON(RATE); G.essais++; G.t = -14; entete(); }

int forger_maj(void)
{
    if (!G.actif) return 0;
    if (G.eclat > 0) G.eclat--;
    if (G.gagne) {
        if (--G.fin <= 0) { G.actif = false; return 1; }
        if (G.fin % 3 == 0) scene();
        return 0;
    }
    G.t++;
    int d = G.p->duree, marge = G.p->marge + (G.essais > 6 ? 5 : 0);       // de plus en plus indulgent
    bool a = entrees.appuis & KEY_A, stylet = false;
    if (entrees.touche) {
        if (!foudre() && bouton_touche(&b_retour, entrees.tx, entrees.ty)) { G.actif = false; return -1; }
        int x = entrees.tx - G.p->p[G.i][0], y = entrees.ty - G.p->p[G.i][1];
        stylet = x * x + y * y < 30 * 30;
    }
    if (G.t >= 0 && (a || stylet)) {
        if (abs(G.t - d) <= marge) {
            G.ex = G.p->p[G.i][0]; G.ey = G.p->p[G.i][1]; G.eclat = 13; G.message[0] = 0;
            son_jouer_ex(SFX_SFX_CLOCHE, 620 + G.i * 34, 255); SON(PARE);
            if (foudre()) SON(ECLAIR);
            entete();
            if (++G.i == G.p->nb) { G.gagne = true; G.fin = 80; forger_dessiner(); return 0; }
            G.t = -16;
        } else rate(G.t < d ? "Trop tôt ! Attends l'anneau" : "Trop tard !");
    } else if (G.t > d + marge) rate("Trop tard ! On reprend");
    if (G.t % 2 == 0) scene();
    return 0;
}
