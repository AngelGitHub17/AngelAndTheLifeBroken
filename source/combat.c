#include <nds.h>
#include <stdio.h>
#include <stdlib.h>
#include "combat.h"
#include "magie.h"
#include <stdio.h>
#include "graphismes.h"
#include "ecran.h"
#include "entrees.h"
#include "ui.h"

// Valeurs de la démo (à équilibrer plus tard)
#define PV_HEROS 20
#ifndef PV_ENNEMI
#define PV_ENNEMI 30
#endif
#define DEGATS_NORMAL 4
#define DEGATS_EXCELLENT 8
#define DEGATS_RATE 2
#define DEGATS_ENNEMI 5

// Jauge d'attaque (écran du bas)
#define JAUGE_X 28
#define JAUGE_Y 128
#define JAUGE_W 200
#define ZONE_DEBUT 150
#define ZONE_FIN 176
// Fenêtre d'esquive (en images, 60 images = 1 seconde)
#ifndef FENETRE_ESQUIVE
#define FENETRE_ESQUIVE 14
#endif

typedef enum {
    P_MENU, P_JAUGE, P_ANIM_ATTAQUE, P_TOUR_ENNEMI, P_ANIM_ENNEMI, P_FIN
} Phase;

static Phase phase;
static int pv_heros, pv_ennemi;
static int choix;       // 0 Attaquer, 1 Défendre
static bool defense;
static int t;           // minuterie de la phase
static int curseur;     // position dans la jauge
static int degats;
static int attente;     // délai avant l'attaque ennemie
static bool esquive, appui_trop_tot;
static int hx, hy, ex, ey; // positions des combattants
static ResultatCombat resultat;
static char nom_ennemi[24] = "Adversaire";
static int pv_max_ennemi = PV_ENNEMI;

void combat_regler(const char *nom, int pv)
{
    snprintf(nom_ennemi, sizeof(nom_ennemi), "%s", (nom && nom[0]) ? nom : "Adversaire");
    pv_max_ennemi = pv > 0 ? pv : PV_ENNEMI;
}

static const Bouton b_attaque = { 12, 136, 112, 44, "Attaquer", ICONE_EPEE };
static const Bouton b_defense = { 132, 136, 112, 44, "Défendre", ICONE_BOUCLIER };
static const Bouton b_esquive = { 48, 132, 160, 48, "Esquiver", ICONE_ESQUIVE };

static const u16 C_FOND = COUL(20, 24, 40);

static void carte_combattant(Surface *s, int x, const char *nom, int pv, int max,
                             bool heros)
{
    StylePanneau st = heros ? PANNEAU_SOMBRE : PANNEAU_ROUGE;
    ui_panneau(s, x, 30, 122, 52, st);
    u16 fond = ui_couleur_panneau(st);
    int tx = x + 8;
    if (heros) {
        ui_portrait(s, x + 8, 38, P_XAVIER, true);
        tx = x + 40;
    } else {
        ui_icone(s, x + 102, 36, ICONE_ETOILE, COUL(200, 120, 230));
    }
    ui_texte_contour(s, tx, 36, nom, heros ? UI_OR : COUL(255, 200, 200),
                     COUL(10, 8, 18), 1);
    int jw = heros ? 74 : 106;
    ui_jauge(s, tx, 55, jw, 7, pv, max);
    char buf[32];
    snprintf(buf, sizeof(buf), "%d / %d", pv < 0 ? 0 : pv, max);
    texte(s, tx + jw - texte_largeur(buf, 64), 65, buf, -1, UI_TEXTE_DOUX, fond, 1);
}

static void dessiner_bas(const char *consigne)
{
    Surface *s = &ecran_bas;
    ui_fond(s);
    ui_entete(s, "Combat", COUL(170, 60, 80), COUL(90, 24, 44), true);
    carte_combattant(s, 4, "Xavier", pv_heros, PV_HEROS, true);
    carte_combattant(s, 130, nom_ennemi, pv_ennemi, pv_max_ennemi, false);
    if (consigne)
        ui_texte_contour_centre(s, 128, 92, consigne, UI_OR, COUL(10, 8, 18), 1);
    if (phase == P_MENU) {
        bouton_dessiner(s, &b_attaque, choix == 0);
        bouton_dessiner(s, &b_defense, choix == 1);
    } else if (phase == P_TOUR_ENNEMI) {
        bouton_dessiner(s, &b_esquive, false);
    }
}

static int curseur_affiche = -1;

static void jauge_fond(void)
{
    Surface *s = &ecran_bas;
    // cadre uni derrière la jauge (le curseur est redessiné colonne par colonne)
    ui_panneau(s, JAUGE_X - 10, JAUGE_Y - 11, JAUGE_W + 20, 46, PANNEAU_SOMBRE);
    surf_rect(s, JAUGE_X - 5, JAUGE_Y - 6, JAUGE_W + 10, 36, C_FOND);
    surf_rect(s, JAUGE_X - 2, JAUGE_Y - 2, JAUGE_W + 4, 24, COUL(240, 240, 240));
    surf_rect(s, JAUGE_X, JAUGE_Y, JAUGE_W, 20, COUL(50, 50, 60));
    surf_rect(s, JAUGE_X + ZONE_DEBUT, JAUGE_Y, ZONE_FIN - ZONE_DEBUT, 20,
              COUL(90, 200, 90));
    curseur_affiche = -1;
}

// Redessine seulement la colonne qui change (pas de clignotement à l'écran)
static void jauge_colonne(int c, bool curseur_ici)
{
    Surface *s = &ecran_bas;
    for (int dx = -1; dx <= 1; dx++) {
        int x = JAUGE_X + c + dx;
        int v = c + dx;
        for (int y = JAUGE_Y - 4; y < JAUGE_Y + 24; y++) {
            u16 coul;
            if (curseur_ici)
                coul = COUL(250, 220, 90);
            else if (y < JAUGE_Y - 2 || y >= JAUGE_Y + 22)
                coul = C_FOND;
            else if (y < JAUGE_Y || y >= JAUGE_Y + 20 || v < 0 || v >= JAUGE_W)
                coul = COUL(240, 240, 240);
            else if (v >= ZONE_DEBUT && v < ZONE_FIN)
                coul = COUL(90, 200, 90);
            else
                coul = COUL(50, 50, 60);
            if (x >= 0 && x < ECRAN_L)
                s->pixels[y * ECRAN_L + x] = coul;
        }
    }
}

static void dessiner_jauge(void)
{
    if (curseur_affiche >= 0)
        jauge_colonne(curseur_affiche, false);
    jauge_colonne(curseur, true);
    curseur_affiche = curseur;
}

static void message_haut(const char *msg, u16 coul)
{
    surf_effacer(&ecran_haut, TRANSPARENT);
    if (msg)
        texte_centre(&ecran_haut, 128, 24, msg, coul, TRANSPARENT, 2);
}

// Effets sur l'écran du haut : chiffre des dégâts qui monte, étincelles de l'impact
static int effet_t = -1, effet_x, effet_y, effet_valeur;
static u16 effet_coul;

static void effet_lancer(int x, int y, int valeur, u16 coul)
{
    effet_t = 0;
    effet_x = x;
    effet_y = y;
    effet_valeur = valeur;
    effet_coul = coul;
}

static void dessiner_effets(void)
{
    if (effet_t < 0)
        return;
    // efface la zone de l'effet précédent (le haut de l'écran garde son message)
    surf_rect(&ecran_haut, effet_x - 30, effet_y - 44, 76, 64, TRANSPARENT);
    if (effet_t > 36) {
        effet_t = -1;
        return;
    }
    // étincelles qui s'écartent du point d'impact
    if (effet_t < 12) {
        static const s8 DIR[8][2] = { { 3, 0 }, { 2, 2 }, { 0, 3 }, { -2, 2 }, { -3, 0 },
                                      { -2, -2 }, { 0, -3 }, { 2, -2 } };
        for (int i = 0; i < 8; i++) {
            int x = effet_x + 8 + DIR[i][0] * effet_t * 2 / 3;
            int y = effet_y + DIR[i][1] * effet_t * 2 / 3;
            surf_rect(&ecran_haut, x, y, 2, 2, effet_t < 6 ? COUL(255, 250, 200) : COUL(250, 200, 80));
        }
    }
    // chiffre qui monte puis s'arrête
    char txt[8];
    snprintf(txt, sizeof(txt), "-%d", effet_valeur);
    int monte = effet_t < 16 ? effet_t * 2 : 32;
    ui_texte_contour(&ecran_haut, effet_x, effet_y - 10 - monte, txt, effet_coul,
                     COUL(20, 10, 20), 1);
    effet_t++;
}

static void dessiner_combattants(int secousse_ennemi, int saut_heros)
{
    // Xavier de profil ; il « marche » quand il fonce vers l'ennemi et revient
    static int horloge;
    horloge++;
    bool course = phase == P_ANIM_ATTAQUE && (t <= 15 || (t > 35 && t <= 51));
    int image = VUE_PROFIL + pose_animee(course, horloge, 0, VUE_PROFIL);
    // touché : Xavier recule et clignote
    bool touche = phase == P_ANIM_ENNEMI && !esquive && t >= 14 && t < 30;
    int recul = touche ? (t < 20 ? (t - 14) : 30 - t) : 0;
    persos_debut();
    if (!(touche && (t & 2)))
        perso_ajouter(0, P_XAVIER, image, hx + 16 - recul, hy + 31 - saut_heros,
                      t > 35 && course);
    persos_fin();
    // l'ennemi flotte doucement ; il clignote quand il est frappé
    bool frappe = phase == P_ANIM_ATTAQUE && t > 15 && t <= 27;
    int flotte = (phase == P_MENU || phase == P_JAUGE || phase == P_TOUR_ENNEMI)
        ? ((horloge / 10) % 4 == 3 ? 1 : (horloge / 10) % 4 == 1 ? -1 : 0) : 0;
    if (frappe && (t & 2))
        sprite_cacher(1);
    else
        sprite32(1, ex + secousse_ennemi, ey + flotte, S32_ENNEMI, false);
    dessiner_effets();
}

static void aller_menu(void)
{
    phase = P_MENU;
    defense = false;
    hx = 48; hy = 104; ex = 176; ey = 96;
    dessiner_bas("Choisis une action");
}

void combat_demarrer(void)
{
    pv_heros = PV_HEROS;
    pv_ennemi = pv_max_ennemi;
    choix = 0;
    resultat = COMBAT_EN_COURS;
    sprites_tout_cacher();
    carte_remplir_damier(T_ARENE_1, T_ARENE_2);
    message_haut(NULL, 0);
    aller_menu();
    dessiner_combattants(0, 0);
}

static void lancer_jauge(void)
{
    phase = P_JAUGE;
    curseur = 0;
    t = 0;
    dessiner_bas("A ou toucher dans la zone verte !");
    jauge_fond();
    dessiner_jauge();
}

static void lancer_tour_ennemi(void)
{
    phase = P_TOUR_ENNEMI;
    t = 0;
    attente = 50 + rand() % 70;
    esquive = false;
    appui_trop_tot = false;
    dessiner_bas(defense ? "En garde ! Esquive au signal « ! »"
                         : "Esquive au signal « ! »");
    message_haut(NULL, 0);
}

ResultatCombat combat_maj(void)
{
    t++;
    // Le bouton tactile « Esquiver » équivaut à la touche B
    if (phase == P_TOUR_ENNEMI && entrees.touche
        && bouton_touche(&b_esquive, entrees.tx, entrees.ty))
        entrees.appuis |= KEY_B;
    switch (phase) {
    case P_MENU:
        if (entrees.appuis & (KEY_LEFT | KEY_RIGHT)) {
            choix ^= 1;
            dessiner_bas("Choisis une action");
        }
        if (entrees.touche) {
            if (bouton_touche(&b_attaque, entrees.tx, entrees.ty)) choix = 0, entrees.appuis |= KEY_A;
            else if (bouton_touche(&b_defense, entrees.tx, entrees.ty)) choix = 1, entrees.appuis |= KEY_A;
        }
        if (entrees.appuis & KEY_A) {
            if (choix == 0) {
                lancer_jauge();
            } else {
                defense = true;
                lancer_tour_ennemi();
            }
        }
        dessiner_combattants(0, 0);
        break;

    case P_JAUGE:
        curseur += 4;
        if (entree_valider() || curseur >= JAUGE_W) {
            if (curseur >= JAUGE_W) {
                degats = DEGATS_RATE;
                message_haut("Raté…", COUL(200, 200, 200));
            } else if (curseur >= ZONE_DEBUT && curseur < ZONE_FIN) {
                degats = DEGATS_EXCELLENT;
                message_haut("Excellent !", COUL(250, 220, 90));
            } else {
                degats = DEGATS_NORMAL;
                message_haut("Bien", COUL(240, 240, 240));
            }
            phase = P_ANIM_ATTAQUE;
            t = 0;
            magie_lancer(P_XAVIER, SORT_ANGELIQUE);
        }
        if (phase == P_JAUGE)
            dessiner_jauge();
        break;

    case P_ANIM_ATTAQUE: {
        // aller (0-15), coup (16-35), retour (36-51)
        int sec = 0;
        if (t <= 15) hx = 48 + t * 6;
        else if (t <= 35) { hx = 138; sec = (t % 4 < 2) ? 3 : -3; }
        else if (t <= 51) hx = 138 - (t - 35) * 6 + 6;
        if (t == 16) {
            pv_ennemi -= degats;
            dessiner_bas(NULL);
            effet_lancer(ex + 8, ey, degats, COUL(255, 230, 120));
        }
        if (t == 36)
            magie_finir(P_XAVIER);
        dessiner_combattants(t > 15 && t <= 35 ? sec : 0, 0);
        if (t > 52) {
            hx = 48;
            message_haut(NULL, 0);
            if (pv_ennemi <= 0) {
                phase = P_FIN;
                resultat = COMBAT_VICTOIRE;
                sprite_cacher(1);
            } else {
                lancer_tour_ennemi();
            }
        }
        break;
    }

    case P_TOUR_ENNEMI: {
        // L'ennemi se prépare (tremblement), puis un « ! » apparaît.
        int sec = (t % 8 < 4) ? 1 : -1;
        if (t < attente) {
            if (entrees.appuis & KEY_B)
                appui_trop_tot = true; // empêche d'appuyer en continu
        } else if (t == attente) {
            message_haut("!", COUL(250, 80, 60));
        } else if (t <= attente + FENETRE_ESQUIVE) {
            if ((entrees.appuis & KEY_B) && !appui_trop_tot)
                esquive = true;
        } else {
            phase = P_ANIM_ENNEMI;
            t = 0;
            message_haut(esquive ? "Esquivé !" : NULL, COUL(120, 220, 255));
        }
        dessiner_combattants(sec, 0);
        break;
    }

    case P_ANIM_ENNEMI: {
        // l'ennemi fonce vers le héros puis revient
        if (t <= 14) ex = 176 - t * 7;
        else if (t <= 30) ex = 78 + (t - 14) * 6;
        int saut = esquive && t <= 22 ? (t < 11 ? t * 3 : (22 - t) * 3) : 0;
        if (t == 14 && !esquive) {
            int d = defense ? DEGATS_ENNEMI / 2 : DEGATS_ENNEMI;
            pv_heros -= d;
            dessiner_bas(NULL);
            message_haut(defense ? "Paré !" : "Aïe !", COUL(240, 240, 240));
            effet_lancer(hx + 8, hy, d, COUL(255, 120, 110));
        }
        dessiner_combattants(0, saut);
        if (t > 34) {
            ex = 176;
            message_haut(NULL, 0);
            if (pv_heros <= 0) {
                phase = P_FIN;
                resultat = COMBAT_DEFAITE;
            } else {
                aller_menu();
            }
        }
        break;
    }

    case P_FIN:
        return resultat;
    }
    return COMBAT_EN_COURS;
}

void combat_redessiner(void)
{
    dessiner_bas(phase == P_MENU ? "Choisis une action" : NULL);
}
