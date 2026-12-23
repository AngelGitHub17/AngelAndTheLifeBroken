// Mini-jeux tactiles (v0.14) : voir epreuves.h
#include "carte.h"
#include "epreuves.h"
#include "son.h"
#include "ecran.h"
#include "entrees.h"
#include "ui.h"
#include <stdlib.h>
#include <string.h>

static struct {
    bool actif;
    TypeEpreuve type;
    int t;                    // temps (images)
    // trace
    int px[3], py[3];         // départ, milieu, arrivée
    bool trace_en_cours, milieu_ok;
    int dx, dy;               // dernier point du tracé
    int message;              // >0 : « Recommence » affiché
    // souffle
    int energie;              // 0..1000
    int angle;                // 0..359
    int sx, sy;               // dernière position du stylet
    bool micro;
    // flamme
    int chaleur;              // 0..1000
    bool tenu;
    // ombre (v0.19) : position et vitesse en 1/16 de pixel, main (croix)
    int ox, oy, vx, vy, mx, my, calme;
    // soin (v0.20) : rayon de l'anneau (1/16 px), réussites, éclat d'une réussite
    int anneau, reussites, eclat, rate;
    // frappe (v0.21) : position du marteau (1/16 px), sens, fissure, coups justes
    int mx16, sens, fissure, coups, secousse;
    // esquive (v0.22) : couloir de Seth, minuterie, couloirs visés, éclairs tenus
    int couloir, minuterie, vises, tenus, touche;
    // sceaux (v0.23) : couleur de l'anneau (0 rouge, 1 orange), anneaux brisés, sort lancé
    int couleur, brises, sort, yeux_angel;
} E;

static const Bouton b_annuler = { 8, 160, 80, 26, "Annuler", 0 };

// --- micro ----------------------------------------------------------------
static u8 tampon_micro[1024] __attribute__((aligned(32)));
static volatile int volume_micro;   // 0..128

static void micro_rappel(void *donnees, int lg)
{
    const s8 *p = (const s8 *)donnees;
    int mini = 127, maxi = -128;
    for (int i = 0; i < lg; i += 2) {
        if (p[i] < mini) mini = p[i];
        if (p[i] > maxi) maxi = p[i];
    }
    volume_micro = (maxi - mini) / 2;
}

// --- dessin ---------------------------------------------------------------
static void point(Surface *s, int x, int y, u16 c)
{
    if (x >= 0 && x < ECRAN_L && y >= 0 && y < ECRAN_H)
        s->pixels[y * 256 + x] = c;
}

static void disque(Surface *s, int cx, int cy, int r, u16 c)
{
    for (int y = -r; y <= r; y++)
        for (int x = -r; x <= r; x++)
            if (x * x + y * y <= r * r) point(s, cx + x, cy + y, c);
}

static void anneau(Surface *s, int cx, int cy, int r, int ep, u16 c)
{
    for (int y = -r; y <= r; y++)
        for (int x = -r; x <= r; x++) {
            int d = x * x + y * y;
            if (d <= r * r && d >= (r - ep) * (r - ep)) point(s, cx + x, cy + y, c);
        }
}

static void ligne(Surface *s, int x0, int y0, int x1, int y1, int ep, u16 c)
{
    int n = abs(x1 - x0) > abs(y1 - y0) ? abs(x1 - x0) : abs(y1 - y0);
    if (n == 0) n = 1;
    for (int i = 0; i <= n; i++) {
        int x = x0 + (x1 - x0) * i / n, y = y0 + (y1 - y0) * i / n;
        disque(s, x, y, ep, c);
    }
}

// sinus en 1/256, angle en degrés
static int sinus(int a)
{
    static const short T[91] = {
        0, 4, 9, 13, 18, 22, 27, 31, 36, 40, 44, 49, 53, 58, 62, 66, 71, 75, 79, 83, 88, 92,
        96, 100, 104, 108, 112, 116, 120, 124, 128, 132, 136, 139, 143, 147, 150, 154, 158,
        161, 165, 168, 171, 175, 178, 181, 184, 187, 190, 193, 196, 199, 202, 204, 207, 210,
        212, 215, 217, 219, 222, 224, 226, 228, 230, 232, 234, 236, 237, 239, 241, 242, 243,
        245, 246, 247, 248, 249, 250, 251, 252, 253, 254, 254, 255, 255, 255, 256, 256, 256,
        256 };
    a %= 360;
    if (a < 0) a += 360;
    if (a <= 90) return T[a];
    if (a <= 180) return T[180 - a];
    if (a <= 270) return -T[a - 180];
    return -T[360 - a];
}

static void dessiner_rune(Surface *s, int x, int y, bool allumee, bool cible)
{
    u16 c = allumee ? COUL(160, 240, 255) : COUL(90, 130, 170);
    disque(s, x, y, 15, COUL(30, 40, 70));
    anneau(s, x, y, 15, 3, c);
    anneau(s, x, y, 8, 2, c);
    disque(s, x, y, 3, c);
    if (cible) anneau(s, x, y, 19, 1, COUL(246, 206, 96));
}

static void dessiner_trace(void)
{
    Surface *s = &ecran_bas;
    ui_fond(s);
    ui_entete(s, "Kaël trace un portail", COUL(40, 110, 170), COUL(20, 50, 90), false);
    texte_centre(s, 128, 28, "Pose le stylet sur la rune de gauche,", UI_TEXTE, UI_FOND_HAUT, 1);
    texte_centre(s, 128, 42, "passe par celle du milieu, lâche à droite.", UI_TEXTE,
                 UI_FOND_HAUT, 1);
    for (int i = 0; i < 3; i++)
        dessiner_rune(s, E.px[i], E.py[i], i == 0 || (i == 1 && E.milieu_ok), i == 0);
    bouton_dessiner(s, &b_annuler, false);
}

static void dessiner_moulin(void)
{
    Surface *s = &ecran_bas;
    int cx = 128, cy = 102;
    surf_rect(s, 40, 58, 176, 96, COUL(130, 180, 230));
    // tour
    for (int y = cy; y < 154; y++) {
        int w = 10 + (y - cy) / 4;
        surf_rect(s, cx - w, y, 2 * w, 1, COUL(226, 214, 188));
    }
    surf_rect(s, cx - 6, 138, 12, 16, COUL(118, 76, 46));
    // ailes
    for (int k = 0; k < 4; k++) {
        int a = E.angle + k * 90;
        int x1 = cx + sinus(a + 90) * 44 / 256, y1 = cy - sinus(a) * 44 / 256;
        ligne(s, cx, cy, x1, y1, 1, COUL(90, 56, 36));
        int xm = cx + sinus(a + 90) * 26 / 256, ym = cy - sinus(a) * 26 / 256;
        int px = sinus(a) * 6 / 256, py = sinus(a + 90) * 6 / 256;
        ligne(s, xm + px, ym + py, x1 + px, y1 + py, 3, COUL(244, 236, 214));
    }
    disque(s, cx, cy, 4, COUL(70, 42, 28));
    // jauge
    ui_jauge(s, 100, 168, 146, 10, E.energie, 1000);
}

static void dessiner_souffle_cadre(void)
{
    Surface *s = &ecran_bas;
    ui_fond(s);
    ui_entete(s, "Faire tourner le moulin", COUL(60, 140, 120), COUL(30, 70, 60), false);
    texte_centre(s, 128, 28, "Souffle dans le micro...", UI_TEXTE, UI_FOND_HAUT, 1);
    texte_centre(s, 128, 42, "... ou frotte les ailes avec le stylet !", UI_TEXTE,
                 UI_FOND_HAUT, 1);
    bouton_dessiner(s, &b_annuler, false);
    dessiner_moulin();
}

static void dessiner_flamme(void)
{
    Surface *s = &ecran_bas;
    surf_rect(s, 40, 56, 176, 100, COUL(16, 18, 30));
    int c = E.chaleur;
    // la braise grossit et rougit avec la chaleur
    int r = 10 + c / 60;
    u16 coul = c < 400 ? COUL(120, 40, 20) : c < 700 ? COUL(220, 90, 30) : c <= 880 ? COUL(255, 180, 60)
             : COUL(255, 250, 200);
    disque(s, 128, 112, r + 4, COUL(40, 20, 16));
    disque(s, 128, 112, r, coul);
    if (c >= 700 && c <= 880)
        for (int k = 0; k < 6; k++)
            disque(s, 128 + (k - 3) * 6, 112 - r - 4 - ((E.t / 3 + k * 5) % 10), 2, COUL(255, 220, 100));
    // jauge de chaleur avec la zone verte
    surf_rect(s, 56, 160, 144, 10, COUL(40, 40, 60));
    surf_rect(s, 56 + 144 * 700 / 1000, 160, 144 * 180 / 1000, 10, COUL(90, 200, 90));
    surf_rect(s, 56, 162, 144 * c / 1000, 6, coul);
}

static void dessiner_flamme_cadre(void)
{
    Surface *s = &ecran_bas;
    ui_fond(s);
    ui_entete(s, "Léo attise la flamme", COUL(190, 90, 30), COUL(100, 40, 16), false);
    texte_centre(s, 128, 28, "Maintiens le stylet sur la braise (ou A)...", UI_TEXTE, UI_FOND_HAUT, 1);
    texte_centre(s, 128, 42, "... et lâche quand la chaleur est dans le vert !", UI_TEXTE, UI_FOND_HAUT, 1);
    bouton_dessiner(s, &b_annuler, false);
    dessiner_flamme();
}

static int distance2(int x0, int y0, int x1, int y1);
static int fin(int r);

// --- ombre (v0.19) ----------------------------------------------------------
static void dessiner_ombre(void)
{
    Surface *s = &ecran_bas;
    surf_rect(s, 40, 56, 176, 100, COUL(28, 30, 58));
    int x = E.ox / 16, y = E.oy / 16;
    int r = 13 + ((E.t / 6) % 2);
    // une ombre noire aux reflets bleu nuit ; plus elle est calme, plus le bleu ressort
    disque(s, x, y + 3, r + 3, COUL(16, 18, 40));
    disque(s, x, y, r, COUL(10, 8, 18));
    for (int k = 0; k < 4; k++)       // petites flammèches d'ombre
        disque(s, x - 9 + k * 6, y - r + 1 - ((E.t / 4 + k * 3) % 4), 3, COUL(10, 8, 18));
    if (E.calme > 300) disque(s, x - 4, y - 5, 3, COUL(40, 60, 140));
    u16 oeil = E.calme > 700 ? COUL(170, 200, 255) : COUL(230, 230, 255);
    int fermes = E.calme > 700;
    surf_rect(s, x - 6, y - 2, 3, fermes ? 1 : 3, oeil);
    surf_rect(s, x + 3, y - 2, 3, fermes ? 1 : 3, oeil);
    // la main de Noam (croix)
    anneau(s, E.mx, E.my, 7, 1, COUL(120, 150, 230));
    ui_jauge(s, 100, 168, 146, 10, E.calme, 1000);
}

static void dessiner_ombre_cadre(void)
{
    Surface *s = &ecran_bas;
    ui_fond(s);
    ui_entete(s, drapeau("jadis") ? "Nox et le noir" : "Noam apaise une ombre", COUL(40, 50, 110), COUL(16, 20, 50), false);
    texte_centre(s, 128, 28, "Garde le stylet sur l'ombre (ou rejoins-la", UI_TEXTE, UI_FOND_HAUT, 1);
    texte_centre(s, 128, 42, "avec la croix) : elle se calme peu à peu.", UI_TEXTE, UI_FOND_HAUT, 1);
    bouton_dessiner(s, &b_annuler, false);
    dessiner_ombre();
}

static int maj_ombre(void)
{
    // l'ombre fuit au hasard ; plus elle se calme, plus elle ralentit
    if (E.t % 36 == 1) {
        int v = 26 - E.calme / 50;
        E.vx = (rand() % (2 * v + 1)) - v;
        E.vy = (rand() % (2 * v + 1)) - v;
    }
    E.ox += E.vx; E.oy += E.vy;
    if (E.ox < 56 * 16) { E.ox = 56 * 16; E.vx = -E.vx; }
    if (E.ox > 200 * 16) { E.ox = 200 * 16; E.vx = -E.vx; }
    if (E.oy < 72 * 16) { E.oy = 72 * 16; E.vy = -E.vy; }
    if (E.oy > 140 * 16) { E.oy = 140 * 16; E.vy = -E.vy; }
    if (entrees.maintenues & KEY_LEFT) E.mx -= 2;
    if (entrees.maintenues & KEY_RIGHT) E.mx += 2;
    if (entrees.maintenues & KEY_UP) E.my -= 2;
    if (entrees.maintenues & KEY_DOWN) E.my += 2;
    if (E.mx < 48) E.mx = 48;
    if (E.mx > 208) E.mx = 208;
    if (E.my < 64) E.my = 64;
    if (E.my > 148) E.my = 148;
    int x = E.ox / 16, y = E.oy / 16;
    bool pres = (entrees.stylet && distance2(entrees.tx, entrees.ty, x, y) < 22 * 22)
                || distance2(E.mx, E.my, x, y) < 16 * 16;
    if (entrees.stylet && entrees.ty > 56 && entrees.ty < 156) { E.mx = entrees.tx; E.my = entrees.ty; }
    if (pres) E.calme += 7;
    else if (E.calme > 0) E.calme -= 3;
    if (E.calme < 0) E.calme = 0;
    if (E.t % 2 == 0) dessiner_ombre();
    return E.calme >= 1000 ? fin(1) : 0;
}

// --- soin (v0.20) -----------------------------------------------------------
#define SOIN_CX 128
#define SOIN_CY 106
#define SOIN_R 22            // le cercle vert
#define SOIN_BUT 5

static void dessiner_soin(void)
{
    Surface *s = &ecran_bas;
    surf_rect(s, 40, 56, 176, 100, COUL(20, 40, 34));
    anneau(s, SOIN_CX, SOIN_CY, SOIN_R, 3, E.eclat ? COUL(200, 255, 200) : COUL(70, 200, 110));
    int r = E.anneau / 16;
    if (r > 4 && r < 49)
        anneau(s, SOIN_CX, SOIN_CY, r, 2, E.rate ? COUL(220, 120, 120) : COUL(170, 255, 210));
    // le cœur de la source : il grandit à chaque réussite
    disque(s, SOIN_CX, SOIN_CY, 6 + E.reussites * 2, COUL(90 + E.reussites * 30, 220, 160));
    for (int k = 0; k < SOIN_BUT; k++)
        disque(s, 92 + k * 18, 146, 4, k < E.reussites ? COUL(120, 255, 160) : COUL(50, 70, 60));
    ui_jauge(s, 100, 168, 146, 10, E.reussites, SOIN_BUT);
}

static void dessiner_soin_cadre(void)
{
    Surface *s = &ecran_bas;
    ui_fond(s);
    ui_entete(s, "Élina soigne", COUL(40, 120, 80), COUL(16, 50, 34), false);
    texte_centre(s, 128, 28, "Touche l'écran (ou A) quand l'anneau", UI_TEXTE, UI_FOND_HAUT, 1);
    texte_centre(s, 128, 42, "passe sur le cercle vert. 5 fois !", UI_TEXTE, UI_FOND_HAUT, 1);
    bouton_dessiner(s, &b_annuler, false);
    dessiner_soin();
}

static int maj_soin(void)
{
    E.anneau -= 16 + E.reussites * 3;              // de plus en plus vite
    if (E.anneau < 2 * 16) { E.anneau = 50 * 16; E.rate = 0; }
    if (E.eclat) E.eclat--;
    bool tape = (entrees.appuis & KEY_A)
                || (entrees.touche && !bouton_touche(&b_annuler, entrees.tx, entrees.ty));
    if (tape) {
        int ecart = E.anneau / 16 - SOIN_R;
        if (ecart >= -5 && ecart <= 5) {
            E.reussites++;
            E.eclat = 12;
            E.anneau = 50 * 16;
        } else {
            if (E.reussites > 0) E.reussites--;
            E.rate = 1;
        }
    }
    if (E.t % 2 == 0 || tape) dessiner_soin();
    return E.reussites >= SOIN_BUT ? fin(1) : 0;
}

// --- frappe (v0.21) ---------------------------------------------------------
#define FR_X0 52
#define FR_X1 204
#define FR_LARGE 8           // demi-largeur de la fissure

static void dessiner_frappe(void)
{
    Surface *s = &ecran_bas;
    int dx = E.secousse ? ((E.t & 1) ? 2 : -2) : 0;
    surf_rect(s, 40, 56, 176, 100, COUL(40, 34, 38));
    // le roc
    surf_rect(s, FR_X0 - 4 + dx, 92, FR_X1 - FR_X0 + 8, 40, COUL(110, 104, 100));
    surf_rect(s, FR_X0 - 4 + dx, 92, FR_X1 - FR_X0 + 8, 4, COUL(150, 144, 138));
    // la fissure, qui s'agrandit à chaque coup juste
    for (int k = 0; k <= E.coups; k++)
        surf_rect(s, E.fissure - 1 + dx + (k & 1 ? k : -k), 96 + k * 6, 3, 40 - k * 6 > 6 ? 12 : 6,
                  COUL(30, 20, 20));
    surf_rect(s, E.fissure - FR_LARGE + dx, 88, 2 * FR_LARGE, 3, COUL(255, 200, 80));
    // le marteau de Soren
    int m = E.mx16 / 16;
    surf_rect(s, m - 2, 62, 4, 22, COUL(120, 80, 50));
    surf_rect(s, m - 9, 78, 18, 10, COUL(170, 176, 190));
    for (int k = 0; k < 3; k++)
        disque(s, 110 + k * 18, 146, 4, k < E.coups ? COUL(255, 190, 80) : COUL(70, 60, 60));
    ui_jauge(s, 100, 168, 146, 10, E.coups, 3);
}

static void nouvelle_fissure(void)
{
    E.fissure = FR_X0 + 14 + rand() % (FR_X1 - FR_X0 - 28);
}

static void dessiner_frappe_cadre(void)
{
    Surface *s = &ecran_bas;
    ui_fond(s);
    ui_entete(s, "Soren brise le roc", COUL(140, 70, 40), COUL(50, 24, 16), false);
    texte_centre(s, 128, 28, "Frappe (écran ou A) quand le marteau", UI_TEXTE, UI_FOND_HAUT, 1);
    texte_centre(s, 128, 42, "passe sur la fissure. 3 coups justes !", UI_TEXTE, UI_FOND_HAUT, 1);
    bouton_dessiner(s, &b_annuler, false);
    dessiner_frappe();
}

static int maj_frappe(void)
{
    int v = 30 + E.coups * 10;                       // de plus en plus vite
    E.mx16 += E.sens * v;
    if (E.mx16 < FR_X0 * 16) { E.mx16 = FR_X0 * 16; E.sens = 1; }
    if (E.mx16 > FR_X1 * 16) { E.mx16 = FR_X1 * 16; E.sens = -1; }
    if (E.secousse) E.secousse--;
    bool tape = (entrees.appuis & KEY_A)
                || (entrees.touche && !bouton_touche(&b_annuler, entrees.tx, entrees.ty));
    if (tape) {
        int ecart = E.mx16 / 16 - E.fissure;
        if (ecart >= -FR_LARGE && ecart <= FR_LARGE) {
            E.coups++;
            E.secousse = 10;
            if (E.coups < 3) nouvelle_fissure();
        } else {
            E.secousse = 4;                          // le roc sonne, rien ne casse
        }
    }
    if (E.t % 2 == 0 || tape) dessiner_frappe();
    return E.coups >= 3 ? fin(1) : 0;
}

// --- esquive (v0.22) --------------------------------------------------------
#define ES_ECLAIR 10                     // durée de l'éclair (images)
#define ES_BUT 8

static int es_alerte(void) { return 46 - E.tenus * 2; }   // de moins en moins de temps

static void es_viser(void)
{
    int a = rand() % 3;
    E.vises = 1 << a;
    if (E.tenus >= 4) E.vises |= 1 << ((a + 1 + rand() % 2) % 3);   // deux couloirs à la fois
    E.minuterie = es_alerte() + ES_ECLAIR;
}

static void dessiner_esquive(void)
{
    Surface *s = &ecran_bas;
    surf_rect(s, 40, 56, 176, 100, COUL(40, 40, 64));
    bool eclair = E.minuterie <= ES_ECLAIR;
    for (int k = 0; k < 3; k++) {
        int x = 62 + k * 48;
        u16 fond = COUL(54, 54, 84);
        if (E.vises & (1 << k)) fond = eclair ? COUL(255, 250, 200) : ((E.t / 4) % 2 ? COUL(120, 90, 60) : COUL(80, 66, 70));
        surf_rect(s, x, 60, 36, 92, fond);
        if (eclair && (E.vises & (1 << k)))
            for (int y = 60; y < 150; y += 10)
                surf_rect(s, x + 14 + ((y / 10) % 2 ? 4 : -4), y, 6, 10, COUL(255, 230, 90));
    }
    // Seth (silhouette simple) dans son couloir
    int sx = 80 + E.couloir * 48;
    u16 c = E.touche ? COUL(255, 120, 120) : COUL(220, 220, 230);
    disque(s, sx, 124, 6, c);
    surf_rect(s, sx - 5, 130, 10, 16, COUL(60, 60, 70));
    for (int k = 0; k < ES_BUT; k++)
        disque(s, 72 + k * 16, 160 - 4, 3, k < E.tenus ? COUL(255, 230, 90) : COUL(70, 70, 90));
    ui_jauge(s, 100, 168, 146, 10, E.tenus, ES_BUT);
}

static void dessiner_esquive_cadre(void)
{
    Surface *s = &ecran_bas;
    ui_fond(s);
    ui_entete(s, drapeau("jadis") ? "Seth joue avec la foudre" : "Seth provoque la sentinelle", COUL(70, 70, 120), COUL(24, 24, 50), false);
    texte_centre(s, 128, 28, "Change de couloir avant que l'éclair", UI_TEXTE, UI_FOND_HAUT, 1);
    texte_centre(s, 128, 42, "tombe (toucher, ou gauche/droite).", UI_TEXTE, UI_FOND_HAUT, 1);
    bouton_dessiner(s, &b_annuler, false);
    dessiner_esquive();
}

static int maj_esquive(void)
{
    if ((entrees.appuis & KEY_LEFT) && E.couloir > 0) E.couloir--;
    if ((entrees.appuis & KEY_RIGHT) && E.couloir < 2) E.couloir++;
    if (entrees.stylet && entrees.ty > 56 && entrees.ty < 156 && entrees.tx >= 62 && entrees.tx < 206)
        E.couloir = (entrees.tx - 62) / 48;
    if (E.touche) E.touche--;
    E.minuterie--;
    if (E.minuterie == ES_ECLAIR / 2 && (E.vises & (1 << E.couloir))) {
        E.tenus = E.tenus >= 2 ? E.tenus - 2 : 0;          // touché : on recule
        E.touche = 20;
    }
    if (E.minuterie <= 0) {
        if (!E.touche) E.tenus++;
        if (E.tenus < ES_BUT) es_viser();
    }
    if (E.t % 2 == 0) dessiner_esquive();
    return E.tenus >= ES_BUT ? fin(1) : 0;
}

// --- bouclier (v0.23) : Elior ------------------------------------------------
#define BO_BUT 8

static int bo_chute(void) { return 64 - E.tenus * 3; }      // le trait tombe de plus en plus vite

static void bo_viser(void)
{
    E.vises = rand() % 3;
    E.minuterie = bo_chute();
}

static void dessiner_bouclier(void)
{
    Surface *s = &ecran_bas;
    surf_rect(s, 40, 56, 176, 100, COUL(36, 40, 60));
    int total = bo_chute();
    for (int k = 0; k < 3; k++) {
        int x = 62 + k * 48;
        surf_rect(s, x, 60, 36, 92, COUL(50, 56, 80));
        // l'habitant à protéger, en bas du couloir
        disque(s, x + 18, 136, 5, COUL(230, 200, 170));
        surf_rect(s, x + 13, 141, 10, 9, COUL(110, 90, 80));
    }
    // le trait d'ombre qui tombe
    int x = 62 + E.vises * 48 + 18;
    int y = 62 + (total - E.minuterie) * 56 / (total > 0 ? total : 1);
    for (int k = 0; k < 4; k++)
        if (y - k * 5 >= 66) disque(s, x, y - k * 5, 5 - k, COUL(70 + k * 10, 30, 110 + k * 20));
    // le bouclier d'Elior (runes vertes et dorées)
    int bx = 62 + E.couloir * 48;
    u16 c = E.touche ? COUL(255, 120, 120) : COUL(150, 230, 170);
    surf_rect(s, bx + 2, 120, 32, 4, c);
    for (int k = 0; k < 4; k++) disque(s, bx + 6 + k * 8, 118, 2, COUL(246, 206, 96));
    for (int k = 0; k < BO_BUT; k++)
        disque(s, 72 + k * 16, 156, 3, k < E.tenus ? COUL(150, 230, 170) : COUL(70, 70, 90));
    ui_jauge(s, 100, 168, 146, 10, E.tenus, BO_BUT);
}

static void dessiner_bouclier_cadre(void)
{
    Surface *s = &ecran_bas;
    ui_fond(s);
    ui_entete(s, "Elior relève la borne", COUL(60, 110, 90), COUL(20, 46, 40), false);
    texte_centre(s, 128, 28, "Place le bouclier sous le trait d'ombre", UI_TEXTE, UI_FOND_HAUT, 1);
    texte_centre(s, 128, 42, "(toucher le couloir, ou gauche/droite).", UI_TEXTE, UI_FOND_HAUT, 1);
    bouton_dessiner(s, &b_annuler, false);
    dessiner_bouclier();
}

static int maj_bouclier(void)
{
    if ((entrees.appuis & KEY_LEFT) && E.couloir > 0) E.couloir--;
    if ((entrees.appuis & KEY_RIGHT) && E.couloir < 2) E.couloir++;
    if (entrees.stylet && entrees.ty > 56 && entrees.ty < 156 && entrees.tx >= 62 && entrees.tx < 206)
        E.couloir = (entrees.tx - 62) / 48;
    if (E.touche) E.touche--;
    if (--E.minuterie <= 0) {
        if (E.couloir == E.vises) E.tenus++;
        else { E.tenus = E.tenus >= 1 ? E.tenus - 1 : 0; E.touche = 20; }
        if (E.tenus < BO_BUT) bo_viser();
    }
    if (E.t % 2 == 0) dessiner_bouclier();
    return E.tenus >= BO_BUT ? fin(1) : 0;
}

// --- sceaux (v0.23) : Angel --------------------------------------------------
#define SC_BUT 6
static const Bouton b_rouge = { 40, 132, 80, 22, "Rouge", 0 };
static const Bouton b_orange = { 136, 132, 80, 22, "Orange", 0 };

static int sc_delai(void) { return 110 - E.brises * 10; }

static void sc_nouveau(void)
{
    E.couleur = rand() % 2;
    E.minuterie = sc_delai();
}

static void dessiner_sceaux(void)
{
    Surface *s = &ecran_bas;
    surf_rect(s, 40, 56, 176, 100, COUL(40, 34, 30));
    u16 c = E.couleur ? COUL(255, 160, 50) : COUL(220, 50, 50);
    int r = 8 + 22 * E.minuterie / (sc_delai() > 0 ? sc_delai() : 1);
    anneau(s, 128, 100, 30, 2, COUL(120, 100, 70));
    anneau(s, 128, 100, r, 4, c);
    disque(s, 128, 100, 5, COUL(246, 206, 96));
    // les yeux d'Angel : couleur du dernier sort (orange : ils brillent déjà de cette couleur)
    if (E.yeux_angel) {
        const char *t = E.sort == 1 ? "Les yeux d'Angel brillent (orange)"
                                    : "Les yeux d'Angel deviennent rouges";
        texte_centre(s, 128, 58, t, E.sort == 1 ? COUL(255, 190, 90) : COUL(255, 110, 110), COUL(40, 34, 30), 1);
    }
    bouton_dessiner(s, &b_rouge, false);
    bouton_dessiner(s, &b_orange, false);
    for (int k = 0; k < SC_BUT; k++)
        disque(s, 88 + k * 16, 160, 3, k < E.brises ? COUL(246, 206, 96) : COUL(70, 70, 90));
}

static void dessiner_sceaux_cadre(void)
{
    Surface *s = &ecran_bas;
    ui_fond(s);
    ui_entete(s, "Angel brise le sceau", COUL(140, 70, 60), COUL(60, 26, 24), false);
    texte_centre(s, 128, 28, "Anneau rouge : magie démoniaque (L).", UI_TEXTE, UI_FOND_HAUT, 1);
    texte_centre(s, 128, 42, "Anneau orange : magie angélique (R).", UI_TEXTE, UI_FOND_HAUT, 1);
    bouton_dessiner(s, &b_annuler, false);
    dessiner_sceaux();
}

static int maj_sceaux(void)
{
    int choix = -1;
    if (entrees.appuis & KEY_L) choix = 0;
    if (entrees.appuis & KEY_R) choix = 1;
    if (entrees.touche && bouton_touche(&b_rouge, entrees.tx, entrees.ty)) choix = 0;
    if (entrees.touche && bouton_touche(&b_orange, entrees.tx, entrees.ty)) choix = 1;
    if (choix >= 0) {
        E.sort = choix;
        E.yeux_angel = 40;
        if (choix == E.couleur) {
            E.brises++;
            if (E.brises < SC_BUT) sc_nouveau();
        } else {
            E.brises = E.brises > 0 ? E.brises - 1 : 0;      // mauvaise magie : l'anneau se renforce
            sc_nouveau();
        }
    } else if (--E.minuterie <= 0) {
        E.brises = E.brises > 0 ? E.brises - 1 : 0;          // trop tard
        sc_nouveau();
    }
    if (E.yeux_angel) E.yeux_angel--;
    if (E.t % 2 == 0 || choix >= 0) dessiner_sceaux();
    return E.brises >= SC_BUT ? fin(1) : 0;
}

// --- logique --------------------------------------------------------------
void epreuve_lancer(TypeEpreuve type, int graine)
{
    memset(&E, 0, sizeof(E));
    E.actif = true;
    E.type = type;
    if (type == EPREUVE_TRACE) {
        srand(graine * 31 + 7);
        E.px[0] = 40;  E.py[0] = 80 + rand() % 60;
        E.px[1] = 128; E.py[1] = 70 + rand() % 70;
        E.px[2] = 216; E.py[2] = 80 + rand() % 60;
        dessiner_trace();
    } else if (type == EPREUVE_BOUCLIER) {
        srand(graine * 11 + 9);
        E.couloir = 1;
        bo_viser();
        E.minuterie += 40;
        dessiner_bouclier_cadre();
    } else if (type == EPREUVE_SCEAUX) {
        srand(graine * 19 + 1);
        sc_nouveau();
        E.minuterie += 40;
        dessiner_sceaux_cadre();
    } else if (type == EPREUVE_ESQUIVE) {
        srand(graine * 13 + 5);
        E.couloir = 1;
        es_viser();
        E.minuterie += 30;                                 // un peu de temps pour lire
        dessiner_esquive_cadre();
    } else if (type == EPREUVE_FRAPPE) {
        srand(graine * 31 + 7);
        E.mx16 = FR_X0 * 16; E.sens = 1;
        nouvelle_fissure();
        dessiner_frappe_cadre();
    } else if (type == EPREUVE_SOIN) {
        E.anneau = 50 * 16;
        dessiner_soin_cadre();
    } else if (type == EPREUVE_OMBRE) {
        srand(graine * 17 + 3);
        E.ox = 128 * 16; E.oy = 104 * 16; E.mx = 128; E.my = 148;
        dessiner_ombre_cadre();
    } else if (type == EPREUVE_FLAMME) {
        dessiner_flamme_cadre();
    } else {
        E.micro = soundMicRecord(tampon_micro, sizeof(tampon_micro), MicFormat_8Bit, 8000,
                                 micro_rappel) != 0;
        son_doucement(E.micro);              // v0.45 : le micro ne doit pas entendre la musique
        volume_micro = 0;
        dessiner_souffle_cadre();
    }
}

bool epreuve_active(void) { return E.actif; }

static int distance2(int x0, int y0, int x1, int y1)
{
    return (x1 - x0) * (x1 - x0) + (y1 - y0) * (y1 - y0);
}

static int fin(int r)
{
    if (E.type == EPREUVE_SOUFFLE && E.micro) soundMicOff();
    son_doucement(false);
    if (r > 0) SON(REUSSI);
    E.actif = false;
    return r;
}

int epreuve_maj(void)
{
    if (!E.actif) return 0;
    E.t++;
    if ((entrees.touche && bouton_touche(&b_annuler, entrees.tx, entrees.ty))
        || (entrees.appuis & KEY_B))
        return fin(-1);

    if (E.type == EPREUVE_TRACE) {
        Surface *s = &ecran_bas;
        if (E.message > 0 && --E.message == 0) dessiner_trace();
        if (entrees.touche && distance2(entrees.tx, entrees.ty, E.px[0], E.py[0]) < 22 * 22) {
            E.trace_en_cours = true;
            E.milieu_ok = false;
            E.dx = entrees.tx; E.dy = entrees.ty;
        } else if (E.trace_en_cours && entrees.stylet) {
            ligne(s, E.dx, E.dy, entrees.tx, entrees.ty, 1, COUL(150, 236, 255));
            E.dx = entrees.tx; E.dy = entrees.ty;
            if (!E.milieu_ok && distance2(E.dx, E.dy, E.px[1], E.py[1]) < 18 * 18) {
                E.milieu_ok = true;
                dessiner_rune(s, E.px[1], E.py[1], true, false);
            }
        } else if (E.trace_en_cours && !entrees.stylet) {
            E.trace_en_cours = false;
            if (E.milieu_ok && distance2(E.dx, E.dy, E.px[2], E.py[2]) < 22 * 22) {
                dessiner_rune(s, E.px[2], E.py[2], true, false);
                return fin(1);
            }
            dessiner_trace();
            texte_centre(s, 128, 150, "Le tracé s'est rompu... Recommence !",
                         COUL(255, 200, 160), UI_FOND_BAS, 1);
            E.message = 90;
        }
        return 0;
    }

    if (E.type == EPREUVE_OMBRE) return maj_ombre();
    if (E.type == EPREUVE_SOIN) return maj_soin();
    if (E.type == EPREUVE_FRAPPE) return maj_frappe();
    if (E.type == EPREUVE_ESQUIVE) return maj_esquive();
    if (E.type == EPREUVE_BOUCLIER) return maj_bouclier();
    if (E.type == EPREUVE_SCEAUX) return maj_sceaux();

    if (E.type == EPREUVE_FLAMME) {
        bool tient = (entrees.maintenues & KEY_A)
                     || (entrees.stylet && entrees.ty > 56 && entrees.ty < 156);
        if (tient) {
            E.tenu = true;
            E.chaleur += 9;
            if (E.chaleur > 1000) {          // trop fort : la braise s'étouffe
                E.chaleur = 0;
                E.tenu = false;
                dessiner_flamme_cadre();
                texte_centre(&ecran_bas, 128, 140, "Trop fort ! La braise s'étouffe...",
                             COUL(255, 200, 160), UI_FOND_BAS, 1);
            }
        } else if (E.tenu) {
            E.tenu = false;
            if (E.chaleur >= 700 && E.chaleur <= 880) return fin(1);
            E.chaleur = E.chaleur / 2;
        } else if (E.chaleur > 0) {
            E.chaleur -= 3;
        }
        if (E.t % 2 == 0) dessiner_flamme();
        return 0;
    }

    // souffle
    int gain = 0;
    if (E.micro && volume_micro > 18) gain += (volume_micro - 14) / 2;
    if (entrees.stylet && entrees.ty > 56 && entrees.ty < 156) {
        if (!entrees.touche) {
            int d = abs(entrees.tx - E.sx) + abs(entrees.ty - E.sy);
            if (d > 90) d = 90;                // un grand saut compte comme un frottement rapide
            gain += d / 3;
        }
        E.sx = entrees.tx; E.sy = entrees.ty;
    }
    E.energie += gain;
    if (E.energie > 4) E.energie -= 4;        // le vent retombe si on s'arrête
    E.angle = (E.angle + E.energie / 40) % 360;
    if (E.t % 2 == 0) dessiner_moulin();
    if (E.energie >= 1000) return fin(1);
    return 0;
}
