// Combat d'équipe au tour par tour, avec des actions en rythme (v0.16)
//
// PROPOSITION de Claude, inspirée des RPG d'action au tour par tour sans en copier
// les règles :
//  - jusqu'à 3 héros (le chef + les deux premiers du groupe) contre 1 à 3 ennemis ;
//  - ordre des tours selon la vitesse ;
//  - Attaque / Sort / Objet / Fuir ;
//  - attaque et sort en rythme : un cercle se resserre, on touche l'écran (ou A)
//    quand il passe sur la cible. « Excellent » = gros dégâts, et une seconde
//    frappe en enchaînement ;
//  - parade : quand un ennemi attaque, on touche « Parer » (ou B) au bon moment ;
//  - expérience, niveaux, objets trouvés sur les ennemis.
#include <nds.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "combat.h"
#include "equipe.h"
#include "magie.h"
#include "graphismes.h"
#include "ecran.h"
#include "entrees.h"
#include "ui.h"
#include "carte.h"
#include "exploration.h"

// --- Ennemis (PROPOSITION) -------------------------------------------------
typedef struct {
    const char *id, *nom;
    int pv, att, def, vit, xp;
    int forme;            // 0 brume, 1 ailé, 2 sentinelle, 3 gardien
    u16 c1, c2;           // couleurs (corps, reflets)
    bool zone;            // attaque parfois toute l'équipe
} TypeEnnemi;

static const TypeEnnemi ENNEMIS[] = {
    { "brume", "Brume d'ombre", 14, 4, 1, 4, 5, 0, COUL(70, 40, 110), COUL(160, 110, 220), false },
    { "corbeau", "Corbeau d'ombre", 12, 5, 1, 8, 6, 1, COUL(40, 30, 60), COUL(120, 90, 180), false },
    { "chauve", "Chauve-souris d'ombre", 10, 4, 1, 9, 5, 1, COUL(60, 30, 70), COUL(200, 90, 160), false },
    { "sentinelle", "Sentinelle de brume", 45, 7, 3, 5, 25, 2, COUL(60, 70, 120), COUL(150, 190, 240), true },
    { "gardien", "Gardien d'ombre", 90, 8, 4, 6, 60, 3, COUL(30, 12, 50), COUL(170, 90, 230), true },
};
#define NB_TYPES (int)(sizeof(ENNEMIS) / sizeof(ENNEMIS[0]))

typedef struct {
    const char *id;
    const char *membres[3];
    bool boss;            // on ne peut pas fuir
} Groupe;

static const Groupe GROUPES[] = {
    { "brume", { "brume", "brume", NULL }, false },
    { "corbeau", { "corbeau", "brume", NULL }, false },
    { "chauve", { "chauve", "chauve", "chauve" }, false },
    { "vent", { "brume", "chauve", NULL }, false },
    { "temple", { "corbeau", "brume", "brume" }, false },
    { "sentinelle", { "sentinelle", "brume", NULL }, true },
    { "gardien", { "brume", "gardien", "brume" }, true },
};
#define NB_GROUPES (int)(sizeof(GROUPES) / sizeof(GROUPES[0]))

// --- Objets utilisables en combat (PROPOSITION) -----------------------------
typedef struct {
    const char *nom;
    int pv, pm;           // soin (PV, PM)
    bool tous, ranime;
} ObjetCombat;

static const ObjetCombat OBJETS[] = {
    { "Baie de brume", 12, 0, false, false },
    { "Soupe du Vent-Doux", 20, 0, true, false },
    { "Graine de nuage", 0, 8, false, false },
    { "Plume de vent", 0, 0, false, true },
};
#define NB_OBJETS (int)(sizeof(OBJETS) / sizeof(OBJETS[0]))

// --- État -------------------------------------------------------------------
#define MAX_HEROS 3
#define MAX_ENN 3

typedef struct {
    Personnage p;
    int pv, pm;
    Stats s;
    int x, y;             // position (pieds) sur l'écran du haut
    int provoque;         // tours de provocation restants
} Heros;

typedef struct {
    const TypeEnnemi *t;
    char nom[24];
    int pv, pv_max, att;
    int x, y;
    int affaibli;         // tours restants
    int dessine_x;        // dernière position dessinée (pour l'effacer)
} Ennemi;

typedef enum {
    P_MENU, P_CIBLE, P_SORT_CIBLE_ALLIE, P_OBJET, P_OBJET_CIBLE, P_RYTHME, P_ANIM_HEROS,
    P_ENNEMI_PREPARE, P_ENNEMI_ANIM, P_MESSAGE, P_FIN_VICTOIRE, P_FIN
} Phase;

typedef enum { ACT_ATTAQUE, ACT_SORT, ACT_OBJET } Action;

static Heros H[MAX_HEROS];
static int nb_heros;
static Ennemi E[MAX_ENN];
static int nb_enn;
static bool fuite_possible;
static int bouclier;      // tours restants (dégâts / 2)

static Phase phase;
static int t;
static int ordre[MAX_HEROS + MAX_ENN];   // >=0 héros, <0 : -(ennemi+1)
static int nb_ordre, tour;               // tour = position dans ordre
static int actif;                        // héros ou ennemi qui agit
static Action action;
static int cible;
static int objet_choisi;
static int rayon;                        // cercle de rythme
static int note;                         // 0 raté, 1 bien, 2 excellent
static bool enchainement;
static int parade;                       // -1 pas tenté, 0 raté, 1 réussi
static bool parade_tentee;
static int cible_enn_tous;               // l'ennemi attaque toute l'équipe
static ResultatCombat resultat;
static char message[64];
static int msg_t;
static int xp_gagne;
static char butin[32];
static int horloge;

// Réglages par la carte (anciens combats : nom + PV d'un seul adversaire)
static char groupe_demande[24];
static char nom_perso[24] = "Adversaire";
static int pv_perso = 30;
static Personnage equipe_demandee[MAX_HEROS];
static int nb_equipe_demandee;

void combat_regler(const char *nom, int pv)
{
    snprintf(nom_perso, sizeof(nom_perso), "%s", (nom && nom[0]) ? nom : "Adversaire");
    pv_perso = pv > 0 ? pv : 30;
    groupe_demande[0] = 0;
}

void combat_regler_groupe(const char *groupe)
{
    snprintf(groupe_demande, sizeof(groupe_demande), "%s", groupe ? groupe : "");
}

void combat_regler_equipe(const Personnage *equipe, int nb)
{
    nb_equipe_demandee = nb > MAX_HEROS ? MAX_HEROS : nb;
    for (int i = 0; i < nb_equipe_demandee; i++) equipe_demandee[i] = equipe[i];
}

// --- Dessin : écran du bas ---------------------------------------------------
static const u16 C_FOND = COUL(20, 24, 40);
static const Bouton B_ACT[4] = {
    { 8, 112, 116, 34, "Attaque", ICONE_EPEE },
    { 132, 112, 116, 34, "Sort", ICONE_ETOILE },
    { 8, 152, 116, 34, "Objet", ICONE_BULLE },
    { 132, 152, 116, 34, "Fuir", ICONE_ESQUIVE },
};
static const Bouton B_RETOUR = { 176, 166, 72, 22, "Retour", 0 };
static const Bouton B_PARER = { 64, 136, 128, 44, "Parer !", ICONE_BOUCLIER };

static Bouton bouton_liste(int i, const char *txt)
{
    Bouton b = { 8, 106 + i * 26, 164, 24, txt, 0 };
    return b;
}

static void carte_heros(Surface *s, int i)
{
    Heros *h = &H[i];
    int x = 4 + i * 84, y = 24;
    bool joue = (phase == P_MENU || phase == P_CIBLE || phase == P_OBJET || phase == P_RYTHME
                 || phase == P_SORT_CIBLE_ALLIE || phase == P_OBJET_CIBLE)
                && actif == i;
    ui_panneau(s, x, y, 80, 46, joue ? PANNEAU_ROUGE : PANNEAU_SOMBRE);
    u16 fond = ui_couleur_panneau(joue ? PANNEAU_ROUGE : PANNEAU_SOMBRE);
    ui_portrait(s, x + 5, y + 6, h->p, false);
    char nom[16];
    snprintf(nom, sizeof(nom), "%s", perso_nom(h->p));
    ui_texte_contour(s, x + 32, y + 4, nom, h->pv > 0 ? UI_OR : COUL(150, 150, 150),
                     COUL(10, 8, 18), 1);
    ui_jauge(s, x + 32, y + 18, 44, 5, h->pv, h->s.pv_max);
    char buf[24];
    snprintf(buf, sizeof(buf), "%d PV", h->pv);
    texte(s, x + 32, y + 25, buf, -1, UI_TEXTE_DOUX, fond, 1);
    if (h->s.pm_max > 0) {
        surf_rect(s, x + 32, y + 37, 44, 4, COUL(30, 30, 60));
        surf_rect(s, x + 32, y + 37, 44 * h->pm / (h->s.pm_max ? h->s.pm_max : 1), 4,
                  COUL(90, 150, 255));
    }
    snprintf(buf, sizeof(buf), "Nv %d", equipe_niveau(h->p));
    texte(s, x + 6, y + 34, buf, -1, UI_TEXTE_DOUX, fond, 1);
}

static void dessiner_bas(const char *consigne)
{
    Surface *s = &ecran_bas;
    ui_fond(s);
    ui_entete(s, "Combat", COUL(170, 60, 80), COUL(90, 24, 44), true);
    for (int i = 0; i < nb_heros; i++) carte_heros(s, i);
    if (consigne)
        ui_texte_contour_centre(s, 128, 76, consigne, UI_OR, COUL(10, 8, 18), 1);
    char buf[48];
    switch (phase) {
    case P_MENU:
        for (int i = 0; i < 4; i++) {
            Bouton b = B_ACT[i];
            if (i == 1) {
                const Sort *so = equipe_sort(H[actif].p);
                if (so) {
                    snprintf(buf, sizeof(buf), "%.14s (%d)", so->nom, so->cout);
                    b.libelle = buf;
                }
            }
            bouton_dessiner(s, &b, false);
        }
        break;
    case P_CIBLE: {
        int k = 0;
        for (int i = 0; i < nb_enn; i++) {
            if (E[i].pv <= 0) continue;
            char l[40];
            snprintf(l, sizeof(l), "%.20s %d", E[i].nom, E[i].pv);
            Bouton b = bouton_liste(k++, l);
            bouton_dessiner(s, &b, false);
        }
        }
        bouton_dessiner(s, &B_RETOUR, false);
        break;
    case P_SORT_CIBLE_ALLIE:
    case P_OBJET_CIBLE:
        for (int i = 0; i < nb_heros; i++) {
            char l[40];
            snprintf(l, sizeof(l), "%s  %d PV", perso_nom(H[i].p), H[i].pv);
            Bouton b = bouton_liste(i, l);
            bouton_dessiner(s, &b, false);
        }
        bouton_dessiner(s, &B_RETOUR, false);
        break;
    case P_OBJET: {
        int k = 0;
        for (int i = 0; i < NB_OBJETS && k < 3; i++) {
            int n = 0;
            for (int j = 0; j < sac_nb(); j++)
                if (!strcmp(sac_objet(j), OBJETS[i].nom)) n++;
            if (!n) continue;
            char l[40];
            snprintf(l, sizeof(l), "%s x%d", OBJETS[i].nom, n);
            Bouton b = bouton_liste(k++, l);
            bouton_dessiner(s, &b, false);
        }
        if (!k) texte_centre(s, 100, 120, "Aucun objet utilisable.", UI_TEXTE, ui_couleur_panneau(PANNEAU_SOMBRE), 1);
        bouton_dessiner(s, &B_RETOUR, false);
        break;
    }
    case P_ENNEMI_PREPARE:
        bouton_dessiner(s, &B_PARER, false);
        break;
    default:
        break;
    }
}

// Liste des objets présents (dans l'ordre affiché)
static int objet_a_la_ligne(int ligne)
{
    int k = 0;
    for (int i = 0; i < NB_OBJETS; i++) {
        bool a = false;
        for (int j = 0; j < sac_nb(); j++)
            if (!strcmp(sac_objet(j), OBJETS[i].nom)) a = true;
        if (!a) continue;
        if (k == ligne) return i;
        k++;
    }
    return -1;
}

// --- Cercle de rythme (écran du bas) ----------------------------------------
#define RC_X 128
#define RC_Y 140
static void point(Surface *s, int x, int y, u16 c)
{
    if (x >= 0 && x < ECRAN_L && y >= 0 && y < ECRAN_H) s->pixels[y * ECRAN_L + x] = c;
}

static void cercle(Surface *s, int cx, int cy, int r, u16 c)
{
    // tracé par octants (Bresenham)
    int x = r, y = 0, err = 1 - r;
    while (x >= y) {
        point(s, cx + x, cy + y, c); point(s, cx + y, cy + x, c);
        point(s, cx - y, cy + x, c); point(s, cx - x, cy + y, c);
        point(s, cx - x, cy - y, c); point(s, cx - y, cy - x, c);
        point(s, cx + y, cy - x, c); point(s, cx + x, cy - y, c);
        y++;
        if (err < 0) err += 2 * y + 1;
        else { x--; err += 2 * (y - x) + 1; }
    }
}

static void rythme_fond(const char *titre)
{
    Surface *s = &ecran_bas;
    surf_rect(s, 0, 86, ECRAN_L, 106, C_FOND);
    ui_texte_contour_centre(s, 128, 90, titre, UI_OR, COUL(10, 8, 18), 1);
}

static void rythme_dessiner(int r_avant, int r)
{
    Surface *s = &ecran_bas;
    if (r_avant >= 0) {
        cercle(s, RC_X, RC_Y, r_avant, C_FOND);
        cercle(s, RC_X, RC_Y, r_avant + 1, C_FOND);
    }
    for (int k = 0; k < 4; k++) cercle(s, RC_X, RC_Y, 17 + k * 2, COUL(90, 200, 90));
    cercle(s, RC_X, RC_Y, 12, COUL(250, 220, 90));
    if (r > 0) {
        cercle(s, RC_X, RC_Y, r, COUL(255, 255, 255));
        cercle(s, RC_X, RC_Y, r + 1, COUL(200, 200, 230));
    }
}

// --- Dessin : écran du haut --------------------------------------------------
static void message_haut(const char *msg, u16 coul)
{
    surf_rect(&ecran_haut, 0, 0, ECRAN_L, 40, TRANSPARENT);
    if (msg) {
        snprintf(message, sizeof(message), "%s", msg);
        bool long_ = texte_largeur(msg, 64) * 2 > 240;
        texte_centre(&ecran_haut, 128, long_ ? 16 : 12, msg, coul, TRANSPARENT, long_ ? 1 : 2);
    }
}

// Effets : chiffres qui montent (dégâts en rouge/jaune, soins en vert)
#define NB_EFFETS 4
static struct { int t, x, y, v; u16 c; } effets[NB_EFFETS];

static void effet_lancer(int x, int y, int v, u16 c)
{
    for (int i = 0; i < NB_EFFETS; i++)
        if (effets[i].t < 0 || effets[i].t > 40) {
            effets[i].t = 0; effets[i].x = x; effets[i].y = y; effets[i].v = v; effets[i].c = c;
            return;
        }
}

static void dessiner_effets(void)
{
    for (int i = 0; i < NB_EFFETS; i++) {
        if (effets[i].t < 0) continue;
        surf_rect(&ecran_haut, effets[i].x - 24, effets[i].y - 46, 64, 52, TRANSPARENT);
        if (effets[i].t > 40) { effets[i].t = -1; continue; }
        if (effets[i].t < 12 && effets[i].v < 0) {
            static const s8 D[8][2] = { { 3, 0 }, { 2, 2 }, { 0, 3 }, { -2, 2 }, { -3, 0 },
                                        { -2, -2 }, { 0, -3 }, { 2, -2 } };
            for (int k = 0; k < 8; k++)
                surf_rect(&ecran_haut, effets[i].x + 6 + D[k][0] * effets[i].t * 2 / 3,
                          effets[i].y - 8 + D[k][1] * effets[i].t * 2 / 3, 2, 2,
                          COUL(255, 240, 190));
        }
        char txt[8];
        snprintf(txt, sizeof(txt), effets[i].v < 0 ? "%d" : "+%d", effets[i].v);
        int monte = effets[i].t < 16 ? effets[i].t * 2 : 32;
        ui_texte_contour(&ecran_haut, effets[i].x, effets[i].y - 12 - monte, txt, effets[i].c,
                         COUL(20, 10, 20), 1);
        effets[i].t++;
    }
}

// Ennemis dessinés à la main dans le calque bitmap (formes d'ombre)
static void disque(Surface *s, int cx, int cy, int rx, int ry, u16 c)
{
    for (int y = -ry; y <= ry; y++)
        for (int x = -rx; x <= rx; x++)
            if (x * x * ry * ry + y * y * rx * rx <= rx * rx * ry * ry) point(s, cx + x, cy + y, c);
}

static void dessiner_un_ennemi(int i, int dx, bool cache)
{
    Surface *s = &ecran_haut;
    Ennemi *e = &E[i];
    int w = e->t->forme >= 2 ? 34 : 22;
    surf_rect(s, e->dessine_x - w - 14, e->y - 2 * w - 8, 2 * w + 28, 2 * w + 16, TRANSPARENT);
    e->dessine_x = e->x + dx;
    if (e->pv <= 0 || cache) return;
    int x = e->x + dx;
    int flotte = (horloge / 8 + i * 3) % 4 == 1 ? -1 : (horloge / 8 + i * 3) % 4 == 3 ? 1 : 0;
    int y = e->y - w + flotte;
    u16 c1 = e->t->c1, c2 = e->t->c2;
    switch (e->t->forme) {
    case 0:   // brume : nuage sombre
        disque(s, x, y, 16, 12, c1);
        disque(s, x - 9, y + 6, 9, 7, c1);
        disque(s, x + 9, y + 6, 9, 7, c1);
        disque(s, x - 4, y - 5, 7, 5, c2);
        break;
    case 1: { // ailé : corps + ailes qui battent
        int b = (horloge / 6) % 2 ? 6 : -2;
        for (int k = 0; k < 16; k++) {
            surf_rect(s, x - 8 - k, y - 2 + b * k / 16, 2, 6 - k / 4, c1);
            surf_rect(s, x + 7 + k, y - 2 + b * k / 16, 2, 6 - k / 4, c1);
        }
        disque(s, x, y, 9, 10, c1);
        disque(s, x - 3, y - 4, 3, 2, c2);
        break;
    }
    case 2:   // sentinelle : grand bloc de brume armé
        disque(s, x, y, 26, 30, c1);
        disque(s, x, y - 10, 18, 14, c2);
        disque(s, x, y - 10, 14, 10, c1);
        surf_rect(s, x + 22, y - 30, 4, 50, COUL(200, 210, 230));
        break;
    default:  // gardien : silhouette cornue
        disque(s, x, y + 6, 30, 30, c1);
        disque(s, x, y - 18, 16, 14, c1);
        for (int k = 0; k < 12; k++) {
            surf_rect(s, x - 12 - k / 2, y - 30 - k, 3, 3, c1);
            surf_rect(s, x + 10 + k / 2, y - 30 - k, 3, 3, c1);
        }
        disque(s, x, y + 6, 20, 18, c2);
        disque(s, x, y + 6, 16, 14, c1);
        break;
    }
    // yeux qui brillent
    int ey = y - (e->t->forme >= 2 ? 14 : 2);
    surf_rect(s, x - 6, ey, 3, 3, COUL(255, 230, 120));
    surf_rect(s, x + 3, ey, 3, 3, COUL(255, 230, 120));
    if (e->affaibli > 0) surf_rect(s, x - 10, y + w - 4, 20, 2, COUL(120, 120, 255));
}

static int decalage_ennemi[MAX_ENN];
static bool ennemi_cache[MAX_ENN];
static int avance_heros[MAX_HEROS], saut_heros[MAX_HEROS];
static bool heros_touche[MAX_HEROS];

static void dessiner_scene(void)
{
    horloge++;
    persos_debut();
    for (int i = 0; i < nb_heros; i++) {
        Heros *h = &H[i];
        bool court = avance_heros[i] != 0 && phase == P_ANIM_HEROS && actif == i;
        int img = VUE_PROFIL + pose_animee(court, horloge, i, VUE_PROFIL);
        if (h->pv <= 0) img = VUE_DOS;   // K.O. : il se détourne
        if (heros_touche[i] && (horloge & 2)) {
            sprite_cacher(10 + i);
            continue;
        }
        perso_ajouter(i, h->p, img, h->x + avance_heros[i], h->y - saut_heros[i], false);
    }
    persos_fin();
    for (int i = 0; i < nb_enn; i++) dessiner_un_ennemi(i, decalage_ennemi[i], ennemi_cache[i]);
    dessiner_effets();
}

// --- Logique -----------------------------------------------------------------
static int alea(int n) { return n > 0 ? rand() % n : 0; }

static const TypeEnnemi *type_ennemi(const char *id)
{
    for (int i = 0; i < NB_TYPES; i++)
        if (!strcmp(ENNEMIS[i].id, id)) return &ENNEMIS[i];
    return &ENNEMIS[0];
}

static bool tous_ennemis_ko(void)
{
    for (int i = 0; i < nb_enn; i++) if (E[i].pv > 0) return false;
    return true;
}

static bool tous_heros_ko(void)
{
    for (int i = 0; i < nb_heros; i++) if (H[i].pv > 0) return false;
    return true;
}

static void calculer_ordre(void)
{
    nb_ordre = 0;
    for (int i = 0; i < nb_heros; i++) ordre[nb_ordre++] = i;
    for (int i = 0; i < nb_enn; i++) ordre[nb_ordre++] = -(i + 1);
    // tri par vitesse (insertion), un peu de hasard pour départager
    for (int a = 1; a < nb_ordre; a++)
        for (int b = a; b > 0; b--) {
            int x = ordre[b - 1], y = ordre[b];
            int vx = x >= 0 ? H[x].s.vit : E[-x - 1].t->vit;
            int vy = y >= 0 ? H[y].s.vit : E[-y - 1].t->vit;
            if (vy > vx) { ordre[b - 1] = y; ordre[b] = x; }
        }
    tour = -1;
}

static void tour_suivant(void);

static void aller_menu_heros(int i)
{
    actif = i;
    phase = P_MENU;
    char c[48];
    snprintf(c, sizeof(c), "Au tour de %s", perso_nom(H[i].p));
    dessiner_bas(c);
}

static void lancer_rythme(const char *titre)
{
    phase = P_RYTHME;
    rayon = 70;
    t = 0;
    rythme_fond(titre);
    rythme_dessiner(-1, rayon);
}

static void ecrire_message(const char *m, u16 c, int duree)
{
    message_haut(m, c);
    msg_t = duree;
}

static int degats_sur_ennemi(int i, int base)
{
    Ennemi *e = &E[i];
    int d = base - e->t->def;
    if (d < 1) d = 1;
    e->pv -= d;
    effet_lancer(e->x - 6, e->y - 20, -d, COUL(255, 230, 120));
    return d;
}

static void appliquer_action_heros(void)
{
    Heros *h = &H[actif];
    const Sort *so = equipe_sort(h->p);
    int mult = note == 2 ? 160 : note == 1 ? 100 : 50;
    if (action == ACT_ATTAQUE) {
        int base = h->s.att * mult / 100 + alea(2);
        if (E[cible].pv > 0) degats_sur_ennemi(cible, base);
        ecrire_message(note == 2 ? "Excellent !" : note == 1 ? "Bien" : "Raté…",
                       note == 2 ? COUL(250, 220, 90) : COUL(240, 240, 240), 40);
        return;
    }
    // sort
    if (so->categorie >= 0) magie_lancer(h->p, (CategorieSort)so->categorie);
    int force = h->s.att * so->puissance / 100 * mult / 100;
    switch (so->effet) {
    case SORT_DEGATS:
        if (E[cible].pv > 0) degats_sur_ennemi(cible, force + 1);
        break;
    case SORT_DEGATS_TOUS:
        for (int i = 0; i < nb_enn; i++)
            if (E[i].pv > 0) degats_sur_ennemi(i, force + 1);
        break;
    case SORT_SOIN_ALLIE: {
        Heros *a = &H[cible];
        if (a->pv <= 0) break;
        int soin = (so->puissance + equipe_niveau(h->p) * 2) * mult / 100;
        a->pv += soin;
        if (a->pv > a->s.pv_max) a->pv = a->s.pv_max;
        effet_lancer(a->x - 4, a->y - 40, soin, COUL(120, 255, 140));
        break;
    }
    case SORT_AFFAIBLIR:
        for (int i = 0; i < nb_enn; i++) if (E[i].pv > 0) E[i].affaibli = note ? 3 : 2;
        break;
    case SORT_BOUCLIER:
        bouclier = note ? 2 : 1;
        break;
    case SORT_PROVOCATION:
        h->provoque = 2;
        break;
    default:
        break;
    }
    char m[48];
    snprintf(m, sizeof(m), "%s%s", so->nom, note == 2 ? " : excellent !" : note == 0 ? " : raté…" : " !");
    ecrire_message(m, COUL(200, 230, 255), 40);
}

static void utiliser_objet_combat(void)
{
    const ObjetCombat *o = &OBJETS[objet_choisi];
    sac_retirer(o->nom);
    for (int i = 0; i < nb_heros; i++) {
        if (!o->tous && i != cible) continue;
        Heros *a = &H[i];
        if (o->ranime && a->pv <= 0) a->pv = a->s.pv_max / 2;
        if (a->pv <= 0) continue;
        if (o->pv) {
            a->pv += o->pv;
            if (a->pv > a->s.pv_max) a->pv = a->s.pv_max;
            effet_lancer(a->x - 4, a->y - 40, o->pv, COUL(120, 255, 140));
        }
        if (o->pm) {
            a->pm += o->pm;
            if (a->pm > a->s.pm_max) a->pm = a->s.pm_max;
        }
    }
    ecrire_message(o->nom, COUL(200, 255, 200), 40);
}

static int cible_ennemie(void)
{
    for (int i = 0; i < nb_heros; i++) if (H[i].pv > 0 && H[i].provoque > 0) return i;
    int vivants[MAX_HEROS], n = 0;
    for (int i = 0; i < nb_heros; i++) if (H[i].pv > 0) vivants[n++] = i;
    return n ? vivants[alea(n)] : 0;
}

static void lancer_tour_ennemi(int i)
{
    actif = i;
    Ennemi *e = &E[i];
    cible = cible_ennemie();
    cible_enn_tous = e->t->zone && alea(3) == 0;
    phase = P_ENNEMI_PREPARE;
    t = 0;
    rayon = 70;
    parade = -1;
    parade_tentee = false;
    char m[48];
    snprintf(m, sizeof(m), cible_enn_tous ? "%s attaque toute l'équipe !" : "%s attaque !", e->nom);
    dessiner_bas(cible_enn_tous ? "Parez quand le cercle touche le vert !"
                                : "Pare quand le cercle touche le vert !");
    ecrire_message(m, COUL(255, 170, 150), 1000);
}

static void distribuer_recompenses(void)
{
    xp_gagne = 0;
    for (int i = 0; i < nb_enn; i++) xp_gagne += E[i].t->xp;
    butin[0] = 0;
    if (alea(100) < 40) {
        snprintf(butin, sizeof(butin), "%s", alea(4) == 0 ? "Graine de nuage" : "Baie de brume");
        sac_ajouter(butin);
    }
    // les PV et PM restent ; les K.O. se relèvent avec 1 PV
    for (int i = 0; i < nb_heros; i++) {
        if (H[i].pv <= 0) H[i].pv = 1;
        equipe_regler(H[i].p, H[i].pv, H[i].pm);
    }
}

static void tour_suivant(void)
{
    if (tous_ennemis_ko()) {
        distribuer_recompenses();
        phase = P_FIN_VICTOIRE;
        t = 0;
        message_haut("Victoire !", COUL(250, 220, 90));
        Surface *s = &ecran_bas;
        dessiner_bas(NULL);
        surf_rect(s, 0, 86, ECRAN_L, 106, C_FOND);
        char l[64];
        snprintf(l, sizeof(l), "+%d points d'expérience pour l'équipe", xp_gagne);
        ui_texte_contour_centre(s, 128, 92, l, UI_OR, COUL(10, 8, 18), 1);
        int y = 108;
        // tout le groupe progresse (même ceux qui ne se battaient pas)
        Personnage tous[12];
        int n = exploration_groupe_complet(tous, 12);
        for (int k = 0; k < n; k++) {
            int g = equipe_gagner_xp(tous[k], xp_gagne);
            if (g && y < 176) {
                snprintf(l, sizeof(l), "%s passe au niveau %d !", perso_nom(tous[k]),
                         equipe_niveau(tous[k]));
                ui_texte_contour_centre(s, 128, y, l, COUL(140, 255, 160), COUL(10, 8, 18), 1);
                y += 14;
            }
        }
        // les héros du combat gardent leurs PV (sauf montée de niveau : soignés)
        if (butin[0] && y < 186) {
            snprintf(l, sizeof(l), "Trouvé : %s", butin);
            ui_texte_contour_centre(s, 128, y, l, COUL(200, 220, 255), COUL(10, 8, 18), 1);
        }
        ui_texte_contour_centre(s, 128, 180, "(touche l'écran)", UI_TEXTE_DOUX, COUL(10, 8, 18), 1);
        return;
    }
    if (tous_heros_ko()) {
        phase = P_FIN;
        resultat = COMBAT_DEFAITE;
        return;
    }
    for (int essai = 0; essai < nb_ordre * 2; essai++) {
        tour++;
        if (tour >= nb_ordre) {
            tour = 0;
            if (bouclier > 0) bouclier--;
            for (int i = 0; i < nb_heros; i++) if (H[i].provoque > 0) H[i].provoque--;
            for (int i = 0; i < nb_enn; i++) if (E[i].affaibli > 0) E[i].affaibli--;
        }
        int o = ordre[tour];
        if (o >= 0 && H[o].pv > 0) { aller_menu_heros(o); return; }
        if (o < 0 && E[-o - 1].pv > 0) { lancer_tour_ennemi(-o - 1); return; }
    }
}

void combat_demarrer(void)
{
    nb_heros = 0;
    for (int i = 0; i < nb_equipe_demandee && nb_heros < MAX_HEROS; i++) {
        Heros *h = &H[nb_heros];
        h->p = equipe_demandee[i];
        h->s = equipe_stats(h->p);
        h->pv = equipe_pv(h->p);
        h->pm = equipe_pm(h->p);
        if (h->pv <= 0) h->pv = 1;
        h->provoque = 0;
        h->x = 70 - nb_heros * 22;
        h->y = 118 + nb_heros * 24;
        nb_heros++;
    }
    if (!nb_heros) {   // sécurité
        H[0].p = P_XAVIER; H[0].s = equipe_stats(P_XAVIER);
        H[0].pv = H[0].s.pv_max; H[0].pm = H[0].s.pm_max; H[0].x = 70; H[0].y = 118;
        nb_heros = 1;
    }
    nb_enn = 0;
    fuite_possible = true;
    const Groupe *g = NULL;
    for (int i = 0; i < NB_GROUPES; i++)
        if (groupe_demande[0] && !strcmp(GROUPES[i].id, groupe_demande)) g = &GROUPES[i];
    if (g) {
        for (int k = 0; k < 3 && g->membres[k]; k++) {
            Ennemi *e = &E[nb_enn++];
            memset(e, 0, sizeof(*e));
            e->t = type_ennemi(g->membres[k]);
            snprintf(e->nom, sizeof(e->nom), "%s", e->t->nom);
            e->pv = e->pv_max = e->t->pv;
        }
        fuite_possible = !g->boss;
    } else {           // ancien format : un seul adversaire (nom et PV)
        Ennemi *e = &E[nb_enn++];
        memset(e, 0, sizeof(*e));
        e->t = &ENNEMIS[0];
        snprintf(e->nom, sizeof(e->nom), "%s", nom_perso);
        e->pv = e->pv_max = pv_perso;
    }
    for (int i = 0; i < nb_enn; i++) {
        bool gros = E[i].t->forme >= 2;
        E[i].x = 196 - (i % 2) * 22 + (gros ? -8 : 0);
        E[i].y = 102 + i * 34 + (gros ? 18 : 0);
        if (nb_enn == 3 && i == 1) { E[i].x = 210; E[i].y = 128 + (gros ? 22 : 0); }
        if (nb_enn == 3 && i == 2) { E[i].y = 166; }
        decalage_ennemi[i] = 0;
        ennemi_cache[i] = false;
        E[i].dessine_x = E[i].x;
    }
    for (int i = 0; i < NB_EFFETS; i++) effets[i].t = -1;
    for (int i = 0; i < MAX_HEROS; i++) { avance_heros[i] = saut_heros[i] = 0; heros_touche[i] = false; }
    bouclier = 0;
    resultat = COMBAT_EN_COURS;
    sprites_tout_cacher();
    carte_remplir_damier(T_ARENE_1, T_ARENE_2);
    surf_effacer(&ecran_haut, TRANSPARENT);
    calculer_ordre();
    tour_suivant();
    dessiner_scene();
}

// Héros qui agit : il s'élance vers sa cible puis revient
static void animer_heros(void)
{
    int i = actif;
    bool vers_ennemi = action == ACT_ATTAQUE
        || (action == ACT_SORT && equipe_sort(H[i].p)->effet <= SORT_DEGATS_TOUS);
    if (action == ACT_ATTAQUE) {
        int dist = E[cible].x - H[i].x - 34;
        if (t <= 14) avance_heros[i] = dist * t / 14;
        else if (t <= 30) {
            avance_heros[i] = dist;
            decalage_ennemi[cible] = (t % 4 < 2) ? 3 : -3;
        } else if (t <= 44) avance_heros[i] = dist * (44 - t) / 14;
        if (t == 16) appliquer_action_heros();
        if (t == 31) {
            decalage_ennemi[cible] = 0;
            if (note == 2 && !enchainement && E[cible].pv > 0) {   // enchaînement !
                enchainement = true;
                avance_heros[i] = dist;
                lancer_rythme("Enchaînement ! Encore une fois !");
                return;
            }
        }
    } else {
        // sort ou objet : petit saut sur place
        saut_heros[i] = t < 10 ? t * 2 : t < 20 ? (20 - t) * 2 : 0;
        if (t == 12) {
            if (action == ACT_OBJET) utiliser_objet_combat();
            else appliquer_action_heros();
        }
        (void)vers_ennemi;
    }
    if (t > 46) {
        avance_heros[i] = saut_heros[i] = 0;
        magie_finir(H[i].p);
        for (int k = 0; k < nb_enn; k++) decalage_ennemi[k] = 0;
        dessiner_bas(NULL);
        tour_suivant();
    }
}

static void degats_sur_heros(int i, int base)
{
    Heros *h = &H[i];
    if (h->pv <= 0) return;
    int d = base - h->s.def / 2 - (h->provoque > 0 ? 2 : 0);
    if (d < 1) d = 1;
    if (bouclier > 0) d = (d + 1) / 2;
    if (parade == 1) d = 0;
    h->pv -= d;
    if (h->pv < 0) h->pv = 0;
    if (d > 0) {
        effet_lancer(h->x - 4, h->y - 44, -d, COUL(255, 120, 110));
        heros_touche[i] = true;
    }
}

static void animer_ennemi(void)
{
    Ennemi *e = &E[actif];
    int cible_x = cible_enn_tous ? 90 : H[cible].x + 30;
    int dist = e->x - cible_x;
    if (t <= 12) decalage_ennemi[actif] = -dist * t / 12;
    else if (t <= 26) decalage_ennemi[actif] = -dist;
    else if (t <= 38) decalage_ennemi[actif] = -dist * (38 - t) / 12;
    // la parade fait sauter le héros
    for (int i = 0; i < nb_heros; i++) {
        bool vise = cible_enn_tous || i == cible;
        saut_heros[i] = (vise && parade == 1 && t >= 8 && t <= 22) ? (t < 15 ? (t - 8) * 3 : (22 - t) * 3) : 0;
    }
    if (t == 13) {
        int att = e->att * (e->affaibli > 0 ? 70 : 100) / 100 + alea(2);
        if (cible_enn_tous) {
            for (int i = 0; i < nb_heros; i++) degats_sur_heros(i, att - 1);
        } else {
            degats_sur_heros(cible, att);
        }
        message_haut(parade == 1 ? "Paré !" : bouclier > 0 ? "Le bouclier amortit le coup" : NULL,
                     COUL(140, 220, 255));
        dessiner_bas(NULL);
    }
    if (t == 30) for (int i = 0; i < nb_heros; i++) heros_touche[i] = false;
    if (t > 40) {
        decalage_ennemi[actif] = 0;
        for (int i = 0; i < nb_heros; i++) saut_heros[i] = 0;
        message_haut(NULL, 0);
        tour_suivant();
    }
}

static int toucher_liste(int nb)
{
    if (!entrees.touche) return -1;
    for (int i = 0; i < nb; i++) {
        Bouton b = bouton_liste(i, "");
        if (bouton_touche(&b, entrees.tx, entrees.ty)) return i;
    }
    return -1;
}

ResultatCombat combat_maj(void)
{
    t++;
    if (msg_t > 0 && --msg_t == 0) message_haut(NULL, 0);
    switch (phase) {
    case P_MENU: {
        int choisi = -1;
        if (entrees.touche)
            for (int i = 0; i < 4; i++)
                if (bouton_touche(&B_ACT[i], entrees.tx, entrees.ty)) choisi = i;
        if (entrees.appuis & KEY_A) choisi = 0;
        if (choisi == 0) {
            action = ACT_ATTAQUE;
            phase = P_CIBLE;
            dessiner_bas("Quel ennemi ?");
        } else if (choisi == 1) {
            const Sort *so = equipe_sort(H[actif].p);
            if (!so) {
                ecrire_message("Pas de sort pour l'instant", COUL(220, 220, 220), 60);
            } else if (H[actif].pm < so->cout) {
                ecrire_message("Pas assez de PM", COUL(220, 220, 220), 60);
            } else {
                action = ACT_SORT;
                if (so->effet == SORT_DEGATS) { phase = P_CIBLE; dessiner_bas("Quel ennemi ?"); }
                else if (so->effet == SORT_SOIN_ALLIE) { phase = P_SORT_CIBLE_ALLIE; dessiner_bas("Quel allié ?"); }
                else {
                    H[actif].pm -= so->cout;
                    cible = 0;
                    enchainement = false;
                    lancer_rythme(so->nom);
                }
            }
        } else if (choisi == 2) {
            action = ACT_OBJET;
            phase = P_OBJET;
            dessiner_bas("Quel objet ?");
        } else if (choisi == 3) {
            if (!fuite_possible) {
                ecrire_message("Impossible de fuir !", COUL(255, 160, 140), 60);
            } else if (alea(100) < 60) {
                for (int i = 0; i < nb_heros; i++) equipe_regler(H[i].p, H[i].pv ? H[i].pv : 1, H[i].pm);
                phase = P_FIN;
                resultat = COMBAT_FUITE;
            } else {
                ecrire_message("La fuite a échoué !", COUL(255, 160, 140), 50);
                tour_suivant();
            }
        }
        break;
    }
    case P_CIBLE: {
        int ligne = toucher_liste(nb_enn), i = -1;
        for (int k = 0, n = 0; k < nb_enn && ligne >= 0; k++)
            if (E[k].pv > 0 && n++ == ligne) i = k;
        if (entrees.appuis & KEY_A)
            for (int k = 0; k < nb_enn; k++) if (E[k].pv > 0) { i = k; break; }
        if (i >= 0 && E[i].pv > 0) {
            cible = i;
            enchainement = false;
            if (action == ACT_SORT) {
                H[actif].pm -= equipe_sort(H[actif].p)->cout;
                lancer_rythme(equipe_sort(H[actif].p)->nom);
            } else {
                lancer_rythme("Touche l'écran quand le cercle passe sur la cible !");
            }
        } else if ((entrees.touche && bouton_touche(&B_RETOUR, entrees.tx, entrees.ty))
                   || (entrees.appuis & KEY_B)) {
            aller_menu_heros(actif);
        }
        break;
    }
    case P_SORT_CIBLE_ALLIE:
    case P_OBJET_CIBLE: {
        int i = toucher_liste(nb_heros);
        if (i >= 0) {
            cible = i;
            if (phase == P_OBJET_CIBLE) {
                phase = P_ANIM_HEROS;
                t = 0;
            } else {
                H[actif].pm -= equipe_sort(H[actif].p)->cout;
                enchainement = true;   // pas d'enchaînement pour un soin
                lancer_rythme(equipe_sort(H[actif].p)->nom);
            }
        } else if ((entrees.touche && bouton_touche(&B_RETOUR, entrees.tx, entrees.ty))
                   || (entrees.appuis & KEY_B)) {
            aller_menu_heros(actif);
        }
        break;
    }
    case P_OBJET: {
        int i = toucher_liste(3);
        if (i >= 0) {
            int o = objet_a_la_ligne(i);
            if (o >= 0) {
                objet_choisi = o;
                if (OBJETS[o].tous) { phase = P_ANIM_HEROS; t = 0; cible = 0; }
                else { phase = P_OBJET_CIBLE; dessiner_bas("Pour qui ?"); }
            }
        } else if ((entrees.touche && bouton_touche(&B_RETOUR, entrees.tx, entrees.ty))
                   || (entrees.appuis & KEY_B)) {
            aller_menu_heros(actif);
        }
        break;
    }
    case P_RYTHME: {
        int avant = rayon;
        rayon -= 2;
        bool appui = entrees.touche || (entrees.appuis & KEY_A);
        if (appui || rayon <= 4) {
            int r = rayon;
            note = (r >= 15 && r <= 25) ? 2 : (r >= 9 && r <= 32) ? 1 : 0;
            if (rayon <= 4) note = 0;
            rythme_dessiner(avant, -1);
            phase = P_ANIM_HEROS;
            t = enchainement && action == ACT_ATTAQUE ? 15 : 0;
            break;
        }
        rythme_dessiner(avant, rayon);
        break;
    }
    case P_ANIM_HEROS:
        animer_heros();
        break;
    case P_ENNEMI_PREPARE: {
        // le cercle se resserre ; « Parer » (ou B) au bon moment
        int avant = rayon;
        rayon -= 2;
        bool appui = (entrees.touche && bouton_touche(&B_PARER, entrees.tx, entrees.ty))
                     || (entrees.appuis & KEY_B);
        if (appui && !parade_tentee) {
            parade_tentee = true;
            parade = (rayon >= 13 && rayon <= 27) ? 1 : 0;
            message_haut(parade ? "Parade parfaite !" : "Trop tôt… ou trop tard !",
                         parade ? COUL(140, 220, 255) : COUL(240, 200, 200));
        }
        surf_rect(&ecran_bas, 0, 100, ECRAN_L, 34, C_FOND);
        if (rayon > 4) {
            // petit cercle au-dessus du bouton
            Surface *s = &ecran_bas;
            int r = rayon / 4, ra = avant / 4;
            cercle(s, 128, 116, ra, C_FOND);
            cercle(s, 128, 116, 5, COUL(90, 200, 90));
            cercle(s, 128, 116, r, COUL(255, 255, 255));
        }
        if (rayon <= 0) {
            if (parade < 0) parade = 0;
            phase = P_ENNEMI_ANIM;
            t = 0;
            dessiner_bas(NULL);
        }
        break;
    }
    case P_ENNEMI_ANIM:
        animer_ennemi();
        break;
    case P_FIN_VICTOIRE:
        if (t > 20 && (entrees.touche || (entrees.appuis & (KEY_A | KEY_B)))) {
            phase = P_FIN;
            resultat = COMBAT_VICTOIRE;
            sprites_tout_cacher();
            surf_effacer(&ecran_haut, TRANSPARENT);
        }
        break;
    case P_MESSAGE:
    case P_FIN:
        return resultat;
    }
    dessiner_scene();
    return phase == P_FIN ? resultat : COMBAT_EN_COURS;
}

void combat_redessiner(void)
{
    if (phase == P_MENU) aller_menu_heros(actif);
    else dessiner_bas(NULL);
}
