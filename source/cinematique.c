#include <nds.h>
#include <string.h>
#include "cinematique.h"
#include "son.h"
#include "ecran.h"
#include "graphismes.h"
#include "gen/cinematiques.h"
#include "ui.h"
#include <stdio.h>
#include <stdlib.h>
#include "fichiers.h"

#define FONDU 16             // images d'un fondu (16 niveaux de luminosité)
#define MAX_PARTICULES 48

typedef enum { C_INACTIF, C_ENTREE_NOIR, C_ENTREE_LUMIERE, C_AFFICHE, C_SORTIE_NOIR,
               C_SORTIE_LUMIERE } Phase;

typedef struct {
    int x, y, vx, vy;        // position et vitesse en 1/256 de pixel
    int vie, age;
    u8 r, g, b;              // couleur ajoutée (0..31)
} Particule;

static Phase phase;
static const CinematiqueDonnees *cine;
static u8 *image;                     // v0.20 : image lue dans NitroFS
static char titre1[48], titre2[96];   // carte de chapitre (cine == NULL)
static int temps, compteur, secousse;
static void (*a_restaurer)(void);
static Particule parts[MAX_PARTICULES];
static u32 graine = 12345;

static int hasard(int n)
{
    graine = graine * 1103515245 + 12345;
    return (int)((graine >> 16) % (u32)n);
}

bool cinematique_active(void) { return phase != C_INACTIF; }

bool cinematique_en_transition(void)
{
    return phase == C_ENTREE_NOIR || phase == C_ENTREE_LUMIERE || phase == C_SORTIE_NOIR
        || phase == C_SORTIE_LUMIERE;
}

void cinematique_secousse(int images) { secousse = images; }

bool cinematique_lancer(const char *nom)
{
    int mus = musique_cinematique(nom);              // v0.45
    if (mus >= 0) musique(mus); else if (mus == -2) musique(-1);   // -2 : le silence (v0.47)
    for (int i = 0; i < cinematiques_nb; i++) {
        if (strcmp(cinematiques[i].nom, nom))
            continue;
#ifdef __3DS__
        u8 *nouvelle = malloc(4);                     // (l'image en grand est lue par la 3DS)
#else
        u8 *nouvelle = (u8 *)fichier_lire(cinematiques[i].fichier, NULL);
#endif
        if (!nouvelle)
            return false;
        free(image);
        image = nouvelle;
        cine = &cinematiques[i];
        // si une cinématique est déjà affichée, on enchaîne par un fondu au noir
        phase = C_ENTREE_NOIR;
        compteur = 0;
        temps = 0;
        memset(parts, 0, sizeof(parts));
        return true;
    }
    return false;
}

void cinematique_titre(const char *l1, const char *l2)
{
    cine = NULL;
    free(image);
    image = NULL;
    snprintf(titre1, sizeof(titre1), "%s", l1 ? l1 : "");
    snprintf(titre2, sizeof(titre2), "%s", l2 ? l2 : "");
    phase = C_ENTREE_NOIR;
    compteur = 0;
    temps = 0;
    memset(parts, 0, sizeof(parts));
}

// Carte de chapitre : fond sombre dégradé, ornements dorés, titre au centre
static void dessiner_titre(void)
{
    Surface *s = &ecran_haut;
    ui_degrade(s, 0, 0, 256, 192, COUL(14, 10, 30), COUL(2, 2, 8));
    for (int i = 0; i < 40; i++) {           // étoiles fixes
        u32 h = (u32)i * 2654435761u;
        surf_rect(s, h % 256, (h >> 8) % 192, 1, 1, (i % 3) ? COUL(120, 120, 160)
                                                              : COUL(220, 220, 255));
    }
    u16 or_ = COUL(236, 196, 84), or_s = COUL(146, 104, 30);
    surf_rect(s, 40, 70, 176, 1, or_);
    surf_rect(s, 40, 71, 176, 1, or_s);
    surf_rect(s, 40, 124, 176, 1, or_s);
    surf_rect(s, 40, 125, 176, 1, or_);
    for (int k = 0; k < 4; k++) {            // losanges aux extrémités
        surf_rect(s, 34 - k, 70 - 3 + k, 1 + 2 * k, 1, or_);
        surf_rect(s, 34 - k, 70 + 3 - k, 1 + 2 * k, 1, or_);
        surf_rect(s, 222 - k, 125 - 3 + k, 1 + 2 * k, 1, or_);
        surf_rect(s, 222 - k, 125 + 3 - k, 1 + 2 * k, 1, or_);
    }
    ui_texte_contour_centre(s, 128, titre2[0] ? 76 : 86, titre1, COUL(255, 236, 170),
                            COUL(40, 20, 10), 2);
    if (titre2[0])
        ui_texte_contour_centre(s, 128, 104, titre2, COUL(230, 226, 245), COUL(10, 8, 20), 1);
}

void cinematique_finir(void (*restaurer)(void))
{
    if (phase == C_INACTIF)
        return;
    a_restaurer = restaurer;
    musique_retour_lieu();
    phase = C_SORTIE_NOIR;
    compteur = 0;
}

// ---------------------------------------------------------------------------
// Particules
// ---------------------------------------------------------------------------
static void naitre(Particule *p)
{
    memset(p, 0, sizeof(*p));
    p->vie = 90 + hasard(120);
    switch (cine->particules) {
    case PART_AMES:      // petites lumières bleutées qui montent (prison des âmes)
        p->x = hasard(256) << 8; p->y = (120 + hasard(72)) << 8;
        p->vy = -(40 + hasard(60)); p->r = 10; p->g = 22; p->b = 31;
        break;
    case PART_OMBRES:    // éclats violets projetés autour de Nox
        p->x = (100 + hasard(56)) << 8; p->y = (60 + hasard(80)) << 8;
        p->vx = (hasard(400) - 200); p->vy = (hasard(300) - 200);
        p->r = 20; p->g = 8; p->b = 30; p->vie = 50 + hasard(60);
        break;
    case PART_RUNES: {   // étincelles dorées qui montent du cercle de runes
        int a = hasard(256);
        int cx = 128 + ((80 * (a < 128 ? a - 64 : 192 - a)) >> 6);
        p->x = cx << 8; p->y = (150 + hasard(22)) << 8;
        p->vy = -(80 + hasard(120)); p->vx = hasard(60) - 30;
        p->r = 31; p->g = 24; p->b = 10;
        break;
    }
    case PART_POUSSIERE: // poussière dans le rai de lumière
        p->x = (20 + hasard(140)) << 8; p->y = hasard(192) << 8;
        p->vx = 20 + hasard(30); p->vy = hasard(40) - 20;
        p->r = 14; p->g = 11; p->b = 7; p->vie = 150 + hasard(150);
        break;
    case PART_ETINCELLES: // éclats dorés autour de la carte
        p->x = (200 + hasard(40)) << 8; p->y = (110 + hasard(60)) << 8;
        p->vx = hasard(160) - 80; p->vy = -(30 + hasard(90));
        p->r = 31; p->g = 27; p->b = 12; p->vie = 40 + hasard(50);
        break;
    case PART_PLUIE:     // v0.22 : la pluie qui tombe en biais (Plateau des Orages)
        p->x = hasard(300) << 8; p->y = hasard(40) << 8;
        p->vx = -(90 + hasard(40)); p->vy = 700 + hasard(200);
        p->r = 14; p->g = 18; p->b = 26; p->vie = 30 + hasard(20);
        break;
    default:
        p->vie = 0;
    }
}

static void maj_particules(void)
{
    if (!cine || cine->particules == PART_AUCUNE)
        return;
    for (int i = 0; i < MAX_PARTICULES; i++) {
        Particule *p = &parts[i];
        if (p->age >= p->vie) {
            if (hasard(4) == 0)
                naitre(p);
            continue;
        }
        p->age++;
        p->x += p->vx;
        p->y += p->vy;
        if (cine->particules == PART_AMES)            // léger balancement
            p->x += ((p->age / 16) % 2 ? 24 : -24);
    }
}

static inline u16 ajouter(u16 d, int r, int g, int b)
{
    int dr = (d & 31) + r, dg = ((d >> 5) & 31) + g, db = ((d >> 10) & 31) + b;
    if (dr > 31) dr = 31;
    if (dg > 31) dg = 31;
    if (db > 31) db = 31;
    return dr | (dg << 5) | (db << 10) | 0x8000;
}

static void dessiner_particules(u16 *ecr)
{
    for (int i = 0; i < MAX_PARTICULES; i++) {
        Particule *p = &parts[i];
        if (p->age >= p->vie || p->age == 0)
            continue;
        int x = p->x >> 8, y = p->y >> 8;
        if (x < 1 || x > 254 || y < 1 || y > 190)
            continue;
#ifdef __3DS__
        {
            int v = p->age < 12 ? p->age : p->vie - p->age < 20 ? (p->vie - p->age) * 12 / 20 : 12;
            vue_particule(x * 400 / 256.0f, y * 1.25f, p->r * 8 * v / 12, p->g * 8 * v / 12, p->b * 8 * v / 12, cine->particules == PART_PLUIE);
            continue;
        }
#endif
        // apparition et disparition en douceur
        int f = 8;
        if (p->age < 12) f = p->age * 8 / 12;
        if (p->vie - p->age < 20) f = (p->vie - p->age) * 8 / 20;
        int r = p->r * f / 8, g = p->g * f / 8, b = p->b * f / 8;
        u16 *c = ecr + y * 256 + x;
        c[0] = ajouter(c[0], r, g, b);
        c[-1] = ajouter(c[-1], r / 3, g / 3, b / 3);
        c[1] = ajouter(c[1], r / 3, g / 3, b / 3);
        c[-256] = ajouter(c[-256], r / 3, g / 3, b / 3);
        c[256] = ajouter(c[256], r / 3, g / 3, b / 3);
        if (cine->particules == PART_PLUIE && y < 186) {   // une goutte = un petit trait
            c[512] = ajouter(c[512], r / 2, g / 2, b / 2);
            c[768] = ajouter(c[768], r / 3, g / 3, b / 3);
        }
    }
}

// ---------------------------------------------------------------------------
// Image
// ---------------------------------------------------------------------------
static int choc_x, choc_y;   // décalage de la secousse (en pixels)

static void dessiner_image(void)
{
    if (!cine) {             // carte de chapitre : dessinée une seule fois
        if (temps <= 1) {
            dessiner_titre();
#ifdef __3DS__
            vue_cinematique(NULL);
#endif
        }
        return;
    }
#ifdef __3DS__           // l'image est affichée en grand par la 3DS ; ici, seulement ce qui vole devant
    vue_particule(-1, 0, 0, 0, 0, false);      // on recommence
    surf_effacer(&ecran_haut, TRANSPARENT);
    dessiner_particules(ecran_haut.pixels);
    return;
#endif
    // lueurs magiques (couleurs 224 à 255) : elles pulsent doucement
    u16 pal[256];
    memcpy(pal, cine->palette, 224 * 2);
    int f = 256;
    switch (cine->pulsation) {
    case 1: f = 200 + ((temps % 120) < 60 ? temps % 60 : 60 - temps % 60) * 56 / 60; break;
    case 2: f = 190 + hasard(66); break;                                    // scintille
    case 3: f = 180 + ((temps % 60) < 30 ? temps % 30 : 30 - temps % 30) * 76 / 30; break;
    }
    for (int i = 224; i < 256; i++) {
        u16 c = cine->palette[i];
        int r = (c & 31) * f >> 8, g = ((c >> 5) & 31) * f >> 8, b = ((c >> 10) & 31) * f >> 8;
        pal[i] = r | (g << 5) | (b << 10);
    }
    for (int i = 0; i < 256; i++)
        pal[i] |= 0x8000;

    // panoramique lent (images plus larges que l'écran)
    int marge = cine->largeur - 256;
    int ox = 0;
    if (marge > 0 && cine->panoramique) {
        ox = temps / 5;
        if (ox > marge) ox = marge;
    }
    // secousse : l'image est décalée (les bords sont prolongés, sans débordement)
    static u16 colonnes[256];
    for (int x = 0; x < 256; x++) {
        int c = x + ox + choc_x;
        colonnes[x] = c < 0 ? 0 : c >= cine->largeur ? cine->largeur - 1 : c;
    }
    u16 *ecr = ecran_haut.pixels;
    for (int y = 0; y < 192; y++) {
        int ys = y + choc_y;
        ys = ys < 0 ? 0 : ys > 191 ? 191 : ys;
        const u8 *src = image + ys * cine->largeur;
        u16 *d = ecr + y * 256;
        for (int x = 0; x < 256; x += 2) {
            d[x] = pal[src[colonnes[x]]];
            d[x + 1] = pal[src[colonnes[x + 1]]];
        }
    }
    dessiner_particules(ecr);
}

void cinematique_maj(void)
{
    if (phase == C_INACTIF)
        return;
    compteur++;
    switch (phase) {
    case C_ENTREE_NOIR:
        setBrightness(1, -compteur);
        if (compteur >= FONDU) {
            sprites_tout_cacher();
            temps = 0;
#ifdef __3DS__
            vue_cinematique(cine ? cine->nom : NULL);
#endif
            for (int i = 0; i < 30; i++) {          // l'image démarre déjà animée
                maj_particules();
            }
            dessiner_image();
            phase = C_ENTREE_LUMIERE;
            compteur = 0;
        }
        return;
    case C_ENTREE_LUMIERE:
        setBrightness(1, -(FONDU - compteur));
        if (compteur >= FONDU) {
            setBrightness(1, 0);
            phase = C_AFFICHE;
        }
        break;
    case C_SORTIE_NOIR:
        setBrightness(1, -compteur);
        if (compteur >= FONDU) {
            choc_x = choc_y = 0;
            phase = C_SORTIE_LUMIERE;
            compteur = 0;
#ifdef __3DS__
            vue_cinematique(NULL);
#endif
            if (a_restaurer)
                a_restaurer();
        }
        return;
    case C_SORTIE_LUMIERE:
        setBrightness(1, -(FONDU - compteur));
        if (compteur >= FONDU) {
            setBrightness(1, 0);
            phase = C_INACTIF;
        }
        return;
    default:
        break;
    }
    // animation de l'image affichée
    temps++;
    sprites_tout_cacher();
    maj_particules();
    if (secousse > 0) {
        secousse--;
        choc_x = secousse ? (secousse % 4 < 2 ? 3 : -3) : 0;
        choc_y = secousse ? (secousse % 6 < 3 ? 2 : -2) : 0;
        dessiner_image();            // chaque image pendant la secousse
    } else if (temps % 2 == 0)
        dessiner_image();
}
