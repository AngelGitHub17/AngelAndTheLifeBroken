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
    C3D_TexFlush(&t_tuiles);
}

// --- fabriquer le décor ---
static Sommet *ou; static int reste;
static void som(float x, float y, float z, float m, float u, float v, int c, int a) { *ou++ = (Sommet){ x, y, z, m, u, v, { c, c, c, a } }; }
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
#define BAS_Y -0.42f

static void sol(float x, float y, float z, int g, const int c[4])
{
    Uv t = uv(g); const float p[4][3] = { { x, y, z }, { x + 1, y, z }, { x, y, z + 1 }, { x + 1, y, z + 1 } };
    quad(p, 0, t.u0, t.v0, t.u1, t.v1, c, 255);
}
static void debout(float cx, float z, float l, float h, float y0, int g, int c, float m)
{
    Uv t = uv(g); const float p[4][3] = { { cx - l / 2, y0 + h, z }, { cx + l / 2, y0 + h, z }, { cx - l / 2, y0, z }, { cx + l / 2, y0, z } };
    const int k[4] = { c, c, c, c }; quad(p, m, t.u0, t.v0, t.u1, t.v1, k, 255);
}
static void cote(float x, float z0, float z1, float y0, float y1, int g, int c, float m)       // une face tournée vers la gauche ou la droite
{
    Uv t = uv(g); const float p[4][3] = { { x, y1, z0 }, { x, y1, z1 }, { x, y0, z0 }, { x, y0, z1 } };
    const int k[4] = { c, c, c * 3 / 4, c * 3 / 4 }; quad(p, m, t.u0, t.v0, t.u1, t.v1, k, 255);
}
// un mur qui aurait un passage derrière lui reste bas : sinon il le cacherait
#define MUR_BAS 1.05f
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

static void decor_construire(void)
{
    ou = carte_v; reste = MAX_CARTE - 7000; nb_lampes = nb_omb = nb_eaux = 0;
    int x0 = 0, x1 = GRILLE - 1, y0 = 0, y1 = GRILLE - 1;
    if (scene_theatre) { x0 = -6; x1 = 21; y1 = 13; }
    static const int B[4] = { 255, 255, 255, 255 };
    for (int y = y0; y <= y1; y++)
        for (int x = x0; x <= x1; x++) {
            int g = lire_case(x, y); if (g < 0 || g >= TUILES3D_NB) continue;
            const Tuile3D *t = &tuiles3d[g]; int c = t->classe; if (c == V_RIEN) continue;
            int n = classe(x, y - 1), s = classe(x, y + 1), o = classe(x - 1, y), e = classe(x + 1, y);
            float fx = x, fz = y, m = y + 1.5f;
            if (plein(c)) {
                int haut = t->sous >= 0 && c == V_MUR ? t->sous : g; const int h_[4] = { 235, 235, 235, 235 }; float H = hauteur(x, y), hs = plein(s) ? hauteur(x, y + 1) : 0, ho = plein(o) ? hauteur(x - 1, y) : 0, he = plein(e) ? hauteur(x + 1, y) : 0;
                { Uv k = uv(haut); const float p[4][3] = { { fx, H, fz }, { fx + 1, H, fz }, { fx, H, fz + 1 }, { fx + 1, H, fz + 1 } }; quad(p, m, k.u0, k.v0, k.u1, k.v1, h_, 255); }
                if (hs < H) { debout(fx + .5f, fz + 1, 1, H - hs, hs, c == V_MUR ? g : haut, 255, m); if (t->lueur) lampe(fx + .5f, H * .62f, fz + 1.15f, t->lueur); }
                if (ho < H && x > x0) cote(fx, fz, fz + 1, ho, H, c == V_MUR ? g : haut, 190, m);
                if (he < H && x < x1) cote(fx + 1, fz + 1, fz, he, H, c == V_MUR ? g : haut, 170, m);
                continue;
            }
            // le sol : assombri au pied des murs
            int nn = plein(n) ? 150 : 255, oo = plein(o) ? 190 : 255, ee = plein(e) ? 190 : 255;
            int k[4] = { nn < oo ? nn : oo, nn < ee ? nn : ee, oo, ee };
            if (c == V_BAS || c == V_BORD) {
                int f = c == V_BORD && t->sous >= 0 ? t->sous : g;
                if (nb_eaux < 1100 && ou - carte_v < 65000) eaux[nb_eaux++] = ou - carte_v;
                sol(fx, BAS_Y, fz, f, B);
                if (c == V_BAS && t->lueur && (x + y) % 2 == 0) lampe(fx + .5f, BAS_Y + .1f, fz + .5f, t->lueur);
                if (!creux(n) && !plein(n)) { int b = c == V_BORD ? g : lire_case(x, y - 1); const float p[4][3] = { { fx, 0, fz + .01f }, { fx + 1, 0, fz + .01f }, { fx, BAS_Y, fz + .01f }, { fx + 1, BAS_Y, fz + .01f } }; Uv q = uv(b); const int d[4] = { 225, 225, 120, 120 }; quad(p, 0, q.u0, q.v0, q.u1, c == V_BORD ? q.v0 + (q.v1 - q.v0) * .6f : q.v1, d, 255); }
                if (!creux(o) && !plein(o)) cote(fx + .01f, fz, fz + 1, BAS_Y, 0, tuiles3d[lire_case(x - 1, y)].sous >= 0 && classe(x - 1, y) != V_SOL ? tuiles3d[lire_case(x - 1, y)].sous : lire_case(x - 1, y), 170, 0);
                if (!creux(e) && !plein(e)) cote(fx + .99f, fz + 1, fz, BAS_Y, 0, tuiles3d[lire_case(x + 1, y)].sous >= 0 && classe(x + 1, y) != V_SOL ? tuiles3d[lire_case(x + 1, y)].sous : lire_case(x + 1, y), 150, 0);
                continue;
            }
            int f = c == V_SOL ? g : t->sous;
            if (f < 0) { f = -1; for (int d = 1; d < 4 && f < 0; d++) { int q = classe(x - d, y) == V_SOL ? lire_case(x - d, y) : classe(x + d, y) == V_SOL ? lire_case(x + d, y) : classe(x, y + d) == V_SOL ? lire_case(x, y + d) : -1; f = q; } if (f < 0) f = c == V_SOL ? g : 8; }
            if (c != V_SOL && tuiles3d[f].classe == V_SOL) f = sol_voisin(x, y, f);
            bool dans_eau = tuiles3d[f].classe == V_BAS; float base = dans_eau ? BAS_Y : 0;
            sol(fx, base, fz, f, k);
            if (s == V_RIEN) { const float p[4][3] = { { fx, base, fz + 1 }, { fx + 1, base, fz + 1 }, { fx, base - .6f, fz + 1 }, { fx + 1, base - .6f, fz + 1 } }; Uv q = uv(f); const int d[4] = { 130, 130, 20, 20 }; quad(p, 0, q.u0, q.v0, q.u1, q.v1, d, 255); }
            if (c == V_SOL) { if (t->lueur) lampe(fx + .5f, .1f, fz + .5f, t->lueur); continue; }
            float cx = fx + .5f;
            if (c == V_HAUT && s != V_OBJET && s != V_HAUT && s != V_MEUBLE && s != V_BLOC && s != V_PORTE) c = V_OBJET;       // rien en dessous : posé par terre
            switch (c) {
            case V_OBJET: {
                float l = 1.3f, h = 1.45f, y_ = base - (32 - t->pied) / 32.0f * h;
                debout(cx, fz + .62f, l, h, y_, g, 255, 0); ombre(cx, fz + .66f, 1.1f);
                if (t->lueur) lampe(cx, base + h * .72f, fz + .7f, t->lueur);
                break;
            }
            case V_HAUT: debout(cx, fz + 1.62f, 1.3f, 1.45f, 1.42f, g, 255, 0); break;
            case V_PORTE: { float a = plein(o) ? hauteur(x - 1, y) : 0, b = plein(e) ? hauteur(x + 1, y) : 0; if (b > a) a = b; debout(cx, fz + .06f, 1, a > 0 && a < 1.5f ? 1.3f : 1.75f, 0, g, 255, 0); break; }
            case V_MEUBLE: {
                float h = 1.35f, z = fz + .78f; Uv q = uv(g); int M = 215;
                debout(cx, z, 1, h, 0, g, 255, 0);
                const float p[4][3] = { { fx, h, fz + .1f }, { fx + 1, h, fz + .1f }, { fx, h, z }, { fx + 1, h, z } }; const int d[4] = { M, M, 240, 240 };
                quad(p, 0, q.u0, q.v0, q.u1, q.v0 + (q.v1 - q.v0) * .12f, d, 255);
                if (o != V_MEUBLE) cote(fx, fz + .1f, z, 0, h, g, 150, 0);
                if (e != V_MEUBLE) cote(fx + 1, z, fz + .1f, 0, h, g, 140, 0);
                ombre(cx, fz + .8f, 1.3f); if (t->lueur) lampe(cx, h * .5f, z + .1f, t->lueur);
                break;
            }
            case V_BLOC: {
                float h = .92f, b = .04f, z0 = fz + .1f, z1 = fz + .92f; Uv q = uv(g); static const int H4[4] = { 255, 255, 255, 255 };
                debout(cx, z1, 1 - 2 * b, h, 0, g, 235, 0);
                const float p[4][3] = { { fx + b, h, z0 }, { fx + 1 - b, h, z0 }, { fx + b, h, z1 }, { fx + 1 - b, h, z1 } }; quad(p, 0, q.u0, q.v0, q.u1, q.v1, H4, 255);
                cote(fx + b, z0, z1, 0, h, g, 165, 0); cote(fx + 1 - b, z1, z0, 0, h, g, 150, 0); ombre(cx, fz + .8f, 1.3f);
                break;
            }
            case V_PLAT: {
                float h = .38f; Uv q = uv(g); const float p[4][3] = { { fx, h, fz }, { fx + 1, h, fz }, { fx, h, fz + 1 }, { fx + 1, h, fz + 1 } }; quad(p, 0, q.u0, q.v0, q.u1, q.v1, B, 255);
                if (s != V_PLAT) { const float r[4][3] = { { fx, h, fz + 1 }, { fx + 1, h, fz + 1 }, { fx, 0, fz + 1 }, { fx + 1, 0, fz + 1 } }; const int d[4] = { 190, 190, 110, 110 }; quad(r, 0, q.u0, q.v0 + (q.v1 - q.v0) * .8f, q.u1, q.v1, d, 255); }
                if (o != V_PLAT) cote(fx, fz, fz + 1, 0, h, g, 130, 0);
                if (e != V_PLAT) cote(fx + 1, fz + 1, fz, 0, h, g, 120, 0);
                break;
            }
            }
        }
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

static int v_fond, n_fond, v_omb, n_omb, v_perso, n_perso, v_petit, n_petit, v_brille, n_brille, v_haut, n_haut, v_fondu, n_fondu, v_cine, n_cine, v_bas, n_bas, v_fbas, n_fbas, v_etinc, n_etinc;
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
        float f = .82f + .12f * sinf((scene_temps + lampes[i].k) * .11f) + .06f * sinf((scene_temps + lampes[i].k) * .37f), l = 3.4f * f; int a = 105 * f;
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
