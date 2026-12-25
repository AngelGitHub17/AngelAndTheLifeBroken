// Version 3DS : le moteur 3D. Les cartes du jeu (des tuiles vues de dessus) deviennent un décor en volume :
// les murs montent, les objets se redressent, l'eau descend, et les personnages sont posés dedans.
#include <3ds.h>
#include <citro3d.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "scene3d.h"
#include "gen/tuiles3d.h"
#include "monde_shbin.h"

#define TRANSFERT (GX_TRANSFER_FLIP_VERT(0) | GX_TRANSFER_OUT_TILED(0) | GX_TRANSFER_RAW_COPY(0) | GX_TRANSFER_IN_FORMAT(GX_TRANSFER_FMT_RGBA8) | GX_TRANSFER_OUT_FORMAT(GX_TRANSFER_FMT_RGB8) | GX_TRANSFER_SCALING(GX_TRANSFER_SCALE_NO))
typedef struct { float x, y, z, mur, u, v; u8 c[4]; } Sommet;
#define MAX_CARTE 48000
#define MAX_VIF 6000

static C3D_RenderTarget *cible[2], *cible_bas;
static DVLB_s *dvlb; static shaderProgram_s prog; static int u_proj, u_coupe;
static C3D_Tex t_tuiles, t_perso, t_petit, t_haut, t_bas, t_lueur, t_cine;
static Sommet *carte_v, *vif;
static int nb_carte, nb_ombres_fixes, nb_vif;       // la carte : [0, nb_carte[ opaque, puis nb_ombres_fixes sommets mélangés
static u16 copie_haut[256 * 192], copie_bas[256 * 192];
static struct { float x, y, z; u8 c[3]; u8 k; } lampes[128]; static int nb_lampes;
static u8 morton8[64];
static struct { float x, y; u32 c; bool pluie; } etinc[64]; static int nb_etinc;
void rendu_etincelle(float x, float y, int r, int g, int b, bool pluie) { if (x < 0) { nb_etinc = 0; return; } if (nb_etinc < 64) { etinc[nb_etinc].x = x; etinc[nb_etinc].y = y; etinc[nb_etinc].c = (r > 255 ? 255 : r) | (g > 255 ? 255 : g) << 8 | (b > 255 ? 255 : b) << 16 | 0xD0000000u; etinc[nb_etinc++].pluie = pluie; } }
static bool cine_vue; int cine_force = 256;
int vue_choisie;                                    // R : de près, normale, de haut

// --- la caméra ---
static const struct { float pente, dist, y; } VUES[3] = { { 40, 16.5f, 0.7f }, { 30, 11.5f, 1.0f }, { 58, 21, 0 } };
static float cam_p = 40, cam_d = 16.5f, cam_y = 0.7f, cam_x = 8, cam_z = 6, coupe_z = 99;
#define FOV 30.0f
#define TH_PENTE 24.0f
#define TH_DIST 15.0f
#define TH_X 8.0f
#define TH_Y 1.2f
#define TH_Z 7.5f
static float rad(float d) { return d * 0.01745329f; }

static void melanger_init(void) { for (int y = 0; y < 8; y++) for (int x = 0; x < 8; x++) { int m = 0; for (int b = 0; b < 3; b++) m |= ((x >> b & 1) << (2 * b)) | ((y >> b & 1) << (2 * b + 1)); morton8[y * 8 + x] = m; } }
static inline u16 couleur(u16 c) { return ((c & 31) << 11) | ((c >> 5 & 31) << 6) | ((c >> 10 & 31) << 1) | (c >> 15); }

static void ecrire(C3D_Tex *t, int x0, int y0, int l, int h, const u16 *px, int pas)
{
    u16 *d = t->data; int large = t->width / 8;
    for (int by = 0; by < h / 8; by++)
        for (int bx = 0; bx < l / 8; bx++) {
            u16 *o = d + ((y0 / 8 + by) * large + x0 / 8 + bx) * 64;
            const u16 *s = px + by * 8 * pas + bx * 8;
            for (int y = 0; y < 8; y++, s += pas) for (int x = 0; x < 8; x++) o[morton8[y * 8 + x]] = couleur(s[x]);
        }
}
void rendu_texture(int page, int x, int y, int l, int h, const u16 *px)
{
    C3D_Tex *t = page ? &t_petit : &t_perso;
    ecrire(t, x, y, l, h, px, l); C3D_TexFlush(t);
}

// --- les tuiles ---
static float blanc_u, blanc_v;                     // un point blanc de la planche de tuiles, pour les faces unies
static FILE *f_tuiles;
static void tuile_charger(int place, const u16 *t)
{
    u16 *d = t_tuiles.data; int sx = place % 16, sy = place / 16;
    for (int by = 0; by < 4; by++) memcpy(d + ((sy * 4 + by) * 64 + sx * 4) * 64, t + by * 256, 512);
}
static int globale(int id) { return id < TUILES3D_COMMUNES || !scene_banque ? id : scene_banque + id - TUILES3D_COMMUNES; }
static int locale(int g) { return g < TUILES3D_COMMUNES ? g : g - scene_banque + TUILES3D_COMMUNES; }
void rendu_banque(void)
{
    static u16 t[1024 * 8]; static bool communes;
    if (!f_tuiles) f_tuiles = fopen("nitro:/tuiles.bin", "rb");
    if (!f_tuiles) return;
    if (!communes) { for (int i = 0; i < TUILES3D_COMMUNES; i++) { if (fread(t, 2048, 1, f_tuiles) == 1) tuile_charger(i, t); } communes = true; }
    if (scene_banque) {
        int n = TUILES3D_NB - scene_banque; if (n > 256 - TUILES3D_COMMUNES) n = 256 - TUILES3D_COMMUNES;
        fseek(f_tuiles, scene_banque * 2048, SEEK_SET);
        for (int i = 0; i < n; i++) if (fread(t, 2048, 1, f_tuiles) == 1) tuile_charger(TUILES3D_COMMUNES + i, t);
    }
    // une case de la planche ne sert jamais (le vide) : on y met du blanc, pour les faces unies
    for (int i = 0; i < TUILES3D_COMMUNES; i++) if (tuiles3d[i].classe == V_RIEN) { memset(t, 0xFF, 2048); tuile_charger(i, t); blanc_u = (i % 16 * 32 + 16) / 512.0f; blanc_v = 1 - (i / 16 * 32 + 16) / 512.0f; break; }
    C3D_TexFlush(&t_tuiles);
}

// --- fabriquer le décor ---
static Sommet *ou; static int reste;
static int enc[3] = { 256, 256, 256 };              // la couleur en cours (256 : telle quelle)
static void encre(const unsigned char *c, float f) { for (int i = 0; i < 3; i++) enc[i] = c ? (int)(c[i] * f * 256 / 255) : 256; }
static inline u8 octet(int v) { return v > 255 ? 255 : v; }
static void som(float x, float y, float z, float m, float u, float v, int c, int a) { *ou++ = (Sommet){ x, y, z, m, u, v, { octet(c * enc[0] >> 8), octet(c * enc[1] >> 8), octet(c * enc[2] >> 8), a } }; }
static void quad(const float p[4][3], float m, float u0, float v0, float u1, float v1, const int c[4], int a)
{   // les coins : haut gauche, haut droite, bas gauche, bas droite
    if (reste < 6) return;
    reste -= 6;
    static const int O[6] = { 0, 2, 1, 1, 2, 3 };
    for (int k = 0; k < 6; k++) { int i = O[k]; som(p[i][0], p[i][1], p[i][2], m, i & 1 ? u1 : u0, i & 2 ? v1 : v0, c[i], a); }
}
typedef struct { float u0, v0, u1, v1; } Uv;
static Uv uv(int g) { int p = locale(g), x = p % 16 * 32, y = p / 16 * 32; return (Uv){ (x + .5f) / 512, 1 - (y + .5f) / 512, (x + 31.5f) / 512, 1 - (y + 31.5f) / 512 }; }
static int lire_case(int x, int y)
{
    if (scene_theatre) { x = x < 0 ? 0 : x > 15 ? 15 : x; y = y < 0 ? 0 : y > 11 ? 11 : y; }
    if (x < 0 || y < 0 || x >= GRILLE || y >= GRILLE) return -1;
    return globale(scene_grille[y][x]);
}
static int classe(int x, int y) { int g = lire_case(x, y); return g < 0 || g >= TUILES3D_NB ? V_RIEN : tuiles3d[g].classe; }
static bool plein(int c) { return c == V_MUR || c == V_DESSUS; }
static bool creux(int c) { return c == V_BAS || c == V_BORD || c == V_RIEN; }
#define BAS_Y -0.5f

// v0.71 : toutes les faces du décor passent par ici : une image (g >= 0) ou une couleur unie (g < 0, voir encre())
static void face(const float p[4][3], float m, int g, const int c[4])
{
    if (g < 0) { quad(p, m, blanc_u, blanc_v, blanc_u, blanc_v, c, 255); return; }
    Uv t = uv(g); quad(p, m, t.u0, t.v0, t.u1, t.v1, c, 255);
}
static void sol(float x, float y, float z, int g, const int c[4])
{
    const float p[4][3] = { { x, y, z }, { x + 1, y, z }, { x, y, z + 1 }, { x + 1, y, z + 1 } }; face(p, 0, g, c);
}
static void debout(float cx, float z, float l, float h, float y0, int g, int c, float m)
{
    const float p[4][3] = { { cx - l / 2, y0 + h, z }, { cx + l / 2, y0 + h, z }, { cx - l / 2, y0, z }, { cx + l / 2, y0, z } };
    const int k[4] = { c, c, c, c }; face(p, m, g, k);
}

// Le contour d'une case, dans le sens des aiguilles d'une montre depuis le coin haut gauche. Un coin peut être arrondi.
typedef struct { float x, z, nx, nz; bool cote; signed char bord; } Point;          // cote : le segment qui part de ce point donne sur le vide
static const float NB[4][2] = { { 0, -1 }, { 1, 0 }, { 0, 1 }, { -1, 0 } };         // haut, droite, bas, gauche
#define ARC 4
static int contour(float x, float z, const bool ext[4], const float r[4], Point *P)
{
    int n = 0;
    for (int k = 0; k < 4; k++) {                   // le coin k est entre le bord k-1 et le bord k
        int av = (k + 3) % 4; float cx = x + (k == 1 || k == 2), cz = z + (k >= 2);
        if (r[k] > 0) {
            float ox = cx + (k == 1 || k == 2 ? -r[k] : r[k]), oz = cz + (k >= 2 ? -r[k] : r[k]);
            for (int i = 0; i <= ARC; i++) { float a = 3.14159265f + (k + (float)i / ARC) * 1.57079633f, c = cosf(a), t = sinf(a); P[n++] = (Point){ ox + c * r[k], oz + t * r[k], c, t, i < ARC ? true : ext[k], i < ARC ? 4 : k }; }
        } else { float nx = 0, nz = 0; if (ext[av]) { nx += NB[av][0]; nz += NB[av][1]; } if (ext[k]) { nx += NB[k][0]; nz += NB[k][1]; } P[n++] = (Point){ cx, cz, nx, nz, ext[k], k }; }
    }
    return n;
}
static float melange(const int c[4], float u, float v) { return (c[0] * (1 - u) + c[1] * u) * (1 - v) + (c[2] * (1 - u) + c[3] * u) * v; }
static void couvercle(const Point *P, int n, float x, float z, float y, float b, float m, int g, const int c[4])     // la face du dessus, rentrée de b
{
    Uv t = g >= 0 ? uv(g) : (Uv){ blanc_u, blanc_v, blanc_u, blanc_v }; bool carre = n == 4;
    if (carre) {
        float p[4][3]; static const int O[4] = { 0, 1, 3, 2 };
        for (int i = 0; i < 4; i++) { const Point *q = &P[O[i]]; p[i][0] = q->x - q->nx * b; p[i][1] = y; p[i][2] = q->z - q->nz * b; }
        quad(p, m, t.u0, t.v0, t.u1, t.v1, c, 255); return;
    }
    for (int i = 0; i < n && reste >= 3; i++) {
        const Point *q[2] = { &P[i], &P[(i + 1) % n] }; som(x + .5f, y, z + .5f, m, (t.u0 + t.u1) / 2, (t.v0 + t.v1) / 2, melange(c, .5f, .5f), 255);
        for (int k = 0; k < 2; k++) { float px = q[k]->x - q[k]->nx * b, pz = q[k]->z - q[k]->nz * b, u = px - x, v = pz - z; som(px, y, pz, m, t.u0 + (t.u1 - t.u0) * u, t.v0 + (t.v1 - t.v0) * v, melange(c, u, v), 255); }
        reste -= 3;
    }
}
static int lumiere_cote(float nx, float nz) { return (int)(205 + nz * 45 + nx * 14); }        // la lumière vient de devant
static void bande(const Point *a, const Point *b, float y0, float y1, float r0, float r1, float m, int g, int c0, int c1)   // une bande le long d'un segment : de y0 (rentré de r0) à y1 (rentré de r1)
{
    const float p[4][3] = { { a->x - a->nx * r1, y1, a->z - a->nz * r1 }, { b->x - b->nx * r1, y1, b->z - b->nz * r1 }, { a->x - a->nx * r0, y0, a->z - a->nz * r0 }, { b->x - b->nx * r0, y0, b->z - b->nz * r0 } };
    int la = a->bord < 4 ? lumiere_cote(NB[a->bord][0], NB[a->bord][1]) : lumiere_cote(a->nx, a->nz), lb = a->bord < 4 ? la : lumiere_cote(b->nx, b->nz);
    const int c[4] = { la * c1 >> 8, lb * c1 >> 8, la * c0 >> 8, lb * c0 >> 8 };
    if (a->bord == 2 && g >= 0) { const float q[4][3] = { { p[1][0], p[1][1], p[1][2] }, { p[0][0], p[0][1], p[0][2] }, { p[3][0], p[3][1], p[3][2] }, { p[2][0], p[2][1], p[2][2] } }; face(q, m, g, c); return; }
    face(p, m, g, c);
}
// Une boîte propre : l'image devant, des couleurs unies prises dans l'image pour le dessus et les côtés
static void boite(float x0, float x1, float z0, float z1, float y0, float h, int g, bool cube, bool og, bool od)
{
    const Tuile3D *t = &tuiles3d[g]; const unsigned char *k = t->cadre; Uv u = uv(g); float px = (u.u1 - u.u0) / 31, py = (u.v1 - u.v0) / 31, a = .05f, y1 = y0 + h;
    float u0 = u.u0 + px * k[0], u1 = u.u0 + px * (k[2] - 1), v0 = u.v0 + py * k[1], v1 = u.v0 + py * (k[3] - 1); static const int U[4] = { 255, 255, 255, 255 };
    encre(NULL, 1); { const float p[4][3] = { { x0, y1 - a, z1 }, { x1, y1 - a, z1 }, { x0, y0, z1 }, { x1, y0, z1 } }; static const int F[4] = { 250, 250, 215, 215 }; quad(p, 0, u0, v0, u1, v1, F, 255); }
    float gx = og ? x0 : x0 + a, dx = od ? x1 : x1 - a;
    if (!cube) encre(t->dessus, 1.45f); { const float p[4][3] = { { gx, y1, z1 - a }, { dx, y1, z1 - a }, { x0, y1 - a, z1 }, { x1, y1 - a, z1 } }; if (cube) encre(t->dessus, 1.5f); face(p, 0, -1, U); }
    if (cube) encre(NULL, 1); else encre(t->dessus, 1.12f);
    { const float p[4][3] = { { gx, y1, z0 }, { dx, y1, z0 }, { gx, y1, z1 - a }, { dx, y1, z1 - a } }; if (cube) quad(p, 0, u0, v0, u1, v1, U, 255); else face(p, 0, -1, U); }
    for (int d = 0; d < 2; d++) {
        if (d ? od : og) continue;
        float x = d ? x1 : x0, xi = d ? dx : gx; const float p[4][3] = { { x, y1 - a, z0 }, { x, y1 - a, z1 }, { x, y0, z0 }, { x, y0, z1 } }, q[4][3] = { { xi, y1, z0 }, { xi, y1, z1 - a }, { x, y1 - a, z0 }, { x, y1 - a, z1 } };
        static const int C[4] = { 165, 185, 105, 125 };
        if (cube) { encre(NULL, 1); quad(p, 0, u0, v0, u1, v1, C, 255); } else { encre(t->cote, 1); face(p, 0, -1, C); }
        encre(t->dessus, 1.25f); face(q, 0, -1, U);
    }
    encre(NULL, 1);
}
// un mur qui aurait un passage derrière lui reste bas : sinon il le cacherait
#define MUR_BAS 1.0f
static float hauteur(int x, int y)
{
    if (scene_theatre) return HAUT_MUR;
    while (plein(classe(x, y))) y--;
    for (int k = 0; k < 2; k++) { int c = classe(x, y - k); if (c != V_RIEN && c != V_BAS && c != V_BORD) return MUR_BAS; }
    return HAUT_MUR;
}
static void lampe(float x, float y, float z, u16 c)
{
    if (nb_lampes >= 128) return;
    int k = nb_lampes++; lampes[k].x = x; lampes[k].y = y; lampes[k].z = z; lampes[k].k = k * 37;
    lampes[k].c[0] = (c & 31) << 3; lampes[k].c[1] = (c >> 5 & 31) << 3; lampes[k].c[2] = (c >> 10 & 31) << 3;
}

static u16 eaux[1100]; static int nb_eaux;          // premiers sommets des cases d'eau, pour les faire onduler
static void eau_onduler(void)
{
    if (!nb_eaux || (scene_temps & 1)) return;
    float t = scene_temps * .045f;
    for (int i = 0; i < nb_eaux; i++) {
        Sommet *s = carte_v + eaux[i]; if (!scene_theatre && (fabsf(s->x - cam_x) > 14 || fabsf(s->z - cam_z) > 14)) continue;
        for (int k = 0; k < 6; k++) { float w = sinf(s[k].x * 1.1f + t) + sinf(s[k].z * 1.7f - s[k].x * .6f + t * 1.4f); int c = 218 + (int)(w * 18); s[k].c[0] = s[k].c[1] = s[k].c[2] = c; s[k].y = BAS_Y + w * .025f; }
        GSPGPU_FlushDataCache(s, 6 * sizeof(Sommet));
    }
}

static struct { float x, z, l; } omb[1100]; static int nb_omb;
static void ombre(float x, float z, float l) { if (nb_omb < 1100) { omb[nb_omb].x = x; omb[nb_omb].z = z; omb[nb_omb++].l = l; } }

// sous un objet, le sol de sa tuile n'est pas toujours celui de la salle : dans ce cas, on prend le plus courant autour
static int sol_voisin(int x, int y, int f)
{
    int v[8], n = 0, mieux = f, nb = 0; const unsigned char *a = tuiles3d[f].moy;
    for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
        if ((!i && !j) || classe(x + i, y + j) != V_SOL) continue;
        int g = lire_case(x + i, y + j); const unsigned char *b = tuiles3d[g].moy;
        if (abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2]) < 60) return f;
        v[n++] = g;
    }
    for (int i = 0; i < n; i++) { int k = 0; for (int j = 0; j < n; j++) k += v[i] == v[j]; if (k > nb) { nb = k; mieux = v[i]; } }
    return mieux;
}

static float grain(float x, float z) { return 1 + .045f * sinf(x * 1.3f + z * .7f) + .04f * sinf(x * .45f - z * 1.15f); }      // le sol n'a pas partout la même lumière
static void eau(float x, float z, int g) { static const int B[4] = { 255, 255, 255, 255 }; if (nb_eaux < 1100 && ou - carte_v < 65000) eaux[nb_eaux++] = ou - carte_v; sol(x, BAS_Y, z, g, B); }
static int eau_voisine(int x, int y)
{
    static const int D[8][2] = { { 0, 1 }, { 1, 0 }, { -1, 0 }, { 0, -1 }, { 1, 1 }, { -1, 1 }, { 1, -1 }, { -1, -1 } };
    for (int k = 0; k < 8; k++) { int c = classe(x + D[k][0], y + D[k][1]), g = lire_case(x + D[k][0], y + D[k][1]); if (c == V_BAS) return g; if (c == V_BORD && tuiles3d[g].sous >= 0) return tuiles3d[g].sous; }
    return -1;
}
static int sol_de(int x, int y)                   // le sol visible d'une case (celui sous l'objet, s'il y en a un)
{
    int g = lire_case(x, y); if (g < 0 || g >= TUILES3D_NB) return -1;
    int c = tuiles3d[g].classe, f = c == V_SOL ? g : tuiles3d[g].sous;
    if (plein(c) || creux(c)) return -1;
    if (f < 0) for (int d = 1; d < 4 && f < 0; d++) f = classe(x - d, y) == V_SOL ? lire_case(x - d, y) : classe(x + d, y) == V_SOL ? lire_case(x + d, y) : classe(x, y + d) == V_SOL ? lire_case(x, y + d) : -1;
    if (f < 0) f = 8;
    if (c != V_SOL && tuiles3d[f].classe == V_SOL) f = sol_voisin(x, y, f);
    return f;
}
static void falaise(const Point *a, const Point *b, int f, bool planche, bool vide)       // le bord d'un terrain : une lèvre claire, puis la terre
{
    const Tuile3D *t = &tuiles3d[f];
    if (planche) { encre(t->moy, .8f); bande(a, b, -.13f, 0, 0, 0, 0, -1, 150, 255); encre(NULL, 1); return; }
    encre(t->moy, 1.15f); bande(a, b, -.09f, 0, -.025f, 0, 0, -1, 230, 256);
    encre(t->moy, .72f); bande(a, b, vide ? -.75f : BAS_Y - .09f, -.05f, 0, 0, 0, -1, vide ? 20 : 120, 235); encre(NULL, 1);
}

// --- v0.72 : de vrais modèles ---
typedef struct { float r, y; u8 k; } Anneau;                       // un profil qu'on fait tourner ; k : la couleur de la bande qui commence ici
static void tourner(float cx, float cz, float y0, const Anneau *p, int n, int cotes, const unsigned char (*col)[3], bool rond)
{
    for (int i = 0; i + 1 < n; i++) {
        float dr = p[i + 1].r - p[i].r, dy = p[i + 1].y - p[i].y, L = sqrtf(dr * dr + dy * dy), nh = L > 0 ? dy / L : 0, nv = L > 0 ? -dr / L : 1; encre(col[p[i].k], 1);
        for (int j = 0; j < cotes; j++) {
            float a0 = (j + .5f) * 6.2831853f / cotes, a1 = (j + 1.5f) * 6.2831853f / cotes, c0 = cosf(a0), s0 = sinf(a0), c1 = cosf(a1), s1 = sinf(a1), am = (a0 + a1) / 2;
            int l0 = 178 + nh * (62 * (rond ? s0 : sinf(am)) - 26 * (rond ? c0 : cosf(am))) + 72 * nv, l1 = 178 + nh * (62 * (rond ? s1 : sinf(am)) - 26 * (rond ? c1 : cosf(am))) + 72 * nv; if (l0 < 60) l0 = 60; if (l1 < 60) l1 = 60;
            const float q[4][3] = { { cx + c0 * p[i + 1].r, y0 + p[i + 1].y, cz + s0 * p[i + 1].r }, { cx + c1 * p[i + 1].r, y0 + p[i + 1].y, cz + s1 * p[i + 1].r }, { cx + c0 * p[i].r, y0 + p[i].y, cz + s0 * p[i].r }, { cx + c1 * p[i].r, y0 + p[i].y, cz + s1 * p[i].r } };
            if (s0 + s1 < -.9f && nh > .8f) continue;                // le dos ne se voit jamais
            const int c[4] = { l0, l1, l0, l1 }; face(q, 0, -1, c);
        }
    }
    encre(NULL, 1);
}
// Un pavé tourné de « a » autour de (cx, cz) ; (x, z) : sa place par rapport à ce point ; g : une image sur les faces, ou -1
static void pave(float cx, float cz, float a, float x, float z, float y0, float l, float p, float h, const unsigned char *col, float f, int g)
{
    float ca = cosf(a), sa = sinf(a), X[4], Z[4]; static const float SX[4] = { -.5f, .5f, .5f, -.5f }, SZ[4] = { -.5f, -.5f, .5f, .5f };
    for (int i = 0; i < 4; i++) { float u = x + SX[i] * l, v = z + SZ[i] * p; X[i] = cx + u * ca - v * sa; Z[i] = cz + u * sa + v * ca; }
    if (g < 0) encre(col, f); else encre(NULL, 1);
    { const float q[4][3] = { { X[0], y0 + h, Z[0] }, { X[1], y0 + h, Z[1] }, { X[3], y0 + h, Z[3] }, { X[2], y0 + h, Z[2] } }; static const int c[4] = { 250, 250, 255, 255 }; face(q, 0, g, c); }
    for (int i = 1; i < 4; i++) {
        int b = i, d = (i + 1) % 4; float nx = Z[d] - Z[b], nz = X[b] - X[d], L = sqrtf(nx * nx + nz * nz); int k = 172 + 58 * nz / L - 24 * nx / L;
        const float q[4][3] = { { X[d], y0 + h, Z[d] }, { X[b], y0 + h, Z[b] }, { X[d], y0, Z[d] }, { X[b], y0, Z[b] } }; const int c[4] = { k, k, k * 4 / 5, k * 4 / 5 }; face(q, 0, g, c);
    }
    encre(NULL, 1);
}
// Des colonnes qui se touchent (3 ou plus) : c'est un garde-corps
static bool colonne(int x, int y) { int g = lire_case(x, y); return g >= 0 && g < TUILES3D_NB && tuiles3d[g].modele == M3_COLONNE; }
static int voisines(int x, int y) { return colonne(x - 1, y) + colonne(x + 1, y) + colonne(x, y - 1) + colonne(x, y + 1); }
static bool rangee(int x, int y)
{
    if (!colonne(x, y)) return false;
    int n = voisines(x, y); if (n != 1) return n > 1;
    return (colonne(x - 1, y) && voisines(x - 1, y) > 1) || (colonne(x + 1, y) && voisines(x + 1, y) > 1) || (colonne(x, y - 1) && voisines(x, y - 1) > 1) || (colonne(x, y + 1) && voisines(x, y + 1) > 1);
}
static struct { float x, y, z; u8 c[3], k; } gemmes[24]; static int nb_gemmes;       // celles-là tournent : voir preparer()
static void modeler(const Tuile3D *t, int g, int x, int y, float base, const int *V)
{
    float cx = x + .5f, cz = y + .6f; const unsigned char (*c)[3] = (const unsigned char (*)[3])&(const unsigned char[4][3]){ { t->moy[0], t->moy[1], t->moy[2] }, { t->dessus[0], t->dessus[1], t->dessus[2] }, { t->cote[0], t->cote[1], t->cote[2] }, { 232, 190, 84 } };
    float hasard = ((x * 37 + y * 61) % 23 - 11) / 11.0f;
    switch (t->modele) {
    case M3_GEMME: {
        static const unsigned char pierre[2][3] = { { 150, 148, 164 }, { 196, 194, 210 } };
        static const Anneau p[] = { { .40f, 0, 0 }, { .40f, .09f, 1 }, { .30f, .14f, 0 }, { .17f, .24f, 0 }, { .15f, .42f, 1 }, { .29f, .54f, 1 }, { .29f, .62f, 1 }, { .22f, .64f, 0 }, { 0, .60f, 0 } };
        tourner(cx, cz, base, p, 9, 8, pierre, false); ombre(cx, cz + .04f, 1.15f);
        if (nb_gemmes < 24) { int k = nb_gemmes++; gemmes[k].x = cx; gemmes[k].y = base + 1.02f; gemmes[k].z = cz; gemmes[k].k = x * 13 + y * 7; u16 l = t->lueur; gemmes[k].c[0] = (l & 31) << 3; gemmes[k].c[1] = (l >> 5 & 31) << 3; gemmes[k].c[2] = (l >> 10 & 31) << 3; }
        lampe(cx, base + 1.02f, cz + .1f, t->lueur ? t->lueur : 0xFE8C); break;
    }
    case M3_COLONNE: {
        if (rangee(x, y)) {                                         // une balustrade : un poteau au milieu, et une travée vers chaque voisine
            static const Anneau q[] = { { .06f, 0, 0 }, { .095f, .12f, 0 }, { .05f, .3f, 0 }, { .06f, .36f, 0 } }; float z = y + .5f; const float P = .3f;
            static const int EX[4] = { 0, 1, 0, -1 }, EY[4] = { -1, 0, 1, 0 };
            pave(cx, z, 0, 0, 0, base, P, P, .56f, c[0], 1, -1); pave(cx, z, 0, 0, 0, base + .56f, P + .08f, P + .08f, .07f, c[1], 1.05f, -1);
            for (int k = 0; k < 4; k++) {
                if (!colonne(x + EX[k], y + EY[k])) continue;
                float m = (.5f + P / 2) / 2, l = .5f - P / 2, u = EX[k] * m, v = EY[k] * m; bool h = EX[k] != 0;
                pave(cx, z, 0, u, v, base, h ? l : .2f, h ? .2f : l, .08f, c[1], .9f, -1); tourner(cx + u, z + v, base + .08f, q, 4, 6, c, true);
                pave(cx, z, 0, u, v, base + .44f, h ? l : .2f, h ? .2f : l, .08f, c[1], 1, -1);
            }
            ombre(cx, z + .04f, 1); break;
        }
        static const Anneau p[] = { { .38f, 0, 1 }, { .38f, .12f, 1 }, { .30f, .17f, 0 }, { .24f, .24f, 0 }, { .255f, .7f, 0 }, { .22f, 1.16f, 1 }, { .30f, 1.25f, 1 }, { .38f, 1.31f, 1 }, { .38f, 1.42f, 1 }, { 0, 1.43f, 1 } };
        tourner(cx, cz, base, p, 10, 10, c, true); ombre(cx, cz + .04f, 1.2f); break;
    }
    case M3_TONNEAU: {
        static const Anneau p[] = { { .25f, 0, 0 }, { .305f, .16f, 2 }, { .325f, .26f, 0 }, { .345f, .44f, 0 }, { .325f, .62f, 2 }, { .305f, .72f, 0 }, { .25f, .88f, 2 }, { .21f, .885f, 0 }, { .20f, .85f, 0 }, { 0, .85f, 0 } };
        tourner(cx, cz, base, p, 10, 10, c, true); ombre(cx, cz + .04f, 1.1f); break;
    }
    case M3_JARRE: {
        static const Anneau p[] = { { .15f, 0, 0 }, { .28f, .18f, 0 }, { .32f, .36f, 1 }, { .30f, .46f, 0 }, { .15f, .66f, 0 }, { .13f, .74f, 1 }, { .19f, .82f, 1 }, { .14f, .82f, 2 }, { 0, .76f, 2 } };
        tourner(cx, cz, base, p, 9, 10, c, true); ombre(cx, cz + .04f, 1); break;
    }
    case M3_CAISSE: {                                               // une caisse de planches, avec son cadre, jamais posée tout à fait droite
        float a = hasard * .16f, l = .74f, h = .72f, e = .075f; const unsigned char *b = c[2], *w = t->moy;
        pave(cx, cz, a, 0, 0, base + .02f, l, l * .86f, h - .04f, w, .82f, -1);
        for (int i = 0; i < 3; i++) pave(cx, cz, a, -l / 2 + l * (i + .5f) / 3, 0, base + h - .03f, l / 3 - .02f, l * .84f, .025f, w, 1.12f + .05f * (i & 1), -1);
        for (int i = 0; i < 4; i++) pave(cx, cz, a, (i & 1 ? .5f : -.5f) * l, (i & 2 ? .5f : -.5f) * l * .86f, base, e, e, h, w, 1.42f, -1);
        for (int k = 0; k < 2; k++) { pave(cx, cz, a, 0, l * .43f, base + k * (h - e), l, e, e, w, 1.38f, -1); pave(cx, cz, a, 0, -l * .43f, base + k * (h - e), l, e, e, w, 1.38f, -1); pave(cx, cz, a, l / 2, 0, base + k * (h - e), e, l * .86f, e, w, 1.34f, -1); pave(cx, cz, a, -l / 2, 0, base + k * (h - e), e, l * .86f, e, w, 1.34f, -1); }
        (void)b; ombre(cx, cz + .04f, 1.2f); break;
    }
    case M3_COFFRE: case M3_OUVERT: {                               // un coffre au couvercle bombé
        float l = .78f, p = .5f, h = .34f; const unsigned char *bois = t->moy, *or_ = c[3]; static const unsigned char noir[3] = { 34, 24, 22 };
        pave(cx, cz, 0, 0, 0, base, l, p, h, bois, .95f, -1); for (int k = 0; k < 3; k++) pave(cx, cz, 0, (k - 1) * l * .44f, 0, base, .07f, p + .03f, h + .005f, or_, .82f, -1);
        if (t->modele == M3_OUVERT) { pave(cx, cz, 0, 0, 0, base + h, l - .1f, p - .1f, .006f, noir, 1, -1); pave(cx, cz, 0, 0, -p / 2, base + h, l, .08f, .34f, bois, .8f, -1); pave(cx, cz, 0, 0, -p / 2 - .01f, base + h + .28f, l + .02f, .1f, .07f, or_, .85f, -1); }
        else {
            for (int i = 0; i < 6; i++) {
                float a0 = i * .5235988f, a1 = a0 + .5235988f, z0 = cosf(a0) * (p / 2 + .02f), z1 = cosf(a1) * (p / 2 + .02f), h0 = sinf(a0) * .24f, h1 = sinf(a1) * .24f; int k0 = 165 + 40 * cosf(a0) + 60 * sinf(a0), k1 = 165 + 40 * cosf(a1) + 60 * sinf(a1); static const float XB[8] = { -.51f, -.40f, -.40f, -.06f, -.06f, .06f, .40f, .51f };
                for (int b = 0; b < 7; b++) { bool m = b == 0 || b == 4 || b == 6; float r = m ? .02f : 0; encre(m ? or_ : bois, m ? .9f : 1.08f); const float q[4][3] = { { cx + XB[b] * l, base + h + h1 + r * sinf(a1), cz + z1 }, { cx + XB[b + 1] * l, base + h + h1 + r * sinf(a1), cz + z1 }, { cx + XB[b] * l, base + h + h0 + r * sinf(a0), cz + z0 }, { cx + XB[b + 1] * l, base + h + h0 + r * sinf(a0), cz + z0 } }; const int kk[4] = { k1, k1, k0, k0 }; face(q, 0, -1, kk); }
                for (int e = -1; e < 2; e += 2) { encre(bois, .8f); float X = cx + e * .5f * l; const float q[4][3] = { { X, base + h + h1, cz + z1 }, { X, base + h + h0, cz + z0 }, { X, base + h, cz + z1 }, { X, base + h, cz + z0 } }; static const int kk[4] = { 190, 190, 150, 150 }; face(q, 0, -1, kk); }
            }
            pave(cx, cz, 0, 0, p / 2 + .03f, base + h - .09f, .12f, .05f, .15f, or_, 1.15f, -1);
        }
        encre(NULL, 1); ombre(cx, cz + .06f, 1.25f); break;
    }
    case M3_GRILLE: {                                               // des barreaux
        const unsigned char *m = t->dessus; static const Anneau p[] = { { .045f, 0, 1 }, { .045f, 1.1f, 1 } }; bool og = V[3] == V_OBJET || plein(V[3]), od = V[1] == V_OBJET || plein(V[1]); float z = y + .5f;
        for (int i = 0; i < 4; i++) tourner(x + .125f + i * .25f, z, base, p, 2, 6, c, true);
        for (int k = 0; k < 3; k++) pave(cx, z, 0, (od ? .5f : .42f) / 2 - (og ? .5f : .42f) / 2, 0, base + (k == 0 ? .04f : k == 1 ? .5f : 1.02f), (og ? .5f : .42f) + (od ? .5f : .42f), k == 2 ? .13f : .09f, k == 2 ? .1f : .06f, m, .85f, -1);
        ombre(cx, z + .04f, 1); break;
    }
    }
    (void)g;
}

static void decor_construire(void)
{
    ou = carte_v; reste = MAX_CARTE - 7000; nb_lampes = nb_omb = nb_eaux = nb_gemmes = 0; encre(NULL, 1);
    int x0 = 0, x1 = GRILLE - 1, y0 = 0, y1 = GRILLE - 1;
    if (scene_theatre) { x0 = -6; x1 = 21; y1 = 13; }
    static const int B[4] = { 255, 255, 255, 255 }; Point P[4 * (ARC + 1)]; static const float R0[4] = { 0, 0, 0, 0 };
    static const int DX[4] = { 0, 1, 0, -1 }, DY[4] = { -1, 0, 1, 0 };
    for (int y = y0; y <= y1; y++)
        for (int x = x0; x <= x1; x++) {
            int g = lire_case(x, y); if (g < 0 || g >= TUILES3D_NB) continue;
            const Tuile3D *t = &tuiles3d[g]; int c = t->classe; if (c == V_RIEN) continue;
            int V[4]; for (int k = 0; k < 4; k++) V[k] = classe(x + DX[k], y + DY[k]);
            int s = V[2]; float fx = x, fz = y, cx = fx + .5f; bool ext[4]; float r[4] = { 0, 0, 0, 0 };
            if (plein(c)) {
                float m = y + 1.5f, H = hauteur(x, y), b = t->forme & F_ORGANIQUE ? .2f : .07f, hv[4]; int haut = t->sous >= 0 && c == V_MUR ? t->sous : g; bool org = t->forme & F_ORGANIQUE; const Tuile3D *th = &tuiles3d[haut];
                if (scene_theatre) m = 0;
                for (int k = 0; k < 4; k++) { hv[k] = plein(V[k]) ? hauteur(x + DX[k], y + DY[k]) : 0; ext[k] = hv[k] < H - .01f && !((k == 3 && x == x0) || (k == 1 && x == x1)); }
                for (int k = 0; k < 4; k++) { int a = (k + 3) % 4; if (ext[a] && ext[k] && !plein(V[a]) && !plein(V[k]) && !(org && c == V_MUR && k >= 2)) r[k] = org ? .42f : .16f; }
                // sous un coin arrondi, on voit le sol d'à côté
                if (r[0] + r[1] + r[2] + r[3] > 0) for (int k = 0; k < 4; k++) if (r[k] > 0) { int f = sol_de(x + DX[k], y + DY[k]); if (f < 0) f = sol_de(x + DX[(k + 3) % 4], y + DY[(k + 3) % 4]); if (f >= 0) { static const int K[4] = { 175, 175, 175, 175 }; sol(fx, 0, fz, f, K); break; } }
                int n = contour(fx, fz, ext, r, P); static const int T[4] = { 235, 235, 250, 250 };
                bool toit = !org && c == V_DESSUS && tuiles3d[g].famille != th->famille; (void)toit;
                unsigned char claire[3]; for (int k = 0; k < 3; k++) claire[k] = octet(th->moy[k] + 12);         // un mur noir garde un dessus visible
                couvercle(P, n, fx, fz, H, b, m, haut, T);
                for (int k = 0; k < n; k++) {
                    const Point *a = &P[k], *q = &P[(k + 1) % n]; if (!a->cote) continue;
                    float bas = a->bord < 4 ? hv[(int)a->bord] : 0;
                    if (org) encre(NULL, 1); else encre(claire, 1.5f);
                    bande(a, q, H - b, H, org ? 0 : -.055f, b, m, org ? haut : -1, 270, 300);
                    if (!org) {                      // une corniche en haut, un soubassement en bas
                        encre(claire, 1.3f); bande(a, q, H - b - .10f, H - b, -.055f, -.055f, m, -1, 215, 250); encre(claire, .55f); bande(a, q, H - b - .16f, H - b - .10f, -.004f, -.055f, m, -1, 150, 190);
                        if (bas < .1f) { encre(claire, .95f); bande(a, q, 0, .15f, -.05f, -.05f, m, -1, 130, 200); encre(claire, 1.35f); bande(a, q, .15f, .19f, -.05f, -.004f, m, -1, 230, 250); }
                    }
                    if (c == V_MUR && a->bord == 2) { encre(NULL, 1); bande(a, q, bas, H - b, 0, 0, m, g, 235, 262); if (t->lueur) lampe(cx, H * .62f, fz + 1.15f, t->lueur); }
                    else if (org) { encre(NULL, 1); bande(a, q, bas, H - b, 0, 0, m, haut, 90, 215); }
                    else { encre(c == V_MUR ? t->cote : th->moy, c == V_MUR ? .8f : .95f); bande(a, q, bas, H - b, 0, 0, m, -1, 130, 225); }
                }
                encre(claire, .8f);
                if (!ext[2] && plein(s) && m > 0) debout(cx, fz + .995f, 1, H - .02f, 0, -1, 200, m);            // la coupe : jamais de trou entre deux rangées
                for (int k = 0; k < 4; k++) { int a = (k + 3) % 4; if (ext[a] || ext[k] || plein(classe(x + DX[a] + DX[k], y + DY[a] + DY[k]))) continue;      // un coin rentrant : on bouche le biseau des voisins
                    float qx = fx + (k == 1 || k == 2), qz = fz + (k >= 2); const float p[4][3] = { { qx, H, qz }, { qx - DX[k] * 0 - (k == 1 || k == 2 ? b : -b), H, qz }, { qx, H - b, qz }, { qx, H, qz - (k >= 2 ? b : -b) } }; encre(th->moy, 1.3f); face(p, m, -1, T); }
                encre(NULL, 1); continue;
            }
            if (creux(c)) {
                int f = c == V_BORD && t->sous >= 0 ? t->sous : g; eau(fx, fz, f);
                if (c == V_BAS && t->lueur && (x + y) % 2 == 0) lampe(cx, BAS_Y + .1f, fz + .5f, t->lueur);
                for (int k = 0; k < 4; k++) {       // un angle rentrant du rivage : on l'adoucit
                    int a = (k + 3) % 4, q = sol_de(x + DX[k], y + DY[k]), w = sol_de(x + DX[a], y + DY[a]); if (q < 0 || w < 0 || !(tuiles3d[q].forme & F_ROND) || !(tuiles3d[w].forme & F_ROND) || sol_de(x + DX[a] + DX[k], y + DY[a] + DY[k]) < 0 || tuiles3d[q].classe != V_SOL) continue;
                    const float z = .34f; float X = fx + (k == 1 || k == 2), Z = fz + (k >= 2), ox = X + (k == 1 || k == 2 ? -z : z), oz = Z + (k >= 2 ? -z : z); Point A[ARC + 1]; Uv u = uv(q);
                    for (int i = 0; i <= ARC; i++) { float an = 3.14159265f + (k + (float)i / ARC) * 1.57079633f, co = cosf(an), si = sinf(an); A[i] = (Point){ ox + co * z, oz + si * z, -co, -si, true, 4 }; }
                    for (int i = 0; i < ARC && reste >= 3; i++) { const Point *W[2] = { &A[i], &A[i + 1] }; int l = 250 * grain(X, Z); som(X, 0, Z, 0, u.u0 + (u.u1 - u.u0) * (X - fx), u.v0 + (u.v1 - u.v0) * (Z - fz), l, 255); for (int e = 0; e < 2; e++) som(W[e]->x, 0, W[e]->z, 0, u.u0 + (u.u1 - u.u0) * (W[e]->x - fx), u.v0 + (u.v1 - u.v0) * (W[e]->z - fz), l, 255); reste -= 3; falaise(W[0], W[1], q, false, false); }
                }
                continue;
            }
            // --- un terrain ---
            int f = sol_de(x, y); const Tuile3D *tf = &tuiles3d[f]; bool dans_eau = tf->classe == V_BAS, planche = tf->forme & F_PLANCHE; float base = dans_eau ? BAS_Y : 0;
            int k4[4]; for (int k = 0; k < 4; k++) { static const int CX[4] = { 0, 1, 0, 1 }, CY[4] = { 0, 0, 1, 1 }; int px = x + CX[k], py = y + CY[k], nb = plein(classe(px - 1, py - 1)) + plein(classe(px, py - 1)) + plein(classe(px - 1, py)) + plein(classe(px, py)); k4[k] = 250 * grain(px, py) * (nb == 0 ? 1 : nb == 1 ? .8f : .66f); }
            if (dans_eau) eau(fx, fz, f);
            else {
                bool bord = false; for (int k = 0; k < 4; k++) { ext[k] = creux(V[k]) || (!plein(V[k]) && sol_de(x + DX[k], y + DY[k]) >= 0 && tuiles3d[sol_de(x + DX[k], y + DY[k])].classe == V_BAS); if ((k == 3 && x == x0) || (k == 1 && x == x1)) ext[k] = false; bord |= ext[k]; }
                bool pose = false; int dessous = -1;
                bool seul = true; for (int k = 0; k < 4; k++) { int q = sol_de(x + DX[k], y + DY[k]); if (q >= 0 && tuiles3d[q].famille == tf->famille) seul = false; }      // un damier reste un damier
                if (tf->forme & F_ROND) for (int k = 0; k < 4; k++) {
                    int a = (k + 3) % 4; if (ext[a] && ext[k]) { r[k] = .42f; continue; }
                    if (seul || ext[a] || ext[k] || plein(V[a]) || plein(V[k])) continue;
                    int q = sol_de(x + DX[k], y + DY[k]), w = sol_de(x + DX[a], y + DY[a]);                       // deux terrains différents : le coin du chemin s'arrondit
                    if (q >= 0 && w >= 0 && tuiles3d[q].famille == tuiles3d[w].famille && tuiles3d[q].famille != tf->famille && (tuiles3d[q].forme & F_ROND) && (dessous < 0 || tuiles3d[dessous].famille == tuiles3d[q].famille)) { r[k] = .42f; pose = true; dessous = q; }
                }
                if (bord && (planche || r[0] + r[1] + r[2] + r[3] > 0)) { int e = eau_voisine(x, y); if (e >= 0) eau(fx, fz, e); }
                if (pose && !bord) { const float w[4][3] = { { fx - .03f, -.012f, fz - .03f }, { fx + 1.03f, -.012f, fz - .03f }, { fx - .03f, -.012f, fz + 1.03f }, { fx + 1.03f, -.012f, fz + 1.03f } }; face(w, 0, dessous, k4); }
                if (pose && bord) for (int k = 0; k < 4; k++) { int a = (k + 3) % 4; if (!ext[a] && !ext[k]) r[k] = 0; }
                int n = contour(fx, fz, ext, r, P); couvercle(P, n, fx, fz, 0, 0, 0, f, k4);
                for (int k = 0; k < n; k++) if (P[k].cote && (P[k].bord == 4 ? bord : ext[(int)P[k].bord])) falaise(&P[k], &P[(k + 1) % n], f, planche, P[k].bord < 4 ? V[(int)P[k].bord] == V_RIEN : eau_voisine(x, y) < 0);
            }
            if (c == V_SOL) { if (t->lueur) lampe(cx, .1f, fz + .5f, t->lueur); continue; }
            if (t->modele) { modeler(t, g, x, y, base, V); continue; }
            if (c == V_HAUT && s != V_OBJET && s != V_HAUT && s != V_MEUBLE && s != V_BLOC && s != V_PORTE) c = V_OBJET;       // rien en dessous : posé par terre
            const unsigned char *q = t->cadre; float bx0 = fx + q[0] / 32.0f, bx1 = fx + q[2] / 32.0f;
            switch (c) {
            case V_OBJET: {
                float l = 1.3f, h = 1.45f, y_ = base - (32 - t->pied) / 32.0f * h;
                debout(cx, fz + .62f, l, h, y_, g, 255, 0); ombre(cx, fz + .66f, .35f + (q[2] - q[0]) / 32.0f * .95f);
                if (t->lueur) lampe(cx, base + h * .72f, fz + .7f, t->lueur);
                break;
            }
            case V_HAUT: debout(cx, fz + 1.62f, 1.3f, 1.45f, 1.42f, g, 255, 0); break;
            case V_PORTE: { float a = plein(V[3]) ? hauteur(x - 1, y) : 0, b = plein(V[1]) ? hauteur(x + 1, y) : 0; if (b > a) a = b; debout(cx, fz + .06f, 1, a > 0 && a < 1.3f ? 1.15f : 1.5f, 0, g, 255, 0); break; }
            case V_MEUBLE: {                        // une rangée de meubles pareils n'en fait qu'un
                bool og = V[3] == V_MEUBLE, od = V[1] == V_MEUBLE; float h = 1.3f * (q[3] - q[1]) / 32.0f;
                boite(og ? fx : bx0, od ? fx + 1 : bx1, fz + .3f, fz + .82f, base, h, g, false, og, od);
                { float a = og ? fx : bx0 - .035f, b = od ? fx + 1 : bx1 + .035f, w = b - a, mx = (a + b) / 2; pave(mx, fz + .56f, 0, 0, 0, base + h - .02f, w, .6f, .07f, t->dessus, 1.15f, -1); pave(mx, fz + .56f, 0, 0, 0, base, w, .6f, .08f, t->cote, .75f, -1); }
                ombre(cx, fz + .85f, 1.25f); if (t->lueur) lampe(cx, h * .5f, fz + .92f, t->lueur);
                break;
            }
            case V_BLOC: { float L = bx1 - bx0, h = L * (t->forme & F_CUBE ? .95f : .9f * (q[3] - q[1]) / (q[2] - q[0])), z1 = fz + .92f; if (h > 1) h = 1; boite(bx0, bx1, z1 - L * (t->forme & F_CUBE ? .92f : .62f), z1, base, h, g, t->forme & F_CUBE, false, false); ombre(cx, fz + .85f, 1.2f); break; }
            case V_PLAT: {
                float h = t->forme & F_FONTAINE ? .42f : .36f; bool e2[4]; float r2[4] = { 0, 0, 0, 0 };
                for (int k = 0; k < 4; k++) e2[k] = V[k] != V_PLAT || tuiles3d[lire_case(x + DX[k], y + DY[k])].famille != t->famille;
                if (t->forme & F_FONTAINE) { for (int k = 0; k < 4; k++) if (e2[k] && e2[(k + 3) % 4]) r2[k] = .96f; }
                else for (int k = 0; k < 4; k++) if (e2[k] && e2[(k + 3) % 4]) r2[k] = .12f;
                int n = contour(fx, fz, e2, r2, P); couvercle(P, n, fx, fz, h, 0, 0, g, B); ombre(cx, fz + .75f, 1.35f);
                for (int k = 0; k < n; k++) if (P[k].cote) { encre(t->cote, 1.1f); bande(&P[k], &P[(k + 1) % n], 0, h, 0, 0, 0, -1, 130, 235); }
                encre(NULL, 1); break;
            }
            }
        }
    (void)R0;
    nb_carte = ou - carte_v; reste = 7000;
    for (int i = 0; i < nb_omb; i++) {
        float x = omb[i].x, z = omb[i].z, l = omb[i].l / 2; const float p[4][3] = { { x - l, .015f, z - l * .55f }, { x + l, .015f, z - l * .55f }, { x - l, .015f, z + l * .55f }, { x + l, .015f, z + l * .55f } };
        const int k[4] = { 0, 0, 0, 0 }; quad(p, 0, 0, 1, 1, 0, k, 120);
    }
    nb_ombres_fixes = ou - carte_v - nb_carte;
    GSPGPU_FlushDataCache(carte_v, (ou - carte_v) * sizeof(Sommet));
}

// --- réglages du GPU ---
enum { M_TEXTURE, M_LUEUR, M_OMBRE, M_COULEUR };
static void mode(C3D_Tex *t, int m, const float *teinte)
{
    if (t) C3D_TexBind(0, t);
    C3D_TexEnv *e = C3D_GetTexEnv(0); C3D_TexEnvInit(e);
    if (m == M_COULEUR) { C3D_TexEnvSrc(e, C3D_Both, GPU_PRIMARY_COLOR, 0, 0); C3D_TexEnvFunc(e, C3D_Both, GPU_REPLACE); }
    else if (m == M_TEXTURE) { C3D_TexEnvSrc(e, C3D_Both, GPU_TEXTURE0, GPU_PRIMARY_COLOR, 0); C3D_TexEnvFunc(e, C3D_Both, GPU_MODULATE); }
    else { C3D_TexEnvSrc(e, C3D_RGB, GPU_PRIMARY_COLOR, 0, 0); C3D_TexEnvFunc(e, C3D_RGB, GPU_REPLACE); C3D_TexEnvSrc(e, C3D_Alpha, GPU_TEXTURE0, GPU_PRIMARY_COLOR, 0); C3D_TexEnvFunc(e, C3D_Alpha, GPU_MODULATE); }
    e = C3D_GetTexEnv(1); C3D_TexEnvInit(e);
    if (teinte) {
        int r = teinte[0] * 200, g = teinte[1] * 200, b = teinte[2] * 200; r = r > 255 ? 255 : r; g = g > 255 ? 255 : g; b = b > 255 ? 255 : b;
        C3D_TexEnvSrc(e, C3D_RGB, GPU_PREVIOUS, GPU_CONSTANT, 0); C3D_TexEnvFunc(e, C3D_RGB, GPU_MODULATE); C3D_TexEnvColor(e, r | g << 8 | b << 16 | 0xFF000000u);
    }
}
static void envoyer(const Sommet *b, int debut, int n)
{
    if (n <= 0) return;
    C3D_BufInfo *i = C3D_GetBufInfo(); BufInfo_Init(i); BufInfo_Add(i, b, sizeof(Sommet), 3, 0x210);
    C3D_DrawArrays(GPU_TRIANGLES, debut, n);
}
static void plan2d(float x, float y, float l, float h, float u0, float v0, float u1, float v1, u32 c)      // en pixels de l'écran
{
    if (nb_vif > MAX_VIF - 6) return;
    static const u8 O[6] = { 0, 2, 1, 1, 2, 3 }; Sommet *s = vif + nb_vif;
    for (int k = 0; k < 6; k++) { int i = O[k]; s[k] = (Sommet){ i & 1 ? x + l : x, i & 2 ? y + h : y, 0.5f, 0, i & 1 ? u1 : u0, i & 2 ? v1 : v0, { c, c >> 8, c >> 16, c >> 24 } }; }
    nb_vif += 6;
}

static void preparer_surface(C3D_Tex *t, const u16 *px, u16 *copie)
{
    bool change = false;
    for (int b = 0; b < 24; b++) {
        const u16 *s = px + b * 8 * 256; u16 *c = copie + b * 8 * 256;
        if (memcmp(s, c, 4096)) { memcpy(c, s, 4096); ecrire(t, 0, b * 8, 256, 8, s, 256); change = true; }
    }
    if (change) C3D_TexFlush(t);
}

void rendu_init(void)
{
    melanger_init();
    C3D_Init(C3D_DEFAULT_CMDBUF_SIZE * 2);
    for (int i = 0; i < 2; i++) { cible[i] = C3D_RenderTargetCreate(240, 400, GPU_RB_RGBA8, GPU_RB_DEPTH24_STENCIL8); C3D_RenderTargetSetOutput(cible[i], GFX_TOP, i ? GFX_RIGHT : GFX_LEFT, TRANSFERT); }
    cible_bas = C3D_RenderTargetCreate(240, 320, GPU_RB_RGBA8, -1); C3D_RenderTargetSetOutput(cible_bas, GFX_BOTTOM, GFX_LEFT, TRANSFERT);
    dvlb = DVLB_ParseFile((u32 *)monde_shbin, monde_shbin_size); shaderProgramInit(&prog); shaderProgramSetVsh(&prog, &dvlb->DVLE[0]); C3D_BindProgram(&prog);
    u_proj = shaderInstanceGetUniformLocation(prog.vertexShader, "projection"); u_coupe = shaderInstanceGetUniformLocation(prog.vertexShader, "coupe");
    C3D_AttrInfo *a = C3D_GetAttrInfo(); AttrInfo_Init(a); AttrInfo_AddLoader(a, 0, GPU_FLOAT, 4); AttrInfo_AddLoader(a, 1, GPU_FLOAT, 2); AttrInfo_AddLoader(a, 2, GPU_UNSIGNED_BYTE, 4);
    struct { C3D_Tex *t; int l, h; GPU_TEXTURE_FILTER_PARAM f; } T[] = { { &t_tuiles, 512, 512, GPU_LINEAR }, { &t_perso, 512, 256, GPU_LINEAR }, { &t_petit, 256, 256, GPU_LINEAR }, { &t_haut, 256, 256, GPU_LINEAR }, { &t_bas, 256, 256, GPU_LINEAR }, { &t_lueur, 64, 64, GPU_LINEAR }, { &t_cine, 512, 256, GPU_LINEAR } };
    for (unsigned i = 0; i < 7; i++) { C3D_TexInit(T[i].t, T[i].l, T[i].h, i == 5 ? GPU_RGBA4 : i == 6 ? GPU_RGB565 : GPU_RGBA5551); C3D_TexSetFilter(T[i].t, T[i].f, T[i].f); C3D_TexSetWrap(T[i].t, GPU_CLAMP_TO_EDGE, GPU_CLAMP_TO_EDGE); memset(T[i].t->data, 0, T[i].t->size); C3D_TexFlush(T[i].t); }
    u16 *l = t_lueur.data;                                  // un rond doux, pour les lueurs et les ombres
    for (int y = 0; y < 64; y++) for (int x = 0; x < 64; x++) { float d = 1 - sqrtf((x - 31.5f) * (x - 31.5f) + (y - 31.5f) * (y - 31.5f)) / 31; int v = d > 0 ? (int)(d * d * (3 - 2 * d) * 15.9f) : 0; l[((y / 8) * 8 + x / 8) * 64 + morton8[(y & 7) * 8 + (x & 7)]] = 0xFFF0 | v; }
    C3D_TexFlush(&t_lueur);
    carte_v = linearAlloc(MAX_CARTE * sizeof(Sommet)); vif = linearAlloc(MAX_VIF * sizeof(Sommet));
    memset(copie_haut, 1, sizeof(copie_haut)); memset(copie_bas, 1, sizeof(copie_bas));
}
void rendu_fin(void) { C3D_Fini(); }

bool rendu_cinematique(const char *nom)
{
    if (!nom) { cine_vue = false; return true; }
    char c[80]; snprintf(c, sizeof(c), "nitro:/cine3ds/%s.565", nom);
    FILE *f = fopen(c, "rb"); if (!f) { cine_vue = false; return false; }
    static u16 bande[400 * 8]; u16 *d = t_cine.data;         // rangée par rangée, déjà dans l'ordre de la carte graphique
    for (int by = 0; by < 30; by++) { if (fread(bande, 2, 400 * 8, f) != 400 * 8) break; memcpy(d + by * 64 * 64, bande, 400 * 8 * 2); }
    fclose(f); C3D_TexFlush(&t_cine); return cine_vue = true;
}

void rendu_sol_ecran(float sx, float sy, float *x, float *z, float *ech)
{
    float p = rad(TH_PENTE), t = tanf(rad(FOV) / 2), ny = (120 - sy) / 120 * t, nx = (sx - 200) / 120 * t, cp = cosf(p), sp = sinf(p);
    float cy = TH_Y + TH_DIST * sp, cz = TH_Z + TH_DIST * cp;      // la caméra
    float dy = -sp + ny * cp, dz = -cp - ny * sp; if (dy > -0.05f) dy = -0.05f;
    float k = cy / -dy; *x = TH_X + nx * k; *z = cz + dz * k; *ech = 2 * k * t / 240;
}

static void vue_calculer(void)
{
    if (scene_theatre) { cam_p = TH_PENTE; cam_d = TH_DIST; cam_y = TH_Y; cam_x = TH_X; cam_z = TH_Z; coupe_z = 99; return; }
    const float k = 0.12f; float vx = scene_cam_x, vz = scene_cam_z;
    // au bord d'une carte, on garde le héros loin du bord de l'écran
    if (scene_joueur_z < 90) { if (vx < scene_joueur_x - 4.5f) vx = scene_joueur_x - 4.5f; if (vx > scene_joueur_x + 4.5f) vx = scene_joueur_x + 4.5f; if (vz < scene_joueur_z - 1.6f) vz = scene_joueur_z - 1.6f; if (vz > scene_joueur_z + 3) vz = scene_joueur_z + 3; }
    if (fabsf(vx - cam_x) + fabsf(vz - cam_z) > 5 || fondu_haut <= -15) { cam_x = vx; cam_z = vz; coupe_z = scene_joueur_z; cam_p = VUES[vue_choisie].pente; cam_d = VUES[vue_choisie].dist; cam_y = VUES[vue_choisie].y; }
    cam_x += (vx - cam_x) * 0.35f; cam_z += (vz - cam_z) * 0.35f; coupe_z += (scene_joueur_z - coupe_z) * 0.15f;
    cam_p += (VUES[vue_choisie].pente - cam_p) * k; cam_d += (VUES[vue_choisie].dist - cam_d) * k; cam_y += (VUES[vue_choisie].y - cam_y) * k;
}

static int v_gemme, n_gemme, v_fond, n_fond, v_omb, n_omb, v_perso, n_perso, v_petit, n_petit, v_brille, n_brille, v_haut, n_haut, v_fondu, n_fondu, v_cine, n_cine, v_bas, n_bas, v_fbas, n_fbas, v_etinc, n_etinc;
#define DEBUT(n) v_##n = nb_vif
#define FIN(n) n_##n = nb_vif - v_##n

static void panneau(float x, float y, float z, float l, float h, float tourne, float u0, float v0, float u1, float v1, u32 c)
{
    if (nb_vif > MAX_VIF - 6) return;
    static const u8 O[6] = { 0, 2, 1, 1, 2, 3 }; Sommet *s = vif + nb_vif; float cs = cosf(tourne), sn = sinf(tourne), cy = y + h / 2;
    for (int k = 0; k < 6; k++) { int i = O[k]; float a = i & 1 ? l / 2 : -l / 2, b = i & 2 ? -h / 2 : h / 2; s[k] = (Sommet){ x + a * cs + b * sn, cy - a * sn + b * cs, z, 0, i & 1 ? u1 : u0, i & 2 ? v1 : v0, { c, c >> 8, c >> 16, c >> 24 } }; }
    nb_vif += 6;
}

static void preparer(void)
{
    nb_vif = 0;
    DEBUT(fond);
    {   // le ciel, ou le noir d'une salle
        float *t = scene_teinte, H[3] = { 8, 8, 13 }, K[3] = { 16, 16, 26 };
        if (scene_ciel == 2 && !scene_theatre) for (int i = 0; i < 3; i++) { H[i] = 214; K[i] = 244; }
        else if (scene_ciel || scene_theatre) {              // de la nuit au plein jour, selon la lumière du lieu
            static const float NH[3] = { 8, 8, 28 }, NK[3] = { 34, 32, 74 }, JH[3] = { 84, 148, 226 }, JK[3] = { 188, 216, 238 };
            float j = ((t[0] + t[1] + t[2]) / 3 - .68f) / .24f, soir = (t[0] - t[2]) * 2.2f; j = j < 0 ? 0 : j > 1 ? 1 : j; soir = soir < 0 ? 0 : soir > 1 ? 1 : soir;
            if (scene_theatre && !scene_ciel) j *= .25f;
            for (int i = 0; i < 3; i++) { static const float S[3] = { 250, 170, 120 }; H[i] = NH[i] + (JH[i] - NH[i]) * j; K[i] = NK[i] + (JK[i] - NK[i]) * j; K[i] += (S[i] * (.35f + .65f * j) - K[i]) * soir; }
        }
        for (int i = 0; i < 3; i++) { H[i] *= t[i]; K[i] *= t[i]; }
        u32 h = (int)H[0] | (int)H[1] << 8 | (int)H[2] << 16 | 0xFF000000u, k = (int)K[0] | (int)K[1] << 8 | (int)K[2] << 16 | 0xFF000000u;
        plan2d(0, 0, 400, 240, 0, 0, 0, 0, h); for (int i = 0; i < 6; i++) { Sommet *s = &vif[v_fond + i]; if (s->y > 100) { s->c[0] = k; s->c[1] = k >> 8; s->c[2] = k >> 16; } }
    }
    FIN(fond);
    DEBUT(omb);
    for (int i = 0; i < scene_nb; i++) {
        Sprite3D *s = &scene_sprites[i]; if (!s->ombre) continue;
        float l = s->page ? .55f : scene_theatre ? s->l * .36f : .5f, z = s->z + .03f, y = .02f; static const u8 O[6] = { 0, 2, 1, 1, 2, 3 };
        for (int k = 0; k < 6; k++) { int c = O[k]; vif[nb_vif++] = (Sommet){ s->x + (c & 1 ? l : -l), y, z + (c & 2 ? l * .55f : -l * .55f), 0, c & 1, !(c & 2), { 0, 0, 0, 150 } }; }
    }
    FIN(omb);
    DEBUT(gemme);
    for (int i = 0; i < nb_gemmes; i++) {
        if (nb_vif > MAX_VIF - 40 || (!scene_theatre && fabsf(gemmes[i].x - cam_x) + fabsf(gemmes[i].z - cam_z) > 20)) continue;
        float a = scene_temps * .035f + gemmes[i].k, y = gemmes[i].y + sinf(scene_temps * .05f + gemmes[i].k) * .045f, R = .19f, H = .33f;
        for (int j = 0; j < 6; j++) for (int e = -1; e < 2; e += 2) {
            float a0 = a + j * 1.0471976f, a1 = a0 + 1.0471976f, am = a0 + .5235988f, l = .74f + .30f * sinf(am) - .16f * cosf(am) + e * .16f; if (sinf(am) > .55f && sinf(am * 1) < .85f && e > 0) l += .25f;          // une facette accroche la lumière
            u8 c[3]; for (int k = 0; k < 3; k++) c[k] = octet((int)((gemmes[i].c[k] * .72f + 70) * l));
            const float p[3][3] = { { gemmes[i].x, y + e * H, gemmes[i].z }, { gemmes[i].x + cosf(a0) * R, y, gemmes[i].z + sinf(a0) * R }, { gemmes[i].x + cosf(a1) * R, y, gemmes[i].z + sinf(a1) * R } };
            for (int k = 0; k < 3; k++) vif[nb_vif++] = (Sommet){ p[k][0], p[k][1], p[k][2], 0, blanc_u, blanc_v, { octet(c[0] + (k ? 0 : 26)), octet(c[1] + (k ? 0 : 26)), octet(c[2] + (k ? 0 : 26)), 255 } };
        }
    }
    FIN(gemme);
    DEBUT(perso);
    float haut = 1 / cosf(rad(cam_p));                       // un panneau vertical vu de haut paraît plus court : on le rallonge
    if (haut > 1.5f) haut = 1.5f;
    for (int i = 0; i < scene_nb; i++) {
        Sprite3D *s = &scene_sprites[i]; if (s->page) continue;
        float u0 = (s->u + .5f) / 512, u1 = (s->u + s->w - .5f) / 512, v0 = 1 - (s->v + .5f) / 256, v1 = 1 - (s->v + s->hh - .5f) / 256;
        panneau(s->x, s->h, s->z, s->l, s->t * (scene_theatre ? 1.05f : haut), 0, s->miroir ? u1 : u0, v0, s->miroir ? u0 : u1, v1, 0xFFFFFFFF);
    }
    FIN(perso);
    for (int b = 0; b < 2; b++) {
        if (b) DEBUT(brille); else DEBUT(petit);
        for (int i = 0; i < scene_nb; i++) {
            Sprite3D *s = &scene_sprites[i]; if (!s->page || s->brille != b) continue;
            float u0 = (s->u + .5f) / 256, u1 = (s->u + s->w - .5f) / 256, v0 = 1 - (s->v + .5f) / 256, v1 = 1 - (s->v + s->hh - .5f) / 256;
            panneau(s->x, s->h, s->z, s->l, s->t * haut, s->tourne, s->miroir ? u1 : u0, v0, s->miroir ? u0 : u1, v1, 0xFFFFFFFF);
        }
        if (b) FIN(brille); else FIN(petit);
    }
    DEBUT(etinc);
    if (cine_vue) for (int i = 0; i < nb_etinc; i++) { float l = etinc[i].pluie ? 2 : 5, h = etinc[i].pluie ? 14 : 5; plan2d(etinc[i].x - l / 2, etinc[i].y - h / 2, l, h, 0, 1, 1, 0, etinc[i].c); }
    FIN(etinc);
    DEBUT(cine);
    if (cine_vue) { int f = cine_force > 255 ? 255 : cine_force; plan2d(-3, 0, 406, 240, 0, 1, 400 / 512.0f, 1 - 240 / 256.0f, f | f << 8 | f << 16 | 0xFF000000u); }
    FIN(cine);
    DEBUT(haut); plan2d(40, 0, 320, 240, 0, 1, 1, 1 - 192 / 256.0f, 0xFFFFFFFF);
    for (int c = 0; c < 2; c++) {                                // les bandeaux qui touchent le bord continuent jusqu'au bout de l'écran
        int deb = -1, x = c ? 252 : 0; float u = c ? 255.5f / 256 : .5f / 256;
        #define UNI(r) (p = pixels_haut + (r) * 256 + x, (p[0] & 0x8000) && p[0] == p[1] && p[1] == p[2] && p[2] == p[3])
        const u16 *p;
        for (int y = 0; y <= 192; y++) {
            bool uni = y < 192 && UNI(y);
            if (uni && deb < 0) deb = y;
            if (uni || deb < 0) continue;
            int n = 0; while (n < 4 && y + n < 192 && !UNI(y + n)) n++;          // une étoile au bord : on prolonge la rangée d'au-dessus
            bool pont = n < 4 && y + n < 192 && (pixels_haut[y * 256 + x] & 0x8000);
            if (y - deb >= 6 || pont) plan2d(c ? 360 : 0, deb * 1.25f, 40, (y - deb) * 1.25f, u, 1 - deb / 256.0f, u, 1 - y / 256.0f, 0xFFFFFFFF);
            deb = -1;
            if (pont) { float v = 1 - (y - .5f) / 256; plan2d(c ? 360 : 0, y * 1.25f, 40, n * 1.25f, u, v, u, v, 0xFFFFFFFF); y += n - 1; }
        }
    }
    FIN(haut);
    DEBUT(fondu); if (fondu_haut) { int n = abs(fondu_haut) * 255 / 16; if (n > 255) n = 255; plan2d(0, 0, 400, 240, 0, 0, 0, 0, (fondu_haut > 0 ? 0xFFFFFF : 0) | (u32)n << 24); } FIN(fondu);
    DEBUT(bas); plan2d(0, 0, 320, 240, 0, 1, 1, 1 - 192 / 256.0f, 0xFFFFFFFF); FIN(bas);
    DEBUT(fbas); if (fondu_bas) { int n = abs(fondu_bas) * 255 / 16; if (n > 255) n = 255; plan2d(0, 0, 320, 240, 0, 0, 0, 0, (fondu_bas > 0 ? 0xFFFFFF : 0) | (u32)n << 24); } FIN(fbas);
}

static int v_lampes, n_lampes;
static void lampes_preparer(void)
{
    v_lampes = nb_vif;
    for (int i = 0; i < nb_lampes; i++) {
        if (!scene_theatre && fabsf(lampes[i].x - cam_x) + fabsf(lampes[i].z - cam_z) > 22) continue;
        float f = .82f + .12f * sinf((scene_temps + lampes[i].k) * .11f) + .06f * sinf((scene_temps + lampes[i].k) * .37f), l = 3.4f * f; int a = 84 * f;
        panneau(lampes[i].x, lampes[i].y - l / 2, lampes[i].z + .05f, l, l, 0, 0, 1, 1, 0, lampes[i].c[0] | lampes[i].c[1] << 8 | lampes[i].c[2] << 16 | (u32)a << 24);
    }
    n_lampes = nb_vif - v_lampes;
}

static void dessiner_haut(int oeil, float iod)
{
    C3D_Mtx plat, p, v, m;
    float dec = oeil ? 1 : -1; dec *= iod;
    Mtx_OrthoTilt(&plat, 0, 400, 240, 0, 0, 1, true);
    C3D_FVUnifSet(GPU_VERTEX_SHADER, u_coupe, 0, 0, 0, 1);
    C3D_FVUnifMtx4x4(GPU_VERTEX_SHADER, u_proj, &plat);
    C3D_CullFace(GPU_CULL_NONE); C3D_AlphaTest(false, GPU_ALWAYS, 0); C3D_DepthTest(false, GPU_ALWAYS, GPU_WRITE_COLOR);
    C3D_AlphaBlend(GPU_BLEND_ADD, GPU_BLEND_ADD, GPU_SRC_ALPHA, GPU_ONE_MINUS_SRC_ALPHA, GPU_ONE, GPU_ONE);
    if (!cine_vue) {
        mode(NULL, M_COULEUR, NULL); envoyer(vif, v_fond, n_fond);
        Mtx_PerspTilt(&p, rad(FOV), 400.0f / 240.0f, 1.5f, 70, false);
        float e = dec * .38f;                    // la moitié de l'écart entre les yeux ; le héros est à la profondeur de l'écran
        Mtx_Identity(&v); Mtx_Translate(&v, -e, 0, -cam_d, true); Mtx_RotateX(&v, rad(cam_p), true); Mtx_Translate(&v, -cam_x, -cam_y, -cam_z, true);
        Mtx_Multiply(&m, &p, &v); { float q = p.r[1].x * e / (scene_theatre ? cam_d - 3 : cam_d); for (int i = 0; i < 4; i++) m.r[1].c[i] += q * m.r[3].c[i]; }
        C3D_FVUnifMtx4x4(GPU_VERTEX_SHADER, u_proj, &m);
        C3D_FVUnifSet(GPU_VERTEX_SHADER, u_coupe, coupe_z + 1.2f, scene_theatre ? 1 : .22f, 1.6f, 1);
        C3D_DepthTest(true, GPU_GREATER, GPU_WRITE_ALL); C3D_AlphaTest(true, GPU_GREATER, 110);
        C3D_AlphaBlend(GPU_BLEND_ADD, GPU_BLEND_ADD, GPU_ONE, GPU_ZERO, GPU_ONE, GPU_ZERO);
        mode(&t_tuiles, M_TEXTURE, scene_teinte); envoyer(carte_v, 0, nb_carte);
        mode(&t_tuiles, M_TEXTURE, NULL); envoyer(vif, v_gemme, n_gemme);
        C3D_AlphaTest(false, GPU_ALWAYS, 0); C3D_DepthTest(true, GPU_GREATER, GPU_WRITE_COLOR);
        C3D_AlphaBlend(GPU_BLEND_ADD, GPU_BLEND_ADD, GPU_SRC_ALPHA, GPU_ONE_MINUS_SRC_ALPHA, GPU_ONE, GPU_ONE);
        mode(&t_lueur, M_OMBRE, NULL); envoyer(carte_v, nb_carte, nb_ombres_fixes); envoyer(vif, v_omb, n_omb);
        C3D_DepthTest(true, GPU_GREATER, GPU_WRITE_ALL); C3D_AlphaTest(true, GPU_GREATER, 60);
        mode(&t_perso, M_TEXTURE, scene_teinte); envoyer(vif, v_perso, n_perso);
        mode(&t_petit, M_TEXTURE, NULL); envoyer(vif, v_petit, n_petit);
        C3D_AlphaTest(false, GPU_ALWAYS, 0); C3D_DepthTest(true, GPU_GREATER, GPU_WRITE_COLOR); C3D_AlphaBlend(GPU_BLEND_ADD, GPU_BLEND_ADD, GPU_SRC_ALPHA, GPU_ONE, GPU_ONE, GPU_ONE);
        mode(&t_petit, M_TEXTURE, NULL); envoyer(vif, v_brille, n_brille);
        mode(&t_lueur, M_LUEUR, NULL); envoyer(vif, v_lampes, n_lampes);
        C3D_AlphaBlend(GPU_BLEND_ADD, GPU_BLEND_ADD, GPU_SRC_ALPHA, GPU_ONE_MINUS_SRC_ALPHA, GPU_ONE, GPU_ONE);
        C3D_DepthTest(false, GPU_ALWAYS, GPU_WRITE_COLOR); C3D_FVUnifSet(GPU_VERTEX_SHADER, u_coupe, 0, 0, 0, 1);
    }
    // les images à plat : la cinématique un peu au fond, le texte un peu devant
    if (cine_vue) { Mtx_OrthoTilt(&m, dec * -3, 400 - dec * 3, 240, 0, 0, 1, true); C3D_FVUnifMtx4x4(GPU_VERTEX_SHADER, u_proj, &m); mode(&t_cine, M_TEXTURE, NULL); envoyer(vif, v_cine, n_cine);
        C3D_AlphaBlend(GPU_BLEND_ADD, GPU_BLEND_ADD, GPU_SRC_ALPHA, GPU_ONE, GPU_ONE, GPU_ONE); C3D_FVUnifMtx4x4(GPU_VERTEX_SHADER, u_proj, &plat); mode(&t_lueur, M_LUEUR, NULL); envoyer(vif, v_etinc, n_etinc); }
    C3D_AlphaBlend(GPU_BLEND_ADD, GPU_BLEND_ADD, GPU_ONE, GPU_ONE_MINUS_SRC_ALPHA, GPU_ONE, GPU_ONE);     // (le vide est noir et transparent : pas de liseré)
    { float k = cine_vue ? 0 : scene_theatre ? 0 : 2.0f; Mtx_OrthoTilt(&m, dec * k, 400 + dec * k, 240, 0, 0, 1, true); C3D_FVUnifMtx4x4(GPU_VERTEX_SHADER, u_proj, &m); mode(&t_haut, M_TEXTURE, NULL); envoyer(vif, v_haut, n_haut); }
    C3D_FVUnifMtx4x4(GPU_VERTEX_SHADER, u_proj, &plat);
    C3D_AlphaBlend(GPU_BLEND_ADD, GPU_BLEND_ADD, GPU_SRC_ALPHA, GPU_ONE_MINUS_SRC_ALPHA, GPU_ONE, GPU_ONE);
    if (n_fondu) { mode(NULL, M_COULEUR, NULL); envoyer(vif, v_fondu, n_fondu); }
}

void rendu_image(void)
{
    float relief = osGet3DSliderState();
    C3D_FrameBegin(C3D_FRAME_SYNCDRAW);
    preparer_surface(&t_haut, pixels_haut, copie_haut); preparer_surface(&t_bas, pixels_bas, copie_bas);
    if (scene_sale) { scene_sale = false; decor_construire(); }
    vue_calculer(); eau_onduler(); preparer(); lampes_preparer();
    GSPGPU_FlushDataCache(vif, nb_vif * sizeof(Sommet));
    for (int o = 0; o < (relief > 0 ? 2 : 1); o++) {
        C3D_RenderTargetClear(cible[o], C3D_CLEAR_ALL, 0x000000FF, 0); C3D_FrameDrawOn(cible[o]); dessiner_haut(o, relief);
    }
    C3D_RenderTargetClear(cible_bas, C3D_CLEAR_COLOR, 0x000000FF, 0); C3D_FrameDrawOn(cible_bas);
    C3D_Mtx p; Mtx_OrthoTilt(&p, 0, 320, 240, 0, 0, 1, true); C3D_FVUnifMtx4x4(GPU_VERTEX_SHADER, u_proj, &p); C3D_FVUnifSet(GPU_VERTEX_SHADER, u_coupe, 0, 0, 0, 1);
    C3D_DepthTest(false, GPU_ALWAYS, GPU_WRITE_COLOR); C3D_AlphaTest(false, GPU_ALWAYS, 0); C3D_AlphaBlend(GPU_BLEND_ADD, GPU_BLEND_ADD, GPU_SRC_ALPHA, GPU_ONE_MINUS_SRC_ALPHA, GPU_ONE, GPU_ONE);
    mode(&t_bas, M_TEXTURE, NULL); envoyer(vif, v_bas, n_bas);
    if (n_fbas) { mode(NULL, M_COULEUR, NULL); envoyer(vif, v_fbas, n_fbas); }
    C3D_FrameEnd(0);
}
