// Version 3DS de graphismes.c : mêmes fonctions, mais le lieu et les personnages partent vers le moteur 3D (rendu.c).
#include "graphismes.h"
#include "gen/gfx_sprites16.h"
#include "gen/gfx_bulles16.h"
#include "scene3d.h"
#include "gen/tuiles3d.h"

u16 scene_grille[GRILLE][GRILLE];
bool scene_sale = true;
int scene_banque;
Sprite3D scene_sprites[160];
int scene_nb;
float scene_cam_x = 8, scene_cam_z = 6, scene_joueur_z = 99;
bool scene_theatre;
float scene_teinte[3] = { 1, 1, 1 };
int scene_temps;

#define ECH_PERSO (0.62f / 16)          // un personnage de 48 pixels fait 1,86 case
static int cam_x, cam_y;

typedef struct { int emplacement, perso, image, x, y, saut; bool miroir, ombre; } Dessin;
static Dessin dessins[PERSO_EMPLACEMENTS];
static int nb_dessins;
static int tex_perso[PERSO_EMPLACEMENTS], tex_image[PERSO_EMPLACEMENTS];
static u16 tex_yeux[PERSO_EMPLACEMENTS];
static u16 yeux[PERSO_NB];

enum { PETITS = 96 };
typedef struct { bool vu; int x, y, image, quarts; bool miroir, bulle, devant, grand; } Petit;
static Petit petits[PETITS];

// Scale2x : deux fois plus de détails, et des traits qui restent nets
static void doubler(const u16 *s, int l, int h, u16 *d)
{
    for (int y = 0; y < h; y++)
        for (int x = 0; x < l; x++) {
            u16 c = s[y * l + x], a = y ? s[(y - 1) * l + x] : c, b = x < l - 1 ? s[y * l + x + 1] : c, g = x ? s[y * l + x - 1] : c, e = y < h - 1 ? s[(y + 1) * l + x] : c;
            u16 *o = d + (y * 2) * (l * 2) + x * 2;
            o[0] = g == a && g != e && a != b ? a : c;
            o[1] = a == b && a != g && b != e ? b : c;
            o[l * 2] = e == g && e != b && g != a ? g : c;
            o[l * 2 + 1] = b == e && b != a && e != g ? e : c;
        }
}

static void charger_petit(int place, const unsigned char *t, const unsigned short *pal)
{
    u16 px[256], gr[1024];
    for (int k = 0; k < 4; k++)
        for (int y = 0; y < 8; y++)
            for (int x = 0; x < 8; x++) {
                int v = t[k * 32 + y * 4 + x / 2]; v = x & 1 ? v >> 4 : v & 15;
                px[((k >> 1) * 8 + y) * 16 + (k & 1) * 8 + x] = v ? pal[v] | 0x8000 : 0;
            }
    doubler(px, 16, 16, gr);
    rendu_texture(1, (place % 8) * 32, (place / 8) * 32, 32, 32, gr);
}

void decors_banque(int theme)
{
    static int actuel = -2;
    if (theme == actuel) return;
    actuel = theme;
    scene_banque = 0;
    _Static_assert(TUILES3D_COMMUNES == T_COMMUNES, "tuiles communes");
    for (int b = 0; b < GFX_DECORS_NB_BANQUES; b++) {      // les banques se suivent dans le fichier, dans l'ordre des tuiles
        if (gfx_decors_banque_theme[b] == theme) { scene_banque = banque_debut[b]; break; }
    }
    rendu_banque();
    scene_sale = true;
}

void graphismes_init(void)
{
    for (int i = 0; i < PERSO_EMPLACEMENTS; i++) tex_perso[i] = -1;
    for (int i = 0; i < GFX_SPRITES16_COUNT; i++) charger_petit(i, gfx_sprites16_tiles + i * 128, gfx_sprites16_pal);
    for (int i = 0; i < GFX_BULLES16_COUNT; i++) charger_petit(32 + i, gfx_bulles16_tiles + i * 128, gfx_bulles16_pal);
    decors_banque(-1);
    carte_remplir(T_HERBE_1);
}

void bloc_poser(int bx, int by, int bloc)
{
    if (bx < 0 || by < 0 || bx >= GRILLE || by >= GRILLE || scene_grille[by][bx] == bloc) return;
    scene_grille[by][bx] = bloc;
    scene_sale = true;
}

void carte_tout_remplir(int bloc)
{
    scene_theatre = false;
    for (int y = 0; y < GRILLE; y++) for (int x = 0; x < GRILLE; x++) bloc_poser(x, y, bloc);
}

void camera(int x, int y)
{
    cam_x = x; cam_y = y;
    scene_cam_x = (x + 128) / 16.0f; scene_cam_z = (y + 96) / 16.0f;
}

void vue_scene(bool oui) { if (scene_theatre != oui) scene_sale = true; scene_theatre = oui; }
int scene_ciel; float scene_joueur_x = 8;
void vue_ciel(int c) { scene_ciel = c; }
void vue_joueur(int px, int py) { scene_joueur_x = px / 16.0f + .5f; scene_joueur_z = py / 16.0f; }

void carte_remplir(int bloc) { carte_remplir_damier(bloc, bloc); }

void carte_remplir_damier(int a, int b)
{
    camera(0, 0);
    carte_tout_remplir(T_VIDE);
    vue_scene(true);
    for (int y = 0; y < 12; y++) for (int x = 0; x < 16; x++) bloc_poser(x, y, (x * 7 + y * 13) % 5 == 0 ? b : a);
}

static void petit(int id, int x, int y, int image, bool miroir, bool est_bulle, bool devant, int quarts)
{
    if (id >= 0 && id < PETITS) petits[id] = (Petit){ true, x, y, image, quarts, miroir, est_bulle, devant, quarts >= 0 };
}
void sprite16(int id, int x, int y, int image, bool m) { petit(id, x, y, image, m, false, false, -1); }
void sprite16_devant(int id, int x, int y, int image, bool m) { petit(id, x, y, image, m, false, true, -1); }
void sprite16_grand(int id, int cx, int cy, int image, int q) { petit(id, cx - 8, cy - 8, image, false, false, false, q & 3); }
void bulle(int id, int x, int y, int image) { petit(id, x, y, image, false, true, true, -1); }
void sprite_cacher(int id) { if (id >= 0 && id < PETITS) petits[id].vu = false; }
void sprites_tout_cacher(void) { for (int i = 0; i < PETITS; i++) petits[i].vu = false; nb_dessins = 0; }

void perso_yeux(Personnage p, u16 c) { if ((unsigned)p < PERSO_NB) yeux[p] = c ? (c & 0x7FFF) | 0x8000 : 0; }

void lumiere_lieu(int r, int g, int b) { scene_teinte[0] = r / 256.0f; scene_teinte[1] = g / 256.0f; scene_teinte[2] = b / 256.0f; }
void decors_animer(int temps) { (void)temps; }     // les flammes et l'eau sont animées par le moteur 3D

void persos_debut(void) { nb_dessins = 0; }
static bool avec_ombre = true;
void persos_ombre(bool avec) { avec_ombre = avec; }
void perso_ajouter(int e, Personnage p, int image, int x, int y, bool miroir)
{
    if (nb_dessins >= PERSO_EMPLACEMENTS || e >= PERSO_EMPLACEMENTS) return;
    dessins[nb_dessins++] = (Dessin){ e, p, image, x, y, 0, miroir, avec_ombre };
}
void perso_saut(int h) { if (nb_dessins) dessins[nb_dessins - 1].saut += h; }
void persos_fin(void) {}

static void envoyer_perso(const Dessin *d)
{
    int e = d->emplacement;
    if (tex_perso[e] == d->perso && tex_image[e] == d->image && tex_yeux[e] == yeux[d->perso]) return;
    tex_perso[e] = d->perso; tex_image[e] = d->image; tex_yeux[e] = yeux[d->perso];
    static u16 px[32 * 64], gr[64 * 128];
    const u8 *t = gfx_personnages_tiles + (d->perso * PERSO_IMAGES + d->image) * PERSO_OCTETS_IMAGE;
    const u16 *pal = gfx_personnages_pal[d->perso];
    int oeil = gfx_personnages_yeux[d->perso];
    for (int k = 0; k < 32; k++)
        for (int y = 0; y < 8; y++)
            for (int x = 0; x < 8; x++) {
                int v = t[k * 64 + y * 8 + x];
                px[((k >> 2) * 8 + y) * 32 + (k & 3) * 8 + x] = !v ? 0 : v == oeil && yeux[d->perso] ? yeux[d->perso] : pal[v] | 0x8000;
            }
    doubler(px, 32, 64, gr);
    rendu_texture(0, (e % 8) * 64, (e / 8) * 128, 64, 128, gr);
}

static Sprite3D *nouveau(void) { return scene_nb < 160 ? &scene_sprites[scene_nb++] : &scene_sprites[159]; }

// À chaque image : les demandes du jeu (en pixels de l'écran de la DS) deviennent des objets posés dans le lieu
void sprites_envoyer(void)
{
    scene_temps++;
    scene_nb = 0;
    for (int i = 0; i < nb_dessins; i++) {
        Dessin *d = &dessins[i];
        envoyer_perso(d);
        Sprite3D *s = nouveau();
        *s = (Sprite3D){ .page = 0, .u = (d->emplacement % 8) * 64, .v = (d->emplacement / 8) * 128, .w = 64, .hh = 128, .miroir = d->miroir, .ombre = d->ombre };
        if (scene_theatre) {
            float ech;
            int sol = d->y + d->saut;
            (void)sol;
            rendu_sol_ecran(d->x * 1.25f + 40, d->y * 1.25f, &s->x, &s->z, &ech);
            s->l = 40 * ech; s->t = 80 * ech; s->h = d->saut * 1.25f * ech;
        } else {
            s->x = (d->x + cam_x) / 16.0f; s->z = (d->y + cam_y) / 16.0f - 0.38f; s->h = d->saut / 16.0f;
            s->l = 32 * ECH_PERSO; s->t = 64 * ECH_PERSO;
        }
    }
    for (int i = 0; i < PETITS; i++) {
        Petit *p = &petits[i];
        if (!p->vu) continue;
        int place = p->bulle ? 32 + p->image : p->image;
        Sprite3D *s = nouveau();
        *s = (Sprite3D){ .page = 1, .u = (place % 8) * 32, .v = (place / 8) * 32, .w = 32, .hh = 32, .miroir = p->miroir };
        float x = p->x + cam_x + 8, pied = p->y + cam_y + 16;
        s->l = s->t = 1.0f;
        s->x = x / 16; s->z = pied / 16 - 0.4f;
        if (p->grand) { s->l = s->t = 2.2f; s->tourne = p->quarts * 1.5708f; s->h = 0.1f; continue; }
        if (p->bulle && p->image >= PART_IMG_POUSSIERE) {      // ce qui vole dans l'air
            s->z = pied / 16 + 1; s->h = 1.6f; s->l = s->t = 0.8f; s->brille = p->image == PART_IMG_LUCIOLE || p->image == PART_IMG_AME;
            continue;
        }
        if (p->devant) {                                       // une bulle, un masque, un objet tenu : au-dessus de quelqu'un
            const Dessin *q = NULL; int mieux = 9999;
            for (int k = 0; k < nb_dessins; k++) {
                int dx = abs(dessins[k].x - (p->x + 6)), dy = dessins[k].y - (p->y + 16);
                if (dx < 14 && dy >= -20 && dy < 80 && dx * 4 + abs(dy) < mieux) { mieux = dx * 4 + abs(dy); q = &dessins[k]; }
            }
            if (q) { s->z = (q->y + cam_y) / 16.0f - 0.36f; s->h = (q->y - (p->y + 16)) * ECH_PERSO; if (s->h < 0) s->h = 0; if (!p->bulle) s->l = s->t = 16 * ECH_PERSO * 1.05f; }
            else if (p->image == S16_GOUTTE && !p->bulle) { s->h = 2; s->z += 1.5f; }
            continue;
        }
        s->ombre = true;
        if (p->image < S16_SOUVENIR) s->l = s->t = 1.35f;      // les ennemis sur la carte
        else s->h = 0.25f;
    }
}

int pose_animee(bool bouge, int temps, int phase, int vue)
{
    if (bouge) return POSE_MARCHE + (temps / 5) % 4;
    int t = temps + phase * 53;
    if (vue != VUE_DOS && t % 230 < 7) return POSE_CLIGNE;
    return ((temps + phase * 17) / 40) % 2 ? POSE_RESPIRE : POSE_IMMOBILE;
}
