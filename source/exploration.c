#include <nds.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "exploration.h"
#include "carte.h"
#include "fichiers.h"
#include "epreuves.h"
#include "inversion.h"
#include "souvenirs.h"
#include "combat.h"
#include "equipe.h"
#include "graphismes.h"
#include "ecran.h"
#include "entrees.h"
#include "dialogue.h"
#include "infos.h"
#include "ui.h"
#include "gen/textes.h"
#include "cloches.h"
#include "son.h"
#include "recit.h"
#include "generique.h"
#include "melodie.h"
#include "constel.h"
#include "forger.h"
#include "temoin.h"
#include "coeur.h"
#include "sauvegarde.h"
#include "cinematique.h"
#include "magie.h"
#include "histoire.h"

// Temps de jeu (en images de 1/60 s), enregistré dans la sauvegarde : sert à
// mesurer la durée réelle du jeu au fil des chapitres (objectif : plus de 3 jours)
static u32 temps_de_jeu;
// Chapitre en cours : 0 = prologue, 1 à 6 = chapitres, 7 = épilogue (sauvegardé)
static int chapitre_courant;

const char *exploration_nom_chapitre(int n)
{
    static const char *const NOMS[8] = { "Prologue", "Chapitre 1", "Chapitre 2", "Chapitre 3",
                                         "Chapitre 4", "Chapitre 5", "Chapitre 6", "\xC3\x89pilogue" };
    return (n >= 0 && n < 8) ? NOMS[n] : "";
}
#include <time.h>

// ===========================================================================
// État du monde
// ===========================================================================
static Carte carte;

typedef struct {
    int gx, gy;          // case
    int px, py;          // position en pixels (coin haut-gauche de la case)
    Direction dir;
    int pas;             // pixels restants à parcourir (0 = immobile)
    int a_parcourir;     // cases restantes (déplacement scripté)
    bool visible;
} Acteur;

static Acteur joueur;
static Acteur pnj[CARTE_MAX_PNJ];
static Acteur jumeau;                     // v0.56 : l'ombre qui nous imite
static bool jumelle_ici(void);
#define REVE_PAS 400
static struct { s8 pas[3][REVE_PAS], cours[REVE_PAS]; int n[3], nb, nc, t; Acteur a[3]; } reve;      // v0.57 : ceux qu'on était
static bool reves_ici(void);
static bool reve_en(int x, int y);
static struct { int n, cur; Personnage p[3]; Acteur a[3]; bool pret; } trio;                          // v0.58 : les amis séparés
static bool trio_ici(void);
static int trio_qui(int x, int y);
static u16 trio_couleur(int k);
static void trio_passer(int k);
static bool membre_present(Personnage p);
static void trio_ranger(void);
static void lampes_charger(void);
static Direction regle_dir;              // v0.60 : le dernier pas
static bool regle_ici(void);
static bool regle_permet(int x, int y, Direction der, Direction d);
static void regle_recommencer(void);
static bool regle_chemin(int cx, int cy, bool adjacent);
static bool pesee_ici(void);                // v0.61
static struct { int tour, pos, montre, t, allume, x, y, fixe; u8 suite[10]; } danse;      // v0.62 : montre = pas en train d'être montré (-1 : à toi)
static bool danse_ici(void);
static struct { signed char dx, dy; int t, coups; bool pret; char init[CARTE_MAX][CARTE_MAX]; } roulis;      // v0.63 : les caisses qui glissent
static bool roulis_ici(void);
static struct { bool part; int x, y, dx, dy, pas, t, hors; } suivre;      // v0.64 : le projecteur
static bool suivre_ici(void);
static void suivre_afficher(void);
static void suivre_marque(void);
static void ombres_calculer(void);
static struct { int sens; unsigned char o[CARTE_MAX][CARTE_MAX]; } soleil;      // v0.65 : le côté où vont les ombres
static bool ombres_ici(void);
static int tiede_niveau;                      // v0.67
static int maree;                             // v0.66 : 1 basse mer, 2 mi-marée, 3 pleine mer
static bool marees_ici(void);
static bool ombre_la(int x, int y) { return x >= 0 && y >= 0 && x < CARTE_MAX && y < CARTE_MAX && soleil.o[y][x]; }
static bool suivre_eclaire(int x, int y) { return abs(x - suivre.x) <= 1 && abs(y - suivre.y) <= 1; }
static void pesee_afficher(void);
static void voisin(int x, int y, Direction d, int *nx, int *ny);
static int anim;

// Groupe : le chef (dirigé par le joueur) et ceux qui le suivent
#define MAX_GROUPE 9            // v0.44 : Angel rejoint le groupe
static Personnage chef = P_XAVIER;
static Personnage groupe[MAX_GROUPE];
static int nb_groupe;
#define ECART_SUIVEURS 10   // images de marche entre deux personnages (20 px)
#define HISTO (MAX_GROUPE * ECART_SUIVEURS + 1)
static struct { s16 x, y; u8 dir; } histo[HISTO];
static int histo_tete;

// Énigme des interrupteurs (zone de test)
static char sequence[8];
static int nb_sequence;
static bool porte_enigme_ouverte;
// v0.16 : rencontres (ennemis visibles sur la carte, jusqu'à 6)
static bool rencontre_vivante[6];
static int rencontre_active = -1;
static int rencontre_image[6];                // v0.42 : l'allure des ennemis dit à qui on a affaire

static int rencontre_en(int x, int y)
{
    for (int k = 0; k < carte.nb_rencontres; k++)
        if (rencontre_vivante[k] && carte.rencontres[k].x == x && carte.rencontres[k].y == y)
            return k;
    return -1;
}

enum { ETQ_PNJ = 100, ETQ_ERREUR, ETQ_REUSSITE, ETQ_SCRIPT };

static int cam_x, cam_y;
static int secousse;
static int banniere;     // durée restante du nom de lieu affiché en haut
static bool demande_titre;
static int sens_indice(char c);
enum { EGARE_X = 8, EGARE_Y = 5 };        // v0.51 : la case de l'épée à lire, dans toutes les plaines
static int egare;                         // v0.51 : la place dans la suite d'épées de la plaine
static struct { int pas; } flamme;        // v0.48 : la flamme qu'on porte (0 : aucune)
static void flamme_afficher(void);
static bool sauver_a_l_arrivee;           // v0.47

// ===========================================================================
// Déplacement automatique au stylet
// ===========================================================================
typedef enum { BUT_ALLER, BUT_PARLER, BUT_COMBAT } TypeBut;

static struct {
    int x[CARTE_MAX * CARTE_MAX], y[CARTE_MAX * CARTE_MAX];
    int nb, indice;
    bool actif;
    TypeBut but;
    int cible_x, cible_y;
} chemin;

// ===========================================================================
// Scènes scriptées
// ===========================================================================
#define SCRIPT_MAX_LIGNES 96
static struct {
    bool actif;
    char lignes[SCRIPT_MAX_LIGNES][128];
    int nb, pc;
    int attente;
    bool attend_dialogue;
    Acteur *attend_acteur;
    int flash;
} script;

// v0.15 : question à choix multiples (énigmes des Ventois)
static struct {
    bool actif;
    char id[NOM_MAX];
    int bonne, nb;
    char rep[4][40];
} choix;

static char coeur_id[NOM_MAX];          // v0.59
static bool lampes_ici(void);
static char temoin_id[NOM_MAX];         // v0.54
static char forge_id[NOM_MAX];          // v0.53
static char constel_id[NOM_MAX];        // v0.52
static char melodie_id[NOM_MAX];        // v0.49
static char recit_id[NOM_MAX];          // v0.46 : drapeau de l'histoire en cours de rangement

static Bouton bouton_choix(int i)
{
    Bouton b = { 16, 56 + i * 32, 224, 28, choix.rep[i], 0 };
    return b;
}

static void dessiner_choix(void)
{
    Surface *s = &ecran_bas;
    ui_fond(s);
    ui_entete(s, "À toi de choisir", COUL(150, 110, 40), COUL(80, 56, 20), false);
    texte_centre(s, 128, 32, "Touche une réponse.", UI_TEXTE, UI_FOND_HAUT, 1);
    for (int i = 0; i < choix.nb; i++) {
        Bouton b = bouton_choix(i);
        bouton_dessiner(s, &b, false);
    }
}

static bool script_lancer(const char *nom);
static void charger_carte(const char *nom, const char *entree);
static void redessiner_haut(void);
static ObjetCarte *objet_en(int x, int y);

// ===========================================================================
// Écran du bas
// ===========================================================================
#define MINI_ZONE_X 10
#define MINI_ZONE_Y 33
#define MINI_ZONE_W 128
#define MINI_ZONE_H 96
static int mini_case_px, mini_x, mini_y;   // taille d'une case et origine

static const Bouton b_agir = { 150, 30, 100, 46, "Agir", ICONE_BULLE };
static const Bouton b_infos = { 150, 84, 100, 46, "Menu", ICONE_INFO };
static const Bouton b_agir3 = { 150, 30, 100, 31, "Agir", ICONE_BULLE }, b_infos3 = { 150, 99, 100, 31, "Menu", ICONE_INFO };      // v0.55 : trois boutons
static const Bouton b_epoque_1 = { 150, 64, 100, 32, "Ce jour-là", ICONE_AUCUNE }, b_epoque_2 = { 150, 64, 100, 32, "Aujourd'hui", ICONE_AUCUNE };
static const Bouton b_reve_1 = { 150, 64, 100, 32, "Se rendormir", ICONE_AUCUNE }, b_reve_2 = { 150, 64, 100, 32, "Tout oublier", ICONE_AUCUNE };      // v0.57
static const Bouton b_regle = { 150, 64, 100, 32, "Recommencer", ICONE_AUCUNE };      // v0.60
static const Bouton b_trio[3] = { { 150, 64, 100, 32, "À Seth", ICONE_AUCUNE }, { 150, 64, 100, 32, "À Angel", ICONE_AUCUNE }, { 150, 64, 100, 32, "À Nox", ICONE_AUCUNE } };      // v0.58
static bool epoques_ici(void);
static bool trois_boutons(void);
static bool panneau_infos;       // le menu est ouvert
static bool menu_console;        // le menu montre les infos console

// Clavier à code (porte_code)
static struct {
    bool actif;
    char saisie[8];
    int n;
    ObjetCarte *porte;
} clavier;

// Message bref en haut de l'écran
static int toast_duree;

// v0.19 : rayons de lumière de la Cité des Reflets (1 : horizontal, 2 : vertical)
static unsigned char faisceau[CARTE_MAX][CARTE_MAX];
static bool rayons_en_calcul;
static char derniere_entree_carte[16];       // v0.43 : pour y revenir quand un œil nous voit
static void rayons_calculer(bool declencher);
static bool pousser_rocher(int x, int y, Direction d);

// ---------------------------------------------------------------------------
static char case_de(int x, int y)
{
    if (x < 0 || y < 0 || x >= carte.w || y >= carte.h) return '#';
    return carte.grille[y][x];
}

// --- v0.47 : les rails de Profonde-Veine ------------------------------------------------------------
static unsigned rail_etats;                  // un bit par aiguillage
static struct { int x, y; bool roule; Direction dir; int pas; } wagon;
static const s8 RAIL_D[4][2] = { [BAS] = { 0, 1 }, [HAUT] = { 0, -1 }, [GAUCHE] = { -1, 0 }, [DROITE] = { 1, 0 } };
static bool rail_vers(int x, int y, Direction d) { return case_de(x + RAIL_D[d][0], y + RAIL_D[d][1]) == 'T'; }
static Direction rail_oppose(Direction d) { return d == BAS ? HAUT : d == HAUT ? BAS : d == GAUCHE ? DROITE : GAUCHE; }

static int aiguillage_en(int x, int y)
{
    for (int k = 0; k < carte.nb_aiguillages; k++) if (carte.aiguillages[k].x == x && carte.aiguillages[k].y == y) return k;
    return -1;
}

// Les deux côtés reliés d'une case de rails (un seul : bout de voie)
static int rail_cotes(int x, int y, Direction out[2])
{
    int k = aiguillage_en(x, y), n = 0;
    if (k >= 0) { out[0] = carte.aiguillages[k].tronc; out[1] = carte.aiguillages[k].d[rail_etats >> k & 1]; return 2; }
    for (int d = 0; d < 4 && n < 2; d++) if (rail_vers(x, y, (Direction)d)) out[n++] = (Direction)d;
    return n;
}

static int rail_tuile(int x, int y)
{
    Direction c[2] = { BAS, BAS };
    int n = rail_cotes(x, y, c);
    if (n < 2) return c[0] == HAUT ? T_MI_BUTOIR_H : c[0] == GAUCHE ? T_MI_BUTOIR_G : c[0] == DROITE ? T_MI_BUTOIR_D : T_MI_BUTOIR_B;
    unsigned m = 1u << c[0] | 1u << c[1];
    if (m == (1u << HAUT | 1u << BAS)) return T_MI_RAIL_HB;
    if (m == (1u << GAUCHE | 1u << DROITE)) return T_MI_RAIL_GD;
    if (m == (1u << HAUT | 1u << GAUCHE)) return T_MI_RAIL_HG;
    if (m == (1u << HAUT | 1u << DROITE)) return T_MI_RAIL_HD;
    if (m == (1u << BAS | 1u << GAUCHE)) return T_MI_RAIL_BG;
    return T_MI_RAIL_BD;
}

// v0.37 : un pont « = » se dessine selon ses voisins : horizontal, vertical, ou large (plusieurs
// rangées côte à côte, sans bandes d'eau entre elles), dans un sens ou dans l'autre.
static int pont_tuile(int x, int y, int t_h, int t_v, int t_lh, int t_lv)
{
    int g = x, d = x, h = y, b = y;
    while (case_de(g - 1, y) == '=') g--;
    while (case_de(d + 1, y) == '=') d++;
    while (case_de(x, h - 1) == '=') h--;
    while (case_de(x, b + 1) == '=') b++;
    int lh = d - g + 1, lv = b - h + 1;
    // un pont relie deux terres : on regarde où chaque rangée aboutit (le bord de la carte compte)
    bool bout_h = case_de(g - 1, y) != '~' && case_de(d + 1, y) != '~';
    bool bout_v = case_de(x, h - 1) != '~' && case_de(x, b + 1) != '~';
    bool eau_g = case_de(x - 1, y) == '~', eau_d = case_de(x + 1, y) == '~';
    bool eau_h = case_de(x, y - 1) == '~', eau_b = case_de(x, y + 1) == '~';
    bool vertical;
    if (bout_h != bout_v) vertical = bout_v;
    else if (lv != lh) vertical = lv > lh;
    else vertical = (eau_g && eau_d) || (!eau_h && !eau_b && (eau_g || eau_d));
    // large : une rangée de pont à côté, ou bien une voisine dans le sens du pont qui est large
    // elle-même (une marche au bout d'un pont large ne fait pas une bande fine à part)
#define EQ(a, b) (case_de(a, b) == '=')
    // le pont fin (avec l'eau de chaque côté) seulement s'il y a vraiment de l'eau des deux côtés
    if (vertical)
        return (!eau_g || !eau_d || (EQ(x, y - 1) && (EQ(x - 1, y - 1) || EQ(x + 1, y - 1)))
                || (EQ(x, y + 1) && (EQ(x - 1, y + 1) || EQ(x + 1, y + 1)))) ? t_lv : t_v;
    return (!eau_h || !eau_b || (EQ(x - 1, y) && (EQ(x - 1, y - 1) || EQ(x - 1, y + 1)))
            || (EQ(x + 1, y) && (EQ(x + 1, y - 1) || EQ(x + 1, y + 1)))) ? t_lh : t_h;
#undef EQ
}

// v0.41 : un objet entouré de sol dallé (« m ») se dessine posé sur ce sol
static bool sur_dalle(int x, int y)
{
    return case_de(x - 1, y) == 'm' || case_de(x + 1, y) == 'm' || case_de(x, y - 1) == 'm' || case_de(x, y + 1) == 'm';
}

static bool est_mur(char c)
{
    // w : faux mur ; j : fenêtre ; J : tableau noir
    return c == '#' || c == 't' || c == 'q' || c == 'h' || c == 'w' || c == 'j' || c == 'J'
        || c == 'i' || c == 'y' || c == 'Q';   // cheminée, miroir, tableau
}
static bool est_sol(char c) { return c == ',' || c == 'E' || c == 'm' || c == 'M'; }
// sol où pousse l'herbe (pour faire déborder l'herbe sur les chemins)
static bool herbeux(char c)
{
    return c == '.' || c == 'f' || c == 'N' || c == 'P' || c == 'b' || c == 'A' || c == 'a';
}
static bool est_herbe(char c) { return c == '.' || c == 'f' || c == 'N' || c == 'P'; }

static int variante(int x, int y, int n)
{
    return (int)((((unsigned)x * 73856093u) ^ ((unsigned)y * 19349663u)) % (unsigned)n);
}

// v0.20+ : thèmes où l'on pousse des rochers sur des plaques
static bool rochers_actifs(void)
{
    return carte.theme == THEME_SOURCES || carte.theme == THEME_BASALTE
           || carte.theme == THEME_REMPARTS || carte.theme == THEME_SABLIER || carte.theme == THEME_CHATEAU
           || carte.theme == THEME_ETOILES      // v0.33 : on pousse les étoiles tombées
           || carte.theme == THEME_GEANT        // v0.34 : et les morceaux de sucre
           || carte.theme == THEME_MOISSON      // v0.44 : et les épouvantails
           || carte.theme == THEME_SEUIL        // v0.35 : et les fragments de mémoire
           || carte.theme == THEME_ABYSSES      // v0.36 : et les perles
           || carte.theme == THEME_GLACE        // v0.37 : et les blocs de glace (qui glissent)
           || carte.theme == THEME_ROUAGES      // v0.38 : et les caisses
           || carte.theme == THEME_LUCIOLES     // v0.39 : et les troncs flottants
           || carte.theme == THEME_JUNGLE       // v0.40 : et les blocs de pierre
           || carte.theme == THEME_GEOLE;       // v0.43 : et les blocs d'obsidienne
}

static int interrupteur_indice(char c)
{
    return (c >= '1' && c <= '8') ? c - '1' : -1;
}

static bool interrupteur_allume(char c)
{
    int i = interrupteur_indice(c);
    for (int k = 0; k < nb_sequence; k++)
        if (sequence[k] == c)
            return true;
    (void)i;
    return false;
}

// Choix de la tuile d'une case selon ses voisines (murs en relief, ombres, bords
// d'herbe, lumière des torches) et le thème du lieu (prison, école)
static int bloc_a_brut(int x, int y);

// v0.45 : Cité des Masques. Le masque porté (0 : aucun, 1 renard, 2 lune, 3 soleil) ouvre les tentures
// de sa couleur (u, o, T) ; on le rend en quittant la salle. Drapeaux masque_1 à masque_3.
static int masque_porte;

static void masque_mettre(int n);
static void mini_case(int x, int y);
static void changer_case(int x, int y, char c);

// v0.42 : les coins du terrain et des chemins s'arrondissent (plus d'effet escalier)
static int bloc_a(int x, int y)
{
    static const struct { u8 theme; s16 terre, chemin, dalle; } R[] = {
#define T3(t, p) { THEME_##t, T_##p##_RV_HG, T_##p##_RC_HG, T_##p##_RM_HG }
        { THEME_ARCHIPEL, T_K_RV_HG, T_K_RC_HG, -1 }, { THEME_VERRE, T_J_RV_HG, T_J_RC_HG, -1 },
        T3(ETOILES, X), T3(GEANT, G), T3(SEUIL, U), T3(ABYSSES, Q), T3(GLACE, W), T3(ROUAGES, H),
        T3(LUCIOLES, L), T3(JUNGLE, I), T3(CANYON, D), T3(GEOLE, P), T3(MOISSON, Z), T3(MASQUES, MQ), T3(LIVRES, BI), T3(MINE, MI), T3(BAMBOU, BB), T3(ECHO, EC), T3(RONCE, RO), T3(LAME, LM), T3(CIEL, CI), T3(FORGE, FG), T3(BALANCE, BA), T3(AMES, AM), T3(MIDI, QO), T3(SONGE, SG), T3(JADIS, JA), T3(LAMPES, MT), T3(SANSLOI, TS), T3(TRIBUNAL, GT), T3(FETE, FE), T3(PAQUEBOT, PB), T3(THEATRE, TH), T3(BLANCHE, BL), T3(RIVAGE, RI)
#undef T3
    };
    if (carte.theme >= THEME_ARCHIPEL) {
        char c = case_de(x, y);
        if ((c == ',' || c == ':' || c == 'm') && !faisceau[y][x] && strcmp(carte.nom, "jad_toits") && strncmp(carte.nom, "bla_dedans", 10) && !(carte.theme == THEME_RIVAGE && (carte.marees_id[0] || (drapeau("ri_mer") && strncmp(carte.nom, "riv_f_", 6)))) && x > 0 && y > 0 && x < carte.w - 1 && y < carte.h - 1) {
            char h = case_de(x, y - 1), b = case_de(x, y + 1), g = case_de(x - 1, y), d = case_de(x + 1, y);
            for (unsigned k = 0; k < sizeof(R) / sizeof(R[0]); k++) {
                if (R[k].theme != carte.theme) continue;
                if (c == ':') {                // un chemin qui tourne sur la terre
#define TERRE(q) (strchr(",.faAr", q) != NULL)
                    if (TERRE(h) && TERRE(g) && !TERRE(b) && !TERRE(d)) return R[k].chemin;
                    if (TERRE(h) && TERRE(d) && !TERRE(b) && !TERRE(g)) return R[k].chemin + 1;
                    if (TERRE(b) && TERRE(g) && !TERRE(h) && !TERRE(d)) return R[k].chemin + 2;
                    if (TERRE(b) && TERRE(d) && !TERRE(h) && !TERRE(g)) return R[k].chemin + 3;
#undef TERRE
                    break;
                }
                int t = c == ',' ? R[k].terre : R[k].dalle;
                if (t < 0) break;
                if (h == '~' && g == '~' && b != '~' && d != '~') return t;
                if (h == '~' && d == '~' && b != '~' && g != '~') return t + 1;
                if (b == '~' && g == '~' && h != '~' && d != '~') return t + 2;
                if (b == '~' && d == '~' && h != '~' && g != '~') return t + 3;
                break;
            }
        }
    }
    return bloc_a_brut(x, y);
}

static int bloc_a_brut(int x, int y)
{
    char c = case_de(x, y);
    char dessous = case_de(x, y + 1), dessus = (y > 0) ? case_de(x, y - 1) : '.';
    bool ecole = carte.theme == THEME_ECOLE, manoir = carte.theme == THEME_MANOIR;
    bool brume = carte.theme == THEME_BRUMEVENT;
    bool nuit = carte.theme == THEME_CENDRELUNE;
    bool refl = carte.theme == THEME_REFLETS;
    bool src = carte.theme == THEME_SOURCES;
    bool bas = carte.theme == THEME_BASALTE;
    bool ora = carte.theme == THEME_ORAGES;
    bool rem = carte.theme == THEME_REMPARTS, sab = carte.theme == THEME_SABLIER;
    bool cha = carte.theme == THEME_CHATEAU, lab = carte.theme == THEME_LABO;
    if (manoir) switch (c) {                  // v0.67 : l'épilogue
        case 'W': return T_EP_TRANSAT;
        case '{': return T_EP_NAPPE;
        case '*': return T_EP_LANTERNE;
        case '(': return T_EP_COUSSIN;
        case ')': return T_EP_BOITE;
        case '>': return T_EP_HUBLOT;
        case '<': return T_EP_PORTILLON;
        case ']': return T_EP_TRAITS;
    }
    if (carte.theme == THEME_RIVAGE) {        // v0.66 : le Rivage (chapitre 6, monde 5)
        bool dalle = sur_dalle(x, y), fond = !strncmp(carte.nom, "riv_f_", 6), mer = drapeau("ri_mer") && !fond;
        if (carte.marees_id[0]) {
            bool tout = !marees_ici(); int L = maree;
            if (c == '1') return tout || L == 1 ? T_RI_PASSE : T_RI_EAU;
            if (c == '2') return tout || L == 2 ? T_RI_BARQUE_OK : L == 1 ? T_RI_BARQUE_SEC : T_RI_EAU;
            if (c == '3') return tout || L == 3 ? T_RI_PONTON : T_RI_PONTON_BAS;
            if (c == '+') return T_RI_MARQUE;
            if (c == '~' && L > 1) return T_RI_EAU;
        }
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return mer ? T_RI_BORD_MER : T_RI_BORD;
            return mer ? (variante(x, y, 4) ? T_RI_MER_1 : T_RI_MER_2) : !variante(x, y, 5) ? T_RI_VIDE_1 : T_RI_VIDE_2;
        }
        case ',': return variante(x, y, 5) ? T_RI_SOL_1 : T_RI_SOL_2;
        case '.': case 'f': return dalle ? T_RI_FLEURS_M : T_RI_FLEURS;
        case ':': return T_RI_CHEMIN;
        case '=': return pont_tuile(x, y, T_RI_PONT, T_RI_PONT_V, T_RI_PONT_LH, T_RI_PONT_LV);
        case 'm': return T_RI_DALLE;
        case 'I': return T_RI_MAISON;
        case 'V': return T_RI_COQUE;
        case 'G': return T_RI_FILET;
        case '*': return T_RI_CLOCHE;
        case '{': return T_RI_FOUR_M;
        case 'n': return T_RI_ETAGERE_M;
        case 'Z': return T_RI_LIT_M;
        case 'h': return T_RI_PORTE_M;
        case 'q': return T_RI_ESCALIER_M;
        case 'A': if (fond) return T_RI_ALGUE; return dalle ? T_RI_OYATS_M : T_RI_OYATS;
        case 'a': if (fond) return T_RI_CORAIL; return dalle ? T_RI_BOUEE_M : T_RI_BOUEE;
        case 'r': if (fond) return T_RI_ANCRE; return dalle ? T_RI_CASIERS_M : T_RI_CASIERS;
#define DEUX(c, n) case c: return dalle ? T_RI_##n##_M : T_RI_##n
        DEUX('l', FANAL); DEUX('}', TABLE); DEUX('W', TRANSAT); DEUX('v', BLANC); DEUX('<', PANNEAU);
#undef DEUX
        case '#': {
            char b = case_de(x, y + 1);
            if (b == '#' || y + 1 >= carte.h) return T_RI_MUR_DESSUS;
            return x % 5 == 2 ? T_RI_MUR_2 : x % 10 == 5 ? T_RI_MUR_3 : T_RI_MUR_1;
        }
        }
    }
    if (carte.theme == THEME_BLANCHE) {       // v0.65 : la Forêt Blanche (chapitre 6, monde 4)
        bool dalle = sur_dalle(x, y);
        if (!strncmp(carte.nom, "bla_dedans", 10)) return c == 'm' || c == ':' ? T_BL_SOMBRE : c == 'a' ? T_BL_ASSISE : c == 'W' ? T_BL_TIGE : c == 'Z' ? T_BL_PERDUE : c == '~' || c == '#' ? T_BL_PLEIN : c == '}' ? T_BL_BALLON : -1;
        if (carte.ombres_id[0]) {
            if (c == 'v') return ombre_la(x, y) ? T_BL_OMBRE : T_BL_PLEIN;
            if (c == '*') return T_BL_CADRAN_H + soleil.sens;
            if (c == '+') return T_BL_MARQUE;
        }
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_BL_BORD;
            return !variante(x, y, 4) ? T_BL_VIDE_1 : T_BL_VIDE_2;
        }
        case ',': return variante(x, y, 5) ? T_BL_SOL_1 : T_BL_SOL_2;
        case '.': case 'f': return dalle ? T_BL_FLEURS_M : T_BL_FLEURS;
        case ':': return T_BL_CHEMIN;
        case '=': return pont_tuile(x, y, T_BL_PONT, T_BL_PONT_V, T_BL_PONT_LH, T_BL_PONT_LV);
        case 'm': return T_BL_DALLE;
        case 'I': return T_BL_CABANE;
        case 'V': return T_BL_SOUCHE;
        case 'G': return T_BL_CLOTURE;
        case '{': return dalle ? T_BL_FEU_M : T_BL_FEU;
        case 'n': return T_BL_FIOLES_M;
        case 'Z': return T_BL_LIT_M;
#define DEUX(c, n) case c: return dalle ? T_BL_##n##_M : T_BL_##n
        DEUX('A', BOULEAU); DEUX('a', HOUX); DEUX('r', BUCHES); DEUX('l', LANTERNE);
        DEUX('}', TABLE); DEUX('W', BANC); DEUX('v', BLANC); DEUX('<', PANNEAU);
#undef DEUX
        case '#': {
            char b = case_de(x, y + 1);
            if (b == '#' || y + 1 >= carte.h) return T_BL_MUR_DESSUS;
            return x % 6 == 2 ? T_BL_MUR_2 : T_BL_MUR_1;
        }
        }
    }
    if (carte.theme == THEME_THEATRE) {       // v0.64 : le Théâtre du Ciel (chapitre 6, monde 3)
        bool dalle = sur_dalle(x, y);
        if (suivre_ici() && (c == 'm' || c == '+')) return c == '+' ? (suivre_eclaire(x, y) ? T_TH_MARQUE : T_TH_MARQUE_N) : suivre_eclaire(x, y) ? T_TH_LUMIERE : T_TH_NOIR;
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_TH_BORD;
            return !variante(x, y, 4) ? T_TH_VIDE_1 : T_TH_VIDE_2;
        }
        case ',': return variante(x, y, 5) ? T_TH_SOL_1 : T_TH_SOL_2;
        case '.': case 'f': return dalle ? T_TH_FLEURS_M : T_TH_FLEURS;
        case ':': return T_TH_CHEMIN;
        case '=': return pont_tuile(x, y, T_TH_PONT, T_TH_PONT_V, T_TH_PONT_LH, T_TH_PONT_LV);
        case 'm': return T_TH_DALLE;
        case '+': return T_TH_MARQUE;
        case 'I': return T_TH_STATUE;
        case 'V': return T_TH_DIVAN_M;
        case 'n': return T_TH_COIFFEUSE_M;
        case '{': return T_TH_PORTANT_M;
        case 'Z': return T_TH_DECOR_M;
        case '*': return T_TH_POULIE_M;
        case 'u': return T_TH_ETEINTE;
        case 'o': return T_TH_ALLUMEE;
#define DEUX(c, n) case c: return dalle ? T_TH_##n##_M : T_TH_##n
        DEUX('A', COLONNE); DEUX('a', ROSES); DEUX('r', MALLE); DEUX('l', TORCHERE); DEUX('G', RIDEAU);
        DEUX('}', TABLE); DEUX('W', FAUTEUIL); DEUX('v', BLANC); DEUX('<', PANNEAU);
#undef DEUX
        case '#': {
            char b = case_de(x, y + 1);
            if (b == '#' || y + 1 >= carte.h) return T_TH_MUR_DESSUS;
            return x % 5 == 2 ? T_TH_MUR_2 : x % 10 == 5 ? T_TH_MUR_3 : T_TH_MUR_1;
        }
        }
    }
    if (carte.theme == THEME_PAQUEBOT) {      // v0.63 : le Paquebot des Nuages (chapitre 6, monde 2)
        bool dalle = sur_dalle(x, y);
        if (carte.roulis_id[0]) switch (c) {
        case 'y': return T_PB_FOSSE;
        case 'x': return T_PB_CROIX;
        case 'b': return T_PB_CAISSE;
        case 'B': return T_PB_CAISSE_OK;
        case 'p': return T_PB_PILIER;
        case '^': return T_PB_LEV_H;
        case '_': return T_PB_LEV_B;
        case '(': return T_PB_LEV_G;
        case ')': return T_PB_LEV_D;
        case '!': return T_PB_CLOCHE;
        }
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_PB_BORD;
            return !variante(x, y, 4) ? T_PB_VIDE_1 : T_PB_VIDE_2;
        }
        case ',': return variante(x, y, 5) ? T_PB_SOL_1 : T_PB_SOL_2;
        case '.': case 'f': return dalle ? T_PB_FLEURS_M : T_PB_FLEURS;
        case ':': return T_PB_CHEMIN;
        case '=': return pont_tuile(x, y, T_PB_PONT, T_PB_PONT_V, T_PB_PONT_LH, T_PB_PONT_LV);
        case 'm': return T_PB_DALLE;
        case 'I': return T_PB_CHALOUPE;
        case 'V': return T_PB_COUCHETTE_M;
        case 'n': return T_PB_COMPTOIR_M;
        case 'Z': return T_PB_ARMOIRE_M;
        case '*': return T_PB_MACHINE_M;
#define DEUX(c, n) case c: return dalle ? T_PB_##n##_M : T_PB_##n
        DEUX('A', PALMIER); DEUX('a', BOUEE); DEUX('r', VALISES); DEUX('l', LAMPE); DEUX('G', PAVOIS); DEUX('{', FOURNEAU);
        DEUX('}', TABLE); DEUX('W', TRANSAT); DEUX('v', BLANC); DEUX('<', PANNEAU);
#undef DEUX
        case '#': {
            char b = case_de(x, y + 1);
            if (b == '#' || y + 1 >= carte.h) return T_PB_MUR_DESSUS;
            return x % 4 == 1 ? T_PB_MUR_2 : x % 12 == 7 ? T_PB_MUR_3 : T_PB_MUR_1;
        }
        }
    }
    if (carte.theme == THEME_FETE) {          // v0.62 : le Pays des Mille Fêtes (chapitre 6, monde 1)
        bool dalle = sur_dalle(x, y);
        if (carte.danse_id[0] && c >= '1' && c <= '4') return (danse.allume == c - '0' ? T_FE_PAS_A1 : T_FE_PAS_E1) + c - '1';
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_FE_BORD;
            return !variante(x, y, 5) ? T_FE_VIDE_1 : T_FE_VIDE_2;
        }
        case ',': return variante(x, y, 4) ? T_FE_SOL_1 : T_FE_SOL_2;
        case '.': case 'f': return dalle ? T_FE_FLEURS_M : T_FE_FLEURS;
        case ':': return T_FE_CHEMIN;
        case '=': return pont_tuile(x, y, T_FE_PONT, T_FE_PONT_V, T_FE_PONT_LH, T_FE_PONT_LV);
        case 'm': return T_FE_DALLE;
        case '+': return T_FE_ROSACE;
        case 'I': return T_FE_MAISON;
        case 'u': return T_FE_ETEINTE;
        case 'o': return T_FE_ALLUMEE;
#define DEUX(c, n) case c: return dalle ? T_FE_##n##_M : T_FE_##n
        DEUX('A', ARBRE); DEUX('a', BALLONS); DEUX('r', CADEAUX); DEUX('l', LAMPION); DEUX('n', ETAL); DEUX('G', FANION); DEUX('{', TORCHE);
        DEUX('}', TABLE); DEUX('W', BANC); DEUX('Z', PORTES); DEUX('v', BLANC); DEUX('<', PANNEAU); DEUX('*', MANEGE);
#undef DEUX
        case '#': {
            char b = case_de(x, y + 1);
            if (b == '#' || y + 1 >= carte.h) return T_FE_MUR_DESSUS;
            return x % 6 == 2 ? T_FE_MUR_2 : x % 6 == 5 ? T_FE_MUR_3 : T_FE_MUR_1;
        }
        }
    }
    if (carte.theme == THEME_PESEE) {         // v0.61 : les salles de pesée
        switch (c) {
        case '#': {
            char b = case_de(x, y + 1);
            if (b == '#' || y + 1 >= carte.h) return T_GP_MUR_DESSUS;
            return x % 6 == 2 ? T_GP_MUR_2 : x % 6 == 5 ? T_GP_MUR_3 : T_GP_MUR_1;
        }
        case ',': return T_GP_SOL_1;
        case ':': return T_GP_CHEMIN;
        case 'l': return T_GP_LAMPE_M;
        case '<': return T_GP_PANNEAU_M;
        case 'W': return T_GP_BANC_M;
        case 'A': return T_GP_COLONNE_M;
        case 'a': return T_GP_PLANTE_M;
        case '_': case '$':
            for (int k = 0; k < carte.nb_poids; k++) if (carte.poids[k].x == x && carte.poids[k].y == y)
                return (c == '_' ? carte.poids[k].scelle ? T_GP_POIDS_S1 : T_GP_POIDS_P1 : carte.poids[k].scelle ? T_GP_POIDS_T1 : T_GP_POIDS_C1) + carte.poids[k].n - 1;
        }
        return T_GP_DALLE;
    }
    if (carte.theme == THEME_TRIBUNAL) {      // v0.61 : le Grand Tribunal (chapitre 5, lieu final)
        bool dalle = sur_dalle(x, y);
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_GT_BORD;
            return !variante(x, y, 6) ? T_GT_VIDE_1 : T_GT_VIDE_2;
        }
        case ',': return variante(x, y, 5) ? T_GT_SOL_1 : T_GT_SOL_2;
        case '.': case 'f': return dalle ? T_GT_FLEURS_M : T_GT_FLEURS;
        case ':': return T_GT_CHEMIN;
        case '=': return pont_tuile(x, y, T_GT_PONT, T_GT_PONT_V, T_GT_PONT_LH, T_GT_PONT_LV);
        case 'm': return T_GT_DALLE;
        case '+': return T_GT_ROSACE;
        case '%': return T_GT_NOIR_1;
        case 'u': return T_GT_ETEINTE;
        case 'o': return T_GT_ALLUMEE;
        case 'I': return T_GT_MAISON;
#define DEUX(c, n) case c: return dalle ? T_GT_##n##_M : T_GT_##n
        DEUX('A', COLONNE); DEUX('a', PLANTE); DEUX('r', DOSSIERS); DEUX('l', LAMPE); DEUX('n', ETAGERE); DEUX('G', BANNIERE); DEUX('{', BRASERO);
        DEUX('}', TABLE); DEUX('W', BANC); DEUX('Z', BARRE); DEUX('v', VIOLET); DEUX('<', PANNEAU); DEUX('*', GRILLE);
#undef DEUX
        case '#': {
            char b = case_de(x, y + 1);
            if (b == '#' || y + 1 >= carte.h) return T_GT_MUR_DESSUS;
            return x % 6 == 2 ? T_GT_MUR_2 : x % 6 == 5 ? T_GT_MUR_3 : T_GT_MUR_1;
        }
        }
    }
    if (carte.theme == THEME_SANSLOI) {       // v0.60 : les Terres sans Loi (chapitre 5, monde 7)
        bool dalle = sur_dalle(x, y);
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_TS_BORD;
            return !variante(x, y, 5) ? T_TS_VIDE_1 : T_TS_VIDE_2;
        }
        case ',': return variante(x, y, 4) ? T_TS_SOL_1 : T_TS_SOL_2;
        case '.': case 'f': return dalle ? T_TS_FLEURS_M : T_TS_FLEURS;
        case ':': return T_TS_CHEMIN;
        case '=': return pont_tuile(x, y, T_TS_PONT, T_TS_PONT_V, T_TS_PONT_LH, T_TS_PONT_LV);
        case 'm': return T_TS_DALLE;
        case '+': return T_TS_ROSACE;
        case 'I': return T_TS_MAISON;
#define DEUX(c, n) case c: return dalle ? T_TS_##n##_M : T_TS_##n
        DEUX('A', ARBRE); DEUX('a', CHOUX); DEUX('r', CAISSE); DEUX('l', TORCHE); DEUX('n', BUTIN); DEUX('G', DRAPEAU); DEUX('{', COFFRE);
        DEUX('}', TABLE); DEUX('W', HAMAC); DEUX('Z', URNE); DEUX('v', VIOLET); DEUX('<', PANNEAU); DEUX('*', BARRICADE);
#undef DEUX
        case '#': {
            char b = case_de(x, y + 1);
            if (b == '#' || y + 1 >= carte.h) return T_TS_MUR_DESSUS;
            return x % 6 == 2 ? T_TS_MUR_2 : x % 6 == 5 ? T_TS_MUR_3 : T_TS_MUR_1;
        }
        }
    }
    if (carte.theme == THEME_LAMPES) {        // v0.59 : la Montagne des Lampes (chapitre 5, monde 6)
        bool dalle = sur_dalle(x, y);
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_MT_BORD;
            return !variante(x, y, 7) ? T_MT_VIDE_1 : T_MT_VIDE_2;
        }
        case ',': return variante(x, y, 3) ? T_MT_SOL_1 : T_MT_SOL_2;
        case '.': case 'f': return dalle ? T_MT_FLEURS_M : T_MT_FLEURS;
        case ':': return T_MT_CHEMIN;
        case '=': return pont_tuile(x, y, T_MT_PONT, T_MT_PONT_V, T_MT_PONT_LH, T_MT_PONT_LV);
        case 'm': return T_MT_DALLE;
        case 'I': return T_MT_MAISON;
#define DEUX(c, n) case c: return dalle ? T_MT_##n##_M : T_MT_##n
        DEUX('A', SAPIN); DEUX('a', CAIRN); DEUX('r', ROCHE); DEUX('l', LAMPE); DEUX('n', CROCHETS); DEUX('G', GLACE); DEUX('{', CAISSE);
        DEUX('}', TABLE); DEUX('W', LIT); DEUX('Z', STELE); DEUX('v', VIOLET); DEUX('<', PANNEAU); DEUX('u', ETEINTE); DEUX('o', ALLUMEE);
#undef DEUX
        case '#': {
            char b = case_de(x, y + 1);
            if (b == '#' || y + 1 >= carte.h) return T_MT_MUR_DESSUS;
            return x % 6 == 2 ? T_MT_MUR_2 : x % 6 == 5 ? T_MT_MUR_3 : T_MT_MUR_1;
        }
        }
    }
    if (carte.theme == THEME_JADIS) {         // v0.58 : l'École de Magie, autrefois (chapitre 5, monde 5)
        bool dalle = sur_dalle(x, y);
        if (!strcmp(carte.nom, "jad_toits")) {                 // des tuiles, et des pans d'ardoise
            if (strchr(",:.fm", c)) return T_JA_CHEMIN;
            if (strchr("AarnG{}", c)) return T_JA_MUR_DESSUS;
        }
        if (x >= 0 && y >= 0 && x < CARTE_MAX && y < CARTE_MAX && faisceau[y][x] && c == 'm') return T_JA_REGARD;
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_JA_BORD;
            return !variante(x, y, 13) && strcmp(carte.nom, "jad_toits") ? T_JA_VIDE_1 : T_JA_VIDE_2;
        }
        case ',': return (x / 2 + y / 2) % 2 ? T_JA_SOL_1 : T_JA_SOL_2;
        case '.': case 'f': return dalle ? T_JA_FLEURS_M : T_JA_FLEURS;
        case ':': return T_JA_CHEMIN;
        case '=': return pont_tuile(x, y, T_JA_PONT, T_JA_PONT_V, T_JA_PONT_LH, T_JA_PONT_LV);
        case 'm': return T_JA_DALLE;
        case 'I': return T_JA_MAISON;
        case '?': return T_JA_VEILLE;
        case 'v': return T_JA_VIOLET;
        case '1': return T_JA_PLAQUE_1; case '2': return T_JA_PLAQUE_2; case '3': return T_JA_PLAQUE_3;
        case '(': return T_JA_PORTE_1; case ')': return T_JA_PORTE_2; case ';': return T_JA_PORTE_3;
        case '+': return T_JA_OUVERT_1; case 'C': return T_JA_OUVERT_2; case 'P': return T_JA_OUVERT_3;
        case 'E': return T_JA_ZONE_1; case 'N': return T_JA_ZONE_2; case 'R': return T_JA_ZONE_3;
#define DEUX(c, n) case c: return dalle ? T_JA_##n##_M : T_JA_##n
        DEUX('A', ARBRE); DEUX('a', BUISSON); DEUX('r', MALLE); DEUX('l', LAMPE); DEUX('n', LIVRES); DEUX('G', ARMURE);
        DEUX('{', COFFRE); DEUX('}', TABLE); DEUX('W', LIT); DEUX('Z', TABLEAU); DEUX('*', RACINE); DEUX('<', PANNEAU);
#undef DEUX
        case '#': {
            char b = case_de(x, y + 1);
            if (b == '#' || y + 1 >= carte.h) return T_JA_MUR_DESSUS;
            return x % 6 == 2 ? T_JA_MUR_2 : x % 6 == 5 ? T_JA_MUR_3 : T_JA_MUR_1;
        }
        }
    }
    if (carte.theme == THEME_SONGE) {         // v0.57 : la Maison des Songes (chapitre 5, monde 4)
        bool dalle = sur_dalle(x, y);
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_SG_BORD;
            return variante(x, y, 4) ? T_SG_VIDE_1 : T_SG_VIDE_2;
        }
        case ',': return (x + y) % 2 ? T_SG_SOL_1 : T_SG_SOL_2;
        case '.': case 'f': return dalle ? T_SG_FLEURS_M : T_SG_FLEURS;
        case ':': return T_SG_CHEMIN;
        case '=': return pont_tuile(x, y, T_SG_PONT, T_SG_PONT_V, T_SG_PONT_LH, T_SG_PONT_LV);
        case 'm': return T_SG_DALLE;
        case 'I': return T_SG_MAISON;
        case '1': return T_SG_COUSSIN_1; case '2': return T_SG_COUSSIN_2; case '3': return T_SG_COUSSIN_3;
        case '(': return T_SG_RIDEAU_1; case ')': return T_SG_RIDEAU_2; case ';': return T_SG_RIDEAU_3;
        case '+': return T_SG_OUVERT_1; case 'C': return T_SG_OUVERT_2; case 'P': return T_SG_OUVERT_3;
#define DEUX(c, n) case c: return dalle ? T_SG_##n##_M : T_SG_##n
        DEUX('A', ARBRE); DEUX('a', OREILLERS); DEUX('r', LAINE); DEUX('l', VEILLEUSE); DEUX('n', CONTES); DEUX('G', PARAVENT);
        DEUX('{', JOUETS); DEUX('}', TABLE); DEUX('W', LIT); DEUX('Z', REVEIL); DEUX('v', VIOLET); DEUX('<', PANNEAU);
#undef DEUX
        case '#': {
            char b = case_de(x, y + 1);
            if (b == '#' || y + 1 >= carte.h) return T_SG_MUR_DESSUS;
            return x % 6 == 2 ? T_SG_MUR_2 : x % 6 == 5 ? T_SG_MUR_3 : T_SG_MUR_1;
        }
        }
    }
    if (carte.theme == THEME_MIDI) {          // v0.56 : le Quartier des Ombres volées (chapitre 5, monde 3)
        bool dalle = sur_dalle(x, y);
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_QO_BORD;
            return variante(x, y, 4) ? T_QO_VIDE_1 : T_QO_VIDE_2;
        }
        case ',': return variante(x, y, 5) ? T_QO_SOL_1 : T_QO_SOL_2;
        case '.': case 'f': return dalle ? T_QO_FLEURS_M : T_QO_FLEURS;
        case ':': return T_QO_CHEMIN;
        case '=': return pont_tuile(x, y, T_QO_PONT, T_QO_PONT_V, T_QO_PONT_LH, T_QO_PONT_LV);
        case 'm': return T_QO_DALLE;
        case 'I': return T_QO_MAISON;
        case 'P': return T_QO_SOLEIL; case 'C': return T_QO_LUNE;
#define DEUX(c, n) case c: return dalle ? T_QO_##n##_M : T_QO_##n
        DEUX('A', ARBRE); DEUX('a', BUISSON); DEUX('r', JARRE); DEUX('l', LAMPE); DEUX('n', LINGE); DEUX('G', PARASOL);
        DEUX('{', CAISSE); DEUX('}', TABLE); DEUX('W', BANC); DEUX('Z', CADRAN); DEUX('v', VIOLET); DEUX('<', PANNEAU);
#undef DEUX
        case '#': {
            char b = case_de(x, y + 1);
            if (b == '#' || y + 1 >= carte.h) return T_QO_MUR_DESSUS;
            return x % 5 == 2 ? T_QO_MUR_2 : x % 5 == 4 ? T_QO_MUR_3 : T_QO_MUR_1;
        }
        }
    }
    if (carte.theme == THEME_AMES) {          // v0.55 : la Prison des âmes (chapitre 5, monde 2)
        bool dalle = sur_dalle(x, y);
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_AM_BORD;
            return variante(x, y, 5) ? T_AM_VIDE_1 : T_AM_VIDE_2;
        }
        case ',': return variante(x, y, 5) ? T_AM_SOL_1 : T_AM_SOL_2;
        case '.': case 'f': return dalle ? T_AM_FLEURS_M : T_AM_FLEURS;
        case ':': return T_AM_CHEMIN;
        case '=': return pont_tuile(x, y, T_AM_PONT, T_AM_PONT_V, T_AM_PONT_LH, T_AM_PONT_LV);
        case 'm': return T_AM_DALLE;
        case 'I': return T_AM_MAISON;
        case '(': return T_AM_BARRIERE; case '+': return T_AM_BARRIERE_B; case ')': return T_AM_GRILLE; case 'C': return T_AM_GRILLE_B; case 'P': return T_AM_MUET;
#define DEUX(c, n) case c: return dalle ? T_AM_##n##_M : T_AM_##n
        DEUX('A', ARBRE); DEUX('a', BUISSON); DEUX('r', STATUE); DEUX('l', LAMPE); DEUX('n', REGISTRES); DEUX('G', COLONNE);
        DEUX('{', CAISSE); DEUX('}', TABLE); DEUX('W', LIT); DEUX('Z', LUTRIN); DEUX('v', VIOLET); DEUX('<', PANNEAU);
#undef DEUX
        case '#': {
            char b = case_de(x, y + 1);
            if (b == '#' || y + 1 >= carte.h) return T_AM_MUR_DESSUS;
            return x % 6 == 2 ? T_AM_MUR_2 : x % 6 == 5 ? T_AM_MUR_3 : T_AM_MUR_1;
        }
        }
    }
    if (carte.theme == THEME_BALANCE) {       // v0.54 : la Cité des Balances (chapitre 5, monde 1)
        bool dalle = sur_dalle(x, y);
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_BA_BORD;
            return variante(x, y, 3) ? T_BA_VIDE_1 : T_BA_VIDE_2;
        }
        case ',': return variante(x, y, 5) ? T_BA_SOL_1 : T_BA_SOL_2;
        case '.': case 'f': return dalle ? T_BA_FLEURS_M : T_BA_FLEURS;
        case ':': return T_BA_CHEMIN;
        case '=': return pont_tuile(x, y, T_BA_PONT, T_BA_PONT_V, T_BA_PONT_LH, T_BA_PONT_LV);
        case 'm': return T_BA_DALLE;
        case 'I': return T_BA_MAISON;
#define DEUX(c, n) case c: return dalle ? T_BA_##n##_M : T_BA_##n
        DEUX('A', ARBRE); DEUX('a', BUISSON); DEUX('r', BUSTE); DEUX('l', LAMPE); DEUX('n', DOSSIERS); DEUX('G', COLONNE);
        DEUX('{', CAISSE); DEUX('}', TABLE); DEUX('W', BANC); DEUX('Z', BARRE); DEUX('v', VIOLET); DEUX('<', PANNEAU);
#undef DEUX
        case '#': {
            char b = case_de(x, y + 1);
            if (b == '#' || y + 1 >= carte.h) return T_BA_MUR_DESSUS;
            return x % 6 == 2 ? T_BA_MUR_2 : x % 3 == 1 ? T_BA_MUR_3 : T_BA_MUR_1;
        }
        }
    }
    if (carte.theme == THEME_FORGE) {         // v0.53 : la Forge des Étoiles
        bool dalle = sur_dalle(x, y);
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_FG_BORD;
            return variante(x, y, 2) ? T_FG_VIDE_1 : T_FG_VIDE_2;
        }
        case ',': return variante(x, y, 5) ? T_FG_SOL_1 : T_FG_SOL_2;
        case '.': case 'f': return dalle ? T_FG_ETINCELLES_M : T_FG_ETINCELLES;
        case ':': return T_FG_CHEMIN;
        case '=': return pont_tuile(x, y, T_FG_PONT, T_FG_PONT_V, T_FG_PONT_LH, T_FG_PONT_LV);
        case 'm': return T_FG_DALLE;
        case '(': return T_FG_HAUT_1; case ')': return T_FG_HAUT_2; case ';': return T_FG_HAUT_3;
        case '+': return T_FG_BAS_1; case 'C': return T_FG_BAS_2; case 'P': return T_FG_BAS_3;
        case '_': return T_FG_VANNE_1; case '$': return T_FG_VANNE_2; case '*': return T_FG_VANNE_3;
#define DEUX(c, n) case c: return dalle ? T_FG_##n##_M : T_FG_##n
        DEUX('A', CREUSET); DEUX('a', BARRE); DEUX('r', ROCHE); DEUX('l', LAMPE); DEUX('n', ENCLUME); DEUX('G', RATELIER);
        DEUX('{', CAISSE); DEUX('}', TABLE); DEUX('W', LIT); DEUX('Z', FOYER); DEUX('v', VIOLET); DEUX('<', PANNEAU);
#undef DEUX
        case '#': {
            char b = case_de(x, y + 1);
            if (b == '#' || y + 1 >= carte.h) return T_FG_MUR_DESSUS;
            return x % 6 == 2 ? T_FG_MUR_2 : x % 6 == 5 ? T_FG_MUR_3 : T_FG_MUR_1;
        }
        }
    }
    if (carte.theme == THEME_CIEL) {          // v0.52 : la montée vers la Forge des Étoiles
        bool dalle = sur_dalle(x, y);
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_CI_BORD;
            return variante(x, y, 3) ? T_CI_VIDE_1 : T_CI_VIDE_2;
        }
        case ',': return variante(x, y, 2) ? T_CI_SOL_1 : T_CI_SOL_2;
        case '.': case 'f': return dalle ? T_CI_FLEURS_M : T_CI_FLEURS;
        case ':': return T_CI_CHEMIN;
        case '=': return pont_tuile(x, y, T_CI_PONT, T_CI_PONT_V, T_CI_PONT_LH, T_CI_PONT_LV);
        case 'm': return T_CI_DALLE;
        case 'I': return T_CI_MAISON;
#define DEUX(c, n) case c: return dalle ? T_CI_##n##_M : T_CI_##n
        DEUX('A', ARBRE); DEUX('a', POUSSE); DEUX('r', ROCHE); DEUX('l', LAMPE); DEUX('{', CAISSE); DEUX('}', TABLE); DEUX('n', LUNETTE);
        DEUX('G', SPHERE); DEUX('W', COUSSIN); DEUX('Z', PUPITRE); DEUX('v', VIOLET); DEUX('<', PANNEAU);
#undef DEUX
        case '#': {
            char b = case_de(x, y + 1);
            if (b == '#' || y + 1 >= carte.h) return T_CI_MUR_DESSUS;
            return x % 4 == 2 ? T_CI_MUR_2 : variante(x, y, 4) ? T_CI_MUR_1 : T_CI_MUR_3;
        }
        }
    }
    if (carte.theme == THEME_LAME) {          // v0.51 : le Champ des Lames (chapitre 4, monde 8)
        bool dalle = sur_dalle(x, y);
        if (carte.egare_id[0] && c == 'a') {   // la plaine sans fin ne se ressemble jamais tout à fait
            static const s16 V[5] = { T_LM_EPEE, T_LM_EPEES, T_LM_BOUCLIER, T_LM_ROCHE, T_LM_ETENDARD };
            return V[(x * 7 + y * 13 + egare * 3 + x * y) % 5];
        }
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_LM_BORD;
            return variante(x, y, 5) ? T_LM_VIDE_1 : T_LM_VIDE_2;
        }
        case ',': if (!strcmp(carte.nom, "lame_premiere_treve") && (x * 5 + y * 7 + x * y) % 8 < 5) return T_LM_COQUELICOT;   // la plaine en fleurs
            return variante(x, y, 4) ? T_LM_SOL_1 : T_LM_SOL_2;
        case '.': case 'f': return dalle ? T_LM_COQUELICOT_M : T_LM_COQUELICOT;
        case ':': return T_LM_CHEMIN;
        case '=': return pont_tuile(x, y, T_LM_PONT, T_LM_PONT_V, T_LM_PONT_LH, T_LM_PONT_LV);
        case 'm': return T_LM_DALLE;
        case 'I': return T_LM_TENTE;
        case '*': return T_LM_DALLE;           // l'épée à lire est posée dessus (sprite16_grand)
#define DEUX(c, n) case c: return dalle ? T_LM_##n##_M : T_LM_##n
        DEUX('A', EPEES); DEUX('a', EPEE); DEUX('r', ROCHE); DEUX('l', FEU); DEUX('{', CAISSE); DEUX('}', TABLE); DEUX('n', BOUCLIER);
        DEUX('G', ETENDARD); DEUX('z', CHOUX); DEUX('Z', STELE); DEUX('v', VIOLET); DEUX('<', PANNEAU);
#undef DEUX
        case '#': {
            char b = case_de(x, y + 1);
            if (b == '#' || y + 1 >= carte.h) return T_LM_MUR_DESSUS;
            return x % 5 == 2 ? T_LM_MUR_2 : variante(x, y, 6) ? T_LM_MUR_1 : T_LM_MUR_3;
        }
        }
    }
    if (carte.theme == THEME_RONCE) {         // v0.50 : le Royaume des Ronces (chapitre 4, monde 7)
        bool dalle = sur_dalle(x, y);
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_RO_BORD;
            return variante(x, y, 5) ? T_RO_VIDE_1 : T_RO_VIDE_2;
        }
        case ',': return variante(x, y, 4) ? T_RO_SOL_1 : T_RO_SOL_2;
        case '.': case 'f': return dalle ? T_RO_PETALES_M : T_RO_PETALES;
        case ':': return T_RO_CHEMIN;
        case '=': return pont_tuile(x, y, T_RO_PONT, T_RO_PONT_V, T_RO_PONT_LH, T_RO_PONT_LV);
        case 'm': return T_RO_DALLE;
        case 'I': return T_RO_MAISON;
        case '_': return T_RO_ROSE_12; case '$': return T_RO_ROSE_13; case '*': return T_RO_ROSE_21; case '&': return T_RO_ROSE_23; case '@': return T_RO_ROSE_31; case '^': return T_RO_ROSE_32;
        case '(': return T_RO_HAUT_1; case ')': return T_RO_HAUT_2; case ';': return T_RO_HAUT_3;
        case '+': return T_RO_BAS_1; case 'C': return T_RO_BAS_2; case 'P': return T_RO_BAS_3;
#define DEUX(c, n) case c: return dalle ? T_RO_##n##_M : T_RO_##n
        DEUX('A', ROSIER); DEUX('a', BUIS); DEUX('r', STATUE); DEUX('l', LAMPE); DEUX('{', LIT); DEUX('}', TABLE); DEUX('n', MANNEQUIN);
        DEUX('G', ARMURE); DEUX('W', TAPISSERIE); DEUX('Z', GRAND_ROSIER); DEUX('v', VIOLET); DEUX('<', PANNEAU);
#undef DEUX
        case '#': {
            char b = case_de(x, y + 1);
            if (b == '#' || y + 1 >= carte.h) return T_RO_MUR_DESSUS;
            return x % 5 == 2 ? T_RO_MUR_2 : variante(x, y, 6) ? T_RO_MUR_1 : T_RO_MUR_3;
        }
        }
    }
    if (carte.theme == THEME_ECHO) {          // v0.49 : le Vallon des Échos (chapitre 4, monde 6)
        bool dalle = sur_dalle(x, y);
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_EC_BORD;
            return variante(x, y, 5) ? T_EC_VIDE_1 : T_EC_VIDE_2;
        }
        case ',': return variante(x, y, 4) ? T_EC_SOL_1 : T_EC_SOL_2;
        case '.': case 'f': return dalle ? T_EC_FLEURS_M : T_EC_FLEURS;
        case ':': return T_EC_CHEMIN;
        case '=': return pont_tuile(x, y, T_EC_PONT, T_EC_PONT_V, T_EC_PONT_LH, T_EC_PONT_LV);
        case 'm': return T_EC_DALLE;
        case 'T': return T_EC_EAU;
        case 'I': return T_EC_MAISON;
        case '_': return T_EC_PIERRE_1; case '$': return T_EC_PIERRE_2; case '*': return T_EC_PIERRE_3;
        case '(': return T_EC_HAUT_1; case ')': return T_EC_HAUT_2; case ';': return T_EC_HAUT_3;
        case '+': return T_EC_BAS_1; case 'C': return T_EC_BAS_2; case 'P': return T_EC_BAS_3;
#define DEUX(c, n) case c: return dalle ? T_EC_##n##_M : T_EC_##n
        DEUX('A', ORGUE); DEUX('a', BUISSON); DEUX('r', ROCHE); DEUX('l', LAMPE); DEUX('{', GONG); DEUX('}', PUPITRE); DEUX('n', DIAPASON);
        DEUX('G', COLONNE); DEUX('W', TAMBOUR); DEUX('z', CLOCHETTES); DEUX('Z', CORNE); DEUX('v', VIOLET); DEUX('<', PANNEAU);
#undef DEUX
        case '#': {
            char b = case_de(x, y + 1);
            if (b == '#' || y + 1 >= carte.h) return T_EC_MUR_DESSUS;
            return x % 5 == 2 ? T_EC_MUR_2 : variante(x, y, 6) ? T_EC_MUR_1 : T_EC_MUR_3;
        }
        }
    }
    if (carte.theme == THEME_BAMBOU) {        // v0.48 : les Monts des Bambous (chapitre 4, monde 5)
        bool dalle = sur_dalle(x, y);
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_BB_BORD;
            return variante(x, y, 5) ? T_BB_VIDE_1 : T_BB_VIDE_2;
        }
        case ',': return variante(x, y, 4) ? T_BB_SOL_1 : T_BB_SOL_2;
        case '.': case 'f': return dalle ? T_BB_FOUGERE_M : T_BB_FOUGERE;
        case ':': return T_BB_CHEMIN;
        case '=': return pont_tuile(x, y, T_BB_PONT, T_BB_PONT_V, T_BB_PONT_LH, T_BB_PONT_LV);
        case 'm': return T_BB_PLANCHER;
        case 'T': return case_de(x, y - 1) != 'T' ? T_BB_EAU_H : T_BB_EAU;
        case '%': return variante(x, y, 3) ? T_BB_BRUME_1 : T_BB_BRUME_2;
        case 'Z': return case_de(x - 1, y) == '=' ? T_BB_PANDA_G : T_BB_PANDA_GH;
        case 'V': return case_de(x + 1, y) == '=' ? T_BB_PANDA_D : T_BB_PANDA_DH;
        case 'I': return T_BB_MAISON;
#define DEUX(c, n) case c: return dalle ? T_BB_##n##_M : T_BB_##n
        DEUX('A', BAMBOU); DEUX('a', POUSSE); DEUX('r', ROCHE); DEUX('l', LAMPION); DEUX('{', FOYER); DEUX('}', TABLE); DEUX('n', STELE);
        DEUX('G', POTEAU); DEUX('W', JARRE); DEUX('z', CARILLON); DEUX('v', VIOLET); DEUX('<', PANNEAU); DEUX('u', LANTERNE); DEUX('o', LANTERNE_ON); DEUX('p', PARAVENT);
#undef DEUX
        case '#': {
            char b = case_de(x, y + 1);
            if (b == '#' || y + 1 >= carte.h) return T_BB_MUR_DESSUS;
            return x % 5 == 2 ? T_BB_MUR_2 : variante(x, y, 6) ? T_BB_MUR_1 : T_BB_MUR_3;
        }
        }
    }
    if (carte.theme == THEME_MINE) {          // v0.47 : Profonde-Veine (chapitre 4, monde 4)
        bool dalle = sur_dalle(x, y);
        switch (c) {
        case 'T': return rail_tuile(x, y);
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=' && h != 'T') return T_MI_BORD;
            return variante(x, y, 7) ? T_MI_VIDE_1 : T_MI_VIDE_2;
        }
        case ',': return variante(x, y, 4) ? T_MI_SOL_1 : T_MI_SOL_2;
        case '.': case 'f': return dalle ? T_MI_GRAVIER_M : T_MI_GRAVIER;
        case ':': return T_MI_PLANCHES;
        case '=': return pont_tuile(x, y, T_MI_PONT, T_MI_PONT_V, T_MI_PONT_LH, T_MI_PONT_LV);
        case 'm': return T_MI_TERRE;
        case 'A': return dalle ? T_MI_CRISTAL_M : T_MI_CRISTAL;
        case 'a': return dalle ? T_MI_ROCHE_M : T_MI_ROCHE;
        case 'r': return dalle ? T_MI_TONNEAU_M : T_MI_TONNEAU;
        case 'l': return dalle ? T_MI_LAMPE_M : T_MI_LAMPE;
        case '{': return dalle ? T_MI_GRANDE_LAMPE_M : T_MI_GRANDE_LAMPE;
        case '}': return dalle ? T_MI_ETABLI_M : T_MI_ETABLI;
        case '^': return dalle ? T_MI_GRANDE_LAMPE_ON_M : T_MI_GRANDE_LAMPE_ON;
        case 'n': return dalle ? T_MI_CANARI_M : T_MI_CANARI;
        case 'G': case 'p': return dalle ? T_MI_ETAI_M : T_MI_ETAI;
        case 'W': return dalle ? T_MI_MINERAI_M : T_MI_MINERAI;
        case 'Z': return dalle ? T_MI_WAGONNET_M : T_MI_WAGONNET;
        case 'z': return dalle ? T_MI_CHAMPI_M : T_MI_CHAMPI;
        case 'v': return dalle ? T_MI_VIOLET_M : T_MI_VIOLET;
        case '<': return dalle ? T_MI_PANNEAU_M : T_MI_PANNEAU;
        case 'u': return T_MI_LEVIER_1_M;
        case 'o': return T_MI_LEVIER_2_M;
        case '#': {
            char b = case_de(x, y + 1);
            if (b == '#' || y + 1 >= carte.h) return T_MI_MUR_DESSUS;
            return x % 5 == 2 ? T_MI_MUR_2 : variante(x, y, 6) ? T_MI_MUR_1 : T_MI_MUR_3;
        }
        }
    }
    if (carte.theme == THEME_LIVRES) {        // v0.46 : la Grande Bibliothèque (chapitre 4, monde 3)
        if (x >= 0 && y >= 0 && x < CARTE_MAX && y < CARTE_MAX && faisceau[y][x] && strchr(",.f:m", c)) return T_BI_REGARD;
        bool dalle = sur_dalle(x, y);
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_BI_BORD;
            return variante(x, y, 5) ? T_BI_VIDE_1 : T_BI_VIDE_2;
        }
        case ',': return variante(x, y, 4) ? T_BI_SOL_1 : T_BI_SOL_2;
        case '.': case 'f': return dalle ? T_BI_PAGES_M : T_BI_PAGES;
        case ':': return T_BI_TAPIS;
        case '=': return pont_tuile(x, y, T_BI_PONT, T_BI_PONT_V, T_BI_PONT_LH, T_BI_PONT_LV);
        case 'm': return T_BI_PARQUET;
        case 'A': return dalle ? T_BI_PILE_M : T_BI_PILE;
        case 'a': return dalle ? T_BI_PETITE_PILE_M : T_BI_PETITE_PILE;
        case 'r': return dalle ? T_BI_GLOBE_M : T_BI_GLOBE;
        case 'l': return dalle ? T_BI_LAMPE_M : T_BI_LAMPE;
        case 'p': return dalle ? T_BI_ECHELLE_M : T_BI_ECHELLE;
        case '{': return dalle ? T_BI_PUPITRE_M : T_BI_PUPITRE;
        case '}': return dalle ? T_BI_BUREAU_M : T_BI_BUREAU;
        case 'n': return dalle ? T_BI_BUSTE_M : T_BI_BUSTE;
        case 'G': return dalle ? T_BI_COLONNE_M : T_BI_COLONNE;
        case 'W': return dalle ? T_BI_VITRINE_M : T_BI_VITRINE;
        case 'Z': return dalle ? T_BI_FAUTEUIL_M : T_BI_FAUTEUIL;
        case 'v': return dalle ? T_BI_VIOLET_M : T_BI_VIOLET;
        case '<': return dalle ? T_BI_PANNEAU_M : T_BI_PANNEAU;
        case 'u': return dalle ? T_BI_LIVRE_M : T_BI_LIVRE;
        case '?': return T_BI_CHOUETTE;
        case '#': {
            char b = case_de(x, y + 1);
            if (b == '#' || y + 1 >= carte.h) return T_BI_MUR_DESSUS;
            return variante(x, y, 3) ? (variante(x, y, 2) ? T_BI_MUR_1 : T_BI_MUR_2) : T_BI_MUR_3;
        }
        }
    }
    if (carte.theme == THEME_MASQUES) {       // v0.45 : la Cité des Masques (chapitre 4, monde 2)
        bool dalle = sur_dalle(x, y);
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_MQ_BORD;
            return variante(x, y, 3) ? T_MQ_CANAL_1 : T_MQ_CANAL_2;
        }
        case ',': return variante(x, y, 4) ? T_MQ_PAVE_1 : T_MQ_PAVE_2;
        case '.': case 'f': return T_MQ_CONFETTIS;
        case ':': return T_MQ_TAPIS;
        case '=': return pont_tuile(x, y, T_MQ_PONT, T_MQ_PONT_V, T_MQ_PONT_LH, T_MQ_PONT_LV);
        case 'm': return T_MQ_PARQUET;
        case 'A': return T_MQ_ARBRE;
        case 'a': return T_MQ_BAC;
        case 'r': return dalle ? T_MQ_MALLE_M : T_MQ_MALLE;
        case 'l': return dalle ? T_MQ_LAMPION_M : T_MQ_LAMPION;
        case 'h': return T_MQ_MAISON;
        case '{': return dalle ? T_MQ_SOCLE_M : T_MQ_SOCLE;
        case '}': return dalle ? T_MQ_ETAL_M : T_MQ_ETAL;
        case 'p': return T_MQ_GONDOLE;
        case 'n': return dalle ? T_MQ_STATUE_M : T_MQ_STATUE;
        case 'G': return dalle ? T_MQ_COLONNE_M : T_MQ_COLONNE;
        case 'W': return dalle ? T_MQ_MIROIR_M : T_MQ_MIROIR;
        case 'Z': return dalle ? T_MQ_MANNEQUIN_M : T_MQ_MANNEQUIN;
        case 'v': return T_MQ_VIOLET;
        case '<': return dalle ? T_MQ_AFFICHE_M : T_MQ_AFFICHE;
        case '1': if (carte.enigme_ordre[0]) break; return T_MQ_PORTANT_1;       // les masques à prendre
        case '2': if (carte.enigme_ordre[0]) break; return T_MQ_PORTANT_2;
        case '3': if (carte.enigme_ordre[0]) break; return T_MQ_PORTANT_3;
        case 'u': return masque_porte == 1 ? T_MQ_TENTURE_1_O : T_MQ_TENTURE_1;
        case 'o': return masque_porte == 2 ? T_MQ_TENTURE_2_O : T_MQ_TENTURE_2;
        case 'T': return masque_porte == 3 ? T_MQ_TENTURE_3_O : T_MQ_TENTURE_3;
        case '#': {
            char b = case_de(x, y + 1);
            return (b == '#' || y + 1 >= carte.h) ? T_MQ_MUR_DESSUS : variante(x, y, 3) ? T_MQ_MUR_FACE : T_MQ_MUR_FENETRE;
        }
        }
    }
    if (carte.theme == THEME_MOISSON) {       // v0.44 : les Moissons d'Or (chapitre 4, monde 1)
        bool dalle = sur_dalle(x, y);
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_Z_BORD;
            return variante(x, y, 3) ? T_Z_MER_1 : T_Z_MER_2;
        }
        case ',': return variante(x, y, 4) ? T_Z_PRE_1 : T_Z_PRE_2;
        case '.': case 'f': return T_Z_FEUILLES;
        case ':': return T_Z_CHEMIN;
        case '=': return pont_tuile(x, y, T_Z_PONT, T_Z_PONT_V, T_Z_PONT_LH, T_Z_PONT_LV);
        case 'm': return T_Z_PLANCHER;
        case 'B': case 'x': return variante(x, y, 5) ? T_Z_BLE_1 : T_Z_BLE_2;
        case 'k': return T_Z_CHAUME;
        case 'A': return T_Z_POMMIER;
        case 'a': return T_Z_HERBES;
        case 'r': return dalle ? T_Z_MEULE_M : T_Z_MEULE;
        case 'l': return dalle ? T_Z_LANTERNE_M : T_Z_LANTERNE;
        case 'h': return T_Z_MAISON;
        case '{': return dalle ? T_Z_SOCLE_M : T_Z_SOCLE;
        case '}': return dalle ? T_Z_ETAL_M : T_Z_ETAL;
        case 'p': return dalle ? T_Z_CHARRETTE_M : T_Z_CHARRETTE;
        case 'n': return dalle ? T_Z_COURGE_M : T_Z_COURGE;
        case 'G': return T_Z_MOULIN;
        case 'W': return T_Z_RUCHE;
        case 'Z': return dalle ? T_Z_EPOUVANTAIL_M : T_Z_EPOUVANTAIL;
        case 'v': return T_Z_VIOLET;
        case '<': return dalle ? T_Z_STELE_M : T_Z_STELE;
        case '0': return T_Z_PANTIN;
        case '9': return T_Z_MARQUE;
        case '!': return T_Z_MARQUE_PLEINE;
        case '#': {
            char b = case_de(x, y + 1);
            return (b == '#' || y + 1 >= carte.h) ? T_Z_MUR_DESSUS : T_Z_MUR_FACE;
        }
        }
    }
    if (carte.theme == THEME_GEOLE) {         // v0.43 : la Geôle d'Obsidienne (chapitre 3)
        if (x >= 0 && y >= 0 && x < CARTE_MAX && y < CARTE_MAX && faisceau[y][x]
            && (c == ',' || c == '.' || c == 'f' || c == ':' || c == 'm'))
            return T_P_REGARD;
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=' && !strchr("NRCP", h)) return T_P_BORD;
            return variante(x, y, 3) ? T_P_VIDE_1 : T_P_VIDE_2;
        }
        case ',': return variante(x, y, 5) ? T_P_SOL_1 : T_P_SOL_2;
        case '.': case 'f': return T_P_FISSURE;
        case ':': return T_P_ALLEE;
        case '=': return pont_tuile(x, y, T_P_PONT, T_P_PONT_V, T_P_PONT_LH, T_P_PONT_LV);
        case 'm': return T_P_DAMIER;
        case 'N': return T_P_VENT_N;
        case 'R': return T_P_VENT_S;
        case 'C': return T_P_VENT_E;
        case 'P': return T_P_VENT_O;
        case 'A': return T_P_COLONNE;
        case 'a': return T_P_ECLATS;
        case 'r': return T_P_BLOC_BRISE;
        case 'l': return T_P_LANTERNE;
        case '{': return T_P_SOCLE;
        case '}': return T_P_SERRURE;
        case 'n': return T_P_CHAINES;
        case 'G': return T_P_CAGE;
        case 'W': return T_P_FERS;
        case 'Z': return T_P_STATUE;
        case 'v': return T_P_VIOLET;
        case '<': return T_P_STELE;
        case 'h': return T_P_CELLULE;
        case '?': return T_P_OEIL;
        case '0': return T_P_BLOC;
        case '9': return T_P_MARQUE;
        case '!': return T_P_MARQUE_PLEINE;
        case '#': {
            char b = case_de(x, y + 1);
            return (b == '#' || y + 1 >= carte.h) ? T_P_MUR_DESSUS : T_P_MUR_FACE;
        }
        }
    }
    if (carte.theme == THEME_CANYON) {        // v0.41 : les Canyons Rouges (chapitre 3, monde 6)
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=' && !strchr("NRCP", h)) return T_D_BORD;
            return variante(x, y, 3) ? T_D_RAVIN_1 : T_D_RAVIN_2;
        }
        case ',': return variante(x, y, 4) ? T_D_SOL_1 : T_D_SOL_2;
        case '.': case 'f': return T_D_CAILLOUX;
        case ':': return T_D_PISTE;
        case '=': return pont_tuile(x, y, T_D_PONT, T_D_PONT_V, T_D_PONT_LH, T_D_PONT_LV);
        case 'm': return T_D_DALLE;
        case 'N': return T_D_VENT_N;      // couloirs de vent (voir vent_en)
        case 'R': return T_D_VENT_S;
        case 'C': return T_D_VENT_E;
        case 'P': return T_D_VENT_O;
        case 'A': return T_D_CACTUS;
        case 'a': return T_D_HERBES;
        case 'r': return sur_dalle(x, y) ? T_D_ROCHER_M : T_D_ROCHER;
        case 'h': return T_D_TENTE;
        case 'l': return sur_dalle(x, y) ? T_D_FANION_M : T_D_FANION;
        case '{': return sur_dalle(x, y) ? T_D_SOCLE_M : T_D_SOCLE;
        case '}': return sur_dalle(x, y) ? T_D_ETAL_M : T_D_ETAL;
        case 'p': return sur_dalle(x, y) ? T_D_CHARIOT_M : T_D_CHARIOT;
        case 'n': return sur_dalle(x, y) ? T_D_CERF_VOLANT_M : T_D_CERF_VOLANT;
        case 'G': return sur_dalle(x, y) ? T_D_GIROUETTE_M : T_D_GIROUETTE;
        case 'W': return sur_dalle(x, y) ? T_D_OS_M : T_D_OS;
        case 'Z': return sur_dalle(x, y) ? T_D_TOTEM_M : T_D_TOTEM;
        case 'v': return T_D_VIOLET;
        case '<': return T_D_CLOCHE;
        case '#': {
            char b = case_de(x, y + 1);
            return (b == '#' || y + 1 >= carte.h) ? T_D_MUR_DESSUS : T_D_MUR_FACE;
        }
        }
    }
    if (carte.theme == THEME_JUNGLE) {        // v0.40 : la Jungle des Titans (chapitre 3, monde 5)
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_I_BORD;
            return variante(x, y, 3) ? T_I_EAU_1 : T_I_EAU_2;
        }
        case ',': return variante(x, y, 4) ? T_I_HERBE_1 : T_I_HERBE_2;
        case '.': case 'f': return T_I_FEUILLES;
        case ':': return T_I_DALLES;
        case '=': return pont_tuile(x, y, T_I_PONT, T_I_PONT_V, T_I_PONT_LH, T_I_PONT_LV);
        case 'm': return T_I_TEMPLE;
        case 'A': return T_I_ARBRE;
        case 'a': return T_I_FOUGERE;
        case 'r': return T_I_ROCHER;
        case 'h': return T_I_HUTTE;
        case 'l': return sur_dalle(x, y) ? T_I_TORCHE_M : T_I_TORCHE;
        case '{': return T_I_SOCLE;
        case '}': return T_I_ETAL;
        case 'p': return T_I_TETE;
        case 'n': return T_I_FLEUR;
        case 'G': return sur_dalle(x, y) ? T_I_COLONNE_M : T_I_COLONNE;
        case 'W': return T_I_BUISSON;
        case 'Z': return sur_dalle(x, y) ? T_I_STATUE_M : T_I_STATUE;
        case 'v': return T_I_VIOLET;
        case '<': return T_I_FRESQUE;
        case '0': return T_I_BLOC;
        case '9': return T_I_MARQUE;
        case '!': return T_I_MARQUE_PLEINE;
        case '#': {
            char b = case_de(x, y + 1);
            return (b == '#' || y + 1 >= carte.h) ? T_I_MUR_DESSUS : T_I_MUR_FACE;
        }
        }
    }
    if (carte.theme == THEME_LUCIOLES) {      // v0.39 : le Marais des Lucioles (chapitre 3, monde 4)
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_L_BORD;
            return variante(x, y, 3) ? T_L_EAU_1 : T_L_EAU_2;
        }
        case ',': return variante(x, y, 4) ? T_L_MOUSSE_1 : T_L_MOUSSE_2;
        case '.': case 'f': return T_L_VASE;
        case ':': return T_L_PLANCHES;
        case '=': return pont_tuile(x, y, T_L_PONT, T_L_PONT_V, T_L_PONT_LH, T_L_PONT_LV);
        case 'm': return T_L_PLANCHER;
        case 'A': return T_L_SAULE;
        case 'a': return T_L_ROSEAUX;
        case 'r': return T_L_SOUCHE;
        case 'h': return T_L_CABANE;
        case 'l': return sur_dalle(x, y) ? T_L_LANTERNE_M : T_L_LANTERNE;
        case '{': return T_L_SOCLE;
        case '}': return T_L_ETAL;
        case 'p': return T_L_BARQUE;
        case 'n': return T_L_NENUPHAR;
        case 'G': return sur_dalle(x, y) ? T_L_CHAMPI_M : T_L_CHAMPI;
        case 'W': return T_L_LUCIOLES;
        case 'Z': return sur_dalle(x, y) ? T_L_TOTEM_M : T_L_TOTEM;
        case 'v': return T_L_VIOLET;
        case '<': return T_L_LANTERNE_PIERRE;
        case '0': return T_L_TRONC;
        case '9': return T_L_MARQUE;
        case '!': return T_L_MARQUE_PLEINE;
        case '#': {
            char b = case_de(x, y + 1);
            return (b == '#' || y + 1 >= carte.h) ? T_L_MUR_DESSUS : T_L_MUR_FACE;
        }
        }
    }
    if (carte.theme == THEME_ROUAGES) {       // v0.38 : Rouages (chapitre 3, monde 3)
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_H_BORD;
            return variante(x, y, 3) ? T_H_FOSSE_1 : T_H_FOSSE_2;
        }
        case ',': return variante(x, y, 4) ? T_H_TOLE_1 : T_H_TOLE_2;
        case '.': case 'f': return T_H_GRILLE;
        case ':': return T_H_RAIL;
        case '=': return pont_tuile(x, y, T_H_PASSERELLE, T_H_PASSERELLE_V, T_H_PASSERELLE_LH, T_H_PASSERELLE_LV);
        case 'm': return T_H_PARQUET;
        case 'A': return sur_dalle(x, y) ? T_H_ENGRENAGE_M : T_H_ENGRENAGE;
        case 'a': return T_H_TUYAUX;
        case 'r': return T_H_CAISSE_DECOR;
        case 'h': return T_H_ATELIER;
        case 'l': return sur_dalle(x, y) ? T_H_LAMPADAIRE_M : T_H_LAMPADAIRE;
        case '{': return T_H_CHAUDIERE;
        case '}': return T_H_ETABLI;
        case 'p': return T_H_AUTOMATE;
        case 'n': return T_H_EVENT;
        case 'G': return sur_dalle(x, y) ? T_H_PENDULE_M : T_H_PENDULE;
        case 'W': return T_H_RESSORT;
        case 'Z': return sur_dalle(x, y) ? T_H_STATUE_M : T_H_STATUE;
        case 'v': return T_H_VIOLET;
        case '<': return T_H_CADRAN;
        case '0': return T_H_CAISSE;
        case '9': return T_H_MARQUE;
        case '!': return T_H_MARQUE_PLEINE;
        case '#': {
            char b = case_de(x, y + 1);
            return (b == '#' || y + 1 >= carte.h) ? T_H_MUR_DESSUS : T_H_MUR_FACE;
        }
        }
    }
    if (carte.theme == THEME_GLACE) {         // v0.37 : Glacebrume (chapitre 3, monde 2)
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_W_BORD;
            return variante(x, y, 3) ? T_W_EAU_1 : T_W_EAU_2;
        }
        case ',': return variante(x, y, 4) ? T_W_NEIGE_1 : T_W_NEIGE_2;
        case '.': case 'f': return T_W_NEIGE_TRACES;
        case ':': return T_W_CHEMIN;
        case '=': return pont_tuile(x, y, T_W_PONT, T_W_PONT_V, T_W_PONT_LH, T_W_PONT_LV);
        case 'm': return T_W_GLACE;
        case 'A': return T_W_SAPIN;
        case 'a': return T_W_SAPIN_PETIT;
        case 'r': return T_W_ROCHER;
        case 'h': return T_W_CHALET;
        case 'l': return sur_dalle(x, y) ? T_W_LANTERNE_M : T_W_LANTERNE;
        case '{': return T_W_SOCLE;
        case '}': return T_W_ETAL;
        case 'p': return T_W_TRAINEAU;
        case 'n': return T_W_CAIRN;
        case 'G': return sur_dalle(x, y) ? T_W_GLACON_M : T_W_GLACON;
        case 'W': return T_W_BUISSON;
        case 'Z': return sur_dalle(x, y) ? T_W_STATUE_M : T_W_STATUE;
        case 'v': return T_W_VIOLET;
        case '<': return T_W_TOTEM;
        case '0': return T_W_BLOC;
        case '9': return T_W_MARQUE;
        case '!': return T_W_MARQUE_PLEINE;
        case '#': {
            char b = case_de(x, y + 1);
            return (b == '#' || y + 1 >= carte.h) ? T_W_MUR_DESSUS : T_W_MUR_FACE;
        }
        }
    }
    if (carte.theme == THEME_ABYSSES) {       // v0.36 : les Abysses de Corail (chapitre 3, monde 1)
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_Q_BORD;
            return variante(x, y, 3) ? T_Q_EAU_1 : T_Q_EAU_2;
        }
        case ',': return variante(x, y, 4) ? T_Q_SABLE_1 : T_Q_SABLE_2;
        case '.': case 'f': return T_Q_SABLE_COQUILLES;
        case ':': return T_Q_CHEMIN;
        case '=': return pont_tuile(x, y, T_Q_PONT, T_Q_PONT_V, T_Q_PONT_LH, T_Q_PONT_LV);
        case 'm': return T_Q_DALLE;
        case 'A': return sur_dalle(x, y) ? T_Q_CORAIL_M : T_Q_CORAIL;
        case 'a': return T_Q_ALGUE;
        case 'r': return T_Q_ROCHER;
        case 'h': return T_Q_MAISON;
        case 'l': return sur_dalle(x, y) ? T_Q_MEDUSE_M : T_Q_MEDUSE;
        case '{': return T_Q_SOCLE;
        case '}': return T_Q_ETAL;
        case 'p': return T_Q_EPAVE;
        case 'n': return T_Q_BULLES;
        case 'G': return T_Q_ANCRE;
        case 'W': return T_Q_OURSIN;
        case 'Z': return sur_dalle(x, y) ? T_Q_STATUE_M : T_Q_STATUE;
        case 'v': return T_Q_VIOLET;
        case '<': return T_Q_CONQUE;
        case '0': return T_Q_PERLE;
        case '9': return T_Q_MARQUE;
        case '!': return T_Q_MARQUE_PLEINE;
        case '#': {
            char b = case_de(x, y + 1);
            return (b == '#' || y + 1 >= carte.h) ? T_Q_MUR_DESSUS : T_Q_MUR_FACE;
        }
        }
    }
    if (carte.theme == THEME_SEUIL) {         // v0.35 : le Seuil Blanc (dimension 5)
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_U_BORD;
            return variante(x, y, 3) ? T_U_VIDE_1 : T_U_VIDE_2;
        }
        case ',': return variante(x, y, 4) ? T_U_SOL_1 : T_U_SOL_2;
        case '.': case 'f': return T_U_SOL_FISSURE;
        case ':': return T_U_CHEMIN;
        case '=': return pont_tuile(x, y, T_U_PONT, T_U_PONT_V, T_U_PONT_LH, T_U_PONT_LV);
        case 'm': return T_U_DALLE;
        case 'A': return T_U_COLONNE;
        case 'a': return T_U_FRAGMENT;
        case 'r': return T_U_ROCHER;
        case 'p': return T_U_STELE;
        case 'l': return T_U_LAMPE;
        case '{': return T_U_SOCLE;
        case 'n': return T_U_MIROIR;
        case 'h': return T_U_ARBRE;
        case 'Z': return T_U_PORTE;
        case 'v': return T_U_VIOLET;
        case '0': return T_U_POUSSE;
        case '9': return T_U_MARQUE;
        case '!': return T_U_MARQUE_PLEINE;
        case '#': {
            char b = case_de(x, y + 1);
            return (b == '#' || y + 1 >= carte.h) ? T_U_MUR_DESSUS : T_U_MUR_FACE;
        }
        }
    }
    if (carte.theme == THEME_GEANT) {         // v0.34 : le Pays Géant (dimension 4)
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_G_BORD;
            return variante(x, y, 3) ? T_G_VIDE_1 : T_G_VIDE_2;
        }
        case ',': return variante(x, y, 4) ? T_G_BOIS_1 : T_G_BOIS_2;
        case '.': case 'f': return T_G_TISSU;
        case 'm': return T_G_CARRELAGE;
        case ':': return T_G_CHEMIN;
        case '=': return pont_tuile(x, y, T_G_PONT, T_G_PONT_V, T_G_PONT_LH, T_G_PONT_LV);
        case 'A': return T_G_BOBINE;
        case 'a': return T_G_DE_COUDRE;
        case 'r': return T_G_BOUTON;
        case 'h': return T_G_MAISON;
        case 'l': return T_G_BOUGIE;
        case '{': return T_G_SOCLE;
        case '}': return T_G_ETAL;
        case 'p': return T_G_CRAYON;
        case 'n': return T_G_TASSE;
        case 'G': return T_G_DE_JEU;
        case 'v': return T_G_LIVRES;
        case 'Z': return T_G_MONTRE;
        case 'W': return T_G_EPINGLE;
        case '0': return T_G_SUCRE;
        case '9': return T_G_MARQUE;
        case '!': return T_G_MARQUE_PLEINE;
        case '#': {
            char b = case_de(x, y + 1);
            return (b == '#' || y + 1 >= carte.h) ? T_G_MUR_DESSUS : T_G_MUR_FACE;
        }
        }
    }
    if (carte.theme == THEME_ETOILES) {       // v0.33 : le Désert des Étoiles (dimension 3)
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '=') return T_X_BORD;
            return variante(x, y, 3) ? T_X_ABIME_1 : T_X_ABIME_2;
        }
        case ',': return variante(x, y, 4) ? T_X_SABLE_1 : T_X_SABLE_2;
        case '.': case 'f': return T_X_SABLE_ETOILES;
        case ':': return T_X_CHEMIN;
        case '=': return pont_tuile(x, y, T_X_PASSAGE, T_X_PASSAGE_V, T_X_PASSAGE_LH, T_X_PASSAGE_LV);
        case 'A': return T_X_CACTUS;
        case 'a': return T_X_DUNE;
        case 'r': return T_X_ROCHER;
        case 'h': return T_X_TENTE;
        case 'l': return T_X_LANTERNE;
        case '{': return T_X_SOCLE;
        case '}': return T_X_ETAL;
        case 'p': return T_X_OBELISQUE;
        case 'n': return T_X_ASTROLABE;
        case 'G': return T_X_TELESCOPE;
        case 'm': return T_X_DALLE;
        case 'v': return T_X_ETOILE;
        case 'Z': return T_X_CARTE_CIEL;
        case '0': return T_X_ETOILE_TOMBEE;
        case '9': return T_X_SOCLE_VIDE;
        case '!': return T_X_SOCLE_ALLUME;
        case '#': {
            char b = case_de(x, y + 1);
            return (b == '#' || y + 1 >= carte.h) ? T_X_MUR_DESSUS : T_X_MUR_FACE;
        }
        }
    }
    if (carte.theme == THEME_VERRE) {         // v0.32 : la Forêt de Verre (dimension 2)
        if (x >= 0 && y >= 0 && x < CARTE_MAX && y < CARTE_MAX && faisceau[y][x])
            return faisceau[y][x] == 2 ? T_J_RAYON_V : T_J_RAYON_H;
        switch (c) {
        case '~': return variante(x, y, 3) ? T_J_FOURRE_1 : T_J_FOURRE_2;
        case ',': return variante(x, y, 4) ? T_J_SOL_1 : T_J_SOL_2;
        case '.': case 'f': return T_J_SOL_FLEURS;
        case ':': return T_J_CHEMIN;
        case '=': return pont_tuile(x, y, T_J_PASSAGE, T_J_PASSAGE_V, T_J_PASSAGE_LH, T_J_PASSAGE_LV);
        case 'A': return T_J_ARBRE;
        case 'a': return T_J_ARBUSTE;
        case 'r': return T_J_ROCHER;
        case 'n': return T_J_CLOCHE;
        case 'h': return T_J_HUTTE;
        case 'l': return T_J_LANTERNE;
        case '{': return T_J_SOCLE;
        case '}': return T_J_ETAL;
        case 'p': return T_J_RACINE;
        case '!': return T_J_EMETTEUR;
        case '0': return T_J_CIBLE;
        case '9': return T_J_CIBLE_ON;
        case '/': return T_J_MIROIR_SL;
        case '\\': return T_J_MIROIR_BS;
        case 'v': return T_J_FISSURE;
        case 'Z': return T_J_GRANDE_CLOCHE;
        case '#': {
            char b = case_de(x, y + 1);
            return (b == '#' || y + 1 >= carte.h) ? T_J_MUR_DESSUS : T_J_MUR_FACE;
        }
        }
    }
    if (carte.theme == THEME_ARCHIPEL) {      // v0.31 : l'Archipel Suspendu (dimension 1)
        switch (c) {
        case '~': {
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '%' && h != '=' && h != 'x') return T_K_FALAISE;
            return variante(x, y, 5) ? T_K_CIEL_1 : T_K_CIEL_2;
        }
        case '%': return T_K_COURANT;
        case ',': return variante(x, y, 4) ? T_K_HERBE_1 : T_K_HERBE_2;
        case '.': return T_K_HERBE_FLEURS;
        case 'f': return T_K_FLEURS;
        case ':': return T_K_CHEMIN;
        case '=': return pont_tuile(x, y, T_K_PONT_NUAGE, T_K_PONT_NUAGE_V, T_K_PONT_NUAGE_LH, T_K_PONT_NUAGE_LV);
        case 'x': return T_K_PONT_BOIS;
        case 'A': return T_K_ARBRE;
        case 'a': return T_K_ARBUSTE;
        case 'r': return T_K_ROCHER;
        case 'h': return T_K_HUTTE;
        case 'W': return T_K_MOULIN;
        case 'n': return T_K_NID;
        case 'l': return T_K_LANTERNE;
        case 'p': return T_K_POTEAU;
        case '{': return T_K_SOCLE;
        case '}': return T_K_ETAL;
        case 'G': return T_K_GIROUETTE;
        case 'm': return T_K_DALLE;
        case '#': {
            char b = case_de(x, y + 1);
            return (b == '#' || y + 1 >= carte.h) ? T_K_MUR_DESSUS : T_K_MUR_FACE;
        }
        }
    }
    if (x >= 0 && y >= 0 && x < CARTE_MAX && y < CARTE_MAX && faisceau[y][x]) {   // rayon de lumière
        bool v = faisceau[y][x] == 2;
        if (ora) return v ? T_O_ARC_V : T_O_ARC_H;      // v0.22 : arc électrique
        if (lab) return v ? T_Y_LASER_V : T_Y_LASER_H;  // v0.26 : laser
        if (c == '~') return v ? T_R_RAYON_EAU_V : T_R_RAYON_EAU_H;
        return v ? T_R_RAYON_V : T_R_RAYON_H;
    }
    if (lab) {                 // les laboratoires d'Angel (v0.26)
        switch (c) {
        case '~': return T_Y_VIDE;
        case '%': return variante(x, y, 3) ? T_R_EAU_1 : T_R_EAU_2;   // v0.27 : l'eau du laboratoire n° 2
        case '?': return T_Y_CUVE;
        case '{': return T_Y_MACHINE;
        case '}': return T_Y_FIOLES;
        case '!': return T_Y_EMETTEUR;
        case '0': return T_Y_RECEPTEUR;
        case '9': return T_Y_RECEPTEUR_ON;
        case '/': return T_Y_MIROIR_SL;
        case '\\': return T_Y_MIROIR_BS;
        case ';': return T_Y_CRISTAL;
        case ')': return T_Y_PLANTE;
        // v0.30 : mobilier et détails
        case 'm': return T_Y_GRILLE;
        case 'k': return T_Y_CABLES;
        case 'J': return T_Y_MUR_TABLEAU;
        case 't': return T_Y_MUR_TUYAUX;
        case 'y': return T_Y_MUR_ECRAN;
        case 'j': return T_Y_MUR_HUBLOT;
        case 'h': return T_Y_MUR_HORLOGE;
        case 'T': return T_Y_PAILLASSE;
        case 'd': return T_Y_BUREAU;
        case 'l': return T_Y_LIVRES;
        case 'b': return T_Y_CAISSES;
        case 'v': return T_Y_BONBONNE;
        case 'r': return T_Y_ARMOIRE;
        case 'g': return T_Y_CONSOLE;
        case 'n': return T_Y_LAMPE;
        case '|': return T_Y_TESLA;
        case 'Z': return T_Y_SABLIER;
        case 'u': return T_Y_ENGRENAGES;
        case 'z': return T_Y_TUYAU_SOL;
        case 'o': return T_Y_TABOURET;
        }
    }
    if (cha) {                 // le château de Nox (v0.25)
        switch (c) {
        case '~': return variante(x, y, 2) ? T_N_VIDE_1 : T_N_VIDE_2;          // le vide
        case '*': return T_N_PIQUES_HAUT;
        case '+': return T_N_PIQUES_BAS;
        case '|': return T_N_TORCHE;
        case ';': return T_N_STATUE;
        case '"': return T_N_BARRIERE;
        case '?': return T_N_ORBE;
        case '{': return T_N_TRONE;
        case '}': return T_N_CHANDELIER;
        case ')': return T_N_RIDEAU;
        case '\'': return T_N_FORME;
        case '.': return T_N_FELURE;
        case '0': return T_S_ROCHER;
        case '9': return T_S_PLAQUE;
        case '!': return T_S_PLAQUE_ROCHER;
        }
    }
    if (rem) {                 // Bastion des Remparts (v0.23)
        switch (c) {
        case '~': return variante(x, y, 3) ? T_R_EAU_1 : T_R_EAU_2;       // les douves
        case '"': return T_V_BORNE;
        case '?': return T_V_BORNE_ON;
        case '[': return T_V_HERSE;
        case ';': return T_V_BRECHE;
        case '\'': return T_V_ETENDARD;
        case ')': return T_V_TENTE;
        case '|': return T_V_SOLDAT;
        case '{': return T_V_CHARRETTE;                                    // v0.24 : décors
        case 'v': return T_V_BAC_FLEURS;
        case 'L': case 'l': return T_V_LIT_SOIN;
        case '0': return T_S_ROCHER;
        case '9': return T_S_PLAQUE;
        case '!': return T_S_PLAQUE_ROCHER;
        case 'U': {
            char b = case_de(x, y + 1);
            return (b == 'Z' || b == 'I' || b == 'D' || b == 'O') ? T_V_TOIT_BAS : T_V_TOIT;
        }
        }
    }
    if (sab) {                 // Ruines du Sablier (v0.23)
        switch (c) {
        case '~': return variante(x, y, 2) ? T_A_MOUVANT_1 : T_A_MOUVANT_2;   // sables suspendus
        case '%': return variante(x, y, 3) ? T_R_EAU_1 : T_R_EAU_2;           // l'eau (oasis, bains)
        case '.': return variante(x, y, 2) ? T_A_SABLE_1 : T_A_SABLE_2;
        case '"': return T_A_SCEAU;
        case '[': return T_A_SABLIER;
        case '?': return T_A_SABLIER_ON;
        case ';': return T_A_COLONNE;
        case '\'': return T_A_RIDEAU;
        case '|': return T_A_FIGE;
        case 'A': case 'a': return T_A_PALMIER;
        case 'o': return T_A_JARRE;                                        // v0.24 : décors
        case '}': return T_A_OBELISQUE;
        case ')': return T_A_AUVENT;
        case '0': return T_S_ROCHER;
        case '9': return T_S_PLAQUE;
        case '!': return T_S_PLAQUE_ROCHER;
        }
    }
    if (ora) {                 // Plateau des Orages (v0.22)
        switch (c) {
        case '~': return variante(x, y, 2) ? T_O_NUAGES : T_O_NUAGES_2;
        case '/': return T_O_DEFLECT_SL;
        case '\\': return T_O_DEFLECT_BS;
        case '!': return T_O_PYLONE;
        case '0': return T_O_TOUR;
        case '9': return T_O_TOUR_ON;
        case '"': return T_O_SENTINELLE;
        case '.': return T_O_BLE;              // blé desséché
        }
    }
    if (bas) {                 // Forges de Basalte (v0.21)
        switch (c) {
        case '~': return variante(x, y, 3) ? T_F_LAVE_1 : T_F_LAVE_2;
        case ';': return T_F_LAVE_FIGEE;
        case '\'': return (y & 1) ? T_F_COULEE_1 : T_F_COULEE_2;
        case '"': return T_F_ROC_FELE;
        case '[': return T_F_MINERAI;
        case '0': return T_S_ROCHER;
        case '9': return T_S_PLAQUE;
        case '!': return T_S_PLAQUE_ROCHER;
        case 'U': {
            char b = case_de(x, y + 1);
            return (b == 'Z' || b == 'I' || b == 'D' || b == 'O') ? T_F_TOIT_BAS : T_F_TOIT;
        }
        }
    }
    if (src) {                 // Vallée des Sources (v0.20)
        switch (c) {
        case '~': return variante(x, y, 3) ? T_R_EAU_1 : T_R_EAU_2;
        case ';': return T_S_EAU_GRISE;
        case '\'': return (y & 1) ? T_S_CASCADE_1 : T_S_CASCADE_2;
        case '"': return T_S_SOURCE_TARIE;
        case '?': return T_S_SOURCE_VIVE;
        case '0': return T_S_ROCHER;
        case '9': return T_S_PLAQUE;
        case '!': return T_S_PLAQUE_ROCHER;
        case '[': return T_S_ROSEAUX;
        case '<': return T_S_CERF;
        case 'U': {
            char b = case_de(x, y + 1);
            return (b == 'Z' || b == 'I' || b == 'D' || b == 'O') ? T_S_TOIT_BAS : T_S_TOIT;
        }
        }
    }
    if (refl) {
        switch (c) {
        case '~': return variante(x, y, 3) ? T_R_EAU_1 : T_R_EAU_2;
        case '/': return T_R_MIROIR_SL;
        case '\\': return T_R_MIROIR_BS;
        case '!': return T_R_PRISME;
        case '0': return T_R_CIBLE;
        case '9': return T_R_CIBLE_ON;
        case '\'': return T_R_VOILE;
        case '"': return T_R_OMBRE_PERDUE;
        case '|': return T_R_REVERBERE;
        case 'Z': return T_R_MAISON;
        case 'I': return T_R_MAISON_FEN;
        case 'U': {
            char b = case_de(x, y + 1);
            return (b == 'Z' || b == 'I' || b == 'D' || b == 'O') ? T_R_TOIT_BAS : T_R_TOIT;
        }
        }
    }
    switch (c) {
    case 'Y': return T_ESCALIER;
    case 'L': return T_LIT_HAUT;
    case 'l': return T_LIT_BAS;
    case 'T': return T_TABLE;
    case 'n': return T_CANAPE;
    case 'r': return T_ARMOIRE;
    case 'z': return T_PIANO;
    case 'v': return T_PLANTE;
    case 'u': return T_BAIGNOIRE;
    case 'o': return T_TONNEAU;
    case 'D': return T_PORTE_FERMEE;
    case 'O': return T_PORTE_OUVERTE;
    case '~':
        if (nuit) return T_C_MARAIS;
        if (brume) {      // mer de nuages ; dessous rocheux des îles
            char h = case_de(x, y - 1);
            if (y > 0 && h != '~' && h != '%' && h != '_' && h != '=' && h != ':')
                return variante(x, y, 2) ? T_FALAISE_2 : T_FALAISE;
            return variante(x, y, 3) == 0 ? T_NUAGE_2 : variante(x, y, 5) == 0 ? T_NUAGE_3 : T_NUAGE_1;
        }
        return T_VIDE;
    case '=': return pont_tuile(x, y, T_PONT_H, T_PONT_V, T_PONT_LH, T_PONT_LV);
    case ':': return T_PONT_V;
    case '_': return T_PONT_LEVE;
    case '%': return T_COURANT;
    case '@': return T_PORTAIL_PIERRE;
    case '&': return T_PORTAIL_ACTIF;
    case '$': return T_ETAL;
    case '*': return T_PUITS;
    case '^': return T_ANCRE;
    case '-': return T_ANCRE_BRISEE;
    case 'Z': return T_MUR_BOIS;
    case 'I': return T_MUR_BOIS_FENETRE;
    case 'U': {
        char b = case_de(x, y + 1);
        return (b == 'Z' || b == 'I' || b == 'D' || b == 'O') ? T_TOIT_BAS : T_TOIT;
    }
    case 'W': case 'V': {   // moulin 2 x 2 (W : arrêté, V : ses ailes tournent)
        bool g = case_de(x - 1, y) == c, h = case_de(x, y - 1) == c;
        int q = h ? (g ? 3 : 2) : (g ? 1 : 0);
        return (c == 'V' ? T_MOULIN_T_HG : T_MOULIN_HG) + q;
    }
    case 'B': return T_BARRIERE;
    case 'x': return T_BARRIERE_BRISEE;
    case 'C': return T_SOL_CELLULE;
    case 'R': return T_RUNE;
    case 'k': return brume ? T_B_TAPIS : manoir ? T_M_TAPIS : ecole ? T_E_TAPIS : T_TAPIS;
    case '{': return T_B_FILET;
    case '}': return T_B_CERF_VOLANT;
    case '(': return T_B_FLOCON;
    case ')': return T_B_CHAPEAU;
    case 'b': return nuit ? T_C_BUISSON : T_BUISSON;
    case 'f': return nuit ? T_C_HERBE_FLEURS : variante(x, y, 2) ? T_HERBE_FLEURS_2 : T_HERBE_FLEURS;
    case ';': return T_C_CHAMPI;
    case '<': return T_C_BRASERO;
    case '>': return T_C_BRASERO_ALLUME;
    case '?': return T_C_BRUME;
    case '|': return T_C_LANTERNE;
    case ']': return T_C_RONCES;
    case '[': return T_C_SOUCHE;
    case '+': return T_C_NENUPHAR;
    case 'S': return T_CRISTAL;
    case 'e': return ecole ? T_E_ETAGERE : T_ETAGERE;
    case 'X': return T_CAISSE;
    case 's': return T_STATUE;
    case 'K': return T_PORTE_CODE;
    case 'H': return T_PORTE_SCELLEE;
    case 'd': return T_BUREAU;
    case 'g': return T_BANC;
    case 'G': return T_GRILLE;
    case 'A': return nuit ? T_C_ARBRE_BAS : T_ARBRE_BAS;
    case 'a': return nuit ? T_C_ARBRE_HAUT : T_ARBRE_HAUT;
    case 'F': {   // fontaine 2 x 2 : le quart dépend des cases voisines
        bool g = case_de(x - 1, y) == 'F', h = case_de(x, y - 1) == 'F';
        return h ? (g ? T_FONTAINE_BD : T_FONTAINE_BG) : (g ? T_FONTAINE_HD : T_FONTAINE_HG);
    }
    case 'c': {
        for (int i = 0; i < carte.nb_objets; i++)
            if (carte.objets[i].type == OBJ_COFFRE && carte.objets[i].x == x
                && carte.objets[i].y == y) {
                char f[NOM_MAX];
                snprintf(f, sizeof(f), "coffre_%s", carte.objets[i].id);
                return drapeau(f) ? T_COFFRE_OUVERT : T_COFFRE;
            }
        return T_COFFRE;
    }
    case 'p':
        return (est_herbe(case_de(x - 1, y)) || est_herbe(case_de(x + 1, y)))
                   ? T_PILIER_HERBE : T_PILIER_SOL;
    }
    if (est_mur(c)) {
        bool face = !est_mur(dessous) && dessous != 'D' && dessous != 'O' && dessous != 'K'
                    && dessous != 'H';
        if (cha) {
            if (c == 'q') return T_PLAQUE;
            return face ? T_N_MUR_FACE : T_N_MUR_DESSUS;
        }
        if (lab) {
            if (c == 'q') return T_PLAQUE;
            return face ? T_Y_MUR_FACE : T_Y_MUR_DESSUS;
        }
        if (!face && rem) return (y > 0 && est_mur(dessus)) ? T_V_MUR_DESSUS : T_V_CRENEAU;
        if (!face && sab) return T_A_MUR_DESSUS;
        if (rem || sab) {      // v0.23 : remparts de pierre grise ; ruines de grès pâle
            if (c == 'q') return T_PLAQUE;
            return rem ? T_V_MUR_FACE : T_A_MUR_FACE;
        }
        if (!face) return ora ? T_O_MUR_DESSUS : bas ? T_F_MUR_DESSUS : src ? T_S_MUR_DESSUS : refl ? T_R_MUR_DESSUS : (brume || nuit) ? T_B_MUR_DESSUS
                                 : manoir ? T_M_MUR_DESSUS : ecole ? T_E_MUR_DESSUS : T_MUR_DESSUS;
        if (ora) {             // Plateau des Orages : grès rouge
            if (c == 'q') return T_PLAQUE;
            return T_O_MUR_FACE;
        }
        if (bas) {             // Forges de Basalte : orgues de basalte
            if (c == 'q') return T_PLAQUE;
            return T_F_MUR_FACE;
        }
        if (src) {             // Vallée des Sources : pierre moussue
            if (c == 'q') return T_PLAQUE;
            return T_S_MUR_FACE;
        }
        if (refl) {            // Cité des Reflets : pierre blanche et miroirs
            if (c == 't' || c == 'y') return T_R_MUR_MIROIR;
            if (c == 'j') return T_R_MUR_FENETRE;
            if (c == 'q') return T_PLAQUE;
            if (c == 'h') return T_HORLOGE;
            return T_R_MUR_FACE;
        }
        if (brume || nuit) {   // intérieurs de Brumevent et de l'Arbre-Cendre : bois
            if (c == 'j') return T_MUR_BOIS_FENETRE;
            if (c == 't') return T_B_MUR_LANTERNE;
            if (c == 'q') return T_PLAQUE;
            if (c == 'h') return T_HORLOGE;
            return T_MUR_BOIS;
        }
        if (c == 'i') return T_CHEMINEE;
        if (c == 'y') return T_MIROIR;
        if (c == 'Q') return T_TABLEAU_PEINT;
        if (manoir) {
            if (c == 't') return T_M_MUR_APPLIQUE;
            if (c == 'j') return T_M_MUR_FENETRE;
            if (c == 'q') return T_PLAQUE;
            if (c == 'h') return T_HORLOGE;
            return T_M_MUR_FACE;
        }
        if (c == 't') return ecole ? T_E_MUR_APPLIQUE : T_MUR_TORCHE;
        if (c == 'q') return T_PLAQUE;
        if (c == 'h') return T_HORLOGE;
        if (c == 'j') return ecole ? T_E_MUR_FENETRE : T_MUR_FENETRE;
        if (c == 'J') return T_E_MUR_TABLEAU;
        if (ecole) return T_E_MUR_FACE;
        return variante(x, y, 4) == 0 ? T_MUR_FACE_2 : T_MUR_FACE;
    }
    if (interrupteur_indice(c) >= 0)
        return interrupteur_allume(c) ? T_INTER_ON : T_INTER_OFF;
    bool ombre = y > 0 && (est_mur(dessus) || dessus == 'D' || dessus == 'O' || dessus == 'K'
                           || dessus == 'H');
    if (c == 'm')
        return ombre ? T_PARQUET_OMBRE : variante(x, y, 2) ? T_PARQUET_2 : T_PARQUET_1;
    if (c == 'M')
        return ombre ? T_MARBRE_OMBRE : ((x + y) & 1) ? T_MARBRE_2 : T_MARBRE_1;
    if (est_sol(c)) {
        if (ecole || manoir)
            return ombre ? T_E_DALLE_OMBRE : variante(x, y, 2) ? T_E_DALLE_2 : T_E_DALLE_1;
        if (brume)
            return variante(x, y, 2) ? T_B_SOL_2 : T_B_SOL_1;
        if (refl)
            return ombre ? T_R_PAVE_OMBRE : ((x + y) & 1) ? T_R_PAVE_2 : T_R_PAVE_1;
        if (src)
            return variante(x, y, 2) ? T_S_SOL_2 : T_S_SOL_1;
        if (bas)
            return variante(x, y, 2) ? T_F_SOL_2 : T_F_SOL_1;
        if (ora)
            return variante(x, y, 2) ? T_O_SOL_2 : T_O_SOL_1;
        if (rem)
            return variante(x, y, 2) ? T_V_PAVE_2 : T_V_PAVE_1;
        if (cha)
            return variante(x, y, 3) ? T_N_DALLE_1 : T_N_DALLE_2;
        if (lab)
            return ombre ? T_Y_SOL_OMBRE : variante(x, y, 3) ? T_Y_SOL_1 : T_Y_SOL_2;
        if (sab)
            return variante(x, y, 3) ? T_A_DALLE_1 : T_A_DALLE_2;
        if (nuit)
            return variante(x, y, 2) ? T_C_SOL_2 : T_C_SOL_1;
        if (dessus == 't') return T_SOL_LUMIERE;     // halo de la torche au-dessus
        if (ombre) return T_SOL_OMBRE;
        // l'herbe déborde sur les bords du chemin
        bool h = herbeux(dessus), b = herbeux(dessous);
        bool g = herbeux(case_de(x - 1, y)), d = herbeux(case_de(x + 1, y));
        int n = h + b + g + d;
        if (n == 1)
            return h ? T_SOL_BORD_H : b ? T_SOL_BORD_B : g ? T_SOL_BORD_G : T_SOL_BORD_D;
        if (n == 2) {
            if (h && g) return T_SOL_COIN_HG;
            if (h && d) return T_SOL_COIN_HD;
            if (b && g) return T_SOL_COIN_BG;
            if (b && d) return T_SOL_COIN_BD;
        }
        static const int SOLS[6] = { T_SOL_1, T_SOL_1, T_SOL_2, T_SOL_3, T_SOL_2, T_SOL_FISSURE };
        return SOLS[variante(x, y, 6)];
    }
    if (nuit) {
        static const int CH[3] = { T_C_HERBE_1, T_C_HERBE_2, T_C_HERBE_3 };
        return CH[variante(x, y, 3)];
    }
    if (ombre) return T_HERBE_OMBRE;
    static const int HERBES[4] = { T_HERBE_1, T_HERBE_2, T_HERBE_3, T_HERBE_4 };
    return HERBES[variante(x, y, 4)];
}

static void dessiner_carte(void)
{
    decors_banque(carte.theme);
    carte_tout_remplir(T_VIDE);
    for (int y = 0; y < carte.h; y++)
        for (int x = 0; x < carte.w; x++)
            bloc_poser(x, y, bloc_a(x, y));
}

static void changer_case(int x, int y, char c)
{
    if (x < 0 || y < 0 || x >= carte.w || y >= carte.h) return;
    carte.grille[y][x] = c;
    for (int dy = -1; dy <= 1; dy++)   // les voisines peuvent changer (murs, ombres)
        for (int dx = -1; dx <= 1; dx++)
            if (x + dx >= 0 && y + dy >= 0 && x + dx < carte.w && y + dy < carte.h)
                bloc_poser(x + dx, y + dy, bloc_a(x + dx, y + dy));
    if (carte.nb_prismes && !rayons_en_calcul) rayons_calculer(true);
}

// ---------------------------------------------------------------------------
// v0.19 : rayons de lumière (Cité des Reflets)
// Un prisme envoie un rayon tout droit ; « / » et « \ » le dévient ; une cible
// atteinte lève le drapeau cible_ID et lance son événement (une seule fois).
// ---------------------------------------------------------------------------
static bool rayon_traverse(char c)
{
    return est_sol(c) || est_herbe(c) || c == '~' || c == '=' || c == ':' || c == 'O'
        || c == 'R' || c == 'k' || c == '+' || c == 'x' || c == ',' || c == '.';
}

static void rayons_calculer(bool declencher)
{
    static unsigned char avant[CARTE_MAX][CARTE_MAX];
    memcpy(avant, faisceau, sizeof(avant));
    memset(faisceau, 0, sizeof(faisceau));
    static const int DX[4] = { 0, 0, -1, 1 }, DY[4] = { -1, 1, 0, 0 };   // HAUT BAS GAUCHE DROITE
    int touchee[4] = { 0, 0, 0, 0 };
    for (int p = 0; p < carte.nb_prismes; p++) {
        int x = carte.prismes[p].x, y = carte.prismes[p].y, d = carte.prismes[p].dir;
        for (int pas = 0; pas < 256; pas++) {
            x += DX[d]; y += DY[d];
            if (x < 0 || y < 0 || x >= carte.w || y >= carte.h) break;
            char c = carte.grille[y][x];
            if (c == '/') {          // droite -> haut, haut -> droite, gauche -> bas, bas -> gauche
                static const int T[4] = { DROITE, GAUCHE, BAS, HAUT };
                d = T[d];
                continue;
            }
            if (c == '\\') {         // droite -> bas, bas -> droite, gauche -> haut, haut -> gauche
                static const int T[4] = { GAUCHE, DROITE, HAUT, BAS };
                d = T[d];
                continue;
            }
            if (c == '0' || c == '9') {
                for (int k = 0; k < carte.nb_cibles; k++)
                    if (carte.cibles[k].x == x && carte.cibles[k].y == y) touchee[k] = 1;
                break;
            }
            if (!rayon_traverse(c)) break;
            faisceau[y][x] = (d == HAUT || d == BAS) ? 2 : 1;
        }
    }
    for (int y = 0; y < carte.h; y++)
        for (int x = 0; x < carte.w; x++)
            if (avant[y][x] != faisceau[y][x]) bloc_poser(x, y, bloc_a(x, y));
    if (!declencher) return;
    rayons_en_calcul = true;
    for (int k = 0; k < carte.nb_cibles; k++) {
        if (!touchee[k]) continue;
        char f[NOM_MAX];
        snprintf(f, sizeof(f), "cible_%s", carte.cibles[k].id);
        if (drapeau(f)) continue;
        drapeau_lever(f);
        changer_case(carte.cibles[k].x, carte.cibles[k].y, '9');
        script_lancer(carte.cibles[k].evenement);
        break;                     // un événement à la fois
    }
    rayons_en_calcul = false;
}

static void rayons_charger(void)
{
    memset(faisceau, 0, sizeof(faisceau));
    for (int k = 0; k < carte.nb_cibles; k++) {
        char f[NOM_MAX];
        snprintf(f, sizeof(f), "cible_%s", carte.cibles[k].id);
        if (drapeau(f)) carte.grille[carte.cibles[k].y][carte.cibles[k].x] = '9';
    }
    rayons_en_calcul = true;
    rayons_calculer(false);
    rayons_en_calcul = false;
}

static PnjCarte *pnj_en(int x, int y, int *indice)
{
    for (int i = 0; i < carte.nb_pnj; i++)
        if (pnj[i].visible && pnj[i].gx == x && pnj[i].gy == y) {
            if (indice) *indice = i;
            return &carte.pnj[i];
        }
    return NULL;
}

// v0.44 : un champ à faucher d'un seul passage (chapitre 4, Moissons d'Or)
static bool champ_actif(void)
{
    if (!carte.champ[0]) return false;
    char f[NOM_MAX];
    snprintf(f, sizeof(f), "champ_%s", carte.champ);
    return !drapeau(f);
}

static void masque_mettre(int n)
{
    static const char *const M[4] = { "", "masque_1", "masque_2", "masque_3" };
    for (int k = 1; k <= 3; k++) drapeau_baisser(M[k]);
    masque_porte = n;
    if (n) drapeau_lever(M[n]);
    if (carte.theme != THEME_MASQUES) return;
    for (int y = 0; y < carte.h; y++)
        for (int x = 0; x < carte.w; x++)
            if (strchr("uoT", case_de(x, y))) { bloc_poser(x, y, bloc_a(x, y)); mini_case(x, y); }
}

static bool bloquant(int x, int y)
{
    char c = case_de(x, y);
    if (carte.theme == THEME_JADIS && trio_ici() && ((c == 'E' && chef != P_SETH_ELEVE) || (c == 'N' && chef != P_ANGEL_ELEVE) || (c == 'R' && chef != P_NOX_ELEVE))) return true;      // v0.58
    if (carte.theme == THEME_MASQUES) {
        if (c == 'u' || c == 'o' || c == 'T') return masque_porte != (c == 'u' ? 1 : c == 'o' ? 2 : 3);
        if (c >= '1' && c <= '3' && !carte.enigme_ordre[0]) return true;
    }
    if (c == 'v' && carte.ombres_id[0]) return !ombre_la(x, y);      // v0.65
    if (carte.marees_id[0] && c >= '1' && c <= '3') return marees_ici() && maree != c - '0';      // v0.66
    if (c == 'w') return false;   // faux mur : on passe à travers (secret)
    if (c == 'k' && champ_actif()) return true;   // v0.44 : on ne repasse pas sur le blé coupé
    if (est_mur(c) || c == 'b' || c == 'B' || c == 'p' || c == '~' || c == 'D')
        return true;
    if (c == 'c' || c == 'S' || c == 'e' || c == 'X' || c == 's' || c == 'K' || c == 'H')
        return true;
    if (c == 'd' || c == 'g' || c == 'G' || c == 'A' || c == 'a' || c == 'F')
        return true;   // bureau, banc, grille, arbre, fontaine
    if (c == 'L' || c == 'l' || c == 'T' || c == 'n' || c == 'r' || c == 'z' || c == 'v'
        || c == 'u' || c == 'o')
        return true;   // mobilier de la maison d'Angel
    if (strchr("_%@&$*^-ZIUWV{}();<>?|][", c))
        return true;
    if (c == '9' && rochers_actifs())
        return false;  // plaque libre : on marche dessus
    if (strchr("/\\!09'\"", c))
        return true;   // Cité des Reflets : miroirs, prisme, cibles, voile et ombres perdues   // Brumevent : pont levé, courant, pierres, étal, puits, ancre, maisons, moulins
    if (pnj_en(x, y, NULL)) return true;
    if (rencontre_en(x, y) >= 0)
        return true;
    return false;
}

// ---------------------------------------------------------------------------
// Mini-carte
// ---------------------------------------------------------------------------
static void mini_case(int x, int y)
{
    if (panneau_infos) return;
    Surface *s = &ecran_bas;
    int k = mini_case_px;
    int sx = mini_x + x * k, sy = mini_y + y * k;
    u16 c;
    char ch = case_de(x, y);
    bool src = carte.theme == THEME_SOURCES;
    bool bas = carte.theme == THEME_BASALTE;
    bool ora = carte.theme == THEME_ORAGES;
    bool rem = carte.theme == THEME_REMPARTS, sab = carte.theme == THEME_SABLIER;
    bool cha = carte.theme == THEME_CHATEAU, lab = carte.theme == THEME_LABO;
    if (carte.theme == THEME_RIVAGE && ((strchr("~#ZnV*IG{+", ch) && ch) || (carte.marees_id[0] && ch >= '1' && ch <= '3'))) {      // v0.66
        bool tout = !marees_ici();
        c = ch >= '1' && ch <= '3' ? (tout || maree == ch - '0' ? (ch == '1' ? COUL(240, 214, 150) : ch == '2' ? COUL(214, 120, 80) : COUL(176, 124, 84)) : ch == '1' ? COUL(70, 130, 190) : ch == '2' ? COUL(120, 80, 70) : COUL(96, 84, 90))
          : ch == '~' ? ((drapeau("ri_mer") && strncmp(carte.nom, "riv_f_", 6)) || (carte.marees_id[0] && maree > 1) ? COUL(50, 110, 180) : COUL(196, 182, 150)) : ch == '#' ? COUL(210, 214, 220) : ch == '*' ? COUL(255, 206, 90) : ch == '+' ? COUL(120, 220, 140)
          : ch == 'I' ? COUL(250, 250, 250) : COUL(150, 120, 100);
    } else if (carte.theme == THEME_BLANCHE && !strncmp(carte.nom, "bla_dedans", 10))      // v0.65
        c = ch == '~' || ch == '#' ? COUL(248, 250, 255) : ch == 'm' || ch == ':' ? COUL(58, 52, 92) : COUL(120, 110, 170);
    else if (carte.theme == THEME_BLANCHE && ((strchr("~#ZnV*IG+", ch) && ch) || (carte.ombres_id[0] && ch == 'v')))
        c = ch == 'v' ? (ombre_la(x, y) ? COUL(92, 100, 160) : COUL(250, 252, 255)) : ch == '~' ? COUL(176, 196, 220) : ch == '#' ? COUL(120, 132, 150) : ch == '*' ? COUL(255, 206, 90) : ch == '+' ? COUL(120, 220, 140)
          : ch == 'I' ? COUL(150, 104, 70) : COUL(150, 130, 120);
    else if (carte.theme == THEME_THEATRE && ((strchr("~#ZnV*I{uo+", ch) && ch) || (suivre_ici() && ch == 'm')))      // v0.64
        c = ch == 'm' ? (suivre_eclaire(x, y) ? COUL(255, 236, 170) : COUL(52, 38, 50)) : ch == '~' ? COUL(96, 92, 156) : ch == '#' ? COUL(112, 28, 48) : ch == '+' ? COUL(250, 250, 250) : ch == 'o' ? COUL(255, 226, 120) : ch == 'u' ? COUL(80, 60, 70)
          : ch == 'Z' ? COUL(90, 150, 110) : ch == 'I' ? COUL(230, 230, 240) : ch == '*' ? COUL(200, 150, 80) : COUL(170, 90, 90);
    else if (carte.theme == THEME_PAQUEBOT && ((strchr("~#ZnV*I", ch) && ch) || (carte.roulis_id[0] && ch && strchr("yxbBp^_()!", ch))))      // v0.63
        c = carte.roulis_id[0] && strchr("yxbBp^_()!", ch) ? (ch == 'y' ? COUL(40, 48, 62) : ch == 'x' ? COUL(240, 90, 80) : ch == 'b' ? COUL(214, 160, 90) : ch == 'B' ? COUL(110, 220, 130) : ch == 'p' ? COUL(120, 130, 150) : ch == '!' ? COUL(250, 214, 90) : COUL(110, 190, 250))
          : ch == '~' ? COUL(150, 186, 226) : ch == '#' ? COUL(36, 58, 104) : ch == 'I' ? COUL(250, 240, 220) : ch == '*' ? COUL(200, 150, 80) : COUL(150, 104, 70);
    else if (carte.theme == THEME_FETE && ((strchr("~#Z+*uo", ch) && ch) || (carte.danse_id[0] && ch >= '1' && ch <= '4')))      // v0.62
        c = ch == '~' ? COUL(24, 34, 70) : ch == '#' ? COUL(150, 60, 70) : ch == 'Z' ? COUL(255, 206, 90) : ch == '+' ? COUL(250, 246, 236) : ch == 'o' ? COUL(255, 226, 120) : ch == 'u' ? COUL(110, 70, 60)
          : ch == '1' ? COUL(236, 74, 84) : ch == '2' ? COUL(70, 150, 240) : ch == '3' ? COUL(246, 196, 60) : ch == '4' ? COUL(90, 200, 120) : COUL(190, 130, 150);
    else if (TRIBUNAL(carte.theme) && strchr("~#Z+*_$%uo", ch) && ch)     // v0.61
        c = ch == '~' ? COUL(40, 44, 84) : ch == '#' ? COUL(92, 74, 96) : ch == 'Z' ? COUL(255, 206, 90) : ch == '+' ? COUL(150, 40, 60) : ch == '_' ? COUL(70, 130, 240) : ch == '$' ? COUL(250, 180, 50)
          : ch == '%' ? COUL(20, 10, 34) : ch == 'o' ? COUL(255, 226, 120) : ch == 'u' ? COUL(110, 70, 60) : COUL(130, 120, 140);
    else if (carte.theme == THEME_SANSLOI && strchr("~#Z+*", ch) && ch)     // v0.60
        c = ch == '~' ? COUL(120, 104, 130) : ch == '#' ? COUL(96, 60, 48) : ch == 'Z' ? COUL(230, 196, 90) : ch == '+' ? COUL(220, 90, 60) : COUL(120, 70, 50);
    else if (carte.theme == THEME_LAMPES && strchr("~#Zuo", ch) && ch)           // v0.59
        c = ch == '~' ? COUL(22, 28, 62) : ch == '#' ? COUL(70, 80, 112) : ch == 'o' ? COUL(255, 214, 90) : ch == 'u' ? COUL(96, 70, 60) : COUL(150, 190, 230);
    else if (carte.theme == THEME_JADIS && faisceau[y][x] && ch == 'm') c = COUL(255, 224, 110);      // v0.58
    else if (carte.theme == THEME_JADIS && strchr("~#Z*?123();+CPENR", ch) && ch)
        c = ch == '~' ? COUL(40, 60, 130) : ch == '#' ? COUL(60, 78, 62) : ch == 'Z' ? COUL(30, 70, 50) : ch == '?' ? COUL(255, 200, 60) : ch == '*' ? COUL(200, 30, 50) : ch == 'E' ? COUL(250, 220, 60) : ch == 'N' ? COUL(230, 60, 70) : ch == 'R' ? COUL(50, 24, 80)
          : strchr("1(", ch) ? COUL(214, 60, 70) : strchr("2)", ch) ? COUL(240, 190, 60) : strchr("3;", ch) ? COUL(130, 190, 240) : COUL(210, 200, 180);
    else if (carte.theme == THEME_SONGE && strchr("~#Z123();+CP", ch) && ch)     // v0.57
        c = ch == '~' ? COUL(34, 28, 70) : ch == '#' ? COUL(110, 84, 130) : ch == 'Z' ? COUL(255, 224, 130) : strchr("1(", ch) ? COUL(230, 70, 90) : strchr("2)", ch) ? COUL(240, 200, 60) : strchr("3;", ch) ? COUL(80, 130, 230) : COUL(190, 170, 200);
    else if (carte.theme == THEME_MIDI && strchr("~#ZPC", ch) && ch)             // v0.56
        c = ch == '~' ? COUL(110, 190, 214) : ch == '#' ? COUL(196, 132, 84) : ch == 'P' ? COUL(255, 200, 60) : ch == 'C' ? COUL(110, 90, 220) : COUL(240, 210, 120);
    else if (carte.theme == THEME_AMES && strchr("~#Z()+CP", ch) && ch)          // v0.55
        c = ch == '~' ? COUL(20, 22, 44) : ch == '#' ? COUL(60, 64, 88) : ch == 'Z' ? COUL(255, 214, 110) : ch == '(' ? COUL(150, 110, 250) : ch == ')' ? COUL(200, 140, 80) : ch == 'P' ? COUL(74, 74, 92) : COUL(130, 160, 176);
    else if (carte.theme == THEME_BALANCE && strchr("~#Z", ch) && ch)            // v0.54
        c = ch == '~' ? COUL(140, 184, 230) : ch == '#' ? COUL(90, 58, 40) : COUL(236, 196, 90);
    else if (carte.theme == THEME_FORGE && strchr("~#Z_$*();+CP", ch) && ch)      // v0.53
        c = ch == '~' ? COUL(150, 56, 30) : ch == '#' ? COUL(60, 58, 78) : ch == 'Z' ? COUL(255, 200, 90) : ch == '(' || ch == '_' ? COUL(230, 60, 60) : ch == ')' || ch == '$' ? COUL(240, 200, 60) : ch == ';' || ch == '*' ? COUL(80, 130, 230) : COUL(150, 120, 104);
    else if (carte.theme == THEME_CIEL && strchr("~#Z", ch) && ch)               // v0.52
        c = ch == '~' ? COUL(22, 20, 48) : ch == '#' ? COUL(58, 80, 150) : COUL(255, 214, 110);
    else if (carte.theme == THEME_LAME && strchr("~#*", ch) && ch)               // v0.51
        c = ch == '~' ? COUL(60, 62, 76) : ch == '#' ? COUL(110, 76, 50) : COUL(250, 240, 200);
    else if (carte.theme == THEME_RONCE && strchr("~#_$*&@^();+CP", ch) && ch)    // v0.50
        c = ch == '~' ? COUL(66, 34, 88) : ch == '#' ? COUL(150, 72, 84) : ch == '(' || ch == '_' || ch == '$' ? COUL(220, 50, 60) : ch == ')' || ch == '*' || ch == '&' ? COUL(240, 200, 60) : ch == ';' || ch == '@' || ch == '^' ? COUL(70, 120, 230)
          : ch == '+' ? COUL(216, 168, 160) : ch == 'C' ? COUL(222, 206, 150) : COUL(160, 176, 214);
    else if (carte.theme == THEME_ECHO && strchr("~#T_$*();+CP", ch) && ch)       // v0.49
        c = ch == '~' ? COUL(70, 96, 150) : ch == '#' ? COUL(92, 92, 120) : ch == 'T' ? COUL(90, 170, 220) : strchr("_(+", ch) ? COUL(220, 70, 70) : strchr("$)C", ch) ? COUL(240, 200, 60) : COUL(70, 130, 240);
    else if (carte.theme == THEME_BAMBOU && strchr("~#T%uo{", ch) && ch)
        c = ch == '~' ? COUL(120, 140, 150) : ch == '#' ? COUL(48, 92, 60) : ch == 'T' ? COUL(90, 160, 200) : ch == '%' ? COUL(214, 222, 230) : ch == 'u' ? COUL(150, 60, 60) : COUL(255, 190, 70);   // v0.48
    else if (carte.theme == THEME_MINE && strchr("~#Tuo", ch) && ch) c = ch == '~' ? COUL(14, 12, 28) : ch == '#' ? COUL(56, 58, 76) : ch == 'T' ? COUL(190, 150, 90) : COUL(240, 90, 70);   // v0.47
    else if (carte.theme == THEME_LIVRES && (ch == '~' || ch == '#')) c = ch == '~' ? COUL(40, 26, 66) : COUL(110, 70, 40);   // v0.46
    else if (carte.theme == THEME_LIVRES && faisceau[y][x]) c = COUL(255, 220, 110);
    else if (carte.theme == THEME_LIVRES && ch == 'u') c = COUL(236, 70, 70);
    else if (carte.theme == THEME_MASQUES && ch == '~') c = COUL(24, 40, 90);                       // v0.45 : les canaux
    else if (carte.theme == THEME_MASQUES && (ch == 'u' || (ch == '1' && !carte.enigme_ordre[0]))) c = COUL(236, 70, 70);
    else if (carte.theme == THEME_MASQUES && (ch == 'o' || (ch == '2' && !carte.enigme_ordre[0]))) c = COUL(110, 150, 255);
    else if (carte.theme == THEME_MASQUES && (ch == 'T' || (ch == '3' && !carte.enigme_ordre[0]))) c = COUL(255, 210, 80);
    else if (carte.theme == THEME_MOISSON && ch == '~') c = COUL(150, 108, 34);                    // v0.44 : la mer de blé
    else if (carte.theme == THEME_MOISSON && (ch == 'B' || ch == 'x')) c = COUL(250, 214, 96);
    else if (carte.theme == THEME_MOISSON && ch == 'k') c = COUL(196, 160, 100);
    else if (carte.theme == THEME_MOISSON && (ch == '0' || ch == '!')) c = COUL(220, 80, 60);
    else if (carte.theme == THEME_CANYON && ch == '~') c = COUL(60, 24, 24);                        // v0.41 : le ravin
    else if (carte.theme == THEME_CANYON && strchr("NRCP", ch)) c = COUL(150, 210, 245);       // v0.41 : le vent
    else if (carte.theme == THEME_JUNGLE && ch == '~') c = COUL(50, 110, 170);                      // v0.40 : la rivière
    else if (carte.theme == THEME_JUNGLE && (ch == '0' || ch == '!')) c = COUL(200, 190, 160);
    else if (carte.theme == THEME_LUCIOLES && ch == '~') c = COUL(20, 50, 50);                      // v0.39 : le marais
    else if (carte.theme == THEME_LUCIOLES && (ch == '0' || ch == '!')) c = COUL(200, 150, 90);
    else if (carte.theme == THEME_ROUAGES && ch == '~') c = COUL(30, 26, 30);                       // v0.38 : la fosse
    else if (carte.theme == THEME_ROUAGES && (ch == '0' || ch == '!')) c = COUL(200, 140, 70);
    else if (carte.theme == THEME_GLACE && ch == '~') c = COUL(30, 50, 100);                        // v0.37 : l'eau glacée
    else if (carte.theme == THEME_GLACE && ch == 'm') c = COUL(170, 215, 245);
    else if (carte.theme == THEME_GLACE && (ch == '0' || ch == '!')) c = COUL(80, 150, 220);
    else if (carte.theme == THEME_ABYSSES && ch == '~') c = COUL(40, 80, 150);                      // v0.36 : la mer
    else if (carte.theme == THEME_ABYSSES && (ch == '0' || ch == '!')) c = COUL(250, 245, 235);
    else if (carte.theme == THEME_SEUIL && ch == '~') c = COUL(235, 235, 250);                    // v0.35 : le blanc
    else if (carte.theme == THEME_SEUIL && (ch == '0' || ch == '!')) c = COUL(120, 170, 240);
    else if (carte.theme == THEME_GEANT && ch == '~') c = COUL(30, 40, 36);                       // v0.34 : le vide
    else if (carte.theme == THEME_GEANT && (ch == '0' || ch == '!')) c = COUL(250, 250, 240);
    else if (carte.theme == THEME_ETOILES && ch == '~') c = COUL(30, 20, 60);                     // v0.33 : abîme
    else if (carte.theme == THEME_ETOILES && (ch == '0' || ch == '!')) c = COUL(250, 220, 120);
    else if (carte.theme == THEME_VERRE && ch == '~') c = COUL(40, 70, 80);                       // v0.32 : fourré
    else if (carte.theme == THEME_VERRE && (ch == '/' || ch == '\\' || ch == '!' || ch == '0' || ch == '9')) c = COUL(250, 220, 120);
    else if (carte.theme == THEME_ARCHIPEL && (ch == '~' || ch == '%')) c = COUL(130, 180, 235);   // v0.31 : ciel
    else if (carte.theme == THEME_ARCHIPEL && (ch == '=' || ch == 'x')) c = COUL(245, 245, 255);
    else if (lab && ch == '~') c = COUL(20, 30, 24);                              // v0.26 : fosse
    else if (lab && ch == '%') c = COUL(70, 150, 220);                       // v0.27 : eau
    else if (lab && strchr("TdlbvrgnZuzo|", ch)) c = COUL(120, 96, 80);      // v0.30 : mobilier
    else if (lab && (ch == '/' || ch == '\\')) c = COUL(200, 240, 255);    // miroirs
    else if (lab && (ch == '!' || ch == '0' || ch == '9')) c = COUL(250, 90, 80);
    else if (lab && (ch == '?' || ch == ';' || ch == ')')) c = COUL(120, 220, 150);
    else if (lab && (ch == '{' || ch == '}')) c = COUL(110, 110, 130);
    else if (cha && ch == '~') c = COUL(10, 4, 16);                               // v0.25 : le vide
    else if (cha && ch == '*') c = COUL(220, 60, 60);                        // pointes levées
    else if (cha && ch == '+') c = COUL(110, 60, 70);                        // pointes baissées
    else if (cha && (ch == '"' || ch == '\'')) c = COUL(150, 110, 240);     // barrières, formes d'ombre
    else if (cha && ch == '?') c = COUL(190, 140, 255);
    else if (cha && (ch == '|' || ch == ';' || ch == '}' || ch == '{' || ch == ')')) c = COUL(90, 70, 110);
    else if (cha && (ch == '0' || ch == '!')) c = COUL(150, 140, 120);
    else if (cha && ch == '9') c = COUL(230, 200, 90);
    else if (rem && ch == '~') c = COUL(60, 110, 170);                            // v0.23 : douves
    else if (rem && (ch == '"' || ch == '?')) c = COUL(170, 140, 250);       // bornes d'égide
    else if (rem && ch == '[') c = COUL(90, 90, 100);                        // herses
    else if (rem && (ch == ';' || ch == '\'' || ch == ')')) c = COUL(130, 120, 120);
    else if (sab && ch == '~') c = COUL(200, 170, 110);                      // sables suspendus
    else if (sab && ch == '%') c = COUL(80, 170, 220);                       // l'eau de l'oasis
    else if (sab && ch == '.') c = COUL(230, 210, 160);
    else if (sab && (ch == '"')) c = COUL(230, 80, 70);                      // sceaux
    else if (sab && (ch == '[' || ch == '?')) c = COUL(250, 210, 90);        // sabliers
    else if (sab && (ch == '\'' || ch == '|')) c = COUL(220, 190, 110);
    else if (sab && (ch == ';' || ch == 'A' || ch == 'a')) c = COUL(150, 130, 100);
    else if ((rem || sab) && (ch == '0' || ch == '!')) c = COUL(150, 140, 120);
    else if ((rem || sab) && ch == '9') c = COUL(230, 200, 90);
    else if (ora && ch == '~') c = COUL(60, 56, 80);                        // v0.22 : nuages d'orage
    else if (ora && x >= 0 && y >= 0 && x < CARTE_MAX && y < CARTE_MAX && faisceau[y][x]) c = COUL(255, 240, 120);
    else if (ora && (ch == '/' || ch == '\\')) c = COUL(220, 140, 80);
    else if (ora && (ch == '!' || ch == '0' || ch == '9')) c = COUL(250, 220, 90);
    else if (ora && ch == '"') c = COUL(120, 170, 230);
    else if (ora && ch == '.') c = COUL(150, 112, 74);                  // blé desséché
    else if (bas && (ch == '~' || ch == '\'')) c = COUL(240, 110, 40);    // v0.21 : lave
    else if (bas && ch == ';') c = COUL(70, 60, 64);
    else if (bas && ch == '"') c = COUL(170, 150, 130);                // rocs fêlés
    else if (bas && (ch == '0' || ch == '!')) c = COUL(150, 140, 120);
    else if (bas && ch == '9') c = COUL(230, 200, 90);
    else if (src && ch == ';') c = COUL(120, 130, 120);               // v0.20 : eau grise
    else if (src && ch == '~') c = COUL(80, 170, 220);
    else if (src && (ch == '0' || ch == '!')) c = COUL(150, 140, 120);  // rochers
    else if (src && ch == '9') c = COUL(230, 200, 90);                 // plaques
    else if (src && (ch == '?' || ch == '\'')) c = COUL(120, 220, 250);
    else if (src && ch == '"') c = COUL(110, 120, 110);
    else if (src && ch == '<') c = COUL(240, 240, 230);
    else if (ch == '~' && carte.theme == THEME_BRUMEVENT) c = COUL(150, 196, 240);
    else if (ch == '~' && carte.theme == THEME_REFLETS) c = COUL(90, 150, 210);
    else if (carte.theme == THEME_GEOLE && faisceau[y][x]) c = COUL(200, 90, 255);   // un regard
    else if (x >= 0 && y >= 0 && x < CARTE_MAX && y < CARTE_MAX && faisceau[y][x]) c = COUL(255, 240, 150);
    else if (carte.theme == THEME_REFLETS && (ch == '/' || ch == '\\')) c = COUL(200, 230, 255);
    else if (carte.theme == THEME_REFLETS && (ch == '!' || ch == '0' || ch == '9')) c = COUL(250, 220, 90);
    else if (carte.theme == THEME_REFLETS && (ch == '\'' || ch == '"')) c = COUL(40, 30, 70);
    else if (est_mur(ch) || ch == '~') c = COUL(92, 86, 100);
    else if (est_sol(ch) || ch == 'O' || ch == 'R' || ch == 'x') c = COUL(170, 162, 150);
    else if (ch == 'k') c = COUL(170, 50, 60);
    else if (ch == 'A' || ch == 'a') c = COUL(40, 100, 56);
    else if (ch == 'F') c = COUL(80, 150, 220);
    else if (ch == 'd' || ch == 'g') c = COUL(150, 100, 60);
    else if (ch == 'G') c = COUL(70, 72, 86);
    else if (ch == 'Y') c = COUL(150, 110, 190);
    else if (ch == '=' || ch == ':') c = COUL(176, 124, 76);
    else if (ch == '@' || ch == '&') c = COUL(110, 200, 240);
    else if (ch == 'W' || ch == 'V') c = COUL(230, 220, 190);
    else if (ch == 'U' || ch == 'Z' || ch == 'I') c = COUL(60, 110, 140);
    else if (ch == '^') c = COUL(120, 50, 170);
    else if (strchr("LlTnrzvuo", ch)) c = COUL(120, 80, 110);
    else if (ch == 'C') c = COUL(96, 88, 112);
    else if (ch == 'B') c = COUL(160, 110, 240);
    else if (ch == 'D' || ch == 'K' || ch == 'H') c = COUL(140, 90, 50);
    else if (ch == 'c') c = COUL(220, 160, 60);
    else if (ch == 'S') c = COUL(90, 200, 250);
    else if (ch == 'e' || ch == 'X' || ch == 's') c = COUL(120, 90, 70);
    else if (ch == 'b' || ch == 'p') c = COUL(60, 70, 80);
    else if (interrupteur_indice(ch) >= 0)
        c = interrupteur_allume(ch) ? COUL(250, 210, 70) : COUL(130, 124, 136);
    else c = COUL(84, 164, 70);
    surf_rect(s, sx, sy, k, k, c);

    u16 point = 0;
    int i;
    if (x == joueur.gx && y == joueur.gy) point = COUL(64, 120, 240);
    else if (jumelle_ici() && x == jumeau.gx && y == jumeau.gy) point = COUL(70, 30, 130);      // v0.56
    else if (trio_qui(x, y) >= 0) point = trio_couleur(trio_qui(x, y));                              // v0.58
    else if (reve_en(x, y)) point = COUL(140, 220, 255);                                             // v0.57
    else if (pnj_en(x, y, &i)) point = COUL(250, 220, 60);
    else if (rencontre_en(x, y) >= 0)
        point = COUL(200, 80, 220);
    if (point) {
        if (k >= 5) {
            surf_rect(s, sx, sy, k, k, COUL(255, 255, 255));
            surf_rect(s, sx + 1, sy + 1, k - 2, k - 2, point);
        } else {
            surf_rect(s, sx, sy, k, k, point);
        }
    } else if (chemin.actif && chemin.nb > 0 && x == chemin.x[chemin.nb - 1]
               && y == chemin.y[chemin.nb - 1]) {
        surf_rect(s, sx + k / 2 - 1, sy + k / 2 - 1, 2, 2, COUL(255, 255, 255));
    }
}

static void dessiner_mini_carte(void)
{
    Surface *s = &ecran_bas;
    ui_panneau(s, MINI_ZONE_X - 6, MINI_ZONE_Y - 5, MINI_ZONE_W + 12, MINI_ZONE_H + 10,
               PANNEAU_SOMBRE);
    surf_rect(s, MINI_ZONE_X - 1, MINI_ZONE_Y - 1, MINI_ZONE_W + 2, MINI_ZONE_H + 2,
              COUL(10, 8, 18));
    int kx = MINI_ZONE_W / (carte.w ? carte.w : 1), ky = MINI_ZONE_H / (carte.h ? carte.h : 1);
    mini_case_px = kx < ky ? kx : ky;
    if (mini_case_px < 2) mini_case_px = 2;
    mini_x = MINI_ZONE_X + (MINI_ZONE_W - carte.w * mini_case_px) / 2;
    mini_y = MINI_ZONE_Y + (MINI_ZONE_H - carte.h * mini_case_px) / 2;
    for (int y = 0; y < carte.h; y++)
        for (int x = 0; x < carte.w; x++)
            mini_case(x, y);
}

static void dessiner_groupe(void)
{
    Surface *s = &ecran_bas;
    ui_panneau(s, 4, 140, 248, 50, PANNEAU_SOMBRE);
    u16 fond = ui_couleur_panneau(PANNEAU_SOMBRE);
    int n = nb_groupe + 1;
    int pas = 240 / n;
    if (pas > 40) pas = 40;
    int x0 = 4 + (248 - pas * n) / 2 + (pas - 24) / 2;
    for (int k = 0; k < n; k++) {
        Personnage p = k == 0 ? chef : groupe[k - 1];
        int x = x0 + k * pas;
        ui_portrait(s, x, 145, p, true);
        if (pas >= 36)
            texte_centre(s, x + 12, 171, perso_nom(p), k == 0 ? UI_OR : UI_TEXTE, fond, 1);
    }
}

static void toast(const char *msg)
{
    ui_degrade(&ecran_haut, 0, 4, ECRAN_L, 24, COUL(30, 24, 10), COUL(60, 44, 16));
    surf_rect(&ecran_haut, 0, 4, ECRAN_L, 1, UI_OR);
    surf_rect(&ecran_haut, 0, 27, ECRAN_L, 1, UI_OR);
    ui_texte_contour_centre(&ecran_haut, 128, 9, msg, UI_OR, COUL(10, 8, 18), 1);
    toast_duree = 150;
}

static const Bouton b_menu_console = { 4, 166, 80, 24, "Options", ICONE_AUCUNE };
static const Bouton b_menu_equipe = { 4, 140, 80, 24, "Équipe", ICONE_AUCUNE };
static const Bouton b_menu_journal = { 88, 140, 80, 24, "Journal", ICONE_AUCUNE };   // v0.42 : les souvenirs
static const Bouton b_menu_mondes = { 172, 140, 80, 24, "Mondes", ICONE_AUCUNE };   // v0.24
static const Bouton b_menu_titre = { 88, 166, 80, 24, "Titre", ICONE_AUCUNE };
static const Bouton b_menu_retour = { 172, 166, 80, 24, "Retour", ICONE_AUCUNE };
static const Bouton b_opt_musique = { 190, 42, 52, 26, "Régler", ICONE_AUCUNE }, b_opt_bruits = { 190, 88, 52, 26, "Régler", ICONE_AUCUNE };
static const Bouton b_opt_infos = { 4, 166, 120, 24, "Infos console", ICONE_AUCUNE };
static bool page_infos;             // v0.45 : le menu Options, puis les infos de la console
static bool menu_journal;
static int page_journal;
static bool menu_mondes;            // v0.24 : la carte des mondes est affichée
static int page_sac, sac_pages;   // v0.19 : le sac a plusieurs pages

// --- v0.17 : choix des 3 héros qui combattent ---------------------------------
static Personnage equipe_combat[3];
static int nb_equipe_combat;          // 0 : automatique (le chef + les 2 premiers)
static bool menu_equipe;
static const Bouton b_eq_valider = { 176, 162, 74, 26, "Valider", ICONE_AUCUNE };
static const Bouton b_eq_effacer = { 6, 162, 74, 26, "Effacer", ICONE_AUCUNE };

static const Bouton b_eq_forme = { 81, 162, 94, 26, "", ICONE_AUCUNE };

int exploration_groupe_complet(Personnage *out, int max);

// v0.44 : jusqu'à neuf héros en trois colonnes, puis cinq colonnes plus étroites
static Bouton tuile_membre(int i, int n)
{
    Bouton b = { 6 + (i % 3) * 82, 44 + (i / 3) * 38, 80, 36, "", 0 };
    if (n > 9) { b.x = 4 + (i % 5) * 50; b.y = 44 + (i / 5) * 58; b.w = 48; b.h = 56; }
    return b;
}

static int rang_equipe(Personnage p)
{
    for (int i = 0; i < nb_equipe_combat; i++) if (equipe_combat[i] == p) return i;
    return -1;
}

// v0.56 : Élina est blessée : elle nous accompagne, mais elle ne combat pas
static bool se_repose(Personnage p) { return (p == P_ANGEL_ANGE && drapeau("angel_bloque")) || (p == P_LEO && drapeau("leo_faible") && !drapeau("leo_gueri")) || (p == P_ELINA && drapeau("elina_blessee") && !drapeau("elina_guerie")) || (p == P_KAEL && drapeau("kael_blesse") && !drapeau("kael_gueri")); }      // v0.57 : Kaël aussi

static int angel_du_groupe(void)
{
    for (int k = 0; k < nb_groupe; k++) if (groupe[k] == P_ANGEL_ANGE || groupe[k] == P_ANGEL_DEMON) return k;
    return -1;
}

// Angel est une seule personne avec deux formes (sa fiche) : on choisit celle qui combat
static void angel_changer_forme(void)
{
    int k = angel_du_groupe();
    if (k < 0) return;
    if (drapeau("angel_bloque")) { SON(RATE); toast("Angel n'a plus assez d'énergie"); return; }      // v0.64
    Personnage a = groupe[k], b = a == P_ANGEL_ANGE ? P_ANGEL_DEMON : P_ANGEL_ANGE;
    equipe_devenir(a, b);
    groupe[k] = b;
    for (int i = 0; i < nb_equipe_combat; i++) if (equipe_combat[i] == a) equipe_combat[i] = b;
    if (b == P_ANGEL_DEMON) drapeau_lever("angel_demon"); else drapeau_baisser("angel_demon");
}

static void dessiner_menu_equipe(void)
{
    Surface *s = &ecran_bas;
    ui_fond(s);
    ui_entete(s, "Équipe de combat", COUL(170, 60, 80), COUL(90, 24, 44), true);
    texte_centre(s, 128, 28, "Choisis 3 héros : touche A, B puis X", UI_TEXTE, UI_FOND_HAUT, 1);
    Personnage tous[10];
    int n = exploration_groupe_complet(tous, 10);
    static const char *const L[3] = { "A", "B", "X" };
    for (int i = 0; i < n; i++) {
        Bouton b = tuile_membre(i, n);
        int r = rang_equipe(tous[i]);
        StylePanneau st = r >= 0 ? PANNEAU_ROUGE : PANNEAU_SOMBRE;
        ui_panneau(s, b.x, b.y, b.w, b.h, st);
        u16 fond = ui_couleur_panneau(st);
        char buf[16];
        if (se_repose(tous[i])) snprintf(buf, sizeof(buf), tous[i] == P_ANGEL_ANGE ? "Épuisé" : tous[i] == P_ELINA ? "Blessée" : "Blessé"); else      // v0.56
        snprintf(buf, sizeof(buf), "Nv %d", equipe_niveau(tous[i]));
        int lx = b.x + 60, ly = b.y + 18;
        if (n > 9) {
            ui_portrait(s, b.x + 12, b.y + 3, tous[i], false);
            ui_texte_contour_centre(s, b.x + 24, b.y + 27, perso_nom(tous[i]), UI_OR, COUL(10, 8, 18), 1);
            texte_centre(s, b.x + 24, b.y + 40, buf, UI_TEXTE_DOUX, fond, 1);
            lx = b.x + 31; ly = b.y + 2;
        } else {
            ui_portrait(s, b.x + 5, b.y + 6, tous[i], false);
            ui_texte_contour(s, b.x + 32, b.y + 4, perso_nom(tous[i]), UI_OR, COUL(10, 8, 18), 1);
            texte(s, b.x + 32, b.y + 20, buf, -1, UI_TEXTE_DOUX, fond, 1);
        }
        if (r >= 0) {
            surf_rect(s, lx, ly, 16, 14, COUL(250, 220, 90));
            texte_centre(s, lx + 8, ly + 1, L[r], COUL(30, 20, 10), COUL(250, 220, 90), 1);
        }
    }
    bouton_dessiner(s, &b_eq_effacer, false);
    bouton_dessiner(s, &b_eq_valider, false);
    int k = angel_du_groupe();
    if (k >= 0) {
        Bouton b = b_eq_forme;
        b.libelle = drapeau("angel_bloque") ? "Angel : bloqué" : groupe[k] == P_ANGEL_ANGE ? "Angel : ange" : "Angel : démon";
        bouton_dessiner(s, &b, false);
    }
}

static void toucher_menu_equipe(int x, int y)
{
    Personnage tous[10];
    int n = exploration_groupe_complet(tous, 10);
    if (bouton_touche(&b_eq_effacer, x, y)) { nb_equipe_combat = 0; dessiner_menu_equipe(); return; }
    if (bouton_touche(&b_eq_valider, x, y)) { menu_equipe = false; return; }
    if (angel_du_groupe() >= 0 && bouton_touche(&b_eq_forme, x, y)) { angel_changer_forme(); dessiner_menu_equipe(); return; }
    for (int i = 0; i < n; i++) {
        Bouton b = tuile_membre(i, n);
        if (!bouton_touche(&b, x, y)) continue;
        int r = rang_equipe(tous[i]);
        if (r < 0 && se_repose(tous[i])) { SON(RATE); return; }
        if (r >= 0) {
            for (int k = r; k < nb_equipe_combat - 1; k++) equipe_combat[k] = equipe_combat[k + 1];
            nb_equipe_combat--;
        } else if (nb_equipe_combat < 3) {
            equipe_combat[nb_equipe_combat++] = tous[i];
        }
        dessiner_menu_equipe();
        return;
    }
}

// v0.24 : la carte des huit mondes (image en haut, état de chaque monde en bas)
static void dessiner_menu_mondes(void)
{
    static const char *const NOMS_M[8] = { "Archipel de Brumevent", "Forêt de Cendrelune", "Cité des Reflets",
        "Vallée des Sources", "Forges de Basalte", "Plateau des Orages", "Bastion des Remparts",
        "Ruines du Sablier" };
    static const char *const VUS[8] = { "vu_brumevent", "vu_cendrelune", "vu_reflets", "vu_sources",
        "vu_basalte", "vu_orages", "vu_remparts", "vu_sablier" };
    static const int THEMES[8] = { THEME_BRUMEVENT, THEME_CENDRELUNE, THEME_REFLETS, THEME_SOURCES,
        THEME_BASALTE, THEME_ORAGES, THEME_REMPARTS, THEME_SABLIER };
    Surface *s = &ecran_bas;
    ui_fond(s);
    ui_entete(s, "Les huit mondes", COUL(150, 100, 50), COUL(80, 50, 24), true);
    ui_panneau(s, 6, 28, 244, 152, PANNEAU_SOMBRE);
    u16 fond = ui_couleur_panneau(PANNEAU_SOMBRE);
    int liberes = 0;
    for (int i = 0; i < 8; i++) {
        char anc[12], l[64];
        snprintf(anc, sizeof(anc), "ancre_%d", i + 1);
        bool libre = drapeau(anc), vu = drapeau(VUS[i]), ici = carte.theme == THEMES[i];
        liberes += libre;
        const char *etat = libre ? "libéré" : vu ? "en cours" : "???";
        snprintf(l, sizeof(l), "%d. %s", i + 1, vu || libre || ici ? NOMS_M[i] : "Monde inconnu");
        int y = 34 + i * 15;
        texte(s, 14, y, l, -1, ici ? UI_OR : UI_TEXTE, fond, 1);
        texte(s, 186, y, ici ? "ici" : etat, -1,
              ici ? UI_OR : libre ? COUL(140, 230, 150) : UI_TEXTE_DOUX, fond, 1);
    }
    char b[48];
    snprintf(b, sizeof(b), "Ancres détruites : %d / 8", liberes);
    texte(s, 14, 156, b, -1, UI_OR, fond, 1);
    texte(s, 14, 168, "Touche l'écran pour revenir.", -1, UI_TEXTE_DOUX, fond, 1);
}

// v0.42 : le journal, où l'on relit les souvenirs trouvés
#define JOURNAL_LIGNES 8
static bool souvenir_trouve(int i)
{
    char f[40];
    snprintf(f, sizeof(f), "sv_%s", SOUVENIRS[i].id);
    return drapeau(f);
}

static int souvenirs_trouves(void)
{
    int n = 0;
    for (int i = 0; i < NB_SOUVENIRS; i++) n += souvenir_trouve(i);
    return n;
}

static void dessiner_menu_journal(void)
{
    Surface *s = &ecran_bas;
    ui_fond(s);
    ui_entete(s, "Souvenirs", COUL(150, 110, 40), COUL(80, 56, 20), true);
    ui_panneau(s, 6, 26, 244, 138, PANNEAU_SOMBRE);
    u16 fond = ui_couleur_panneau(PANNEAU_SOMBRE);
    for (int k = 0; k < JOURNAL_LIGNES; k++) {
        int i = page_journal * JOURNAL_LIGNES + k;
        if (i >= NB_SOUVENIRS) break;
        char l[64];
        bool vu = souvenir_trouve(i);
        snprintf(l, sizeof(l), "%d. %s", i + 1, vu ? SOUVENIRS[i].titre : "…");
        texte(s, 16, 31 + k * 16, l, -1, vu ? UI_TEXTE : COUL(90, 96, 130), fond, 1);
    }
    char b[48];
    snprintf(b, sizeof(b), "Trouvés : %d / %d", souvenirs_trouves(), NB_SOUVENIRS);
    ui_texte_contour(s, 10, 172, b, UI_OR, COUL(10, 8, 18), 1);
    static const Bouton suite = { 134, 166, 56, 22, "Page", ICONE_AUCUNE }, retour = { 194, 166, 56, 22, "Retour", ICONE_AUCUNE };
    bouton_dessiner(s, &suite, false);
    bouton_dessiner(s, &retour, false);
}

static void dessiner_menu(void)
{
    Surface *s = &ecran_bas;
    if (menu_journal) {
        dessiner_menu_journal();
        return;
    }
    if (menu_mondes) {
        dessiner_menu_mondes();
        return;
    }
    if (menu_console) {
        if (page_infos) { infos_dessiner(s, "Touche l'écran pour revenir"); return; }
        static const char *const N[4] = { "coupé", "doux", "moyen", "fort" };
        ui_fond(s);
        ui_entete(s, "Options", COUL(70, 130, 120), COUL(30, 66, 62), true);
        ui_panneau(s, 6, 30, 244, 104, PANNEAU_SOMBRE);
        u16 fo = ui_couleur_panneau(PANNEAU_SOMBRE);
        for (int k = 0; k < 2; k++) {
            int v = k ? volume_bruits : volume_musique, y = 40 + k * 46;
            ui_texte_contour(s, 18, y + 8, k ? "Bruitages" : "Musique", UI_OR, COUL(10, 8, 18), 1);
            for (int j = 1; j <= 3; j++) surf_rect(s, 96 + j * 12, y + 22 - j * 5, 9, j * 5, j <= v ? COUL(250, 210, 90) : COUL(60, 66, 100));
            texte(s, 146, y + 8, N[v & 3], -1, UI_TEXTE, fo, 1);
            bouton_dessiner(s, k ? &b_opt_bruits : &b_opt_musique, false);
        }
        bouton_dessiner(s, &b_opt_infos, false);
        bouton_dessiner(s, &b_menu_retour, false);
        return;
    }
    if (menu_equipe) {
        dessiner_menu_equipe();
        return;
    }
    ui_fond(s);
    ui_entete(s, "Menu", COUL(70, 88, 176), COUL(36, 44, 104), true);
    ui_panneau(s, 6, 26, 244, 110, PANNEAU_SOMBRE);
    u16 fond = ui_couleur_panneau(PANNEAU_SOMBRE);
    ui_texte_contour(s, 16, 31, "Sac", UI_OR, COUL(10, 8, 18), 1);
    // v0.19 : les objets identiques sont regroupés (« Thé d'argent x3 »), 10 par page ;
    // toucher la liste montre la page suivante
    int n = sac_nb(), nb_types = 0;
    if (n == 0)
        texte(s, 16, 47, "(vide)", -1, UI_TEXTE_DOUX, fond, 1);
    for (int i = 0; i < n; i++) {
        bool deja = false;
        for (int j = 0; j < i && !deja; j++) deja = !strcmp(sac_objet(j), sac_objet(i));
        if (deja) continue;
        int k = nb_types++ - page_sac * 10;
        if (k < 0 || k >= 10) continue;
        int nb = 0;
        for (int j = 0; j < n; j++) nb += !strcmp(sac_objet(j), sac_objet(i));
        char l[56];
        if (nb > 1) snprintf(l, sizeof(l), "%s x%d", sac_objet(i), nb);
        else snprintf(l, sizeof(l), "%s", sac_objet(i));
        texte(s, 16 + (k / 5) * 118, 47 + (k % 5) * 14, l, -1, UI_TEXTE, fond, 1);
    }
    sac_pages = (nb_types + 9) / 10;
    if (sac_pages > 1) {
        char p[32];
        snprintf(p, sizeof(p), "page %d/%d", page_sac + 1, sac_pages);
        texte(s, 190, 31, p, -1, UI_TEXTE_DOUX, fond, 1);
    }
    int passages, coffres;
    carte_compter_secrets(&passages, &coffres);
    int vus_p = 0, vus_c = 0;
    for (int i = 0; i < drapeaux_nb(); i++) {
        if (!strncmp(drapeau_n(i), "secret_", 7)) vus_p++;
        if (!strncmp(drapeau_n(i), "coffre_", 7)) vus_c++;
    }
    char buf[64];
    snprintf(buf, sizeof(buf), "Passages secrets : %d/%d", vus_p, passages);
    texte(s, 14, 119, buf, -1, UI_TEXTE_DOUX, fond, 1);
    snprintf(buf, sizeof(buf), "Coffres : %d/%d", vus_c, coffres);
    texte(s, 158, 119, buf, -1, UI_TEXTE_DOUX, fond, 1);
    bouton_dessiner(s, &b_menu_console, false);
    bouton_dessiner(s, &b_menu_equipe, false);
    bouton_dessiner(s, &b_menu_journal, false);
    bouton_dessiner(s, &b_menu_mondes, false);
    bouton_dessiner(s, &b_menu_titre, false);
    bouton_dessiner(s, &b_menu_retour, false);
}

// Clavier : 3 x 4 touches
static Bouton touche_clavier(int i)
{
    static const char *const L[12] = { "1", "2", "3", "4", "5", "6", "7", "8", "9",
                                       "Effacer", "0", "Valider" };
    Bouton b = { 30 + (i % 3) * 66, 66 + (i / 3) * 31, 62, 28, L[i], ICONE_AUCUNE };
    return b;
}

static void dessiner_clavier(void)
{
    Surface *s = &ecran_bas;
    ui_fond(s);
    ui_entete(s, "Serrure à code", COUL(40, 140, 100), COUL(20, 70, 50), true);
    int lg = strlen(clavier.porte->code);
    for (int i = 0; i < lg; i++) {
        int x = 128 - lg * 14 + i * 28;
        ui_panneau(s, x, 30, 24, 30, PANNEAU_CLAIR);
        if (i < clavier.n) {
            char c[2] = { clavier.saisie[i], 0 };
            ui_texte_contour_centre(s, x + 12, 34, c, COUL(60, 40, 20), COUL(250, 240, 220), 1);
        }
    }
    for (int i = 0; i < 12; i++) {
        Bouton b = touche_clavier(i);
        bouton_dessiner(s, &b, false);
    }
}

static void dessiner_panneau(void)
{
    Surface *s = &ecran_bas;
    if (generique_actif()) {
        generique_dessiner();
        return;
    }
    if (recit_actif()) {
        recit_dessiner();
        return;
    }
    if (melodie_active()) {
        melodie_dessiner();
        return;
    }
    if (constel_active()) {
        constel_dessiner();
        return;
    }
    if (forger_active()) {
        forger_dessiner();
        return;
    }
    if (temoin_actif()) {
        temoin_dessiner();
        return;
    }
    if (coeur_actif()) { coeur_dessiner(); return; }
    if (choix.actif) {
        dessiner_choix();
        return;
    }
    if (clavier.actif) {
        dessiner_clavier();
        return;
    }
    if (panneau_infos) {
        dessiner_menu();
        return;
    }
    ui_fond(s);
    ui_entete(s, "Exploration", COUL(70, 88, 176), COUL(36, 44, 104), true);
    dessiner_mini_carte();
    if (regle_ici()) {                         // v0.60
        bouton_dessiner(s, &b_agir3, false);
        bouton_dessiner(s, &b_regle, true);
        bouton_dessiner(s, &b_infos3, false);
    } else if (trio_ici()) {                   // v0.58
        Personnage p = trio.p[(trio.cur + 1) % trio.n];
        bouton_dessiner(s, &b_agir3, false);
        bouton_dessiner(s, &b_trio[p == P_SETH_ELEVE ? 0 : p == P_ANGEL_ELEVE ? 1 : 2], true);
        bouton_dessiner(s, &b_infos3, false);
    } else if (reves_ici()) {                  // v0.57
        bouton_dessiner(s, &b_agir3, false);
        bouton_dessiner(s, reve.nb >= carte.reves_max ? &b_reve_2 : &b_reve_1, true);
        bouton_dessiner(s, &b_infos3, false);
    } else if (epoques_ici()) {                // v0.55
        bouton_dessiner(s, &b_agir3, false);
        bouton_dessiner(s, drapeau("epoque_passe") ? &b_epoque_2 : &b_epoque_1, true);
        bouton_dessiner(s, &b_infos3, false);
    } else {
        bouton_dessiner(s, &b_agir, false);
        bouton_dessiner(s, &b_infos, false);
    }
    dessiner_groupe();
    if (flamme.pas > 0) flamme_afficher();
    pesee_afficher();
    suivre_afficher();                      // v0.64
}

static void dessiner_banniere(void)
{
    if (banniere <= 0)
        return;
    ui_degrade(&ecran_haut, 0, 150, ECRAN_L, 36, COUL(10, 10, 24), COUL(30, 30, 60));
    surf_rect(&ecran_haut, 0, 150, ECRAN_L, 1, UI_OR);
    surf_rect(&ecran_haut, 0, 185, ECRAN_L, 1, UI_OR);
    // nom trop long pour l'écran : on garde la partie après « — »
    const char *lieu = carte.lieu;
    if (texte_largeur(lieu, 1 << 30) > 244) {
        const char *tiret = strstr(lieu, "\xE2\x80\x94");
        if (tiret) { lieu = tiret + 3; while (*lieu == ' ') lieu++; }
    }
    ui_texte_contour_centre(&ecran_haut, 128, 154, lieu, UI_OR, COUL(10, 8, 18), 1);
    ui_texte_contour_centre(&ecran_haut, 128, 169, "Touche la mini-carte pour te déplacer",
                            UI_TEXTE, COUL(10, 8, 18), 1);
}

// ===========================================================================
// Personnages à l'écran
// ===========================================================================
static int image_de(int dir, bool bouge, int phase, bool *miroir)
{
    *miroir = (dir == GAUCHE);
    int vue = dir == HAUT ? VUE_DOS : dir == BAS ? VUE_FACE : VUE_PROFIL;
    return vue + pose_animee(bouge, anim, phase, vue);
}

static void mettre_a_jour_camera(void)
{
    int w = carte.w * 16, h = carte.h * 16;
    int cx = joueur.px + 8 - 128, cy = joueur.py - 96;
    if (jumelle_ici()) {                          // v0.56 : on montre les deux, tant que le chef reste à l'écran
        cx = (joueur.px + jumeau.px) / 2 + 8 - 128; cy = (joueur.py + jumeau.py) / 2 - 96;
        if (cy > joueur.py - 48) cy = joueur.py - 48;
        if (cy < joueur.py - 160) cy = joueur.py - 160;
    }
    if (w <= 256) cx = (w - 256) / 2;
    else { if (cx < 0) cx = 0; if (cx > w - 256) cx = w - 256; }
    if (h <= 192) cy = (h - 192) / 2;
    else { if (cy < 0) cy = 0; if (cy > h - 192) cy = h - 192; }
    cam_x = cx;
    cam_y = cy;
    int sx = 0, sy = 0;
    if (secousse > 0) {
        sx = (secousse % 4 < 2) ? 2 : -2;
        sy = (secousse % 6 < 3) ? 1 : -1;
    }
    camera(cam_x + sx, cam_y + sy);
#ifdef __3DS__
    vue_joueur(joueur.px, joueur.py);         // les murs s'abaissent devant lui
    switch (carte.theme) {                    // dehors, le ciel suit la lumière ; sous la mer, sous la terre ou dans l'espace, il n'y en a pas
    case THEME_ABYSSES: case THEME_MINE: case THEME_GEOLE: case THEME_LABO: case THEME_ROUAGES: case THEME_ETOILES: case THEME_AMES: case THEME_FORGE: case THEME_CIEL: case THEME_CHATEAU: vue_ciel(0); break;
    case THEME_BLANCHE: case THEME_SEUIL: vue_ciel(2); break;
    default: vue_ciel(carte.exterieur ? 1 : 0);
    }
#endif
}

// ---------------------------------------------------------------------------
// Bulles d'émotion (« ! », « ? »...) avec un petit saut de surprise
// ---------------------------------------------------------------------------
typedef struct { int image, t; } Emotion;
#define EMOTION_DUREE 80
static Emotion emo_joueur, emo_groupe[MAX_GROUPE], emo_pnj[CARTE_MAX_PNJ];

static void emotions_effacer(void)
{
    memset(&emo_joueur, 0, sizeof(emo_joueur));
    memset(emo_groupe, 0, sizeof(emo_groupe));
    memset(emo_pnj, 0, sizeof(emo_pnj));
}

static void emotion_avancer(Emotion *e)
{
    if (e->t > 0) e->t--;
}

// À appeler juste après perso_ajouter() du personnage concerné
static void dessiner_emotion(Emotion *e, int emplacement, Personnage p, int pieds_x, int pieds_y)
{
    int id = 10 + emplacement;
    if (e->t <= 0) {
        sprite_cacher(id);
        return;
    }
    int age = EMOTION_DUREE - e->t;
    bool surprise = e->image == BULLE_EXCLAMATION || e->image == BULLE_QUESTION;
    static const s8 SAUT[10] = { 2, 4, 5, 6, 6, 5, 4, 3, 1, 0 };
    if (surprise && age < 10)
        perso_saut(SAUT[age]);
    // la bulle apparaît en rebondissant, puis reste immobile
    static const s8 REBOND[8] = { -6, -3, -1, 1, 2, 1, 0, 0 };
    int dy = age < 8 ? REBOND[age] : 0;
    int img = e->image;
    if (age < 4 && e->image == BULLE_EXCLAMATION) img = BULLE_EXCLAMATION_GRANDE;
    if (age < 4 && e->image == BULLE_QUESTION) img = BULLE_QUESTION_GRANDE;
    if (e->t < 6 && (e->t & 1)) {        // disparition en clignotant
        sprite_cacher(id);
        return;
    }
    int h = gfx_personnages_hauteur[p];
    bulle(id, pieds_x + 2, pieds_y - h - 15 + dy, img);
}

static int emotion_image(const char *n)
{
    if (!strcmp(n, "!") || !strcmp(n, "exclamation")) return BULLE_EXCLAMATION;
    if (!strcmp(n, "?") || !strcmp(n, "question")) return BULLE_QUESTION;
    if (!strcmp(n, "...") || !strcmp(n, "\xE2\x80\xA6") || !strcmp(n, "points")) return BULLE_POINTS;
    if (!strcmp(n, "\xE2\x99\xAA") || !strcmp(n, "note")) return BULLE_NOTE;
    if (!strcmp(n, "colere") || !strcmp(n, "col\xC3\xA8re")) return BULLE_COLERE;
    if (!strcmp(n, "sueur")) return BULLE_SUEUR;
    return -1;
}

// Personnage désigné par un nom de script : joueur, identifiant de pnj, P_LEO ou « Léo »
static Emotion *emotion_de(const char *id)
{
    if (!strcmp(id, "joueur")) return &emo_joueur;
    for (int i = 0; i < carte.nb_pnj; i++)
        if (!strcmp(carte.pnj[i].id, id)) return &emo_pnj[i];
    int p = carte_perso_par_nom(id);
    if (p < 0) p = ui_perso_par_nom(id);
    if (p < 0) return NULL;
    if ((Personnage)p == chef) return &emo_joueur;
    for (int k = 0; k < nb_groupe; k++)
        if (groupe[k] == (Personnage)p) return &emo_groupe[k];
    return NULL;
}

static int perso_de(const char *id)
{
    if (!strcmp(id, "joueur")) return chef;
    for (int i = 0; i < carte.nb_pnj; i++)
        if (!strcmp(carte.pnj[i].id, id)) return carte.pnj[i].perso;
    int p = carte_perso_par_nom(id);
    return p >= 0 ? p : ui_perso_par_nom(id);
}

// ---------------------------------------------------------------------------
// Ambiance : particules (poussière dans la lumière, lucioles, pétales, âmes) et
// lumière du lieu selon l'heure réelle (extérieurs)
// ---------------------------------------------------------------------------
#define NB_PART 10
#define PART_ID 26                    // sprites 26 à 35
typedef struct { int x, y, vx, vy, vie, age; } PartAmb;
static PartAmb parts[NB_PART];
static int amb_type, amb_heure = -1;
static u32 amb_graine = 777;

static int amb_hasard(int n)
{
    amb_graine = amb_graine * 1103515245 + 12345;
    return (int)((amb_graine >> 16) % (u32)n);
}

static int heure_reelle(void)
{
    time_t t = time(NULL);
    struct tm *tm = localtime(&t);
    return tm ? tm->tm_hour : 12;
}

// v0.42 : la lumière du lieu, nuancée par la « teinte » de la carte
static void lumiere_carte(int r, int g, int b)
{
    int *t = carte.teinte;
    if (t[0] > 0) { r = r * t[0] / 100; g = g * t[1] / 100; b = b * t[2] / 100; }
    lumiere_lieu(r > 256 ? 256 : r, g > 256 ? 256 : g, b > 256 ? 256 : b);
}

// Choix de l'ambiance et de la lumière du lieu (à l'arrivée, puis chaque minute)
static void ambiance_choisir(void)
{
    int h = heure_reelle();
    amb_heure = h;
    if (carte.theme == THEME_CENDRELUNE && !drapeau("ancre_2")) {
        lumiere_carte(150, 150, 210);                                // la nuit qui ne finit pas
    } else if (!strncmp(carte.nom, "epi_", 4)) {                     // v0.67 : l'épilogue
        const char *q = carte.nom + 4;
        if (!strcmp(q, "rue")) lumiere_carte(206, 210, 226);
        else if (!strcmp(q, "mere")) lumiere_carte(214, 206, 206);
        else if (!strcmp(q, "diner")) lumiere_carte(150, 140, 196);
        else if (!strcmp(q, "nuit")) lumiere_carte(150, 132, 158);
        else if (!strcmp(q, "cachette")) lumiere_carte(256, 226, 180);
        else lumiere_carte(256, 246, 224);
    } else if (!strcmp(carte.nom, "manoir_hall") && drapeau("fg_retour") && !drapeau("c4_fini")) {
        lumiere_carte(116, 112, 158);                                // v0.53 : une seule lampe est restée allumée
    } else if (carte.theme == THEME_RIVAGE) {     // v0.66 : le soleil, le fond de la mer, la nuit, et le matin
        const char *q = carte.nom + 4;
        if (!strcmp(q, "f_seuil") || !strcmp(q, "f_horizon") || !strcmp(q, "f_maree_4") || !strcmp(q, "f_plaine")) lumiere_carte(226, 232, 250);
        else if (!strncmp(q, "f_", 2)) lumiere_carte(232, 234, 246);
        else if (!strcmp(q, "gare") || !strcmp(q, "chemin_gare") || !strcmp(q, "soir_mer")) lumiere_carte(256, 196, 160);
        else if (!strcmp(q, "soiree") || !strcmp(q, "salon_soir")) lumiere_carte(250, 212, 172);
        else if (!strcmp(q, "nuit") || !strcmp(q, "etage")) lumiere_carte(190, 170, 196);
        else if (!strcmp(q, "aube") || !strcmp(q, "chambre_aube") || !strcmp(q, "marches") || !strcmp(q, "depart")) lumiere_carte(206, 208, 236);
        else if (!strcmp(q, "greve_aube") || !strcmp(q, "barque")) lumiere_carte(246, 220, 216);
        else lumiere_carte(256, 252, 240);
    } else if (carte.theme == THEME_BLANCHE) {    // v0.65 : un plein jour sans ombres ; une nuit ; puis un soir, avec
        if (!strncmp(carte.nom, "bla_dedans", 10)) lumiere_lieu(256, 256, 256);
        else if (!strcmp(carte.nom, "bla_cabane")) lumiere_carte(226, 186, 160);
        else if (!strcmp(carte.nom, "bla_soir")) lumiere_carte(166, 164, 220);
        else if (!strcmp(carte.nom, "bla_neige") || !strcmp(carte.nom, "bla_hameau_soir")) lumiere_carte(238, 208, 206);
        else if (!strcmp(carte.nom, "bla_sortie")) lumiere_carte(256, 244, 222);
        else lumiere_carte(248, 252, 256);
    } else if (carte.theme == THEME_THEATRE) {    // v0.64 : le soir, la nuit, le lendemain, le petit matin
        if (strstr("|thc_couloir_nuit|thc_infirmerie|thc_couture|thc_dessous|thc_fosse|thc_trappe|", carte.nom)) lumiere_carte(156, 150, 206);
        else if (!strcmp(carte.nom, "thc_toit")) lumiere_carte(164, 172, 232);
        else if (!strcmp(carte.nom, "thc_loge")) lumiere_carte(236, 206, 190);
        else if (!strcmp(carte.nom, "thc_cintres") || !strcmp(carte.nom, "thc_grenier")) lumiere_carte(206, 196, 220);
        else if (!strcmp(carte.nom, "thc_perron")) lumiere_carte(232, 238, 256);
        else if (!strcmp(carte.nom, "thc_route") || !strcmp(carte.nom, "thc_parvis")) lumiere_carte(246, 220, 220);
        else lumiere_carte(256, 236, 216);
    } else if (carte.theme == THEME_PAQUEBOT) {   // v0.63 : un jour sans fin, une nuit, puis le troisième jour
        if (strstr("|pqt_penchee|pqt_chaloupes|pqt_bagages|pqt_cale_3|pqt_tordue|pqt_arbre|pqt_helice|", carte.nom)) lumiere_carte(150, 150, 206);
        else if (!strcmp(carte.nom, "pqt_poupe")) lumiere_carte(206, 196, 222);
        else if (!strcmp(carte.nom, "pqt_pont_nuit") || !strcmp(carte.nom, "pqt_adieu")) lumiere_carte(158, 170, 228);
        else if (!strcmp(carte.nom, "pqt_gala")) lumiere_carte(256, 232, 196);
        else if (!strcmp(carte.nom, "pqt_machines") || !strcmp(carte.nom, "pqt_cale_1") || !strcmp(carte.nom, "pqt_cale_2")) lumiere_carte(224, 204, 192);
        else if (!strcmp(carte.nom, "pqt_matin") || !strcmp(carte.nom, "pqt_escale")) lumiere_carte(248, 240, 232);
        else lumiere_carte(256, 250, 240);
    } else if (carte.theme == THEME_FETE) {   // v0.62 : un soir qui n'en finit pas, puis le bal, puis le matin
        if (strstr("|fet_mois_vide|fet_semaine_vide|fet_piste_3|fet_jour_sans_nom|fet_trou|", carte.nom) && !drapeau("ft_fini")) lumiere_carte(206, 210, 226);
        else if (!strcmp(carte.nom, "fet_silence") || !strcmp(carte.nom, "fet_ombres") || !strcmp(carte.nom, "fet_balcon")) lumiere_carte(166, 172, 226);
        else if (!strcmp(carte.nom, "fet_grand_bal")) lumiere_carte(256, 226, 190);
        else if (!strcmp(carte.nom, "fet_parade") || !strcmp(carte.nom, "fet_quai_nuit")) lumiere_carte(256, 240, 222);
        else lumiere_carte(240, 214, 214);
    } else if (TRIBUNAL(carte.theme) || !strncmp(carte.nom, "gtr_", 4)) { // v0.61 : la veille est dorée, le procès est clair, puis le noir, puis le matin
        static const char *const NUIT[] = { "gtr_nuit", "gtr_toit", "gtr_loge_angel", "gtr_depot", "gtr_allees", "gtr_procedure", "gtr_casier", "gtr_chapelle", NULL };
        static const char *const SOIR[] = { "gtr_terrasse", "gtr_maison", NULL };
        bool n = false, s = false;
        for (int k = 0; NUIT[k]; k++) n |= !strcmp(carte.nom, NUIT[k]);
        for (int k = 0; SOIR[k]; k++) s |= !strcmp(carte.nom, SOIR[k]);
        if (s) lumiere_carte(256, 214, 176);
        else if (drapeau("gt_fini")) lumiere_carte(256, 240, 214);
        else if (!strncmp(carte.nom, "gtr_souv_", 9)) lumiere_carte(166, 146, 214);
        else if (!strcmp(carte.nom, "gtr_coupole")) lumiere_carte(170, 140, 206);
        else if (drapeau("gt_souffle") && carte.theme == THEME_PESEE) lumiere_carte(196, 180, 232);
        else if (drapeau("gt_souffle")) lumiere_carte(134, 118, 190);
        else if (n) lumiere_carte(150, 158, 216);
        else if (!strcmp(carte.nom, "gtr_chambre_2")) lumiere_carte(164, 156, 200);
        else if (!strcmp(carte.nom, "gtr_chambre_4")) lumiere_carte(256, 220, 170);
        else lumiere_carte(250, 240, 232);
    } else if (carte.theme == THEME_SANSLOI) { // v0.60 : un ciel bas ; puis il se lève
        if (drapeau("ts_fini")) lumiere_carte(256, 244, 224);
        else if (!strcmp(carte.nom, "tsl_tempete")) lumiere_carte(170, 172, 214);
        else if (!strcmp(carte.nom, "tsl_plaisir")) lumiere_carte(226, 180, 150);
        else lumiere_carte(240, 218, 208);
    } else if (carte.theme == THEME_LAMPES) { // v0.59 : la nuit de la montagne ; dedans, le noir ; puis toutes les lampes
        static const char *const DEDANS[] = { "mtl_tunnel", "mtl_croisee", "mtl_etais", "mtl_casques", "mtl_glaces", "mtl_plafond", "mtl_puits", "mtl_longue", "mtl_eboulis", "mtl_crochet", "mtl_rochers", "mtl_tenu", NULL };
        static const char *const NOIR[] = { "mtl_noir", "mtl_main", NULL };
        bool d = false, n = false;
        for (int k = 0; DEDANS[k]; k++) d |= !strcmp(carte.nom, DEDANS[k]);
        for (int k = 0; NOIR[k]; k++) n |= !strcmp(carte.nom, NOIR[k]);
        if (drapeau("mt_fini")) lumiere_carte(256, 232, 196);
        else if (n) lumiere_carte(118, 104, 176);
        else if (d) lumiere_carte(196, 176, 190);
        else lumiere_carte(176, 190, 236);
    } else if (carte.theme == THEME_JADIS) {  // v0.58 : hier est doré ; aujourd'hui est un peu gris ; la nuit est bleue
        static const struct { const char *n; u8 c; } J_[] = {
            { "jad_grille", 1 }, { "jad_hall_present", 1 }, { "jad_classe_present", 1 }, { "jad_aile_fermee", 2 }, { "jad_chambre_12", 1 },
            { "jad_dortoir_nuit", 3 }, { "jad_rondes", 3 }, { "jad_passage_balais", 2 }, { "jad_grenier", 2 }, { "jad_cloches", 3 }, { "jad_toits", 3 }, { "jad_reserve", 2 }, { "jad_retenue", 4 }, { "jad_salle_ronde", 5 }, { "jad_lac", 4 },
            { "jad_miroirs", 2 }, { "jad_sous_sols", 2 }, { "jad_caves", 2 }, { "jad_racines", 5 }, { "jad_salle_respire", 5 }, { "jad_trois_heures", 3 }, { "jad_couloir_bat", 5 }, { "jad_au_bout", 5 }, { "jad_grille_soir", 4 },
            { "jad_lit_vide", 1 }, { "jad_banc", 1 }, { "jad_passage_deux", 2 }, { "jad_refectoire_soir", 4 }, { "jad_vingt_deux", 3 }, { "jad_galerie", 3 }, { "jad_attente", 1 }, { "jad_conseil", 1 }, { "jad_grille_fermee", 1 }, { "jad_croisee", 4 } };
        int q = 0;
        for (unsigned k = 0; k < sizeof(J_) / sizeof(J_[0]); k++) if (!strcmp(carte.nom, J_[k].n)) q = J_[k].c;
        if (q == 1) lumiere_carte(206, 212, 230);
        else if (q == 2) lumiere_carte(176, 168, 206);
        else if (q == 3) lumiere_carte(128, 144, 216);
        else if (q == 4) lumiere_carte(256, 206, 168);
        else if (q == 5) lumiere_carte(220, 140, 156);
        else lumiere_carte(256, 246, 222);
    } else if (carte.theme == THEME_SONGE) {  // v0.57 : la maison est chaude ; le rêve est violet
        static const char *const MAISON_[] = { "sng_allee", "sng_hameau", "sng_hall", "sng_cuisine", "sng_salon", "sng_jardin_moutons", "sng_sablerie", "sng_dortoir", "sng_chambre", "sng_matin", "sng_chemin_reveil", NULL };
        bool maison = false;
        for (int k = 0; MAISON_[k]; k++) maison |= !strcmp(carte.nom, MAISON_[k]);
        if (!maison) { if (!strcmp(carte.nom, "sng_grenier") || !strcmp(carte.nom, "sng_ciel_cousu")) lumiere_carte(230, 220, 256); else lumiere_carte(186, 146, 236); }
        else if (drapeau("so_fini") || !strcmp(carte.nom, "sng_matin")) lumiere_carte(256, 244, 224);
        else lumiere_carte(206, 194, 232);
    } else if (carte.theme == THEME_MIDI) {   // v0.56 : trop de lumière ; puis enfin un soir
        static const char *const BAS_[] = { "omb_puits_clair", "omb_dessous", "omb_jumelle_1", "omb_talons", "omb_garde_robe", "omb_refuge", "omb_theatre", "omb_jumelle_2", "omb_gouffre", "omb_remontee", "omb_fond_du_puits", NULL };
        bool dessous = false;
        for (int k = 0; BAS_[k]; k++) dessous |= !strcmp(carte.nom, BAS_[k]);
        if (dessous) lumiere_carte(150, 140, 214);
        else if (drapeau("qo_fini") || !strcmp(carte.nom, "omb_place_soir")) lumiere_carte(256, 214, 186);
        else if (drapeau("qo_lampe")) lumiere_carte(136, 146, 214);
        else lumiere_carte(256, 254, 244);
    } else if (carte.theme == THEME_AMES) {   // v0.55 : ce jour-là, tout est bleu, comme un vieux rêve
        if (carte.epoques_id[0] && drapeau("epoque_passe")) lumiere_carte(140, 190, 256);
        else if (drapeau("pa_registre")) lumiere_carte(256, 246, 236);
        else lumiere_carte(226, 228, 250);
    } else if (carte.theme == THEME_FORGE) {  // v0.53 : le feu ; puis plus de feu ; puis le matin
        if (drapeau("seth_mort")) lumiere_carte(142, 158, 212);
        else lumiere_carte(256, 244, 226);
    } else if (carte.theme == THEME_CIEL) {   // v0.52 : plus une constellation brille, plus il fait clair
        int n = drapeau("constel_lanterne") + drapeau("constel_cerfvolant") + drapeau("constel_cle") + drapeau("constel_livre") + drapeau("constel_epee");
        if (!strncmp(carte.nom, "forge_", 6)) {                            // v0.53 : après Seth
            if (!drapeau("fg_fourchette")) lumiere_carte(150, 162, 214);
            else if (!strcmp(carte.nom, "forge_ciel_fourchette")) lumiere_carte(206, 206, 246);
            else lumiere_carte(262, 232, 224);                             // le matin
        } else if (drapeau("fo_eclipse_vaincue")) lumiere_carte(262, 250, 236);
        else if (!strcmp(carte.nom, "astre_escalier_lune") || !strcmp(carte.nom, "astre_face_claire") || !strcmp(carte.nom, "astre_cratere") || !strcmp(carte.nom, "astre_jardin_poussiere"))
            lumiere_carte(282, 282, 214);                                  // la lune : de la poussière d'argent
        else if (!strcmp(carte.nom, "astre_face_cachee") || !strcmp(carte.nom, "astre_dernier_quartier")) lumiere_carte(176, 178, 168);
        else if (!strcmp(carte.nom, "astre_pont_aurore")) lumiere_carte(206, 286, 236);
        else lumiere_carte(204 + n * 9, 204 + n * 9, 244 + n * 2);
    } else if (carte.theme == THEME_LAME) {   // v0.51 : un matin de fer, puis la trêve, puis les étoiles
        if (!strcmp(carte.nom, "lame_escalier_etoiles") || !strcmp(carte.nom, "lame_seuil_forge")) lumiere_carte(168, 172, 236);
        else if (drapeau("lm_melee_vaincue")) lumiere_carte(256, 246, 226);
        else lumiere_carte(222, 220, 230);
    } else if (carte.theme == THEME_RONCE) {  // v0.50 : un après-midi arrêté, puis le réveil
        if (drapeau("ro_mere_vaincue")) lumiere_carte(256, 250, 238);
        else lumiere_carte(236, 206, 232);
    } else if (carte.theme == THEME_ECHO) {   // v0.49 : une aube qui commence sans finir, puis le vrai matin
        if (drapeau("ec_vacarme_vaincu")) lumiere_carte(256, 250, 236);
        else lumiere_carte(246, 214, 222);
    } else if (carte.theme == THEME_BAMBOU) { // v0.48 : une pluie du soir, puis la nuit des lanternes
        int n = 0; char q[16];
        for (int k = 1; k <= 5; k++) { snprintf(q, sizeof(q), "bb_lanterne_%d", k); n += drapeau(q); }
        if (!strcmp(carte.nom, "bambou_mer_brume") && !drapeau("bb_brume_vaincue")) lumiere_carte(178, 184, 214);
        else if (drapeau("bb_fini")) lumiere_carte(250, 246, 236);
        else if (drapeau("bb_brume_vaincue")) lumiere_carte(170, 158, 212);
        else lumiere_carte(196 + n * 8, 208 + n * 5, 220);
    } else if (carte.theme == THEME_MINE) {   // v0.47 : la ville s'éclaire avec chaque grande lampe
        int n = drapeau("mi_lampe_1") + drapeau("mi_lampe_2") + drapeau("mi_lampe_3");
        if (drapeau("xavier_mort")) lumiere_carte(176, 182, 214);
        else lumiere_carte(190 + n * 20, 186 + n * 17, 214);
    } else if (carte.theme == THEME_LIVRES && carte.exterieur) {
        if (drapeau("li_fini")) lumiere_carte(256, 244, 220);
        else lumiere_carte(222, 206, 236);                          // v0.46 : une lumière de fin de soirée
    } else if (carte.theme == THEME_MASQUES && carte.exterieur) {
        if (drapeau("mq_fini")) lumiere_carte(256, 226, 206);        // le jour se lève enfin
        else lumiere_carte(196, 190, 246);                          // v0.45 : une nuit de carnaval
    } else if (carte.theme == THEME_MOISSON && carte.exterieur) {
        if (drapeau("mo_fini")) lumiere_carte(256, 250, 240);        // le lendemain, enfin
        else lumiere_carte(256, 226, 178);                          // v0.44 : un soir d'automne qui dure
    } else if (carte.theme == THEME_GEOLE) {
        lumiere_carte(236, 226, 256);                               // v0.43 : la lueur violette de la Geôle
    } else if (carte.theme == THEME_ETOILES) {
        lumiere_carte(170, 170, 235);                                // v0.33 : la nuit éternelle
    } else if (carte.theme == THEME_CANYON && carte.exterieur && !drapeau("cy_fini")) {
        lumiere_carte(225, 200, 180);                                // v0.41 : la poussière que le vent fait tourner
    } else if (carte.theme == THEME_JUNGLE && carte.exterieur && !drapeau("jg_fini")) {
        lumiere_carte(200, 190, 170);                                // v0.40 : la jungle qui se fane
    } else if (carte.theme == THEME_LUCIOLES && carte.exterieur && !drapeau("lc_fini")) {
        lumiere_carte(150, 170, 180);                                // v0.39 : le marais sans ses lucioles
    } else if (carte.theme == THEME_GLACE && carte.exterieur && !drapeau("gl_fini")) {
        lumiere_carte(206, 218, 240);                                // v0.37 : la brume de glace
    } else if (carte.theme == THEME_LABO) {
        lumiere_carte(235, 250, 240);                                // la lumière des laboratoires
    } else if (carte.theme == THEME_CHATEAU) {
        lumiere_carte(220, 205, 240);                                // le château de Nox
    } else if (carte.theme == THEME_SABLIER && carte.exterieur && !drapeau("ancre_8")) {
        lumiere_carte(236, 214, 170);                                // un après-midi figé
    } else if (carte.theme == THEME_REMPARTS && carte.exterieur && !drapeau("ancre_7")) {
        lumiere_carte(170, 164, 196);                                // le ciel du siège
    } else if (carte.theme == THEME_ORAGES && carte.exterieur && !drapeau("ancre_6")) {
        lumiere_carte(176, 172, 206);                                // l'orage sans pluie
    } else if (carte.theme == THEME_BASALTE && carte.exterieur && !drapeau("ancre_5")) {
        lumiere_carte(190, 198, 222);                                // une montagne qui a froid
    } else if (carte.theme == THEME_SOURCES && carte.exterieur && !drapeau("ancre_4")) {
        lumiere_carte(206, 212, 204);                                // une vallée grise et fanée
    } else if (carte.theme == THEME_REFLETS && carte.exterieur && !drapeau("ancre_3")) {
        lumiere_carte(214, 218, 246);                                // une ville pâle, sans ombres
    } else if (carte.exterieur) {
        if (h >= 21 || h < 5)       lumiere_carte(120, 136, 200);   // nuit
        else if (h < 7)             lumiere_carte(220, 196, 214);   // aube
        else if (h < 17)            lumiere_carte(256, 256, 256);   // jour
        else if (h < 19)            lumiere_carte(256, 214, 176);   // fin d'après-midi
        else                        lumiere_carte(186, 156, 206);   // crépuscule
    } else {
        lumiere_carte(256, 256, 256);
    }
    amb_type = carte.ambiance;
    if (amb_type == AMB_AUTO) {
        if (carte.exterieur)
            amb_type = (h >= 19 || h < 6) ? AMB_LUCIOLES : AMB_PETALES;
        else
            amb_type = carte.theme == THEME_ECOLE ? AMB_POUSSIERE : AMB_AMES;
    }
    memset(parts, 0, sizeof(parts));
}

static void ambiance_maj(void)
{
    if (anim % 1800 == 0 && heure_reelle() != amb_heure)
        ambiance_choisir();
    for (int i = 0; i < NB_PART; i++) {
        PartAmb *p = &parts[i];
        if (p->age >= p->vie) {
            sprite_cacher(PART_ID + i);
            if (amb_type == AMB_AUCUNE || amb_hasard(30))
                continue;
            // naissance dans le champ de la caméra
            p->x = (cam_x + amb_hasard(256)) << 8;
            p->y = (cam_y + amb_hasard(192)) << 8;
            p->age = 0;
            p->vie = 160 + amb_hasard(200);
            switch (amb_type) {
            case AMB_POUSSIERE: p->vx = 20 + amb_hasard(30); p->vy = amb_hasard(20) - 10; break;
            case AMB_LUCIOLES: p->vx = amb_hasard(80) - 40; p->vy = amb_hasard(60) - 30; break;
            case AMB_PETALES:
                p->x = (cam_x + amb_hasard(256) - 40) << 8;
                p->y = (cam_y - 8) << 8;
                p->vx = 60 + amb_hasard(60); p->vy = 70 + amb_hasard(50); p->vie = 400;
                break;
            case AMB_AMES: p->vx = amb_hasard(30) - 15; p->vy = -(30 + amb_hasard(30)); break;
            case AMB_NEIGE:                                    // v0.37 : flocons qui tombent
                p->x = (cam_x + amb_hasard(256)) << 8;
                p->y = (cam_y - 8) << 8;
                p->vx = amb_hasard(40) - 20; p->vy = 60 + amb_hasard(50); p->vie = 400;
                break;
            case AMB_PLUIE:                                    // v0.48 : une pluie fine
                p->x = (cam_x + amb_hasard(290)) << 8;
                p->y = (cam_y - 8) << 8;
                p->vx = -160; p->vy = 900 + amb_hasard(300); p->vie = 300;
                break;
            case AMB_VENT:                                     // v0.41 : poussière emportée par le vent
                p->x = (cam_x - 8) << 8;
                p->vx = 420 + amb_hasard(300); p->vy = amb_hasard(60) - 30; p->vie = 300;
                break;
            }
            continue;
        }
        p->age++;
        p->x += p->vx;
        p->y += p->vy;
        if (amb_type == AMB_LUCIOLES && p->age % 40 == 0) {   // vol hésitant
            p->vx = amb_hasard(80) - 40;
            p->vy = amb_hasard(60) - 30;
        }
        if (amb_type == AMB_PETALES || amb_type == AMB_NEIGE)  // balancement
            p->x += ((p->age / 20) % 2) ? 40 : -40;
        int sx = (p->x >> 8) - cam_x - 8, sy = (p->y >> 8) - cam_y - 8;
        if (sx < -16 || sx > 256 || sy < -16 || sy > 192) {
            p->age = p->vie;
            continue;
        }
        // apparition / disparition en clignotant ; les lucioles s'allument et s'éteignent
        bool visible = true;
        if (p->age < 10 || p->vie - p->age < 10) visible = p->age & 1;
        if (amb_type == AMB_LUCIOLES && (p->age / 25) % 3 == 2) visible = false;
        if (!visible) {
            sprite_cacher(PART_ID + i);
            continue;
        }
        if (amb_type == AMB_PLUIE) { sprite16_devant(PART_ID + i, sx, sy, S16_GOUTTE, false); continue; }
        static const int IMG[] = { 0, 0, PART_IMG_POUSSIERE, PART_IMG_LUCIOLE, PART_IMG_PETALE,
                                   PART_IMG_AME, PART_IMG_POUSSIERE, PART_IMG_POUSSIERE };
        bulle(PART_ID + i, sx, sy, IMG[amb_type]);
    }
}

// Les personnages qui attendent jettent parfois un coup d'œil à gauche et à droite
static Direction regard_oisif(int i, Direction d)
{
    if (script.actif || d != BAS || pnj[i].pas > 0)
        return d;
    int t = (anim + i * 97) % 420;
    if (t >= 330 && t < 360) return GAUCHE;
    if (t >= 375 && t < 400) return DROITE;
    return d;
}

// Mise en scène (v0.13) : cacher les suiveurs, ou aussi le chef (la caméra le suit
// toujours : on le place au centre de la scène).
static bool suiveurs_caches, chef_cache;

static void dessiner_sprites(void)
{
    bool miroir;
    persos_debut();
    int emp = 0;
    bool bouge = joueur.pas > 0;
    int img = image_de(joueur.dir, bouge, 0, &miroir);
    if (chef_cache) {
        sprite_cacher(10 + emp);
    } else {
        perso_ajouter(emp, chef, img, joueur.px + 8 - cam_x, joueur.py + 15 - cam_y, miroir);
        dessiner_emotion(&emo_joueur, emp, chef, joueur.px + 8 - cam_x, joueur.py + 15 - cam_y);
    }
    emp++;

    for (int k = 0; k < nb_groupe; k++) {
        if (trio_ici()) {                                                // v0.58 : l'ami attend là où on l'a laissé
            int q = k < trio.cur ? k : k + 1;
            img = image_de(trio.a[q].dir, false, k + 1, &miroir);
            perso_ajouter(emp, trio.p[q], img, trio.a[q].px + 8 - cam_x, trio.a[q].py + 15 - cam_y, miroir);
            emp++;
            continue;
        }
        if (suiveurs_caches || wagon.roule || danse_ici() || roulis_ici() || suivre_ici() || ombres_ici() || marees_ici()) { sprite_cacher(10 + emp); emp++; continue; }
        int i = (histo_tete - (k + 1) * ECART_SUIVEURS + HISTO * 2) % HISTO;
        img = image_de(histo[i].dir, bouge, k + 1, &miroir);
        perso_ajouter(emp, groupe[k], img, histo[i].x + 8 - cam_x, histo[i].y + 15 - cam_y,
                      miroir);
        dessiner_emotion(&emo_groupe[k], emp, groupe[k], histo[i].x + 8 - cam_x,
                         histo[i].y + 15 - cam_y);
        emp++;
    }
    if (jumelle_ici() && emp < PERSO_EMPLACEMENTS) {                     // v0.56
        img = image_de(jumeau.dir, jumeau.pas > 0, 3, &miroir);
        perso_ajouter(emp++, P_OMBRE, img, jumeau.px + 8 - cam_x, jumeau.py + 15 - cam_y, miroir);
    }
    if (reves_ici()) {                                                   // v0.57 : ils n'ont pas d'ombre : ce sont des rêves
        persos_ombre(false);
        for (int k = 0; k < reve.nb && emp < PERSO_EMPLACEMENTS; k++) {
            img = image_de(reve.a[k].dir, reve.a[k].pas > 0, 4 + k, &miroir);
            perso_ajouter(emp++, chef, img, reve.a[k].px + 8 - cam_x, reve.a[k].py + 15 - cam_y, miroir);
        }
    }
    persos_ombre(carte.theme != THEME_MIDI || drapeau("qo_fini"));       // v0.56 : les gens d'ici n'ont plus d'ombre
    for (int i = 0; i < carte.nb_pnj && emp < PERSO_EMPLACEMENTS; i++) {
        if (!pnj[i].visible) { sprite_cacher(10 + emp); emp++; continue; }
        img = image_de(regard_oisif(i, pnj[i].dir), pnj[i].pas > 0, i + 9, &miroir);
        perso_ajouter(emp, carte.pnj[i].perso, img, pnj[i].px + 8 - cam_x,
                      pnj[i].py + 15 - cam_y, miroir);
        dessiner_emotion(&emo_pnj[i], emp, carte.pnj[i].perso, pnj[i].px + 8 - cam_x,
                         pnj[i].py + 15 - cam_y);
        emp++;
    }
    persos_ombre(true);
    for (; emp < PERSO_EMPLACEMENTS; emp++)
        sprite_cacher(10 + emp);
    persos_fin();
    // v0.45 : le masque du chef (sprite 8, devant lui)
    if (masque_porte && !chef_cache && joueur.dir != HAUT) {
        int dx = joueur.dir == GAUCHE ? -1 : joueur.dir == DROITE ? 1 : 0, haut = chef == P_XAVIER ? 46 : 39;
        sprite16_devant(8, joueur.px + dx - cam_x, joueur.py + 15 - haut - cam_y, S16_MASQUE + (masque_porte - 1) * 2 + (joueur.dir != BAS), joueur.dir == GAUCHE);
    } else if (carte.nb_quais) {             // v0.47 : le wagonnet, devant celui qui est dedans
        bool cote = wagon.dir == GAUCHE || wagon.dir == DROITE;
        int k = wagon.roule ? wagon.pas : 0;
        sprite16_devant(8, wagon.x * 16 + RAIL_D[wagon.dir][0] * k - cam_x, wagon.y * 16 + RAIL_D[wagon.dir][1] * k + 2 - (wagon.roule && k % 8 < 4) - cam_y, S16_WAGON + cote, false);
    } else if (flamme.pas > 0) {             // v0.48 : la flamme, au-dessus de celui qui la porte
        int haut = (chef == P_XAVIER ? 66 : 59) + (anim / 12 % 4 == 1), img = S16_FLAMME + (flamme.pas * 3 <= carte.flamme_pas ? 2 : 0) + anim / 8 % 2;
        sprite16_devant(8, joueur.px - cam_x, joueur.py + 15 - haut - cam_y, img, false);
    } else if (carte.egare_id[0]) {          // v0.51 : la grande épée à lire, au milieu de la plaine
        char g = carte.egare_suite[egare * 2];
        sprite16_grand(8, EGARE_X * 16 + 8 - cam_x, EGARE_Y * 16 + 8 - cam_y, S16_EPEE + (g == 'R' ? 1 : g == 'C' ? 2 : 0), sens_indice(carte.egare_suite[egare * 2 + 1]));
    } else sprite_cacher(8);

    // v0.42 : les souvenirs, une étoile qui flotte (sprites 0 et 1)
    for (int k = 0; k < 2; k++) {
        if (k < carte.nb_souvenirs && carte.souvenirs[k].x >= 0) {
            static const s8 FLOTTE[8] = { 0, -1, -2, -3, -3, -2, -1, 0 };
            sprite16(k, carte.souvenirs[k].x * 16 - cam_x, carte.souvenirs[k].y * 16 - cam_y - 2 + FLOTTE[(anim / 8) % 8],
                     S16_SOUVENIR + (anim / 12) % 2, false);
        } else {
            sprite_cacher(k);
        }
    }
    for (int k = 0; k < 6; k++) {
        if (k < carte.nb_rencontres && rencontre_vivante[k])
            sprite16(2 + k, carte.rencontres[k].x * 16 - cam_x, carte.rencontres[k].y * 16 - cam_y,
                     rencontre_image[k] + ((anim + k * 13) / 18) % 2, false);
        else
            sprite_cacher(2 + k);
    }
}

// ===========================================================================
// Chargement des cartes
// ===========================================================================
static void historique_remplir(void)
{
    for (int i = 0; i < HISTO; i++) {
        histo[i].x = joueur.px;
        histo[i].y = joueur.py;
        histo[i].dir = joueur.dir;
    }
    histo_tete = 0;
}

// Fondu au noir entre deux lieux
static int fondu_sortie, fondu_entree;
#define FONDU_LIEU 10
static char prochaine_carte[NOM_MAX], prochaine_entree[NOM_MAX];

static void changer_carte(const char *nom, const char *entree)
{
    if (trio_ici()) { trio.pret = false; trio_ranger(); }      // v0.58
    if (masque_porte) masque_mettre(0);                 // v0.45 : on rend son masque en sortant
    snprintf(prochaine_carte, sizeof(prochaine_carte), "%s", nom);
    snprintf(prochaine_entree, sizeof(prochaine_entree), "%s", entree);
    fondu_sortie = FONDU_LIEU;
    chemin.actif = false;
}

// Maison d'Angel : Angel se cache dans une cachette tirée au hasard au début de
// chaque session (0 = pas encore tirée, -1 = trouvé pendant cette session).
static int cachette_session;
static char indices_vus[24][NOM_MAX];   // lieux où l'indice a déjà été donné
static int nb_indices_vus;

static bool cachette_indice(void)
{
    if (carte.cachettes_total <= 0 || drapeau("maison_angel_trouve")) return false;
    if (cachette_session == 0) cachette_session = 1 + rand() % carte.cachettes_total;
    if (cachette_session < 0) return false;
    bool ici = false;
    for (int i = 0; i < carte.nb_objets; i++)
        if (carte.objets[i].type == OBJ_CACHETTE && carte.objets[i].num == cachette_session)
            ici = true;
    if (!ici) return false;
    for (int i = 0; i < nb_indices_vus; i++)
        if (!strcmp(indices_vus[i], carte.nom)) return false;
    if (nb_indices_vus < 24)
        snprintf(indices_vus[nb_indices_vus++], NOM_MAX, "%s", carte.nom);
    return true;
}

static void cachette_nouvelle_session(void)
{
    suiveurs_caches = chef_cache = false;
    cachette_session = 0;
    nb_indices_vus = 0;
}

// v0.47 : le wagonnet attend au bout de voie le plus proche du groupe
static void wagon_placer(void)
{
    rail_etats = 0;                                    // v0.47 : le wagonnet attend au bout de voie le plus proche
    wagon.roule = false;
    wagon.dir = BAS;
    for (int i = 0, mieux = 9999; i < carte.nb_quais; i++) {
        int e = abs(carte.quais[i].x - joueur.gx) + abs(carte.quais[i].y - joueur.gy);
        if (e < mieux) { mieux = e; wagon.x = carte.quais[i].x; wagon.y = carte.quais[i].y; }
    }
}

// ---------------------------------------------------------------------------
// v0.48 : les lanternes des Monts des Bambous (la même règle est dans outils/flamme.py)
// ---------------------------------------------------------------------------
static void brume_chasser(int k)
{
    int r = carte.lanternes[k].rayon, lx = carte.lanternes[k].x, ly = carte.lanternes[k].y;
    for (int y = ly - r; y <= ly + r; y++)
        for (int x = lx - r; x <= lx + r; x++)
            if (case_de(x, y) == '%' && (x - lx) * (x - lx) + (y - ly) * (y - ly) <= r * r) { changer_case(x, y, ','); mini_case(x, y); }
}

static void flamme_nom(char *f, int n) { snprintf(f, n, "flamme_%s", carte.flamme_id); }

static void flamme_charger(void)
{
    flamme.pas = 0;
    if (!carte.flamme_id[0]) return;
    char f[NOM_MAX]; flamme_nom(f, sizeof(f));
    if (!drapeau(f)) return;
    for (int y = 0; y < carte.h; y++)            // déjà allumées : plus de brume
        for (int x = 0; x < carte.w; x++) if (carte.grille[y][x] == '%') carte.grille[y][x] = ',';
    for (int k = 0; k < carte.nb_lanternes; k++) carte.grille[carte.lanternes[k].y][carte.lanternes[k].x] = 'o';
}

static void flamme_prendre(void)
{
    flamme.pas = carte.flamme_pas + 1;       // elle s'éteint au pas d'après
    char m[48]; snprintf(m, sizeof(m), "Une flamme ! Elle tiendra %d pas", carte.flamme_pas);
    toast(m); SON(ELAN);
    flamme_afficher();
}

static bool flamme_toucher(int x, int y)
{
    if (!carte.flamme_id[0]) return false;
    char f[NOM_MAX]; flamme_nom(f, sizeof(f));
    if (drapeau(f)) return false;
    for (int k = 0; k < carte.nb_foyers; k++) if (carte.foyers[k].x == x && carte.foyers[k].y == y) { flamme_prendre(); return true; }
    for (int k = 0; k < carte.nb_lanternes; k++) {
        if (carte.lanternes[k].x != x || carte.lanternes[k].y != y) continue;
        if (case_de(x, y) == 'o') { flamme_prendre(); return true; }
        if (flamme.pas <= 0) { toast("Il faut une flamme"); return true; }
        changer_case(x, y, 'o'); mini_case(x, y);
        brume_chasser(k);
        flamme.pas = carte.flamme_pas + 1;       // la lanterne redonne une flamme neuve
        int restent = 0;
        for (int i = 0; i < carte.nb_lanternes; i++) restent += case_de(carte.lanternes[i].x, carte.lanternes[i].y) != 'o';
        SON(REUSSI);
        if (!restent) {
            flamme.pas = 0; chemin.actif = false;
            drapeau_lever(f);
            script_lancer(carte.flamme_evenement);
            return true;
        }
        flamme_afficher();
        char m[48]; snprintf(m, sizeof(m), restent > 1 ? "Encore %d lanternes" : "Encore une lanterne", restent);
        toast(m);
        return true;
    }
    return false;
}

// Les pas qui restent, dans l'en-tête de l'écran tactile
static void flamme_afficher(void)
{
    if (panneau_infos || dialogue_actif()) return;
    Surface *s = &ecran_bas;
    ui_degrade(s, 106, 1, 90, 20, COUL(69, 86, 173), COUL(38, 46, 108));
    if (flamme.pas <= 0) return;
    char m[24]; snprintf(m, sizeof(m), "Flamme : %d", flamme.pas - 1);
    ui_texte_contour(s, 108, 4, m, flamme.pas * 3 <= carte.flamme_pas ? COUL(255, 130, 90) : COUL(255, 220, 120), COUL(10, 10, 20), 1);
}

// Un pas de plus : la pluie, sauf sous un toit (« m »)
static void flamme_avancer(void)
{
    if (flamme.pas <= 0 || case_de(joueur.gx, joueur.gy) == 'm') return;
    flamme.pas--; flamme_afficher();
    if (flamme.pas > 0) return;
    toast("La pluie a éteint la flamme"); SON(RATE);
}

// v0.49 : les colonnes du Vallon des Échos. Une pierre qui sonne fait bouger toutes celles de sa couleur.
static const char COL_PIERRE[] = "_$*", COL_HAUT[] = "();", COL_BAS[] = "+CP";

static bool colonnes_actives(void)
{
    if (!carte.colonnes_id[0]) return false;
    char f[NOM_MAX]; snprintf(f, sizeof(f), "colonnes_%s", carte.colonnes_id);
    return !drapeau(f);
}

static void colonnes_charger(void)               // déjà résolu : tout reste baissé
{
    if (!carte.colonnes_id[0] || colonnes_actives()) return;
    for (int y = 0; y < carte.h; y++)
        for (int x = 0; x < carte.w; x++)
            for (int k = 0; k < 3; k++) if (carte.grille[y][x] == COL_HAUT[k]) carte.grille[y][x] = COL_BAS[k];
}

// v0.50 : les roses du Royaume des Ronces. Les pétales ouvrent les ronces de leur couleur, le pot referme celles de la sienne.
static bool rose_toucher(int x, int y)
{
    static const char ROSES[] = "_$*&@^"; static const u8 OF[6][2] = { { 0, 1 }, { 0, 2 }, { 1, 0 }, { 1, 2 }, { 2, 0 }, { 2, 1 } };
    char c = case_de(x, y);
    if (!carte.colonnes_id[0] || !c || !strchr(ROSES, c)) return false;
    int o = OF[strchr(ROSES, c) - ROSES][0], f = OF[strchr(ROSES, c) - ROSES][1];
    SON(BLE);
    if (!colonnes_actives()) return true;
    bool bouge = false;
    for (int j = 0; j < carte.h; j++)
        for (int i = 0; i < carte.w; i++) {
            char q = carte.grille[j][i];
            if (q == COL_HAUT[o]) { changer_case(i, j, COL_BAS[o]); mini_case(i, j); bouge = true; }
            else if (q == COL_BAS[f] && !(i == joueur.gx && j == joueur.gy)) { changer_case(i, j, COL_HAUT[f]); mini_case(i, j); bouge = true; }
        }
    static const char *const N[3] = { "rouges", "jaunes", "bleues" };
    char m[56];
    if (bouge) snprintf(m, sizeof(m), "Ronces %s ouvertes, %s fermées", N[o], N[f]); else snprintf(m, sizeof(m), "Rien ne bouge");
    toast(m);
    return true;
}

static bool pierre_sonner(int x, int y)
{
    if (carte.theme == THEME_RONCE) return rose_toucher(x, y);
    char c = case_de(x, y);
    if (!carte.colonnes_id[0] || !c || !strchr(COL_PIERRE, c)) return false;
    int k = strchr(COL_PIERRE, c) - COL_PIERRE;
    if (carte.theme == THEME_FORGE) { SON(RAIL); } else melodie_note(k == 0 ? 0 : k == 1 ? 2 : 4);      // v0.53 : une vanne
    cinematique_secousse(6);
    if (!colonnes_actives()) return true;
    for (int j = 0; j < carte.h; j++)
        for (int i = 0; i < carte.w; i++) {
            char q = carte.grille[j][i];
            if (q == COL_HAUT[k]) { changer_case(i, j, COL_BAS[k]); mini_case(i, j); }
            else if (q == COL_BAS[k] && !(i == joueur.gx && j == joueur.gy)) { changer_case(i, j, COL_HAUT[k]); mini_case(i, j); }
        }
    return true;
}

// ---------------------------------------------------------------------------
// v0.58 : les amis se séparent. On passe de l'un à l'autre ; chacun traverse ce que lui seul peut traverser, et une porte
// reste ouverte tant qu'un ami est sur la dalle de sa couleur. Il faut se retrouver, tous, au même endroit.
// ---------------------------------------------------------------------------
static bool trio_ici(void)
{
    if (!carte.trio_id[0] || !trio.pret) return false;
    char f[NOM_MAX]; snprintf(f, sizeof(f), "trio_%s", carte.trio_id);
    return !drapeau(f);
}

static int trio_qui(int x, int y)                                        // l'ami arrêté là (pas celui qu'on dirige), ou -1
{
    if (!trio_ici()) return -1;
    for (int k = 0; k < trio.n; k++) if (k != trio.cur && trio.a[k].gx == x && trio.a[k].gy == y) return k;
    return -1;
}

static u16 trio_couleur(int k) { return trio.p[k] == P_SETH_ELEVE ? COUL(240, 120, 60) : trio.p[k] == P_ANGEL_ELEVE ? COUL(240, 50, 90) : COUL(220, 214, 240); }

static void trio_ranger(void)                                            // Seth repasse devant, les autres derrière
{
    int s = -1;
    for (int k = 0; k < nb_groupe; k++) if (groupe[k] == P_SETH_ELEVE) s = k;
    if (s >= 0) { groupe[s] = chef; chef = P_SETH_ELEVE; }
    for (int k = 0; k + 1 < nb_groupe; k++) if (groupe[k] == P_NOX_ELEVE && groupe[k + 1] == P_ANGEL_ELEVE) { groupe[k] = P_ANGEL_ELEVE; groupe[k + 1] = P_NOX_ELEVE; }
}

static void trio_portes(void)
{
    static const char FERME[] = "();", OUVERT[] = "+CP";
    bool on[3] = { false, false, false }, bouge = false;
    for (int k = 0; k < trio.n; k++) {
        char c = k == trio.cur ? case_de(joueur.gx, joueur.gy) : case_de(trio.a[k].gx, trio.a[k].gy);
        if (c >= '1' && c <= '3') on[c - '1'] = true;
    }
    for (int y = 0; y < carte.h; y++)
        for (int x = 0; x < carte.w; x++)
            for (int k = 0; k < 3; k++) {
                char q = carte.grille[y][x];
                if (q == FERME[k] && on[k]) { changer_case(x, y, OUVERT[k]); mini_case(x, y); bouge = true; }
                else if (q == OUVERT[k] && !on[k] && !(x == joueur.gx && y == joueur.gy) && trio_qui(x, y) < 0) { changer_case(x, y, FERME[k]); mini_case(x, y); bouge = true; }
            }
    if (bouge) SON(PORTE);
}

static void trio_charger(void)
{
    memset(&trio, 0, sizeof(trio));
    if (!carte.trio_id[0]) return;
    trio_ranger();
    char f[NOM_MAX]; snprintf(f, sizeof(f), "trio_%s", carte.trio_id);
    if (drapeau(f)) {
        for (int y = 0; y < carte.h; y++)
            for (int x = 0; x < carte.w; x++) if (strchr("();", carte.grille[y][x]) && carte.grille[y][x]) carte.grille[y][x] = 'm';
        return;
    }
    static const s8 D[3] = { 0, -1, 1 };
    trio.n = 1 + (nb_groupe > 2 ? 2 : nb_groupe);
    for (int k = 0; k < trio.n; k++) {
        trio.p[k] = k ? groupe[k - 1] : chef;
        Acteur *a = &trio.a[k];
        a->gx = carte.trio_x + D[k]; a->gy = carte.trio_y; a->px = a->gx * 16; a->py = a->gy * 16; a->dir = HAUT;
    }
    joueur.gx = carte.trio_x; joueur.gy = carte.trio_y; joueur.px = joueur.gx * 16; joueur.py = joueur.gy * 16; joueur.dir = HAUT; joueur.pas = joueur.a_parcourir = 0;
    trio.pret = true;
}

static void trio_passer(int k)
{
    if (!trio_ici() || joueur.pas > 0 || k == trio.cur || k < 0 || k >= trio.n) return;
    trio.a[trio.cur] = joueur;
    trio.cur = k;
    joueur = trio.a[k];
    int j = 0;
    chef = trio.p[k];
    for (int q = 0; q < trio.n; q++) if (q != k) groupe[j++] = trio.p[q];
    chemin.actif = false;
    historique_remplir();
    SON(CLIC);
    dessiner_panneau();
}

static void trio_arrivee(void)
{
    trio_portes();
    for (int k = 0; k < trio.n; k++) {
        const Acteur *a = k == trio.cur ? &joueur : &trio.a[k];
        if (a->gx < carte.trio_x0 || a->gx > carte.trio_x1 || a->gy < carte.trio_y0 || a->gy > carte.trio_y1) return;
    }
    char f[NOM_MAX]; snprintf(f, sizeof(f), "trio_%s", carte.trio_id);
    drapeau_lever(f);
    trio.pret = false;
    trio_ranger();
    for (int y = 0; y < carte.h; y++)
        for (int x = 0; x < carte.w; x++) if (strchr("();+CP", carte.grille[y][x]) && carte.grille[y][x]) changer_case(x, y, 'm');
    chemin.actif = false;
    historique_remplir();
    SON(PARFAIT);
    dessiner_panneau();
    script_lancer(carte.trio_ev);
}

// v0.58 : on entre dans le carnet, on en ressort. Le groupe d'aujourd'hui est gardé dans des drapeaux (jg_RANG_PERSO).
static void jadis_entrer(void)
{
    if (drapeau("jadis")) return;
    char f[NOM_MAX]; int niv = equipe_niveau(chef);
    snprintf(f, sizeof(f), "jg_0_%d", (int)chef); drapeau_lever(f);
    for (int k = 0; k < nb_groupe; k++) { snprintf(f, sizeof(f), "jg_%d_%d", k + 1, (int)groupe[k]); drapeau_lever(f); if (equipe_niveau(groupe[k]) > niv) niv = equipe_niveau(groupe[k]); }
    drapeau_lever("jadis");
    chef = P_SETH_ELEVE; groupe[0] = P_ANGEL_ELEVE; groupe[1] = P_NOX_ELEVE; nb_groupe = 2; nb_equipe_combat = 0;
    equipe_rattraper(P_SETH_ELEVE, niv); equipe_rattraper(P_ANGEL_ELEVE, niv); equipe_rattraper(P_NOX_ELEVE, niv);
    equipe_soigner_tout();
}

static void groupe_rendre(int niv)
{
    char f[NOM_MAX];
    nb_groupe = 0; nb_equipe_combat = 0; chef = P_SOREN;
    for (int r = 0; r <= MAX_GROUPE; r++)
        for (int p = 0; p < PERSO_NB; p++) {
            snprintf(f, sizeof(f), "jg_%d_%d", r, p);
            if (!drapeau(f)) continue;
            drapeau_baisser(f);
            equipe_rattraper((Personnage)p, niv);                        // l'expérience d'autrefois n'est pas perdue
            if (r == 0) chef = (Personnage)p; else if (nb_groupe < MAX_GROUPE) groupe[nb_groupe++] = (Personnage)p;
        }
    equipe_soigner_tout();
}

static void jadis_sortir(void)
{
    if (!drapeau("jadis")) return;
    groupe_rendre(equipe_niveau(P_SETH_ELEVE));
    drapeau_baisser("jadis");
}

// ---------------------------------------------------------------------------
// v0.57 : « Se rendormir » : on repart du début du rêve, et celui qu'on était refait les mêmes pas, en même temps que nous.
// Un rideau s'ouvre tant que quelqu'un est sur le coussin de sa couleur.
// ---------------------------------------------------------------------------
static bool reves_ici(void)
{
    if (!carte.reves_id[0]) return false;
    char f[NOM_MAX]; snprintf(f, sizeof(f), "reves_%s", carte.reves_id);
    return !drapeau(f);
}

static bool reve_en(int x, int y)
{
    if (!reves_ici()) return false;
    for (int k = 0; k < reve.nb; k++) if (reve.a[k].gx == x && reve.a[k].gy == y) return true;
    return false;
}

static void reve_rideaux(void)
{
    static const char FERME[] = "();", OUVERT[] = "+CP";
    bool on[3] = { false, false, false };
    char c = case_de(joueur.gx, joueur.gy);
    if (c >= '1' && c <= '3') on[c - '1'] = true;
    for (int k = 0; k < reve.nb; k++) { c = case_de(reve.a[k].gx, reve.a[k].gy); if (c >= '1' && c <= '3') on[c - '1'] = true; }
    bool bouge = false;
    for (int y = 0; y < carte.h; y++)
        for (int x = 0; x < carte.w; x++)
            for (int k = 0; k < 3; k++) {
                char q = carte.grille[y][x];
                if (q == FERME[k] && on[k]) { changer_case(x, y, OUVERT[k]); mini_case(x, y); bouge = true; }
                else if (q == OUVERT[k] && !on[k] && !(x == joueur.gx && y == joueur.gy)) { changer_case(x, y, FERME[k]); mini_case(x, y); bouge = true; }
            }
    if (bouge) SON(PORTE);
}

static void reves_charger(void)
{
    memset(&reve, 0, sizeof(reve));
    if (!carte.reves_id[0] || reves_ici()) return;
    for (int y = 0; y < carte.h; y++)
        for (int x = 0; x < carte.w; x++) if (strchr("();", carte.grille[y][x]) && carte.grille[y][x]) carte.grille[y][x] = 'm';
}

static void reve_pas(Direction d)
{
    if (!reves_ici()) return;
    if (reve.nc < REVE_PAS) reve.cours[reve.nc++] = d;
    for (int k = 0; k < reve.nb; k++) {
        if (reve.t >= reve.n[k]) continue;
        Acteur *a = &reve.a[k]; int ax = a->gx, ay = a->gy, x, y;
        a->dir = (Direction)reve.pas[k][reve.t];
        voisin(ax, ay, a->dir, &x, &y);
        a->gx = x; a->gy = y; a->pas = 16;
        mini_case(ax, ay); mini_case(x, y);
    }
    reve.t++;
}

static void reve_rendormir(void)
{
    if (!reves_ici() || joueur.pas > 0) return;
    chemin.actif = false;
    if (reve.nb >= carte.reves_max) reve.nb = 0;                    // on oublie tout
    else if (reve.nc == 0) { SON(RATE); toast("Marche d'abord un peu"); return; }
    else { memcpy(reve.pas[reve.nb], reve.cours, sizeof(reve.cours)); reve.n[reve.nb++] = reve.nc; }
    reve.nc = reve.t = 0;
    for (int k = 0; k < reve.nb; k++) {
        Acteur *a = &reve.a[k]; memset(a, 0, sizeof(*a));
        a->gx = carte.reves_x; a->gy = carte.reves_y; a->px = a->gx * 16; a->py = a->gy * 16; a->dir = HAUT;
    }
    joueur.gx = carte.reves_x; joueur.gy = carte.reves_y; joueur.px = joueur.gx * 16; joueur.py = joueur.gy * 16; joueur.dir = HAUT; joueur.a_parcourir = 0;
    historique_remplir();
    reve_rideaux();
    SON(SOUVENIR);
    fondu_entree = 14;
    dessiner_panneau();
    char m[48];
    if (reve.nb) { snprintf(m, sizeof(m), "Celui d'avant refait ses pas (%d / %d)", reve.nb, carte.reves_max); toast(m); } else toast("Le rêve recommence à zéro");
}

// ---------------------------------------------------------------------------
// v0.56 : l'ombre jumelle : elle fait les mêmes pas que nous, en miroir ; un mur l'arrête, pas nous.
// ---------------------------------------------------------------------------
static bool jumelle_ici(void)
{
    if (!carte.jumelle_id[0]) return false;
    char f[NOM_MAX]; snprintf(f, sizeof(f), "jumelle_%s", carte.jumelle_id);
    return !drapeau(f);
}

static void jumelle_charger(void)
{
    memset(&jumeau, 0, sizeof(jumeau));
    jumeau.gx = carte.jumelle_x; jumeau.gy = carte.jumelle_y; jumeau.px = jumeau.gx * 16; jumeau.py = jumeau.gy * 16; jumeau.dir = HAUT;
}

static void jumelle_pas(Direction d)
{
    if (!jumelle_ici()) return;
    int x, y;
    jumeau.dir = d == GAUCHE ? DROITE : d == DROITE ? GAUCHE : d;
    voisin(jumeau.gx, jumeau.gy, jumeau.dir, &x, &y);
    if (bloquant(x, y) || case_de(x, y) == 'P') return;
    int ax = jumeau.gx, ay = jumeau.gy;
    jumeau.gx = x; jumeau.gy = y; jumeau.pas = 16;
    mini_case(ax, ay); mini_case(x, y);
}

static bool jumelle_arrivee(void)
{
    if (!jumelle_ici() || case_de(joueur.gx, joueur.gy) != 'P') return false;
    if (case_de(jumeau.gx, jumeau.gy) != 'C') return false;
    char f[NOM_MAX]; snprintf(f, sizeof(f), "jumelle_%s", carte.jumelle_id);
    drapeau_lever(f); SON(REUSSI); chemin.actif = false;
    mini_case(jumeau.gx, jumeau.gy);
    script_lancer(carte.jumelle_evenement);
    return true;
}

// ---------------------------------------------------------------------------
// v0.55 : la Lanterne des âmes : la même salle, aujourd'hui ou le jour de l'évasion.
// L'époque est un drapeau (epoque_passe) : elle est gardée dans la sauvegarde, et oubliée en changeant de salle.
// ---------------------------------------------------------------------------
static bool trois_boutons(void) { return epoques_ici() || reves_ici() || trio_ici() || regle_ici(); }
static bool epoques_ici(void) { return carte.epoques_id[0] && drapeau("pa_lanterne"); }

static char epoque_case(char c, bool passe)
{
    if (passe) return c == '(' ? '+' : c == 'C' ? ')' : c;
    return c == '+' ? '(' : c == ')' ? 'C' : c;
}

static void epoque_gens(bool passe)
{
    for (int i = 0; i < carte.nb_pnj; i++)
        if (!strncmp(carte.pnj[i].id, "ec_", 3)) pnj[i].visible = passe && carte.pnj[i].visible;
}

static void epoques_charger(void)
{
    if (!carte.epoques_id[0]) return;
    char f[NOM_MAX]; snprintf(f, sizeof(f), "epoques_%s", carte.epoques_id);
    bool passe = drapeau("epoque_passe"), fini = drapeau(f);
    for (int y = 0; y < carte.h; y++)
        for (int x = 0; x < carte.w; x++) {
            char *c = &carte.grille[y][x];
            if (fini && strchr("()+C", *c) && *c) *c = 'm';
            else if (passe) *c = epoque_case(*c, true);
        }
    epoque_gens(passe);
}

static void epoque_changer(void)
{
    if (!epoques_ici() || joueur.pas > 0) return;
    bool passe = !drapeau("epoque_passe");
    char ici = case_de(joueur.gx, joueur.gy);
    if (ici == 'P') { SON(RATE); toast("Ici, les murs ne se souviennent de rien"); return; }
    char futur = epoque_case(ici, passe); int g;
    bool quelquun = false;
    for (g = 0; g < carte.nb_pnj; g++)
        if (passe && !strncmp(carte.pnj[g].id, "ec_", 3) && pnj[g].gx == joueur.gx && pnj[g].gy == joueur.gy) quelquun = true;
    if (futur == '(' || futur == ')' || quelquun) { SON(RATE); toast("La place est prise, à l'autre époque"); return; }
    chemin.actif = false;
    if (passe) drapeau_lever("epoque_passe"); else drapeau_baisser("epoque_passe");
    SON(ECLAIR);
    epoque_gens(passe);
    for (int y = 0; y < carte.h; y++)
        for (int x = 0; x < carte.w; x++) {
            char n = epoque_case(carte.grille[y][x], passe);
            if (n != carte.grille[y][x]) changer_case(x, y, n);
        }
    ambiance_choisir();
    fondu_entree = 10;
    dessiner_panneau();
    toast(passe ? "Le jour de l'évasion" : "Aujourd'hui");
}

// ---------------------------------------------------------------------------
// v0.51 : la plaine sans fin du Champ des Lames : à chaque bord, on lit l'épée du milieu
// ---------------------------------------------------------------------------
static const char SENS[] = "HDBG";            // dans l'ordre des aiguilles d'une montre
static int sens_indice(char c) { const char *p = c ? strchr(SENS, c) : NULL; return p ? p - SENS : 0; }

static int egare_attendu(void)
{
    int s = sens_indice(carte.egare_suite[egare * 2 + 1]);
    char g = carte.egare_suite[egare * 2];
    return g == 'R' ? (s + 2) % 4 : g == 'C' ? (s + 1) % 4 : s;
}

static void egare_annoncer(void)
{
    static const char *const N[4] = { "le nord", "l'est", "le sud", "l'ouest" };
    char g = carte.egare_suite[egare * 2], m[64];
    snprintf(m, sizeof(m), "Épée %s, vers %s", g == 'R' ? "rouillée" : g == 'C' ? "brisée" : "claire", N[sens_indice(carte.egare_suite[egare * 2 + 1])]);
    toast(m);
}

// Au bord de la plaine : renvoie vrai si l'on est reparti de l'autre côté
static bool egare_bord(void)
{
    if (!carte.egare_id[0]) return false;
    int x = joueur.gx, y = joueur.gy, d = y == 0 ? 0 : x == carte.w - 1 ? 1 : y == carte.h - 1 ? 2 : x == 0 ? 3 : -1;
    if (d < 0) return false;
    chemin.actif = false;
    char f[NOM_MAX]; snprintf(f, sizeof(f), "egarement_%s", carte.egare_id);
    if (drapeau(f)) { script_lancer(carte.egare_evenement); return true; }
    bool juste = d == egare_attendu();
    egare = juste ? egare + 1 : 0;
    if (juste && !carte.egare_suite[egare * 2]) {
        egare--;
        drapeau_lever(f); SON(REUSSI);
        script_lancer(carte.egare_evenement);
        return true;
    }
    if (juste) SON(PORTE); else SON(RATE);
    // on ressort de l'autre côté
    joueur.gx = d == 1 ? 1 : d == 3 ? carte.w - 2 : x; joueur.gy = d == 0 ? carte.h - 2 : d == 2 ? 1 : y;
    joueur.px = joueur.gx * 16; joueur.py = joueur.gy * 16; joueur.pas = 0; joueur.a_parcourir = 0;
    historique_remplir();
    fondu_entree = FONDU_LIEU; setBrightness(1, -16);
    exploration_reprendre();
    if (juste) egare_annoncer(); else toast("Perdus… On repart du début");
    return true;
}

static void charger_carte(const char *nom, const char *entree)
{
    memset(&danse, 0, sizeof(danse)); danse.montre = -1;      // v0.62
    egare = 0;
    if (!carte_charger(&carte, nom)) {
        // carte introuvable : on reste sur place (erreur de fichier)
        setBrightness(1, 0);
        return;
    }
    snprintf(derniere_entree_carte, sizeof(derniere_entree_carte), "%s", entree);
    if (!cinematique_active()) musique_lieu(carte.theme, nom);
    memset(faisceau, 0, sizeof(faisceau));
    emotions_effacer();
    magie_tout_finir();
    ambiance_choisir();
    if (!cinematique_active()) {
        fondu_entree = FONDU_LIEU;
        setBrightness(1, -16);
    }
    joueur.gx = 1; joueur.gy = 1; joueur.dir = BAS;
    for (int i = 0; i < carte.nb_entrees; i++)
        if (!strncmp(carte.entrees[i].nom, entree, sizeof carte.entrees[i].nom - 1)) {   // v0.37 : noms coupés à 15 lettres
            joueur.gx = carte.entrees[i].x;
            joueur.gy = carte.entrees[i].y;
            joueur.dir = carte.entrees[i].dir;
        }
    // v0.63 : on arrive par une porte encore fermée (vieille sauvegarde) : on la rouvre, pour ne pas rester dans le mur
    if (entree[0]) for (int k = 0, x = joueur.gx, y = joueur.gy; k < 5 && x >= 0 && y >= 0 && x < carte.w && y < carte.h && (carte.grille[y][x] == '#' || carte.grille[y][x] == '~'); k++) {
        carte.grille[y][x] = 'm';
        voisin(x, y, joueur.dir, &x, &y);
    }
    joueur.px = joueur.gx * 16;
    joueur.py = joueur.gy * 16;
    joueur.pas = 0;
    joueur.a_parcourir = 0;
    historique_remplir();

    for (int i = 0; i < carte.nb_pnj; i++) {
        pnj[i].gx = carte.pnj[i].x;
        pnj[i].gy = carte.pnj[i].y;
        pnj[i].px = pnj[i].gx * 16;
        pnj[i].py = pnj[i].gy * 16;
        pnj[i].dir = carte.pnj[i].dir;
        pnj[i].pas = 0;
        pnj[i].a_parcourir = 0;
        pnj[i].visible = carte.pnj[i].visible;
        if (carte.pnj[i].perso == P_ANGEL_DEMON && drapeau("angel_bloque") && !drapeau("jadis")) carte.pnj[i].perso = P_ANGEL_ANGE;      // v0.64
        if ((carte.pnj[i].perso == P_ANGEL_ANGE || carte.pnj[i].perso == P_ANGEL_DEMON) && drapeau("angel_mort") && !drapeau("jadis")) pnj[i].visible = false;      // v0.66
        if (carte.pnj[i].perso == P_NOAM && drapeau("noam_mort") && !drapeau("jadis")) pnj[i].visible = false;        // v0.65
        if (carte.pnj[i].perso == P_SOREN && drapeau("soren_mort") && !drapeau("jadis")) pnj[i].visible = false;      // v0.63
    }
    memset(&roulis, 0, sizeof(roulis));                      // v0.63
    memset(&suivre, 0, sizeof(suivre)); suivre_marque();     // v0.64
    soleil.sens = carte.ombres_sens; ombres_calculer();      // v0.65
    maree = carte.marees_niveau;                             // v0.66
    tiede_niveau = -1;                                       // v0.67
    for (int b = 0; b < carte.h; b++) for (int a = 0; a < carte.w; a++) roulis.init[b][a] = carte.grille[b][a];
    wagon_placer();
    flamme_charger();
    colonnes_charger();
    if (entree[0]) drapeau_baisser("epoque_passe");      // v0.55
    epoques_charger();
    jumelle_charger();
    reves_charger();
    trio_charger();
    lampes_charger();
    regle_dir = joueur.dir;
    nb_sequence = 0;
    porte_enigme_ouverte = false;
    // l'ancien « ennemi X Y [PV NOM] » devient une rencontre comme les autres
    if (carte.a_ennemi && carte.nb_rencontres < 6) {
        int k = carte.nb_rencontres++;
        carte.rencontres[k].x = carte.ennemi_x;
        carte.rencontres[k].y = carte.ennemi_y;
        carte.rencontres[k].groupe[0] = 0;
        carte.rencontres[k].evenement[0] = 0;
        carte.a_ennemi = false;
    }
    for (int k = 0; k < 6; k++) {
        rencontre_vivante[k] = k < carte.nb_rencontres;
        if (rencontre_vivante[k]) rencontre_image[k] = combat_apparence(carte.rencontres[k].groupe);
    }
    rencontre_active = -1;
    chemin.actif = false;
    panneau_infos = false;
    banniere = 200;
    rayons_charger();

    exploration_reprendre();
    if (carte.au_chargement[0])
        script_lancer(carte.au_chargement);
    else if (cachette_indice())
        dialogue_lancer("maison_indice", ETQ_PNJ);
}

void exploration_nouvelle_partie(const char *nom, const char *entree)
{
    cachette_nouvelle_session();
    equipe_nouvelle_partie();
    nb_equipe_combat = 0;
    temps_de_jeu = 0;
    chapitre_courant = 0;
    drapeaux_effacer();
    sac_vider();
    chef = P_XAVIER;
    static const Personnage CLASSE[] = { P_KAEL, P_LEO, P_NOAM, P_ELINA, P_SOREN };
    nb_groupe = 5;
    for (int i = 0; i < nb_groupe; i++)
        groupe[i] = CLASSE[i];
    script.actif = false;
    demande_titre = false;
    masque_porte = 0;
    charger_carte(nom, entree);
}

// Après une cinématique : la carte et les personnages reviennent (sans bannière)
static void redessiner_haut(void)
{
    surf_effacer(&ecran_haut, TRANSPARENT);
    sprites_tout_cacher();
    dessiner_carte();
    mettre_a_jour_camera();
    dessiner_sprites();
}

void exploration_reprendre(void)
{
    surf_effacer(&ecran_haut, TRANSPARENT);
    dessiner_banniere();
    sprites_tout_cacher();
    dessiner_carte();
    mettre_a_jour_camera();
    dessiner_panneau();
    dessiner_sprites();
}

// ===========================================================================
// Interactions
// ===========================================================================
static void voisin(int x, int y, Direction d, int *nx, int *ny)
{
    *nx = x; *ny = y;
    switch (d) {
        case HAUT: (*ny)--; break;
        case BAS: (*ny)++; break;
        case GAUCHE: (*nx)--; break;
        case DROITE: (*nx)++; break;
    }
}

static Direction oppose(Direction d)
{
    switch (d) {
        case HAUT: return BAS;
        case BAS: return HAUT;
        case GAUCHE: return DROITE;
        default: return GAUCHE;
    }
}

static void sauvegarder(void);

static ObjetCarte *objet_en(int x, int y)
{
    for (int i = 0; i < carte.nb_objets; i++)
        if (carte.objets[i].x == x && carte.objets[i].y == y) {
            ObjetCarte *o = &carte.objets[i];
            // une porte déjà ouverte n'est plus un objet : on passe simplement
            if ((o->type == OBJ_PORTE_HEURE || o->type == OBJ_PORTE_CODE)
                && case_de(x, y) == 'O')
                return NULL;
            return o;
        }
    return NULL;
}

// v0.14 : mini-jeu en cours (portail de Kaël, moulin)
static ObjetCarte *objet_epreuve;

static bool membre_present(Personnage p)
{
    if (chef == p) return true;
    for (int k = 0; k < nb_groupe; k++)
        if (groupe[k] == p) return true;
    return false;
}

// v0.44 : l'expérience est partagée à égalité ; ceux qui ont rejoint le groupe en route (Elior,
// Chaos, Angel) étaient restés au niveau 1. Ils ont maintenant le niveau de l'équipe.
static void groupe_niveler(void)
{
    int n = equipe_niveau(chef);
    for (int k = 0; k < nb_groupe; k++) if (equipe_niveau(groupe[k]) > n) n = equipe_niveau(groupe[k]);
    equipe_rattraper(chef, n);
    for (int k = 0; k < nb_groupe; k++) equipe_rattraper(groupe[k], n);
}

static bool kael_present(void) { return membre_present(P_KAEL); }

// Préfixe du drapeau d'un objet à mini-jeu (« brasero_ID », « egide_ID »...)
static const char *prefixe_epreuve(char code)
{
    switch (code) {
    case 'F': return "brasero";
    case 'N': return "ombre";
    case 'L': return "source";
    case 'B': return "roc";
    case 'P': return "provoc";
    case 'E': return "egide";       // v0.23 : Elior
    case 'A': return "sceau";       // v0.23 : Angel
    }
    return "moulin";
}

static ObjetCarte *portail_jumeau(ObjetCarte *o)
{
    for (int i = 0; i < carte.nb_objets; i++) {
        ObjetCarte *p = &carte.objets[i];
        if (p != o && p->type == OBJ_PORTAIL && !strcmp(p->id, o->id)) return p;
    }
    return NULL;
}

// On arrive à côté de la pierre jumelle (en dessous si possible)
static void traverser_portail(ObjetCarte *o)
{
    ObjetCarte *j = portail_jumeau(o);
    if (!j) return;
    static const int D[4][2] = { { 0, 1 }, { 0, -1 }, { -1, 0 }, { 1, 0 } };
    for (int k = 0; k < 4; k++) {
        int x = j->x + D[k][0], y = j->y + D[k][1];
        if (!bloquant(x, y)) {
            joueur.gx = x; joueur.gy = y;
            joueur.px = x * 16; joueur.py = y * 16;
            joueur.dir = k == 0 ? BAS : k == 1 ? HAUT : k == 2 ? GAUCHE : DROITE;
            joueur.pas = 0; joueur.a_parcourir = 0;
            chemin.actif = false;
            historique_remplir();
            break;
        }
    }
    exploration_reprendre();
}

// v0.47 : monter dans le wagonnet, le laisser rouler jusqu'au bout de la voie, descendre
static bool wagon_monter(int x, int y)
{
    Direction c[2];
    if (!carte.nb_quais || wagon.roule || x != wagon.x || y != wagon.y) return false;
    if (rail_cotes(x, y, c) < 1) return false;
    wagon.dir = c[0]; wagon.pas = 0; wagon.roule = true;
    chemin.actif = false;
    joueur.gx = x; joueur.gy = y; joueur.px = x * 16; joueur.py = y * 16; joueur.dir = wagon.dir;
    SON(PORTE);
    return true;
}

static bool levier_tirer(int x, int y)
{
    for (int k = 0; k < carte.nb_leviers; k++) {
        if (carte.leviers[k].x != x || carte.leviers[k].y != y) continue;
        rail_etats ^= carte.leviers[k].masque;
        changer_case(x, y, case_de(x, y) == 'u' ? 'o' : 'u');
        for (int i = 0; i < carte.nb_aiguillages; i++)
            if (carte.leviers[k].masque >> i & 1) changer_case(carte.aiguillages[i].x, carte.aiguillages[i].y, 'T');
        SON(CLIC);
        toast(__builtin_popcount(carte.leviers[k].masque) > 1 ? "Deux aiguillages ont bougé" : "Un aiguillage a bougé");
        return true;
    }
    return false;
}

static bool wagon_maj(void)
{
    if (!wagon.roule) return false;
    wagon.pas += 4;
    joueur.px = wagon.x * 16 + RAIL_D[wagon.dir][0] * wagon.pas;
    joueur.py = wagon.y * 16 + RAIL_D[wagon.dir][1] * wagon.pas - 3;
    if (anim % 9 == 0) SON(RAIL);
    if (wagon.pas < 16) return true;
    wagon.pas = 0;
    wagon.x += RAIL_D[wagon.dir][0]; wagon.y += RAIL_D[wagon.dir][1];
    Direction venu = rail_oppose(wagon.dir), c[2];
    int k = aiguillage_en(wagon.x, wagon.y), n = rail_cotes(wagon.x, wagon.y, c);
    if (k >= 0 && venu != carte.aiguillages[k].tronc) { wagon.dir = joueur.dir = carte.aiguillages[k].tronc; return true; }   // d'une branche, on rejoint toujours le tronc
    if (n == 2) { wagon.dir = joueur.dir = c[0] == venu ? c[1] : c[0]; return true; }
    wagon.roule = false;                               // bout de voie : tout le monde descend
    for (int d = 0; d < 4; d++) {
        int x = wagon.x + RAIL_D[d][0], y = wagon.y + RAIL_D[d][1];
        if (bloquant(x, y)) continue;
        joueur.gx = x; joueur.gy = y; joueur.dir = (Direction)d;
        break;
    }
    joueur.px = joueur.gx * 16; joueur.py = joueur.gy * 16;
    joueur.pas = 0; joueur.a_parcourir = 0;
    historique_remplir();
    SON(PORTE);
    dessiner_panneau();
    return true;
}

// v0.59 : les lampes sœurs : en toucher une change aussi celles qui sont à trois cases, sur la même ligne ou la même colonne
static bool lampes_ici(void)
{
    if (!carte.lampes_id[0]) return false;
    char f[NOM_MAX]; snprintf(f, sizeof(f), "lampes_%s", carte.lampes_id);
    return !drapeau(f);
}

static void lampes_charger(void)
{
    if (!carte.lampes_id[0] || lampes_ici()) return;
    for (int y = 0; y < carte.h; y++) for (int x = 0; x < carte.w; x++) if (carte.grille[y][x] == 'u') carte.grille[y][x] = 'o';
}

static bool lampe_toucher(int x, int y)
{
    char c = case_de(x, y);
    if (!carte.lampes_id[0] || (c != 'u' && c != 'o')) return false;
    if (!lampes_ici()) return true;
    static const s8 D[5][2] = { { 0, 0 }, { 3, 0 }, { -3, 0 }, { 0, 3 }, { 0, -3 } };
    for (int k = 0; k < 5; k++) {
        int a = x + D[k][0], b = y + D[k][1]; char q = case_de(a, b);
        if (q == 'u' || q == 'o') { changer_case(a, b, q == 'u' ? 'o' : 'u'); mini_case(a, b); }
    }
    SON(CRISTAL);
    for (int b = 0; b < carte.h; b++) for (int a = 0; a < carte.w; a++) if (carte.grille[b][a] == 'u') return true;
    char f[NOM_MAX]; snprintf(f, sizeof(f), "lampes_%s", carte.lampes_id);
    drapeau_lever(f);
    chemin.actif = false;
    SON(PARFAIT);
    script_lancer(carte.lampes_ev);
    return true;
}

// v0.66 : les marées : on sonne la cloche, et l'eau se souvient de l'heure
static bool marees_ici(void)
{
    if (!carte.marees_id[0]) return false;
    char f[NOM_MAX]; snprintf(f, sizeof(f), "marees_%s", carte.marees_id);
    return !drapeau(f);
}

static void marees_redessiner(void)
{
    for (int y = 0; y < carte.h; y++) for (int x = 0; x < carte.w; x++) { char c = case_de(x, y); if (c == '~' || (c >= '1' && c <= '3')) { changer_case(x, y, c); mini_case(x, y); } }
}

static bool cloche_toucher(int x, int y)
{
    if (!carte.marees_id[0] || case_de(x, y) != '*') return false;
    if (!marees_ici()) return true;
    char ici = case_de(joueur.gx, joueur.gy);
    if (ici >= '1' && ici <= '3') { SON(RATE); toast("Pas d'ici : l'eau va bouger !"); return true; }
    chemin.actif = false;
    maree = maree % 3 + 1; marees_redessiner();
    son_jouer_ex(SFX_SFX_CRISTAL, 700 + maree * 160, 220);
    toast(maree == 1 ? "Basse mer" : maree == 2 ? "Mi-marée" : "Pleine mer");
    return true;
}

static void marees_maj(void)
{
    if (!marees_ici() || joueur.pas > 0 || case_de(joueur.gx, joueur.gy) != '+') return;
    char f[NOM_MAX]; snprintf(f, sizeof(f), "marees_%s", carte.marees_id);
    chemin.actif = false;
    drapeau_lever(f); marees_redessiner();
    SON(PARFAIT); script_lancer(carte.marees_ev);
}

// v0.67 : le cache-cache : froid, tiède, chaud, brûlant
static void tiede_maj(void)
{
    if (!carte.tiede_f[0] || !drapeau("ep_compte") || drapeau(carte.tiede_f) || joueur.pas > 0) return;
    int d = abs(joueur.gx - carte.tiede_x) + abs(joueur.gy - carte.tiede_y), k = d <= 2 ? 3 : d <= 6 ? 2 : d <= 12 ? 1 : 0;
    if (k == tiede_niveau) return;
    static const char *const MOT[] = { "Froid…", "Tiède.", "Chaud !", "BRÛLANT !" };
    if (k > tiede_niveau && k) son_jouer_ex(SFX_SFX_CRISTAL, 700 + k * 200, 160);
    tiede_niveau = k; toast(MOT[k]);
}

// v0.65 : les ombres : on tourne la lumière, et on marche sur l'ombre des arbres
static bool ombres_ici(void)
{
    if (!carte.ombres_id[0]) return false;
    char f[NOM_MAX]; snprintf(f, sizeof(f), "ombres_%s", carte.ombres_id);
    return !drapeau(f);
}

static void ombres_calculer(void)                            // résolu : les ombres restent, de tous les côtés
{
    static const s8 D[4][2] = { { 0, -1 }, { 1, 0 }, { 0, 1 }, { -1, 0 } };
    memset(soleil.o, 0, sizeof(soleil.o));
    if (!carte.ombres_id[0]) return;
    bool tout = !ombres_ici();
    for (int y = 0; y < carte.h; y++) for (int x = 0; x < carte.w; x++) {
        if (carte.grille[y][x] != 'A') continue;
        for (int d = 0; d < 4; d++) {
            if (!tout && d != soleil.sens) continue;
            for (int k = 1; k <= carte.ombres_long; k++) {
                int u = x + k * D[d][0], v = y + k * D[d][1]; if (u < 0 || v < 0 || u >= carte.w || v >= carte.h) break;
                char c = carte.grille[v][u];
                if (c == 'v') soleil.o[v][u] = 1; else if (c != ',') break;
            }
        }
    }
}

static void ombres_redessiner(void)
{
    for (int y = 0; y < carte.h; y++) for (int x = 0; x < carte.w; x++) { char c = case_de(x, y); if (c == 'v' || c == '*') { changer_case(x, y, c); mini_case(x, y); } }
}

static bool cadran_toucher(int x, int y)
{
    if (!carte.ombres_id[0] || case_de(x, y) != '*') return false;
    if (!ombres_ici()) return true;
    if (case_de(joueur.gx, joueur.gy) == 'v') { SON(RATE); toast("Pas depuis une ombre !"); return true; }
    chemin.actif = false;
    soleil.sens = (soleil.sens + 1) & 3; ombres_calculer(); ombres_redessiner();
    SON(CLIC);
    return true;
}

static void ombres_maj(void)
{
    if (!ombres_ici() || joueur.pas > 0 || case_de(joueur.gx, joueur.gy) != '+') return;
    char f[NOM_MAX]; snprintf(f, sizeof(f), "ombres_%s", carte.ombres_id);
    chemin.actif = false;
    drapeau_lever(f); ombres_calculer(); ombres_redessiner();
    SON(PARFAIT); script_lancer(carte.ombres_ev);
}

// v0.64 : la poursuite : la lumière bouge, l'acteur reste dedans
static bool suivre_ici(void)
{
    if (!carte.suivre_id[0]) return false;
    char f[NOM_MAX]; snprintf(f, sizeof(f), "poursuite_%s", carte.suivre_id);
    return !drapeau(f);
}

static void suivre_poser(int x, int y)                      // le rond de lumière change de place
{
    int ax = suivre.x, ay = suivre.y; suivre.x = x; suivre.y = y;
    for (int b = -1; b <= 1; b++) for (int a = -1; a <= 1; a++) for (int k = 0; k < 2; k++) {
        int u = (k ? x : ax) + a, v = (k ? y : ay) + b; char c = case_de(u, v);
        if (c == 'm' || c == '+') { changer_case(u, v, c); mini_case(u, v); }
    }
}

static void suivre_marque(void)                             // il attend sur la marque
{
    for (int y = 0; y < carte.h; y++) for (int x = 0; x < carte.w; x++) if (carte.grille[y][x] == '+') { suivre.x = x; suivre.y = y; }
}

static bool suivre_libre(int x, int y) { char c = case_de(x, y); return c == 'm' || c == '+'; }

static void suivre_afficher(void)
{
    if (!suivre_ici() || !suivre.part || panneau_infos || dialogue_actif()) return;
    char m[24]; Surface *s = &ecran_bas; int w = 150 * suivre.pas / (carte.suivre_pas ? carte.suivre_pas : 1);
    ui_rect_arrondi(s, 12, 167, 232, 17, 5, COUL(28, 34, 78), COUL(24, 28, 66)); surf_rect(s, 20, 173, 150, 6, COUL(12, 14, 34)); surf_rect(s, 20, 173, w, 6, COUL(255, 220, 110));
    snprintf(m, sizeof(m), "%d / %d", suivre.pas, carte.suivre_pas); ui_texte_contour(s, 184, 168, m, COUL(255, 236, 170), COUL(10, 10, 20), 1);
}

static void suivre_maj(void)
{
    if (!suivre_ici()) return;
    if (!suivre.part) {
        if (case_de(joueur.gx, joueur.gy) != '+' || joueur.pas > 0) return;
        suivre.part = true; suivre.pas = 0; suivre.t = 60; suivre.hors = 0; suivre.dx = suivre.dy = 0;
        SON(CRISTAL); toast("Reste dans la lumière !"); suivre_afficher();
        return;
    }
    suivre.hors = suivre_eclaire(joueur.gx, joueur.gy) ? 0 : suivre.hors + 1;
    if (suivre.hors > carte.suivre_rythme) {
        SON(RATE); toast("Plus personne ne te voit ! Reviens sur la marque"); chemin.actif = false;
        int x = suivre.x, y = suivre.y; suivre_marque(); int mx = suivre.x, my = suivre.y; suivre.x = x; suivre.y = y; suivre_poser(mx, my);
        suivre.part = false; suivre.pas = 0; dessiner_panneau();
        return;
    }
    if (--suivre.t > 0) return;
    suivre.t = carte.suivre_rythme;
    static const s8 D[4][2] = { { 0, -1 }, { 0, 1 }, { -1, 0 }, { 1, 0 } };
    int k = -1;
    if ((suivre.dx || suivre.dy) && rand() % 100 < 62 && suivre_libre(suivre.x + suivre.dx, suivre.y + suivre.dy)) k = suivre.dy < 0 ? 0 : suivre.dy > 0 ? 1 : suivre.dx < 0 ? 2 : 3;
    for (int e = 0; k < 0 && e < 40; e++) {
        int d = rand() % 4;
        if (D[d][0] == -suivre.dx && D[d][1] == -suivre.dy && (suivre.dx || suivre.dy) && e < 30) continue;      // pas de demi-tour, sauf dans un cul-de-sac
        if (suivre_libre(suivre.x + D[d][0], suivre.y + D[d][1])) k = d;
    }
    if (k < 0) return;
    suivre.dx = D[k][0]; suivre.dy = D[k][1];
    suivre_poser(suivre.x + suivre.dx, suivre.y + suivre.dy);
    suivre.pas++; suivre_afficher();
    if (suivre.pas < carte.suivre_pas) return;
    char f[NOM_MAX]; snprintf(f, sizeof(f), "poursuite_%s", carte.suivre_id);
    suivre.part = false; chemin.actif = false;
    drapeau_lever(f); SON(PARFAIT);
    for (int y = 0; y < carte.h; y++) for (int x = 0; x < carte.w; x++) { char c = case_de(x, y); if (c == 'm' || c == '+') changer_case(x, y, c); }      // on rallume la salle
    dessiner_panneau();
    script_lancer(carte.suivre_ev);
}

// v0.63 : le roulis : on touche un levier, le bateau penche, et toutes les caisses glissent
static bool roulis_ici(void)
{
    if (!carte.roulis_id[0]) return false;
    char f[NOM_MAX]; snprintf(f, sizeof(f), "roulis_%s", carte.roulis_id);
    return !drapeau(f);
}

static bool roulis_croix(int x, int y) { return roulis.init[y][x] == 'x' || roulis.init[y][x] == 'B'; }

static bool roulis_toucher(int x, int y)
{
    char c = case_de(x, y);
    if (!carte.roulis_id[0] || !c || !strchr("^_()!", c)) return false;
    if (!roulis_ici() || roulis.dx || roulis.dy) return true;
    chemin.actif = false;
    if (c == '!') {                                         // la cloche : tout revient à sa place
        SON(CLIC); roulis.coups = 0;
        for (int b = 0; b < carte.h; b++) for (int a = 0; a < carte.w; a++) if (strchr("yxbB", case_de(a, b)) && case_de(a, b) != roulis.init[b][a]) { changer_case(a, b, roulis.init[b][a]); mini_case(a, b); }
        toast("Tout est revenu à sa place");
        return true;
    }
    roulis.dx = c == '(' ? -1 : c == ')' ? 1 : 0; roulis.dy = c == '^' ? -1 : c == '_' ? 1 : 0; roulis.t = 6; roulis.coups++;
    secousse = 10; SON(CLIC);
    return true;
}

static bool roulis_maj(void)                                // vrai pendant que les caisses glissent
{
    if (!roulis.dx && !roulis.dy) return false;
    chemin.actif = false;
    if (--roulis.t > 0) return true;
    roulis.t = 3;
    bool bouge = false;
    for (int j = 0; j < carte.h; j++) for (int i = 0; i < carte.w; i++) {      // celles de devant d'abord
        int a = roulis.dx > 0 ? carte.w - 1 - i : i, b = roulis.dy > 0 ? carte.h - 1 - j : j; char c = case_de(a, b);
        if (c != 'b' && c != 'B') continue;
        int u = a + roulis.dx, v = b + roulis.dy; char d = case_de(u, v);
        if (d != 'y' && d != 'x') continue;
        changer_case(a, b, roulis_croix(a, b) ? 'x' : 'y'); changer_case(u, v, roulis_croix(u, v) ? 'B' : 'b'); mini_case(a, b); mini_case(u, v);
        bouge = true;
    }
    if (bouge) return true;
    roulis.dx = roulis.dy = 0;
    for (int b = 0; b < carte.h; b++) for (int a = 0; a < carte.w; a++) if (case_de(a, b) == 'x') { SON(CLIC); return true; }
    char f[NOM_MAX]; snprintf(f, sizeof(f), "roulis_%s", carte.roulis_id);
    drapeau_lever(f); SON(PARFAIT); script_lancer(carte.roulis_ev);
    return true;
}

// v0.62 : la piste de danse
static bool danse_ici(void)
{
    if (!carte.danse_id[0]) return false;
    char f[NOM_MAX]; snprintf(f, sizeof(f), "danse_%s", carte.danse_id);
    return !drapeau(f);
}

static void danse_dalle(int n, bool son)                    // allume une dalle (0 : tout éteint)
{
    static const int H[5] = { 1024, 1024, 1290, 1534, 2048 };       // do, mi, sol, do
    danse.allume = n;
    for (int y = 0; y < carte.h; y++) for (int x = 0; x < carte.w; x++) { char c = case_de(x, y); if (c >= '1' && c <= '4') changer_case(x, y, c); }
    if (n && son) son_jouer_ex(SFX_SFX_CRISTAL, H[n], 220);
}

static void danse_montrer(bool nouvelle)
{
    if (nouvelle) {
        danse.tour = carte.danse_min;
        for (int k = 0; k < 10; k++) {
            int n; do n = 1 + rand() % 4; while (k && n == danse.suite[k - 1]);
            danse.suite[k] = n;
        }
    }
    danse.pos = 0; danse.montre = 0; danse.t = 34; danse_dalle(0, false);
}

static bool danse_maj(void)                                 // vrai pendant que la piste montre la suite : on regarde
{
    if (!danse_ici()) return false;
    if (danse.montre >= 0) {
        chemin.actif = false;
        if (--danse.t > 0) { if (danse.t == 8) danse_dalle(0, false); return true; }
        if (danse.montre >= danse.tour) { danse.montre = -1; danse.x = joueur.gx; danse.y = joueur.gy; danse_dalle(0, false); toast("À toi ! Refais la suite"); return true; }
        danse_dalle(danse.suite[danse.montre++], true); danse.t = 32;
        return true;
    }
    if (danse.allume && --danse.t <= 0) danse_dalle(0, false);
    if (joueur.pas > 0 || chemin.actif) { danse.fixe = 0; return false; }
    if ((joueur.gx == danse.x && joueur.gy == danse.y) || ++danse.fixe < 6) return false;
    danse.x = joueur.gx; danse.y = joueur.gy; danse.fixe = 0;      // on vient de s'arrêter sur une autre case
    char c = case_de(joueur.gx, joueur.gy);
    if (c == '+') { danse_montrer(danse.tour == 0); return true; }
    if (c < '1' || c > '4' || !danse.tour) return false;
    danse_dalle(c - '0', true); danse.t = 20;
    if (c - '0' != danse.suite[danse.pos]) { SON(RATE); toast("Raté ! Regarde encore"); danse_montrer(false); danse.t = 60; return true; }
    if (++danse.pos < danse.tour) return false;
    if (danse.tour >= carte.danse_max) {
        char f[NOM_MAX]; snprintf(f, sizeof(f), "danse_%s", carte.danse_id);
        drapeau_lever(f); SON(PARFAIT); script_lancer(carte.danse_ev);
        return true;
    }
    danse.tour++; SON(REUSSI); toast("Bien ! Un pas de plus"); danse_montrer(false); danse.t = 60;
    return true;
}

// v0.61 : la pesée : le pour et le contre doivent peser pareil
static bool pesee_ici(void)
{
    if (!carte.pesee_id[0]) return false;
    char f[NOM_MAX]; snprintf(f, sizeof(f), "pesee_%s", carte.pesee_id);
    return !drapeau(f);
}

static void pesee_comptes(int *pour, int *contre)
{
    *pour = *contre = 0;
    for (int k = 0; k < carte.nb_poids; k++) *(case_de(carte.poids[k].x, carte.poids[k].y) == '_' ? pour : contre) += carte.poids[k].n;
}

static void pesee_afficher(void)
{
    if (!pesee_ici() || panneau_infos || dialogue_actif()) return;
    int p, q; pesee_comptes(&p, &q);
    char m[24]; Surface *s = &ecran_bas;
    ui_rect_arrondi(s, 12, 167, 232, 17, 5, COUL(28, 34, 78), COUL(24, 28, 66));
    snprintf(m, sizeof(m), "Pour : %d", p); ui_texte_contour(s, 24, 168, m, COUL(150, 200, 255), COUL(10, 10, 20), 1);
    ui_texte_contour(s, 122, 168, p == q ? "=" : p < q ? "<" : ">", COUL(230, 230, 240), COUL(10, 10, 20), 1);
    snprintf(m, sizeof(m), "Contre : %d", q); ui_texte_contour(s, 166, 168, m, COUL(255, 214, 110), COUL(10, 10, 20), 1);
}

static bool poids_toucher(int x, int y)
{
    char c = case_de(x, y);
    if (!carte.pesee_id[0] || (c != '_' && c != '$')) return false;
    if (!pesee_ici()) return true;
    for (int k = 0; k < carte.nb_poids; k++) if (carte.poids[k].x == x && carte.poids[k].y == y && carte.poids[k].scelle) { SON(RATE); toast("Ce poids est scellé : il ne changera pas d'avis"); return true; }
    changer_case(x, y, c == '_' ? '$' : '_'); mini_case(x, y);
    SON(CLIC);
    int p, q; pesee_comptes(&p, &q); pesee_afficher();
    if (p != q) return true;
    char f[NOM_MAX]; snprintf(f, sizeof(f), "pesee_%s", carte.pesee_id);
    drapeau_lever(f);
    chemin.actif = false;
    SON(PARFAIT);
    script_lancer(carte.pesee_ev);
    return true;
}

static bool utiliser_objet(int x, int y)
{
    if (carte.theme == THEME_MINE && (wagon_monter(x, y) || levier_tirer(x, y))) return true;
    if (flamme_toucher(x, y)) return true;
    if (carte.egare_id[0] && case_de(x, y) == '*') { egare_annoncer(); return true; }
    if (pierre_sonner(x, y)) return true;
    if (lampe_toucher(x, y)) return true;      // v0.59
    if (poids_toucher(x, y)) return true;      // v0.61
    if (roulis_toucher(x, y)) return true;     // v0.63
    if (cadran_toucher(x, y)) return true;     // v0.65
    if (cloche_toucher(x, y)) return true;     // v0.66
    ObjetCarte *o = objet_en(x, y);
    if (rochers_actifs() && case_de(x, y) == '0' && !o) {
        pousser_rocher(x, y, joueur.dir);
        return true;
    }
    if ((carte.theme == THEME_REFLETS || carte.theme == THEME_ORAGES || carte.theme == THEME_LABO || carte.theme == THEME_VERRE) && (case_de(x, y) == '/' || case_de(x, y) == '\\') && !o) {
        changer_case(x, y, case_de(x, y) == '/' ? '\\' : '/');   // le miroir pivote
        if (!script.actif) toast("Le miroir pivote");
        return true;
    }
    if (case_de(x, y) == 'S' && !o) {
        equipe_soigner_tout();             // v0.16 : le cristal soigne toute l'équipe
        sauvegarder();
        toast("Équipe soignée et partie sauvegardée");
        SON(CRISTAL);
        return true;
    }
    if (!o) return false;
    char f[NOM_MAX];
    switch (o->type) {
    case OBJ_PANNEAU:
        dialogue_lancer(o->scene, ETQ_PNJ);
        return true;
    case OBJ_COFFRE:
        snprintf(f, sizeof(f), "coffre_%s", o->id);
        if (drapeau(f)) return true;           // déjà ouvert
        drapeau_lever(f);
        sac_ajouter(o->objet);
        bloc_poser(x, y, T_COFFRE_OUVERT);
        SON(COFFRE);
        {
            char msg[80];
            snprintf(msg, sizeof(msg), "Objet obtenu : %s", o->objet);
            toast(msg);
        }
        dialogue_lancer(o->scene, ETQ_PNJ);
        return true;
    case OBJ_PORTE_HEURE:
        if (heure_est(o->heure, o->minute) && o->evenement[0])
            script_lancer(o->evenement);
        else
            dialogue_lancer(o->scene, ETQ_PNJ);
        return true;
    case OBJ_EXAMINER:
        script_lancer(o->evenement);
        return true;
    case OBJ_PORTAIL:
        snprintf(f, sizeof(f), "portail_%s", o->id);
        if (drapeau(f)) {
            SON(PORTAIL);
            traverser_portail(o);
        } else if (!kael_present()) {
            dialogue_lancer("portail_sans_kael", ETQ_PNJ);
        } else {
            objet_epreuve = o;
            epreuve_lancer(EPREUVE_TRACE, o->x * 7 + o->y);
        }
        return true;
    case OBJ_MOULIN:
        snprintf(f, sizeof(f), "%s_%s", prefixe_epreuve(o->code[0]), o->id);
        if (drapeau(f)) {
            dialogue_lancer(o->scene, ETQ_PNJ);
        } else if (o->code[0] == 'F' && !membre_present(P_LEO)) {
            dialogue_lancer("brasero_sans_leo", ETQ_PNJ);
        } else if (o->code[0] == 'N' && !membre_present(P_NOAM) && !membre_present(P_NOX_ELEVE)) {
            dialogue_lancer("ombre_sans_noam", ETQ_PNJ);
        } else if (o->code[0] == 'L' && !membre_present(P_ELINA)) {
            dialogue_lancer("source_sans_elina", ETQ_PNJ);
        } else if (o->code[0] == 'B' && !membre_present(P_SOREN)) {
            dialogue_lancer("roc_sans_soren", ETQ_PNJ);
        } else if (o->code[0] == 'P' && !membre_present(P_SETH) && !membre_present(P_SETH_ELEVE) && !(drapeau("seth_mort") && membre_present(P_CHAOS))) {   // v0.53 : Chaos a appris
            dialogue_lancer("provoc_sans_seth", ETQ_PNJ);
        } else if (o->code[0] == 'E' && !membre_present(P_ELIOR) && !membre_present(P_ELIOR_DEMON)) {
            dialogue_lancer("egide_sans_elior", ETQ_PNJ);
        } else if (o->code[0] == 'A' && !membre_present(P_ANGEL_ANGE) && !membre_present(P_ANGEL_DEMON) && !membre_present(P_ANGEL_ELEVE)) {
            dialogue_lancer("sceau_sans_angel", ETQ_PNJ);
        } else {
            objet_epreuve = o;
            epreuve_lancer(o->code[0] == 'F' ? EPREUVE_FLAMME : o->code[0] == 'N' ? EPREUVE_OMBRE
                           : o->code[0] == 'L' ? EPREUVE_SOIN : o->code[0] == 'B' ? EPREUVE_FRAPPE
                           : o->code[0] == 'P' ? EPREUVE_ESQUIVE : o->code[0] == 'E' ? EPREUVE_BOUCLIER
                           : o->code[0] == 'A' ? EPREUVE_SCEAUX : EPREUVE_SOUFFLE, o->x * 5 + o->y);
        }
        return true;
    case OBJ_CACHETTE:
        if (o->num == cachette_session && !drapeau("maison_angel_trouve")) {
            cachette_session = -1;                // trouvé pour cette session
            script_lancer("maison_angel_trouve");
        } else {
            dialogue_lancer(o->scene, ETQ_PNJ);
        }
        return true;
    case OBJ_PORTE_CODE:
        clavier.actif = true;
        clavier.n = 0;
        clavier.porte = o;
        dessiner_panneau();
        return true;
    }
    return false;
}

static void agir(void)
{
    int x, y;
    voisin(joueur.gx, joueur.gy, joueur.dir, &x, &y);
    int ox = x, oy = y;
    // on peut parler à quelqu'un à travers une barrière magique
    if (case_de(x, y) == 'B')
        voisin(x, y, joueur.dir, &x, &y);
    int i;
    PnjCarte *p = pnj_en(x, y, &i);
    if (!p || p->action == PNJ_RIEN) {
        if (utiliser_objet(ox, oy)) return;
        // v0.60 : rien devant soi ? On se tourne vers la personne ou l'objet d'à côté
        for (int d = 0; d < 4; d++) {
            voisin(joueur.gx, joueur.gy, (Direction)d, &x, &y);
            p = pnj_en(x, y, &i);
            if (p && p->action != PNJ_RIEN) { joueur.dir = (Direction)d; break; }
            p = NULL;
            if (objet_en(x, y)) { joueur.dir = (Direction)d; if (utiliser_objet(x, y)) return; }
            if (lampe_toucher(x, y) || poids_toucher(x, y) || roulis_toucher(x, y) || cadran_toucher(x, y) || cloche_toucher(x, y)) { joueur.dir = (Direction)d; dessiner_sprites(); return; }      // v0.63
        }
        if (!p) return;
    }
    pnj[i].dir = oppose(joueur.dir);
    dessiner_sprites();
    if (p->action == PNJ_PARLER)
        dialogue_lancer(p->cible, ETQ_PNJ);
    else
        script_lancer(p->cible);
}

static void verifier_enigme(void)
{
    char c = case_de(joueur.gx, joueur.gy);
    if (!carte.enigme_ordre[0] || interrupteur_indice(c) < 0 || porte_enigme_ouverte)
        return;
    if (interrupteur_allume(c))
        return;
    sequence[nb_sequence++] = c;
    bloc_poser(joueur.gx, joueur.gy, T_INTER_ON);
    SON(CLIC);
    mini_case(joueur.gx, joueur.gy);
    int total = strlen(carte.enigme_ordre);
    if (sequence[nb_sequence - 1] != carte.enigme_ordre[nb_sequence - 1]) {
        chemin.actif = false;
        SON(ERREUR);
        dialogue_lancer(carte.scene_erreur, ETQ_ERREUR);
    } else if (nb_sequence == total) {
        chemin.actif = false;
        porte_enigme_ouverte = true;
        changer_case(carte.porte_x, carte.porte_y, 'O');
        char f[NOM_MAX];
        snprintf(f, sizeof(f), "enigme_%.24s", carte.nom);
        drapeau_lever(f);
        SON(REUSSI);
        dialogue_lancer(carte.scene_ok, ETQ_REUSSITE);
    }
}

// Arrivée sur une case : sorties, déclencheurs, interrupteurs
// v0.44 : le champ. Une case coupée se referme derrière soi ; coincé, ou ressorti trop tôt, le blé
// repousse. Après trois essais ratés, Angel montre le début (puis un peu plus à chaque essai).
static int champ_essais;
static char champ_essais_id[16];

static void champ_repousser(void)
{
    for (int y = 0; y < carte.h; y++)
        for (int x = 0; x < carte.w; x++)
            if (case_de(x, y) == 'k') { changer_case(x, y, 'x'); mini_case(x, y); }
}

static bool champ_maj(void)
{
    if (!champ_actif()) return false;
    int restent = 0, coupes = 0, x = joueur.gx, y = joueur.gy;
    for (int j = 0; j < carte.h; j++)
        for (int i = 0; i < carte.w; i++) {
            char c = case_de(i, j);
            if (c == 'x') restent++; else if (c == 'k') coupes++;
        }
    if (!coupes) return false;
    chemin.actif = chemin.actif && case_de(x, y) == 'k';
    if (!restent) {
        char f[NOM_MAX];
        snprintf(f, sizeof(f), "champ_%s", carte.champ);
        drapeau_lever(f);
        chemin.actif = false;
        script_lancer(carte.champ_ev);
        return true;
    }
    if (case_de(x, y) != 'k') {                 // ressorti avant la fin
        champ_repousser();
        toast("Le blé repousse aussitôt…");
        return false;
    }
    if (!bloquant(x + 1, y) || !bloquant(x - 1, y) || !bloquant(x, y + 1) || !bloquant(x, y - 1)) return false;
    // coincé : on recommence depuis le bord du champ
    if (strcmp(champ_essais_id, carte.champ)) { champ_essais = 0; snprintf(champ_essais_id, sizeof(champ_essais_id), "%s", carte.champ); }
    champ_essais++;
    champ_repousser();
    x = carte.champ_x; y = carte.champ_y;
    int aide = champ_essais < 3 ? 0 : (int)strlen(carte.champ_aide) * (champ_essais - 2) / 4;
    for (int k = 0; k < aide && carte.champ_aide[k]; k++) {
        char d = carte.champ_aide[k];
        if (d == 'H') y--; else if (d == 'B') y++; else if (d == 'G') x--; else x++;
        changer_case(x, y, 'k');
    }
    joueur.gx = x; joueur.gy = y; joueur.px = x * 16; joueur.py = y * 16;
    joueur.pas = 0; joueur.a_parcourir = 0;
    chemin.actif = false;
    historique_remplir();
    exploration_reprendre();
    toast(aide ? "Angel te montre le début" : "Coincé ! Le blé repousse");
    return true;
}

static void arrivee_sur_case(void)
{
    if (egare_bord()) return;
    if (jumelle_arrivee()) return;      // v0.56
    if (reves_ici()) reve_rideaux();    // v0.57
    if (trio_ici()) { trio_arrivee(); if (script.actif) return; }      // v0.58
    flamme_avancer();
    if (champ_maj()) return;
    if (case_de(joueur.gx, joueur.gy) == 'w') {
        char f[48];   // au plus 7 + 12 + 6 = 25 caractères (< NOM_MAX)
        snprintf(f, sizeof(f), "secret_%.12s_%d_%d", carte.nom, joueur.gx & 63, joueur.gy & 63);
        if (!drapeau(f)) {
            drapeau_lever(f);
            toast("Passage secret découvert !");
            SON(REUSSI);
        }
    }
    for (int i = 0; i < carte.nb_sorties; i++)
        if (carte.sorties[i].x == joueur.gx && carte.sorties[i].y == joueur.gy) {
            char c[NOM_MAX], e[16];
            snprintf(c, sizeof(c), "%s", carte.sorties[i].carte);
            snprintf(e, sizeof(e), "%s", carte.sorties[i].entree);
            chemin.actif = false;
            SON(PORTE);
            changer_carte(c, e);
            return;
        }
    for (int k = 0; k < carte.nb_souvenirs && !script.actif; k++)
        if (carte.souvenirs[k].x == joueur.gx && carte.souvenirs[k].y == joueur.gy) {
            char f[40];
            snprintf(f, sizeof(f), "sv_%s", carte.souvenirs[k].id);
            carte.souvenirs[k].x = -1;
            chemin.actif = false;
            drapeau_lever(f);
            char m[48];
            snprintf(m, sizeof(m), "Souvenir trouvé : %d / %d", souvenirs_trouves(), NB_SOUVENIRS);
            toast(m);
            SON(SOUVENIR);
            dialogue_lancer(f, ETQ_PNJ);
            return;
        }
    if (!script.actif)
        for (int i = 0; i < carte.nb_decl; i++)
            if (carte.decl[i].x == joueur.gx && carte.decl[i].y == joueur.gy
                && script_lancer(carte.decl[i].evenement))
                return;   // (un événement déjà vu ne bloque pas le déplacement)
    verifier_enigme();
}

void exploration_fin_dialogue(int etiquette)
{
    if (etiquette == ETQ_ERREUR) {
        nb_sequence = 0;
        for (int y = 0; y < carte.h; y++)
            for (int x = 0; x < carte.w; x++)
                if (interrupteur_indice(carte.grille[y][x]) >= 0)
                    bloc_poser(x, y, T_INTER_OFF);
    }
    dessiner_panneau();
}

static const char *evenement_victoire(void)
{
    if (rencontre_active >= 0 && carte.rencontres[rencontre_active].evenement[0])
        return carte.rencontres[rencontre_active].evenement;
    return carte.ennemi_vaincu;
}

bool exploration_ennemi_vaincu(void)
{
    if (rencontre_active >= 0) rencontre_vivante[rencontre_active] = false;
    // la Zone de test garde sa fin de démo ; ailleurs, on reprend l'exploration
    return strcmp(carte.nom, "demo") != 0;
}

int exploration_groupe_complet(Personnage *out, int max)
{
    int n = 0;
    if (n < max) out[n++] = chef;
    for (int k = 0; k < nb_groupe && n < max; k++) out[n++] = groupe[k];
    return n;
}

// v0.41 : le combat se joue dans une petite arène faite avec les tuiles du lieu (avant, c'était
// toujours le mur de la prison). On remplace un instant la grille pour profiter de bloc_a.
void exploration_fond_combat(void)
{
    static char vraie[CARTE_MAX][CARTE_MAX + 1];
    _Static_assert(sizeof(vraie) == sizeof(carte.grille), "taille de la grille");
    char sol = case_de(joueur.gx, joueur.gy);
    if (!strchr(",.mM", sol)) sol = ',';
    int w = carte.w, h = carte.h;
    memcpy(vraie, carte.grille, sizeof(vraie));
    carte.w = 16; carte.h = 12;
    for (int y = 0; y < 12; y++)
        for (int x = 0; x < 16; x++)
            carte.grille[y][x] = y < 3 ? '#' : sol;
    if (carte.theme >= THEME_ARCHIPEL) {          // un peu de décor au fond et sur les bords
        char a = sol == 'm' ? 'l' : 'A', r = sol == 'm' ? 'l' : 'r';
        carte.grille[3][0] = carte.grille[3][15] = a;
        carte.grille[3][5] = r;
        carte.grille[3][10] = sol == 'm' ? 'l' : 'a';
        if (sol != 'm') { carte.grille[4][15] = r; carte.grille[11][0] = 'a'; }
    }
    decors_banque(carte.theme);
    camera(0, 0);
    for (int y = 0; y < 12; y++)
        for (int x = 0; x < 16; x++)
            bloc_poser(x, y, bloc_a(x, y));
    memcpy(carte.grille, vraie, sizeof(vraie));
    carte.w = w; carte.h = h;
}

void exploration_regler_combat(void)
{
    combat_regler(carte.ennemi_nom, carte.ennemi_pv);
    if (rencontre_active >= 0) combat_regler_groupe(carte.rencontres[rencontre_active].groupe);
    // équipe choisie dans le menu (si ses membres sont toujours là), sinon automatique
    Personnage tous[12], eq[3];
    int n = exploration_groupe_complet(tous, 12), k = 0, v = 0;
    for (int j = 0; j < n; j++) if (!se_repose(tous[j])) tous[v++] = tous[j];      // v0.56
    n = v;
    for (int i = 0; i < nb_equipe_combat; i++)
        for (int j = 0; j < n; j++)
            if (tous[j] == equipe_combat[i] && k < 3) eq[k++] = tous[j];
    for (int j = 0; j < n && k < 3 && nb_equipe_combat == 0; j++) eq[k++] = tous[j];
    if (k == 0) { eq[0] = tous[0]; k = 1; }
    combat_regler_equipe(eq, k);
}

void exploration_apres_victoire(void)
{
    musique_lieu(carte.theme, carte.nom);
    exploration_reprendre();
    const char *ev = evenement_victoire();
    if (ev[0]) script_lancer(ev);
}

void exploration_apres_fuite(void)
{
    musique_lieu(carte.theme, carte.nom);
    exploration_reprendre();
}

// v0.20 : Vallée des Sources — pousser un rocher (« 0 ») d'une case. Sur une plaque
// (« 9 »), il s'y bloque (« ! »). Quand il n'y a plus de plaque libre sur la carte,
// le drapeau plaques_ID est levé et l'événement de la carte est lancé.
static bool pousser_rocher(int x, int y, Direction d)
{
    if (abs(joueur.gx - x) + abs(joueur.gy - y) != 1) return false;
    int bx, by, i;
    voisin(x, y, d, &bx, &by);
    if (bx < 0 || by < 0 || bx >= carte.w || by >= carte.h) return false;
    char b = case_de(bx, by);
    if (b != '9' && (bloquant(bx, by) || pnj_en(bx, by, &i) || rencontre_en(bx, by) >= 0)) {
        toast("Le rocher ne bouge pas");
        return false;
    }
    // v0.37 : à Glacebrume, un bloc de glace glisse jusqu'à un obstacle (ou s'arrête sur sa marque)
    if (carte.theme == THEME_GLACE && b != '9') {
        for (;;) {
            int nx, ny;
            voisin(bx, by, d, &nx, &ny);
            if (nx < 0 || ny < 0 || nx >= carte.w || ny >= carte.h) break;
            char n = case_de(nx, ny);
            if (n != '9' && (bloquant(nx, ny) || pnj_en(nx, ny, &i) || rencontre_en(nx, ny) >= 0)) break;
            if (nx == joueur.gx && ny == joueur.gy) break;
            bx = nx; by = ny; b = n;
            if (n == '9') break;
        }
    }
    changer_case(x, y, carte.sol_rocher ? carte.sol_rocher : ',');
    SON(POUSSER);
    changer_case(bx, by, b == '9' ? '!' : '0');
    mini_case(x, y);                   // v0.37 : la mini-carte suit le rocher (ou le bloc qui glisse)
    mini_case(bx, by);
    if (b == '9' && carte.plaques_id[0]) {
        bool reste = false;
        for (int yy = 0; yy < carte.h && !reste; yy++)
            for (int xx = 0; xx < carte.w; xx++)
                if (carte.grille[yy][xx] == '9') { reste = true; break; }
        char f[NOM_MAX];
        snprintf(f, sizeof(f), "plaques_%s", carte.plaques_id);
        if (!reste && !drapeau(f)) {
            drapeau_lever(f);
            script_lancer(carte.plaques_evenement);
        }
    }
    return true;
}

// Essaie de faire un pas. Renvoie true si le joueur touche l'ennemi.
static bool essayer_pas(Direction d)
{
    joueur.dir = d;
    int x, y;
    voisin(joueur.gx, joueur.gy, d, &x, &y);
    if (regle_ici() && !bloquant(x, y)) {                    // v0.60
        if (!regle_permet(joueur.gx, joueur.gy, regle_dir, d)) {
            static u32 dit; if (temps_de_jeu - dit > 50) { SON(RATE); toast(regle_dir == oppose(d) ? "Pas de demi-tour !" : carte.regle_type == 'g' ? "Interdit de tourner à gauche !" : carte.regle_type == 'd' ? "Interdit de tourner à droite !" : "Interdit de continuer tout droit !"); }
            dit = temps_de_jeu;
            joueur.dir = regle_dir; chemin.actif = false;
            return false;
        }
        regle_dir = d;
    }
    if ((rencontre_active = rencontre_en(x, y)) >= 0)
        return true;
    if (rochers_actifs() && case_de(x, y) == '0')
        pousser_rocher(x, y, d);       // v0.20 : on pousse le rocher, puis on avance
    if (!bloquant(x, y)) {
        int ax = joueur.gx, ay = joueur.gy;
        joueur.gx = x;
        joueur.gy = y;
        joueur.pas = 16;
        jumelle_pas(d);                // v0.56
        reve_pas(d);                   // v0.57
        if (carte.theme == THEME_MOISSON && case_de(x, y) == 'x') { changer_case(x, y, 'k'); SON(BLE); }   // v0.44 : la faucille
        mini_case(ax, ay);
        mini_case(x, y);
    }
    return false;
}

// v0.41 : Canyons Rouges — couloirs de vent. Sur une case N, R, C ou P (haut, bas, droite,
// gauche), le vent porte le joueur dans cette direction, même au-dessus du vide, jusqu'à ce
// qu'il se repose sur une case sans vent (ou qu'un obstacle l'arrête).
static int vent_en(int x, int y)
{
    if (carte.theme != THEME_CANYON && carte.theme != THEME_GEOLE) return -1;
    switch (case_de(x, y)) {
    case 'N': return HAUT;
    case 'R': return BAS;
    case 'C': return DROITE;
    case 'P': return GAUCHE;
    }
    return -1;
}

static bool vent_porte(void)
{
    int d = vent_en(joueur.gx, joueur.gy), x, y;
    if (d < 0) return false;
    voisin(joueur.gx, joueur.gy, (Direction)d, &x, &y);
    if (bloquant(x, y)) return false;
    if (chemin.actif) {
        chemin.actif = false;
        if (chemin.nb > 0) mini_case(chemin.x[chemin.nb - 1], chemin.y[chemin.nb - 1]);
    }
    essayer_pas((Direction)d);
    return true;
}

static Direction direction_vers(int x, int y, int nx, int ny)
{
    if (ny < y) return HAUT;
    if (ny > y) return BAS;
    if (nx < x) return GAUCHE;
    return DROITE;
}

static bool sortie_en(int x, int y)
{
    for (int i = 0; i < carte.nb_sorties; i++)
        if (carte.sorties[i].x == x && carte.sorties[i].y == y) return true;
    return false;
}

// Plus court chemin sur la grille (parcours en largeur)
// v0.60 : la règle du panneau : elle ne vaut qu'entre deux rangées ; dehors, on marche comme on veut
static bool regle_ici(void)
{
    if (!carte.regle_id[0]) return false;
    char f[NOM_MAX]; snprintf(f, sizeof(f), "regle_%s", carte.regle_id);
    return !drapeau(f);
}

static bool regle_permet(int x, int y, Direction der, Direction d)
{
    static const Direction GAUCHE_DE[4] = { [HAUT] = GAUCHE, [GAUCHE] = BAS, [BAS] = DROITE, [DROITE] = HAUT };
    if (y < carte.regle_h || y > carte.regle_b) return true;                 // devant l'entrée, après la sortie
    if (d == oppose(der)) return false;
    if (carte.regle_type == 'g') return d != GAUCHE_DE[der];
    if (carte.regle_type == 'd') return der != GAUCHE_DE[d];
    return !(d == der && case_de(x, y) == '+');
}

static void regle_recommencer(void)
{
    if (!regle_ici() || joueur.pas > 0) return;
    joueur.gx = carte.regle_x; joueur.gy = carte.regle_y; joueur.px = joueur.gx * 16; joueur.py = joueur.gy * 16; joueur.dir = regle_dir = HAUT; joueur.a_parcourir = 0;
    chemin.actif = false;
    historique_remplir();
    SON(PORTE);
    fondu_entree = 14;
    dessiner_panneau();
}

static bool regle_chemin(int cx, int cy, bool adjacent)                       // le plus court trajet permis (la case, et le dernier pas)
{
    static s16 prec[CARTE_MAX * CARTE_MAX * 4], file[CARTE_MAX * CARTE_MAX * 4];
    int W = carte.w, N = W * carte.h * 4, debut = 0, fin = 0, trouve = -1, dep = (joueur.gy * W + joueur.gx) * 4 + (int)regle_dir;
    for (int i = 0; i < N; i++) prec[i] = -2;
    prec[dep] = -1; file[fin++] = dep;
    while (debut < fin && trouve < 0) {
        int e = file[debut++], c = e / 4, x = c % W, y = c / W;
        if (adjacent ? abs(x - cx) + abs(y - cy) == 1 : x == cx && y == cy) { trouve = e; break; }
        for (int d = 0; d < 4; d++) {
            int nx, ny; voisin(x, y, (Direction)d, &nx, &ny);
            if (nx < 0 || ny < 0 || nx >= W || ny >= carte.h || bloquant(nx, ny) || !regle_permet(x, y, (Direction)(e % 4), (Direction)d)) continue;
            if (!(nx == cx && ny == cy) && sortie_en(nx, ny)) continue;
            int n = (ny * W + nx) * 4 + d;
            if (prec[n] == -2) { prec[n] = e; file[fin++] = n; }
        }
    }
    int nb = 0, zone = 0;                                    // le stylet ne résout pas l'énigme : deux carrefours à la fois, pas plus
    for (int e = trouve; e >= 0 && e != dep; e = prec[e]) { nb++; int y = e / 4 / W; zone += y >= carte.regle_h && y <= carte.regle_b; }
    bool loin = cy <= carte.regle_b && joueur.gy >= carte.regle_h && abs(cx - joueur.gx) + abs(cy - (joueur.gy > carte.regle_b ? carte.regle_b : joueur.gy)) > 7;
    if (loin) { SON(RATE); toast("Trop loin : un carrefour après l'autre"); return false; }
    if (trouve < 0 || zone > 7) { SON(RATE); toast("La règle ne le permet pas d'ici"); return false; }
    if (nb > (int)(sizeof(chemin.x) / sizeof(chemin.x[0]))) return false;
    chemin.nb = nb;
    for (int e = trouve, i = nb - 1; e != dep; e = prec[e], i--) { chemin.x[i] = e / 4 % W; chemin.y[i] = e / 4 / W; }
    chemin.indice = 0; chemin.actif = true;
    return true;
}

static bool calculer_chemin(int cx, int cy, bool adjacent)
{
    if (regle_ici()) return regle_chemin(cx, cy, adjacent);
    static s16 precedent[CARTE_MAX * CARTE_MAX];
    static s16 file[CARTE_MAX * CARTE_MAX];
    int debut = 0, fin = 0, W = carte.w, N = carte.w * carte.h;
    for (int i = 0; i < N; i++)
        precedent[i] = -2;
    int depart = joueur.gy * W + joueur.gx;
    precedent[depart] = -1;
    file[fin++] = depart;
    int trouve = -1;
    if (flamme.pas > 0) {        // v0.48 : avec une flamme, on prend le trajet le plus abrité (puis le plus court)
        static u16 cout[CARTE_MAX * CARTE_MAX];
        static bool dedans[CARTE_MAX * CARTE_MAX];
        memset(cout, 0xFF, sizeof(cout)); memset(dedans, 0, sizeof(dedans));
        cout[depart] = 0;
        for (int en_file = 1; en_file; en_file--) {
            int c = file[debut]; debut = (debut + 1) % N;
            dedans[c] = false;
            for (int d = 0; d < 4; d++) {
                int nx, ny;
                voisin(c % W, c / W, (Direction)d, &nx, &ny);
                if (nx < 0 || ny < 0 || nx >= W || ny >= carte.h || bloquant(nx, ny) || (!(nx == cx && ny == cy) && sortie_en(nx, ny))) continue;
                int n = ny * W + nx, q = cout[c] + (case_de(nx, ny) == 'm' ? 1 : 41);
                if (q >= cout[n]) continue;
                cout[n] = q; precedent[n] = c;
                if (!dedans[n]) { dedans[n] = true; file[fin] = n; fin = (fin + 1) % N; en_file++; }
            }
        }
        for (int i = 0; i < N; i++) {
            if (cout[i] == 0xFFFF || !(adjacent ? abs(i % W - cx) + abs(i / W - cy) == 1 : i % W == cx && i / W == cy)) continue;
            if (trouve < 0 || cout[i] < cout[trouve]) trouve = i;
        }
        debut = fin = 0;
    }
    while (debut < fin) {
        int c = file[debut++];
        int x = c % W, y = c / W;
        bool ok = adjacent ? (abs(x - cx) + abs(y - cy) == 1) : (x == cx && y == cy);
        if (ok) { trouve = c; break; }
        for (int d = 0; d < 4; d++) {
            int nx, ny;
            voisin(x, y, (Direction)d, &nx, &ny);
            if (nx < 0 || ny < 0 || nx >= W || ny >= carte.h) continue;
            int n = ny * W + nx;
            if (precedent[n] != -2 || bloquant(nx, ny)) continue;
            if (!(nx == cx && ny == cy) && vent_en(nx, ny) >= 0)
                continue;   // v0.41 : on n'entre dans le vent que si on le touche
            if (!(nx == cx && ny == cy) && sortie_en(nx, ny))
                continue;   // v0.20 : le chemin automatique ne passe jamais par une sortie (cercles !)
            precedent[n] = c;
            file[fin++] = n;
        }
    }
    if (trouve < 0)
        return false;
    int nb = 0;
    for (int c = trouve; c != depart; c = precedent[c])
        nb++;
    chemin.nb = nb;
    for (int c = trouve, i = nb - 1; c != depart; c = precedent[c], i--) {
        chemin.x[i] = c % W;
        chemin.y[i] = c / W;
    }
    chemin.indice = 0;
    chemin.actif = true;
    return true;
}

static void toucher_mini_carte(int tx, int ty)
{
    if (tx < mini_x || ty < mini_y) return;
    int cx = (tx - mini_x) / mini_case_px, cy = (ty - mini_y) / mini_case_px;
    if (cx >= carte.w || cy >= carte.h) return;
    if (trio_qui(cx, cy) >= 0) { trio_passer(trio_qui(cx, cy)); return; }      // v0.58 : toucher un ami, c'est passer à lui

    bool avait = chemin.actif && chemin.nb > 0;
    int ax = avait ? chemin.x[chemin.nb - 1] : 0, ay = avait ? chemin.y[chemin.nb - 1] : 0;
    chemin.actif = false;
    if (avait) mini_case(ax, ay);

    // toucher derrière une barrière = viser la personne derrière
    int i;
    char cc = case_de(cx, cy);
    bool interactif = objet_en(cx, cy) || cc == 'S' || cc == 'c'
                      || ((carte.theme == THEME_REFLETS || carte.theme == THEME_ORAGES || carte.theme == THEME_LABO || carte.theme == THEME_VERRE) && (cc == '/' || cc == '\\'))
                      || (rochers_actifs() && cc == '0')
                      || (carte.theme == THEME_MINE && (cc == 'u' || cc == 'o' || (carte.nb_quais && cx == wagon.x && cy == wagon.y)))    // v0.47
                      || (carte.colonnes_id[0] && cc && strchr(carte.theme == THEME_RONCE ? "_$*&@^" : "_$*", cc))                                                                     // v0.49
                      || (carte.marees_id[0] && cc == '*')                                                                                     // v0.66
                      || (carte.ombres_id[0] && cc == '*')                                                                                     // v0.65
                      || (carte.roulis_id[0] && cc && strchr("^_()!", cc))                                                                      // v0.63
                      || (carte.pesee_id[0] && (cc == '_' || cc == '$'))                                                                       // v0.61
                      || (carte.lampes_id[0] && (cc == 'u' || cc == 'o'))                                                                      // v0.59
                      || (carte.egare_id[0] && cc == '*')                                                                                      // v0.51
                      || (carte.flamme_id[0] && (cc == 'u' || cc == 'o' || cc == '{'));                                                         // v0.48
    if (pnj_en(cx, cy, &i) || interactif) chemin.but = BUT_PARLER;
    else if (rencontre_en(cx, cy) >= 0)
        chemin.but = BUT_COMBAT;
    else if (cx == joueur.gx && cy == joueur.gy) { agir(); return; }
    else chemin.but = BUT_ALLER;
    chemin.cible_x = cx;
    chemin.cible_y = cy;

    if (chemin.but == BUT_PARLER) {
        // case libre la plus proche face au personnage (éventuellement derrière une barrière)
        for (int d = 0; d < 4; d++) {
            int bx, by;
            voisin(cx, cy, (Direction)d, &bx, &by);
            if (case_de(bx, by) == 'B') {
                int fx, fy;
                voisin(bx, by, (Direction)d, &fx, &fy);
                if (!bloquant(fx, fy) || (fx == joueur.gx && fy == joueur.gy)) {
                    chemin.cible_x = bx; // on vise la barrière
                    chemin.cible_y = by;
                    break;
                }
            }
        }
    }
    bool adjacent = chemin.but != BUT_ALLER;
    if (adjacent && abs(joueur.gx - chemin.cible_x) + abs(joueur.gy - chemin.cible_y) == 1) {
        chemin.nb = 0;
        chemin.indice = 0;
        chemin.actif = true;
    } else if (!calculer_chemin(chemin.cible_x, chemin.cible_y, adjacent)) {
        if (carte.theme == THEME_CANYON && chemin.but == BUT_ALLER && !bloquant(cx, cy))
            toast("Touche le vent pour te laisser porter");
        return;
    }
    if (chemin.nb > 0)
        mini_case(chemin.x[chemin.nb - 1], chemin.y[chemin.nb - 1]);
}

static bool suivre_chemin(void)
{
    if (chemin.indice < chemin.nb) {
        int nx = chemin.x[chemin.indice], ny = chemin.y[chemin.indice];
        if (bloquant(nx, ny)) { chemin.actif = false; return false; }
        chemin.indice++;
        return essayer_pas(direction_vers(joueur.gx, joueur.gy, nx, ny));
    }
    chemin.actif = false;
    if (chemin.cible_x != joueur.gx || chemin.cible_y != joueur.gy) joueur.dir = direction_vers(joueur.gx, joueur.gy, chemin.cible_x, chemin.cible_y);      // v0.60 : arrivé pile sur la case, on garde sa direction
    if (chemin.but == BUT_PARLER)
        agir();
    else if (chemin.but == BUT_COMBAT)
        return essayer_pas(joueur.dir);
    return false;
}

// ===========================================================================
// Scènes scriptées : cartes/evenements.txt
// ===========================================================================
// v0.50 : seul l'index reste en mémoire ; l'événement est lu au moment de le lancer (à libérer ensuite)
static char *chercher_evenement(const char *nom)
{
    static struct { unsigned hache, pos, taille; } *index;
    static int nb;
    unsigned tete[2];
    if (!index && fichier_lire_morceau("nitro:/index.bin", 0, tete, 8) && tete[1] > 0 && tete[1] < 20000) {        // v0.53
        char *garde = malloc(tete[1] * 12);
        if (garde && fichier_lire_morceau("nitro:/index.bin", 8 + tete[0] * 12, garde, tete[1] * 12)) { index = (void *)garde; nb = tete[1]; }
        else free(garde);
    }
    if (!index) {
        char *t = fichier_lire("nitro:/cartes/evenements.txt", NULL);
        if (!t) return NULL;
        const char *p, *n, *fin; int l, total = 0;
        for (p = t; (p = texte_bloc(p, &n, &l, &fin)); p = fin) total++;
        char *garde = malloc(total * sizeof(*index));
        if (!garde) { free(t); return NULL; }
        index = (void *)garde;
        for (p = t; (p = texte_bloc(p, &n, &l, &fin)); p = fin) { index[nb].hache = texte_hache(n, l); index[nb].pos = p - t; index[nb++].taille = fin - p; }
        free(t);
    }
    unsigned h = texte_hache(nom, -1);
    for (int i = 0; i < nb; i++) {
        if (index[i].hache != h) continue;
        char *t = malloc(index[i].taille + 1);
        if (!t || !fichier_lire_morceau("nitro:/cartes/evenements.txt", index[i].pos, t, index[i].taille)) { free(t); return NULL; }
        t[index[i].taille] = 0;
        return t;
    }
    return NULL;
}

void exploration_preparer(void) { free(chercher_evenement("")); }   // l'index, dès le démarrage

static bool script_lancer(const char *nom)
{
    char *bloc = chercher_evenement(nom);
    const char *p = bloc;
    if (!p) return false;
    script.nb = 0;
    while (*p && script.nb < SCRIPT_MAX_LIGNES) {
        const char *n = strchr(p, '\n');
        int l = n ? (int)(n - p) : (int)strlen(p);
        if (l > 127) l = 127;
        char *d = script.lignes[script.nb];
        memcpy(d, p, l);
        d[l] = 0;
        if (l && d[l - 1] == '\r') d[--l] = 0;
        if (l && d[0] != '#' && !(d[0] == '=' && d[1] == '='))
            script.nb++;
        p = n ? n + 1 : "";
    }
    free(bloc);
    // conditions en tête : « si DRAPEAU » / « si_pas DRAPEAU »
    script.pc = 0;
    while (script.pc < script.nb) {
        char a[16], b[NOM_MAX];
        if (sscanf(script.lignes[script.pc], "%15s %31s", a, b) != 2) break;
        if (!strcmp(a, "si")) { if (!drapeau(b)) return false; }
        else if (!strcmp(a, "si_pas")) { if (drapeau(b)) return false; }
        else break;
        script.pc++;
    }
    script.actif = true;
    script.attente = 0;
    script.attend_dialogue = false;
    script.attend_acteur = NULL;
    chemin.actif = false;
    return true;
}

static Acteur *acteur(const char *id)
{
    if (!strcmp(id, "joueur")) return &joueur;
    for (int i = 0; i < carte.nb_pnj; i++)
        if (!strcmp(carte.pnj[i].id, id))
            return &pnj[i];
    return NULL;
}

static void script_maj(void)
{
    if (script.flash > 0) {
        script.flash--;
        int f = script.flash > 15 ? 30 - script.flash : script.flash;
        setBrightness(3, f);   // vers le blanc puis retour
        if (script.flash > 0) return;
    }
    while (script.actif) {
        if (cinematique_en_transition()) return;   // fondu d'une cinématique
        if (script.attente > 0) { script.attente--; return; }
        if (script.attend_dialogue) {
            if (dialogue_actif()) return;
            script.attend_dialogue = false;
        }
        if (choix.actif || generique_actif() || recit_actif() || melodie_active() || constel_active() || forger_active() || temoin_actif() || coeur_actif()) return;
        if (script.attend_acteur) {
            if (script.attend_acteur->pas > 0 || script.attend_acteur->a_parcourir > 0)
                return;
            script.attend_acteur = NULL;
        }
        if (script.pc >= script.nb) { script.actif = false; dessiner_panneau(); return; }

        char m[5][NOM_MAX] = { { 0 } };
        int n = sscanf(script.lignes[script.pc++], "%31s %31s %31s %31s %31s", m[0], m[1],
                       m[2], m[3], m[4]);
        if (n <= 0) continue;
        const char *c = m[0];
        if (!strcmp(c, "dialogue")) {
            dialogue_lancer(m[1], ETQ_SCRIPT);
            script.attend_dialogue = true;
            return;
        } else if (!strcmp(c, "attendre")) {
            script.attente = atoi(m[1]);
        } else if (!strcmp(c, "deplacer")) {          // deplacer ID DIRECTION CASES
            Acteur *a = acteur(m[1]);
            Direction d;
            if (a && direction_lire(m[2], &d)) {
                a->dir = d;
                a->a_parcourir = atoi(m[3]);
                script.attend_acteur = a;
            }
        } else if (!strcmp(c, "regarder")) {          // regarder ID DIRECTION
            Acteur *a = acteur(m[1]);
            Direction d;
            if (a && direction_lire(m[2], &d)) a->dir = d;
            dessiner_sprites();
        } else if (!strcmp(c, "apparaitre") || !strcmp(c, "cacher")) {
            Acteur *a = acteur(m[1]);
            if (a && a != &joueur) a->visible = (c[0] == 'a');
            dessiner_sprites();
        } else if (!strcmp(c, "tuile")) {             // tuile X Y CARACTERE
            changer_case(atoi(m[1]), atoi(m[2]), m[3][0]);
            mini_case(atoi(m[1]), atoi(m[2]));
        } else if (!strcmp(c, "remplacer")) {         // v0.20 : remplacer A B (toute la carte)
            for (int y = 0; y < carte.h; y++)
                for (int x = 0; x < carte.w; x++)
                    if (carte.grille[y][x] == m[1][0]) {
                        changer_case(x, y, m[2][0]);
                        mini_case(x, y);
                    }
        } else if (!strcmp(c, "drapeau")) {
            drapeau_lever(m[1]);
        } else if (!strcmp(c, "drapeau_baisser")) {   // v0.14
            drapeau_baisser(m[1]);
        } else if (!strcmp(c, "secousse")) {
            secousse = atoi(m[1]);
            if (secousse > 5) SON(GRONDEMENT);
            if (cinematique_active())
                cinematique_secousse(secousse);
        } else if (!strcmp(c, "emotion")) {           // emotion ID ! | ? | ... | note | colere | sueur
            Emotion *e = emotion_de(m[1]);
            int img = emotion_image(m[2]);
            if (e && img >= 0) { e->image = img; e->t = EMOTION_DUREE; }
        } else if (!strcmp(c, "sort")) {              // sort ID rouge|orange|vert|noir
            int p = perso_de(m[1]);
            CategorieSort cat = magie_categorie(m[2]);
            if (p >= 0 && cat != SORT_AUCUN) magie_lancer((Personnage)p, cat);
        } else if (!strcmp(c, "fin_sort")) {          // fin_sort ID
            int p = perso_de(m[1]);
            if (p >= 0) magie_finir((Personnage)p);
        } else if (!strcmp(c, "chapitre")) {          // chapitre N : carte de titre
            chapitre_courant = atoi(m[1]);
            char id[24];
            snprintf(id, sizeof(id), "titre_chapitre_%d", chapitre_courant);
            cinematique_titre(exploration_nom_chapitre(chapitre_courant),
                              histoire_premiere_ligne(id));
            return;
        } else if (!strcmp(c, "carton")) {            // carton SCENE (v0.67) : une carte de titre (le nom, puis le texte de la première réplique)
            const Replique *r; if (histoire_scene(m[1], &r) > 0) { cinematique_titre(r->nom, r->texte); return; }
        } else if (!strcmp(c, "generique")) {         // generique SCENE (v0.67)
            generique_lancer(m[1]);
            return;
        } else if (!strcmp(c, "cinematique")) {
            cinematique_lancer(m[1]);
            return;
        } else if (!strcmp(c, "fin_cinematique")) {
            cinematique_finir(redessiner_haut);
            return;
        } else if (!strcmp(c, "masque")) {            // masque N (v0.45)
            SON(MASQUE);
            masque_mettre(atoi(m[1]));
            dessiner_sprites();
        } else if (!strcmp(c, "musique")) {           // musique NOM | musique lieu (v0.45)
            if (!strcmp(m[1], "lieu")) musique_retour_lieu(); else if (!strcmp(m[1], "rien")) musique(-1); else musique(musique_par_nom(m[1]));
        } else if (!strcmp(c, "flash")) {
            SON(ECLAIR);
            script.flash = 30;
            return;
        } else if (!strcmp(c, "dialogue_selon")) {    // dialogue_selon DRAPEAU SI_LEVE SINON
            dialogue_lancer(drapeau(m[1]) ? m[2] : m[3], ETQ_SCRIPT);
            script.attend_dialogue = true;
            return;
        } else if (!strcmp(c, "groupe_cacher")) {     // groupe_cacher [tout] : mise en scène
            suiveurs_caches = true;
            chef_cache = n >= 2 && !strcmp(m[1], "tout");
            dessiner_sprites();
        } else if (!strcmp(c, "groupe_montrer")) {
            suiveurs_caches = chef_cache = false;
            historique_remplir();
            dessiner_sprites();
        } else if (!strcmp(c, "seul")) {               // seul PERSONNAGE : il n'y a plus que lui (v0.65) ; ensuite, groupe_ajouter
            int p = carte_perso_par_nom(m[1]);
            if (p >= 0) { chef = (Personnage)p; nb_groupe = 0; nb_equipe_combat = 1; equipe_combat[0] = chef; historique_remplir(); dessiner_sprites(); }
        } else if (!strcmp(c, "angel_bloquer")) {      // v0.64 (DidiKaria) : il ne peut plus quitter sa forme féminine ; et il ne combat plus
            int k = angel_du_groupe();
            if (k >= 0 && groupe[k] == P_ANGEL_DEMON) angel_changer_forme();
            if (chef == P_ANGEL_DEMON) { equipe_devenir(P_ANGEL_DEMON, P_ANGEL_ANGE); chef = P_ANGEL_ANGE; }
            drapeau_baisser("angel_demon"); drapeau_lever("angel_bloque");
            dessiner_sprites();
        } else if (!strcmp(c, "perdre")) {             // perdre PERSONNAGE CHEF : il quitte le groupe, qui que ce soit devant ; CHEF passe en tête, l'ancien chef reste (v0.63)
            int p = carte_perso_par_nom(m[1]), q = carte_perso_par_nom(m[2]);
            if (p >= 0 && q >= 0) {
                Personnage tous[MAX_GROUPE + 1]; int nt = 0;
                if (chef != (Personnage)p && chef != (Personnage)q) tous[nt++] = chef;
                for (int k = 0; k < nb_groupe; k++) if (groupe[k] != (Personnage)p && groupe[k] != (Personnage)q) tous[nt++] = groupe[k];
                chef = (Personnage)q; nb_groupe = 0;
                for (int k = 0; k < nt && nb_groupe < MAX_GROUPE; k++) groupe[nb_groupe++] = tous[k];
                nb_equipe_combat = 1; equipe_combat[0] = chef;
                for (int k = 0; k < nb_groupe && nb_equipe_combat < 3; k++) if (!se_repose(groupe[k])) equipe_combat[nb_equipe_combat++] = groupe[k];
                groupe_niveler();
                historique_remplir(); dessiner_sprites();
            }
        } else if (!strcmp(c, "groupe_retirer")) {    // groupe_retirer PERSONNAGE
            int p = carte_perso_par_nom(m[1]);
            for (int k = 0; k < nb_groupe; k++)
                if (groupe[k] == (Personnage)p) {
                    for (int j = k; j < nb_groupe - 1; j++) groupe[j] = groupe[j + 1];
                    nb_groupe--;
                    break;
                }
            {                                             // v0.53 : il quitte aussi l'équipe de combat, et quelqu'un prend sa place
                int e = 0, avant = nb_equipe_combat;
                for (int k = 0; k < nb_equipe_combat; k++) if (equipe_combat[k] != (Personnage)p) equipe_combat[e++] = equipe_combat[k];
                nb_equipe_combat = e;
                for (int k = 0; k < nb_groupe && e < avant; k++) {
                    bool deja = false;
                    for (int j = 0; j < e; j++) deja |= equipe_combat[j] == groupe[k];
                    deja |= se_repose(groupe[k]);
                    if (!deja) equipe_combat[e++] = groupe[k];
                }
                nb_equipe_combat = e;
            }
            dessiner_panneau();
        } else if (!strcmp(c, "chef")) {               // chef PERSONNAGE : il passe en tête ; l'ancien chef quitte le groupe (v0.47)
            int p = carte_perso_par_nom(m[1]);
            if (p >= 0 && chef != (Personnage)p) {
                int j = 0;
                for (int k = 0; k < nb_groupe; k++) if (groupe[k] != (Personnage)p) groupe[j++] = groupe[k];
                nb_groupe = j;
                int e = 0;
                for (int k = 0; k < nb_equipe_combat; k++) if (equipe_combat[k] != chef) equipe_combat[e++] = equipe_combat[k];
                nb_equipe_combat = e;
                chef = (Personnage)p;
                groupe_niveler();
                historique_remplir();
            }
            dessiner_panneau();
        } else if (!strcmp(c, "groupe_garder")) {      // v0.59 : quelqu'un part seul ; les autres attendent (drapeaux jg_RANG_PERSO)
            char f[NOM_MAX]; snprintf(f, sizeof(f), "jg_0_%d", (int)chef); drapeau_lever(f);
            for (int k = 0; k < nb_groupe; k++) { snprintf(f, sizeof(f), "jg_%d_%d", k + 1, (int)groupe[k]); drapeau_lever(f); }
        } else if (!strcmp(c, "groupe_rendre")) { groupe_rendre(equipe_niveau(chef)); historique_remplir(); dessiner_panneau();
        } else if (!strcmp(c, "jadis_entrer")) { jadis_entrer(); dessiner_panneau();      // v0.58
        } else if (!strcmp(c, "jadis_sortir")) { jadis_sortir(); dessiner_panneau();
        } else if (!strcmp(c, "groupe_vider")) {      // Xavier seul (début du prologue)
            nb_groupe = 0;
            dessiner_panneau();
        } else if (!strcmp(c, "groupe_ajouter")) {
            int p = carte_perso_par_nom(m[1]);
            if (p >= 0 && nb_groupe < MAX_GROUPE && !membre_present((Personnage)p)) {
                groupe[nb_groupe++] = p;
                groupe_niveler();
            }
            dessiner_panneau();
        } else if (!strcmp(c, "aller")) {              // aller CARTE ENTREE
            script.actif = false;
            changer_carte(m[1], m[2]);
            return;
        } else if (!strcmp(c, "positionner")) {       // positionner ID X Y
            Acteur *a = acteur(m[1]);
            if (a) {
                a->gx = atoi(m[2]); a->gy = atoi(m[3]);
                a->px = a->gx * 16; a->py = a->gy * 16;
                a->pas = 0; a->a_parcourir = 0;
                if (a == &joueur) historique_remplir();
            }
            dessiner_sprites();
        } else if (!strcmp(c, "cloches")) {           // cloches COUPS
            cloches_sonner(atoi(m[1]));
        } else if (!strcmp(c, "objet")) {             // objet NOM (avec espaces)
            const char *nom = script.lignes[script.pc - 1] + 5;
            while (*nom == ' ') nom++;
            sac_ajouter(nom);
            char msg[80];
            snprintf(msg, sizeof(msg), "Objet obtenu : %s", nom);
            toast(msg);
            SON(OBJET);
        } else if (!strcmp(c, "sauvegarder")) {
            // v0.47 : si l'on part juste après, on enregistre à l'arrivée (sinon, en reprenant la
            // partie, on se retrouverait dans un lieu dont l'histoire est déjà passée)
            if (script.pc < script.nb && !strncmp(script.lignes[script.pc], "aller ", 6)) sauver_a_l_arrivee = true;
            else sauvegarder();
        } else if (!strcmp(c, "retour_titre")) {
            script.actif = false;
            demande_titre = true;
            return;
        } else if (!strcmp(c, "fin")) {
            script.actif = false;
            dessiner_panneau();
            return;
        } else if (!strcmp(c, "inversion")) {         // v0.43 : inversion SCENE NUMERO TOTAL (sort interdit)
            inversion_lancer(histoire_premiere_ligne(m[1]), atoi(m[2]), atoi(m[3]));
            return;
        } else if (!strcmp(c, "ranger")) {
            // (voir aussi melodie)
            // ranger SCENE (v0.46) : remettre les phrases dans l'ordre ; lève recit_SCENE
            snprintf(recit_id, sizeof(recit_id), "recit_%.24s", m[1]);
            recit_lancer(m[1]);
            return;
        } else if (!strcmp(c, "colonnes_baisser")) {   // v0.49 : elles restent toutes baissées, pour de bon
            if (carte.colonnes_id[0]) {
                char f[NOM_MAX]; snprintf(f, sizeof(f), "colonnes_%s", carte.colonnes_id);
                drapeau_lever(f);
                for (int y = 0; y < carte.h; y++)
                    for (int x = 0; x < carte.w; x++)
                        for (int k = 0; k < 3; k++) if (carte.grille[y][x] == COL_HAUT[k]) { changer_case(x, y, COL_BAS[k]); mini_case(x, y); }
            }
        } else if (!strcmp(c, "coeur")) {              // coeur ID (v0.59) ; lève coeur_ID
            snprintf(coeur_id, sizeof(coeur_id), "coeur_%.20s", m[1]);
            if (drapeau(coeur_id)) continue;
            coeur_lancer();
            return;
        } else if (!strcmp(c, "temoignage")) {
            // temoignage ID PHRASE PREUVE (v0.54) : trouver la contradiction ; lève temoin_ID
            snprintf(temoin_id, sizeof(temoin_id), "temoin_%.20s", m[1]);
            if (drapeau(temoin_id)) continue;     // déjà réfuté : on reprend le procès où on l'avait laissé
            temoin_lancer(m[1], atoi(m[2]), atoi(m[3]));
            return;
        } else if (!strcmp(c, "forger")) {
            // forger PIECE (v0.53) : frapper au bon moment ; lève forge_PIECE
            snprintf(forge_id, sizeof(forge_id), "forge_%.20s", m[1]);
            forger_lancer(m[1]);
            return;
        } else if (!strcmp(c, "constellation")) {
            // constellation NOM (v0.52) : la retracer au stylet ; lève constel_NOM
            snprintf(constel_id, sizeof(constel_id), "constel_%.20s", m[1]);
            constel_lancer(m[1]);
            return;
        } else if (!strcmp(c, "melodie")) {
            // melodie ID NOTES (v0.49) : écouter puis rejouer ; lève melodie_ID
            snprintf(melodie_id, sizeof(melodie_id), "melodie_%.20s", m[1]);
            melodie_lancer(m[2]);
            return;
        } else if (!strcmp(c, "page")) {               // le bruit d'une page qu'on tourne (v0.46)
            SON(PAGE);
        } else if (!strcmp(c, "choix")) {
            // choix ID BONNE Réponse 1|Réponse 2|Réponse 3 : lève choix_ID si c'est juste
            const char *r = script.lignes[script.pc - 1];
            for (int k = 0; k < 3 && *r; k++) {        // saute « choix ID BONNE »
                while (*r && *r != ' ') r++;
                while (*r == ' ') r++;
            }
            memset(&choix, 0, sizeof(choix));
            snprintf(choix.id, sizeof(choix.id), "choix_%s", m[1]);
            choix.bonne = atoi(m[2]) - 1;
            while (*r && choix.nb < 4) {
                const char *f = strchr(r, '|');
                int l = f ? (int)(f - r) : (int)strlen(r);
                if (l > 39) l = 39;
                memcpy(choix.rep[choix.nb], r, l);
                choix.rep[choix.nb++][l] = 0;
                r = f ? f + 1 : r + l;
            }
            drapeau_baisser(choix.id);
            choix.actif = true;
            dessiner_choix();
            return;
        } else if (!strcmp(c, "retirer_objet")) {      // retirer_objet NOM (avec espaces)
            const char *nom = script.lignes[script.pc - 1] + 13;
            while (*nom == ' ') nom++;
            sac_retirer(nom);
        } else if (!strcmp(c, "arreter_si_pas_objet") || !strcmp(c, "arreter_si_objet")) {
            const char *nom = script.lignes[script.pc - 1] + strlen(c);
            while (*nom == ' ') nom++;
            bool a = sac_contient(nom);
            if (c[10] == '_' && c[11] == 'p' ? !a : a) {
                script.actif = false;
                dessiner_panneau();
                return;
            }
        } else if (!strcmp(c, "arreter_si_moins")) {   // arreter_si_moins PREFIXE N
            if (drapeaux_compter(m[1]) < atoi(m[2])) {
                script.actif = false;
                dessiner_panneau();
                return;
            }
        } else if (!strcmp(c, "arreter_si") || !strcmp(c, "arreter_si_pas")) {
            // v0.14 : arreter_si DRAPEAU / arreter_si_pas DRAPEAU (au milieu d'un script)
            bool leve = drapeau(m[1]);
            if (c[10] == 0 ? leve : !leve) {
                script.actif = false;
                dessiner_panneau();
                return;
            }
        }
    }
}

// Déplacement d'un personnage d'une case (2 px par image)
static bool avancer(Acteur *a, bool est_joueur)
{
    if (a->pas == 0 && a->a_parcourir > 0) {
        int x, y;
        voisin(a->gx, a->gy, a->dir, &x, &y);
        int ax = a->gx, ay = a->gy;
        a->gx = x; a->gy = y;
        a->pas = 16;
        a->a_parcourir--;
        mini_case(ax, ay);
        mini_case(x, y);
    }
    if (a->pas == 0)
        return false;
    switch (a->dir) {
        case HAUT: a->py -= 2; break;
        case BAS: a->py += 2; break;
        case GAUCHE: a->px -= 2; break;
        case DROITE: a->px += 2; break;
    }
    a->pas -= 2;
    if (est_joueur) {
        histo_tete = (histo_tete + 1) % HISTO;
        histo[histo_tete].x = a->px;
        histo[histo_tete].y = a->py;
        histo[histo_tete].dir = a->dir;
    }
    return a->pas == 0;
}

// ===========================================================================
// Mise à jour (une fois par image)
// ===========================================================================
unsigned long exploration_temps_de_jeu(void) { return temps_de_jeu / 60; }

// Temps de jeu et chapitre inscrits dans la sauvegarde (écran titre) ; -1 si inconnu
long exploration_temps_sauvegarde(int *chapitre)
{
    FILE *f = sauvegarde_ouvrir(false);
    if (chapitre) *chapitre = -1;
    if (!f)
        return -1;
    char ligne[96];
    long t = -1;
    while (fgets(ligne, sizeof(ligne), f)) {
        if (!strncmp(ligne, "temps ", 6))
            t = strtol(ligne + 6, NULL, 10);
        if (chapitre && !strncmp(ligne, "chapitre ", 9))
            *chapitre = atoi(ligne + 9);
    }
    fclose(f);
    return t;
}
void exploration_compter_temps(void) { temps_de_jeu++; }

// v0.25 : les pièges à pointes du château montent et descendent (« * » levées, « + » baissées)
static void pieges_maj(void)
{
    if (carte.theme != THEME_CHATEAU || anim % 80) return;
    bool lever = (anim / 80) % 2;
    for (int y = 0; y < carte.h; y++)
        for (int x = 0; x < carte.w; x++) {
            char c = carte.grille[y][x];
            if (lever && c == '+' && !(x == joueur.gx && y == joueur.gy)) { changer_case(x, y, '*'); mini_case(x, y); }
            else if (!lever && c == '*') { changer_case(x, y, '+'); mini_case(x, y); }
        }
}

// v0.43 : les yeux de la Geôle. Chacun regarde dans une direction, puis dans la suivante ; son
// regard s'élargit après deux cases et s'arrête aux murs, colonnes et objets. Être vu ramène à
// l'entrée de la salle. Le dernier quart de seconde, le regard clignote : il va tourner.
static bool yeux_ouverts(void) { return carte.nb_yeux > 0 && !drapeau(carte.theme == THEME_LIVRES ? "li_fini" : carte.theme == THEME_JADIS ? "ja_plus_de_rondes" : "yeux_fermes"); }

static void yeux_maj(void)
{
    if ((carte.theme != THEME_GEOLE && carte.theme != THEME_LIVRES && carte.theme != THEME_JADIS) || !carte.nb_yeux || anim % 5) return;
    static unsigned char vu[CARTE_MAX][CARTE_MAX];
    memset(vu, 0, sizeof(vu));
    static const int DX[4] = { 0, 0, -1, 1 }, DY[4] = { -1, 1, 0, 0 };
    if (yeux_ouverts())
        for (int k = 0; k < carte.nb_yeux; k++) {
            int n = strlen(carte.yeux[k].dirs), per = carte.yeux[k].periode;
            if (!n || per < 20) continue;
            char lettre = carte.yeux[k].dirs[(anim / per) % n];
            int d = lettre == 'H' ? HAUT : lettre == 'B' ? BAS : lettre == 'G' ? GAUCHE : lettre == 'D' ? DROITE : -1;
            if (d < 0 || (per - anim % per < 16 && (anim / 5) % 2)) continue;     // '-' : l'œil est fermé
            for (int cote = -1; cote <= 1; cote++)
                for (int pas = 1; pas <= 7; pas++) {
                    int x = carte.yeux[k].x + DX[d] * pas, y = carte.yeux[k].y + DY[d] * pas;
                    if (cote && pas < 3) continue;
                    if (DX[d]) y += cote; else x += cote;
                    char c = case_de(x, y);
                    if (!strchr(",.f:m", c)) break;
                    vu[y][x] = 1;
                }
        }
    for (int y = 0; y < carte.h; y++)
        for (int x = 0; x < carte.w; x++)
            if (vu[y][x] != faisceau[y][x]) {
                faisceau[y][x] = vu[y][x];
                bloc_poser(x, y, bloc_a(x, y));
                if (!dialogue_actif() && !script.actif) mini_case(x, y);   // on les suit aussi sur la mini-carte
            }
}

// Vrai si le chef est pris dans un regard (et qu'on le ramène à l'entrée)
static bool yeux_reperer(void)
{
    if ((carte.theme != THEME_GEOLE && carte.theme != THEME_LIVRES && carte.theme != THEME_JADIS) || !yeux_ouverts() || script.actif || dialogue_actif() || epreuve_active()
        || panneau_infos || choix.actif || fondu_entree > 0 || fondu_sortie > 0) return false;
    if (!faisceau[joueur.gy][joueur.gx]) return false;
    for (int i = 0; i < carte.nb_entrees; i++)
        if (carte.entrees[i].x == joueur.gx && carte.entrees[i].y == joueur.gy) return false;
    secousse = 12;
    chemin.actif = false;
    static char ici[NOM_MAX];
    snprintf(ici, sizeof(ici), "%s", carte.nom);
    changer_carte(ici, derniere_entree_carte);
    drapeau_lever("vu_par_oeil");
    return true;
}

void exploration_eclaircir(void)               // on arrive : retour de la lumière (v0.70 : même si un dialogue s'ouvre aussitôt)
{
    if (fondu_entree <= 0 || cinematique_active()) return;
    fondu_entree--;
    setBrightness(1, -(fondu_entree * 16 / FONDU_LIEU));
}

ResultatExplo exploration_maj(void)
{
    anim++;
    decors_animer(anim);
    pieges_maj();
    yeux_maj();
    static bool repere;                        // le message attend la fin du fondu
    if (yeux_reperer()) repere = true;
    else if (repere && fondu_sortie == 0 && fondu_entree == 0) { repere = false; toast(carte.theme == THEME_LIVRES ? "Chut ! Retour à l'entrée." : "Repéré ! Retour à l'entrée."); SON(ALERTE); }
    emotion_avancer(&emo_joueur);
    for (int k = 0; k < MAX_GROUPE; k++) emotion_avancer(&emo_groupe[k]);
    for (int i = 0; i < CARTE_MAX_PNJ; i++) emotion_avancer(&emo_pnj[i]);
    if (fondu_sortie > 0) {                 // on quitte le lieu : fondu au noir
        fondu_sortie--;
        setBrightness(1, -(16 - fondu_sortie * 16 / FONDU_LIEU));
        if (fondu_sortie == 0) {
            charger_carte(prochaine_carte, prochaine_entree);
            if (sauver_a_l_arrivee) { sauver_a_l_arrivee = false; sauvegarder(); }
        } else
            dessiner_sprites();
        return EXPLO_RIEN;
    }
    exploration_eclaircir();
    bool cine = cinematique_active();
    if (banniere > 0 && --banniere == 0 && !cine)
        surf_rect(&ecran_haut, 0, 150, ECRAN_L, 36, TRANSPARENT);
    if (secousse > 0) secousse--;
    if (toast_duree > 0 && --toast_duree == 0 && !cine)
        surf_rect(&ecran_haut, 0, 4, ECRAN_L, 24, TRANSPARENT);

    if (demande_titre) {
        demande_titre = false;
        return EXPLO_RETOUR_TITRE;
    }

    // --- le sort interdit : une phrase à dire à l'envers (v0.43) ---
    if (inversion_active()) {
        if (inversion_maj()) { script.flash = 30; dessiner_panneau(); }
        mettre_a_jour_camera();
        if (!cinematique_active()) dessiner_sprites();
        return EXPLO_RIEN;
    }

    // --- le générique (v0.67) ---
    if (generique_actif()) {
        if (generique_maj()) dessiner_panneau();
        script_maj();
        return EXPLO_RIEN;
    }

    // --- une histoire à remettre dans l'ordre (v0.46) ---
    if (recit_actif()) {
        int res = dialogue_actif() ? 0 : recit_maj();
        if (res > 0) drapeau_lever(recit_id);
        if (res) dessiner_panneau();
        script_maj();
        mettre_a_jour_camera();
        dessiner_sprites();
        return EXPLO_RIEN;
    }

    // --- un cœur à tenir (v0.59) ---
    if (coeur_actif()) {
        if (coeur_maj()) { drapeau_lever(coeur_id); dessiner_panneau(); }
        script_maj();
        mettre_a_jour_camera();
        dessiner_sprites();
        return EXPLO_RIEN;
    }

    // --- un témoignage (v0.54) ---
    if (temoin_actif()) {
        int res = dialogue_actif() ? 0 : temoin_maj();
        if (res > 0) drapeau_lever(temoin_id);
        if (res) dessiner_panneau();
        script_maj();
        mettre_a_jour_camera();
        dessiner_sprites();
        return EXPLO_RIEN;
    }

    // --- une pièce à forger (v0.53) ---
    if (forger_active()) {
        int res = dialogue_actif() ? 0 : forger_maj();
        if (res > 0) drapeau_lever(forge_id);
        if (res) dessiner_panneau();
        script_maj();
        mettre_a_jour_camera();
        dessiner_sprites();
        return EXPLO_RIEN;
    }

    // --- une constellation à retracer (v0.52) ---
    if (constel_active()) {
        int res = dialogue_actif() ? 0 : constel_maj();
        if (res > 0) drapeau_lever(constel_id);
        if (res) dessiner_panneau();
        script_maj();
        mettre_a_jour_camera();
        dessiner_sprites();
        return EXPLO_RIEN;
    }

    // --- une mélodie à rejouer (v0.49) ---
    if (melodie_active()) {
        int res = dialogue_actif() ? 0 : melodie_maj();
        if (res > 0) drapeau_lever(melodie_id);
        if (res) dessiner_panneau();
        script_maj();
        mettre_a_jour_camera();
        dessiner_sprites();
        return EXPLO_RIEN;
    }

    // --- question à choix multiples (v0.15) ---
    if (choix.actif) {
        if (entrees.touche && !dialogue_actif())
            for (int i = 0; i < choix.nb; i++) {
                Bouton b = bouton_choix(i);
                if (bouton_touche(&b, entrees.tx, entrees.ty)) {
                    if (i == choix.bonne) drapeau_lever(choix.id);
                    choix.actif = false;
                    dessiner_panneau();
                    break;
                }
            }
        script_maj();
        mettre_a_jour_camera();
        dessiner_sprites();
        return EXPLO_RIEN;
    }

    // --- mini-jeu tactile (v0.14) ---
    if (epreuve_active()) {
        int r = epreuve_maj();
        if (r != 0) {
            ObjetCarte *o = objet_epreuve;
            objet_epreuve = NULL;
            dessiner_panneau();
            char f[NOM_MAX];
            if (r > 0 && o && o->type == OBJ_PORTAIL) {
                snprintf(f, sizeof(f), "portail_%s", o->id);
                drapeau_lever(f);
                ObjetCarte *j = portail_jumeau(o);
                changer_case(o->x, o->y, '&');
                if (j) changer_case(j->x, j->y, '&');
                traverser_portail(o);
                SON(PORTAIL);
                dialogue_lancer("portail_relie", ETQ_PNJ);
            } else if (r > 0 && o && o->type == OBJ_MOULIN) {
                snprintf(f, sizeof(f), "%s_%s", prefixe_epreuve(o->code[0]), o->id);
                drapeau_lever(f);
                exploration_reprendre();
                script_lancer(o->evenement);
            } else {
                exploration_reprendre();
            }
        }
        mettre_a_jour_camera();
        dessiner_sprites();
        return EXPLO_RIEN;
    }

    // --- clavier à code ---
    if (clavier.actif) {
        int lg = strlen(clavier.porte->code);
        int touche = -1;
        if (entrees.touche)
            for (int i = 0; i < 12; i++) {
                Bouton b = touche_clavier(i);
                if (bouton_touche(&b, entrees.tx, entrees.ty)) touche = i;
            }
        if (entrees.appuis & KEY_B) touche = 9;
        if (touche >= 0 && touche != 9 && touche != 11 && clavier.n < lg) {
            clavier.saisie[clavier.n++] = (touche == 10) ? '0' : (char)('1' + touche);
            dessiner_panneau();
        } else if (touche == 9) {                     // effacer / quitter
            if (clavier.n > 0) clavier.n--;
            else clavier.actif = false;
            dessiner_panneau();
        } else if (touche == 11 || (clavier.n == lg && (entrees.appuis & KEY_A))) {
            clavier.saisie[clavier.n] = 0;
            bool bon = !strcmp(clavier.saisie, clavier.porte->code);
            ObjetCarte *porte = clavier.porte;
            clavier.actif = false;
            dessiner_panneau();
            if (bon) script_lancer(porte->evenement);
            else dialogue_lancer(porte->scene, ETQ_PNJ);
        }
        mettre_a_jour_camera();
        dessiner_sprites();
        return EXPLO_RIEN;
    }

    // --- écran tactile (pas pendant une scène) ---
    if (entrees.touche && !script.actif) {
        if (panneau_infos) {
            if (menu_mondes) {
                menu_mondes = false;
                cinematique_finir(redessiner_haut);
            } else if (menu_journal) {
                if (entrees.ty >= 166) {
                    if (entrees.tx >= 194) menu_journal = false;
                    else if (entrees.tx >= 134) page_journal = (page_journal + 1) * JOURNAL_LIGNES < NB_SOUVENIRS ? page_journal + 1 : 0;
                } else if (entrees.ty >= 30 && entrees.ty < 30 + JOURNAL_LIGNES * 16) {
                    int i = page_journal * JOURNAL_LIGNES + (entrees.ty - 30) / 16;
                    if (i < NB_SOUVENIRS && souvenir_trouve(i)) {        // relire la scène
                        char sc[40];
                        snprintf(sc, sizeof(sc), "sv_%s", SOUVENIRS[i].id);
                        panneau_infos = false;
                        dessiner_panneau();
                        dialogue_lancer(sc, ETQ_PNJ);
                        return EXPLO_RIEN;
                    }
                }
            } else if (bouton_touche(&b_menu_journal, entrees.tx, entrees.ty)) {
                menu_journal = true;
            } else if (menu_console && page_infos) {
                page_infos = false;
            } else if (menu_console) {
                int x = entrees.tx, y = entrees.ty;
                if (bouton_touche(&b_opt_musique, x, y)) { volume_musique = (volume_musique + 1) % 4; son_volumes(); }
                else if (bouton_touche(&b_opt_bruits, x, y)) { volume_bruits = (volume_bruits + 1) % 4; son_volumes(); SON(VALIDER); }
                else if (bouton_touche(&b_opt_infos, x, y)) page_infos = true;
                else if (bouton_touche(&b_menu_retour, x, y)) menu_console = false;
            } else if (menu_equipe) {
                toucher_menu_equipe(entrees.tx, entrees.ty);
            } else if (bouton_touche(&b_menu_equipe, entrees.tx, entrees.ty)) {
                menu_equipe = true;
            } else if (bouton_touche(&b_menu_console, entrees.tx, entrees.ty)) {
                menu_console = true;
            } else if (bouton_touche(&b_menu_mondes, entrees.tx, entrees.ty)) {
                menu_mondes = true;
                cinematique_lancer("carte_mondes");
            } else if (bouton_touche(&b_menu_retour, entrees.tx, entrees.ty)) {
                panneau_infos = false;
            } else if (bouton_touche(&b_menu_titre, entrees.tx, entrees.ty)) {
                panneau_infos = false;
                return EXPLO_RETOUR_TITRE;   // (la partie n'est pas sauvegardée)
            } else if (entrees.ty > 30 && entrees.ty < 124 && sac_pages > 1) {
                page_sac = (page_sac + 1) % sac_pages;
            }
            dessiner_panneau();
        } else if (regle_ici() && bouton_touche(&b_regle, entrees.tx, entrees.ty)) {           // v0.60
            regle_recommencer();
        } else if (trio_ici() && bouton_touche(&b_reve_1, entrees.tx, entrees.ty)) {           // v0.58
            trio_passer((trio.cur + 1) % trio.n);
        } else if (reves_ici() && bouton_touche(&b_reve_1, entrees.tx, entrees.ty)) {          // v0.57
            reve_rendormir();
        } else if (epoques_ici() && bouton_touche(&b_epoque_1, entrees.tx, entrees.ty)) {      // v0.55
            epoque_changer();
        } else if (bouton_touche(trois_boutons() ? &b_infos3 : &b_infos, entrees.tx, entrees.ty)) {
            panneau_infos = true;
            menu_console = page_infos = false; menu_equipe = false; menu_journal = false;
            chemin.actif = false;
            dessiner_panneau();
        } else if (bouton_touche(trois_boutons() ? &b_agir3 : &b_agir, entrees.tx, entrees.ty)) {
            chemin.actif = false;
            if (joueur.pas == 0) agir();
        } else {
            toucher_mini_carte(entrees.tx, entrees.ty);
        }
    }
    if (entrees.maintenues & (KEY_UP | KEY_DOWN | KEY_LEFT | KEY_RIGHT))
        chemin.actif = false;
    if (menu_mondes && (entrees.appuis & (KEY_START | KEY_X | KEY_B))) {   // v0.24
        menu_mondes = false;
        cinematique_finir(redessiner_haut);
        dessiner_panneau();
    } else if ((entrees.appuis & (KEY_START | KEY_X)) && !script.actif) {
        panneau_infos = !panneau_infos;
        menu_console = page_infos = false; menu_equipe = false; menu_journal = false;
        chemin.actif = false;
        dessiner_panneau();
    } else if (panneau_infos && (entrees.appuis & KEY_B)) {
        panneau_infos = false;
        dessiner_panneau();
    }

    // --- personnages non joueurs en mouvement (scènes) ---
    for (int i = 0; i < carte.nb_pnj; i++)
        avancer(&pnj[i], false);
    if (jumelle_ici()) avancer(&jumeau, false);      // v0.56
    if (reves_ici()) for (int k = 0; k < reve.nb; k++) avancer(&reve.a[k], false);      // v0.57

    if (!script.actif && !dialogue_actif() && !panneau_infos) { suivre_maj(); ombres_maj(); marees_maj(); tiede_maj(); }      // v0.64 : la lumière avance, même pendant qu'on marche
    bool combat = false;
    if (wagon_maj()) {                         // v0.47 : on roule
    } else if (joueur.pas > 0 || joueur.a_parcourir > 0) {
        if (avancer(&joueur, true) && !script.actif)
            arrivee_sur_case();
    } else if (script.actif) {
        script_maj();
    } else if (!dialogue_actif() && !panneau_infos) {
        u32 k = entrees.maintenues;
        if (vent_porte()) ;                    // v0.41 : le vent décide
        else if (roulis_maj()) ;               // v0.63 : les caisses glissent
        else if (danse_maj()) ;                // v0.62 : la piste montre la suite
        else if (entrees.appuis & KEY_A) agir();
        else if ((entrees.appuis & KEY_B) && epoques_ici()) epoque_changer();      // v0.55
        else if ((entrees.appuis & KEY_B) && regle_ici()) regle_recommencer();     // v0.60
        else if ((entrees.appuis & KEY_B) && trio_ici()) trio_passer((trio.cur + 1) % trio.n);      // v0.58
        else if ((entrees.appuis & KEY_B) && reves_ici()) reve_rendormir();        // v0.57
        else if (k & KEY_UP) combat = essayer_pas(HAUT);
        else if (k & KEY_DOWN) combat = essayer_pas(BAS);
        else if (k & KEY_LEFT) combat = essayer_pas(GAUCHE);
        else if (k & KEY_RIGHT) combat = essayer_pas(DROITE);
        else if (chemin.actif) combat = suivre_chemin();
    }
    // le script avance aussi pendant que les autres personnages bougent
    if (script.actif && (joueur.pas > 0 || joueur.a_parcourir > 0))
        script_maj();

    if (!cinematique_active()) {
        mettre_a_jour_camera();
        dessiner_sprites();
        ambiance_maj();
    } else {
        for (int i = 0; i < NB_PART; i++) sprite_cacher(PART_ID + i);
    }
    if (combat) {
        chemin.actif = false;
        return EXPLO_COMBAT;
    }
    return EXPLO_RIEN;
}

// ===========================================================================
// Sauvegarde
// ===========================================================================
static void sauvegarder(void)
{
    FILE *f = sauvegarde_ouvrir(true);
    if (!f) {
        toast("Sauvegarde impossible : carte SD introuvable");
        return;
    }
    fprintf(f, "angel_life_broken 1\n");
    fprintf(f, "carte %s\n", carte.nom);
    fprintf(f, "position %d %d %d\n", joueur.gx, joueur.gy, (int)joueur.dir);
    fprintf(f, "chef %d\n", (int)chef);
    fprintf(f, "temps %lu\n", (unsigned long)(temps_de_jeu / 60));   // secondes
    fprintf(f, "chapitre %d\n", chapitre_courant);
    for (int i = 0; i < nb_groupe; i++)
        fprintf(f, "groupe %d\n", (int)groupe[i]);
    for (int i = 0; i < drapeaux_nb(); i++)
        fprintf(f, "drapeau %s\n", drapeau_n(i));
    for (int i = 0; i < sac_nb(); i++)
        fprintf(f, "objet %s\n", sac_objet(i));
    equipe_ecrire(f);
    fprintf(f, "son %d %d\n", volume_musique, volume_bruits);
    for (int i = 0; i < nb_equipe_combat; i++)
        fprintf(f, "combat_equipe %d\n", (int)equipe_combat[i]);
    bool ok = fclose(f) == 0;
    toast(ok ? "Partie sauvegardée" : "Erreur pendant la sauvegarde");
}

bool exploration_charger_sauvegarde(void)
{
    sauver_a_l_arrivee = false;
    cachette_nouvelle_session();
    FILE *f = sauvegarde_ouvrir(false);
    if (!f) return false;
    char ligne[96], nom_carte[NOM_MAX] = "";
    int x = -1, y = -1, d = BAS;
    drapeaux_effacer();
    sac_vider();
    equipe_nouvelle_partie();          // anciennes sauvegardes : niveau 1, soignés
    nb_equipe_combat = 0;
    nb_groupe = 0;
    chef = P_XAVIER;
    while (fgets(ligne, sizeof(ligne), f)) {
        ligne[strcspn(ligne, "\r\n")] = 0;
        if (!strncmp(ligne, "carte ", 6)) snprintf(nom_carte, sizeof(nom_carte), "%.31s", ligne + 6);
        else if (!strncmp(ligne, "position ", 9)) sscanf(ligne + 9, "%d %d %d", &x, &y, &d);
        else if (!strncmp(ligne, "chef ", 5)) chef = atoi(ligne + 5);
        else if (!strncmp(ligne, "temps ", 6)) temps_de_jeu = strtoul(ligne + 6, NULL, 10) * 60;
        else if (!strncmp(ligne, "chapitre ", 9)) chapitre_courant = atoi(ligne + 9);
        else if (!strncmp(ligne, "groupe ", 7) && nb_groupe < MAX_GROUPE)
            groupe[nb_groupe++] = atoi(ligne + 7);
        else if (!strncmp(ligne, "drapeau ", 8)) drapeau_lever(ligne + 8);
        else if (!strncmp(ligne, "objet ", 6)) sac_ajouter(ligne + 6);
        else if (!strncmp(ligne, "combat_equipe ", 14) && nb_equipe_combat < 3)
            equipe_combat[nb_equipe_combat++] = atoi(ligne + 14);
        else if (!strncmp(ligne, "son ", 4)) {
            sscanf(ligne + 4, "%d %d", &volume_musique, &volume_bruits);
            volume_musique &= 3; volume_bruits &= 3;
        } else equipe_lire_ligne(ligne);
    }
    fclose(f);
    if (!nom_carte[0]) return false;
    groupe_niveler();
    script.actif = false;
    demande_titre = false;
    masque_porte = drapeau("masque_1") ? 1 : drapeau("masque_2") ? 2 : drapeau("masque_3") ? 3 : 0;
    charger_carte(nom_carte, "");
    if (x >= 0) {
        joueur.gx = x; joueur.gy = y; joueur.dir = (Direction)d;
        if (champ_actif() && case_de(x, y) == 'x') { joueur.gx = x = carte.champ_x; joueur.gy = y = carte.champ_y; }
        regle_dir = (Direction)d;
        if (regle_ici()) { joueur.gx = x = carte.regle_x; joueur.gy = y = carte.regle_y; joueur.dir = regle_dir = HAUT; }      // v0.60
        if (trio_ici()) { joueur.gx = x = carte.trio_x; joueur.gy = y = carte.trio_y; joueur.dir = HAUT; }      // v0.58 : une salle à trois recommence au début
        joueur.px = x * 16; joueur.py = y * 16;
        wagon_placer();
        historique_remplir();
        exploration_reprendre();
    }
    return true;
}

const char *exploration_debut_combat(void)
{
    if (!strcmp(carte.nom, "gtr_pretoire")) return "combat_debut_nox";
    if (!strcmp(carte.nom, "gtr_coupole")) return "combat_debut_devoreur";
    if (carte.theme == THEME_RIVAGE) return "combat_debut_riv";    // v0.66
    if (carte.theme == THEME_BLANCHE) return "combat_debut_bla";   // v0.65
    if (carte.theme == THEME_THEATRE) return "combat_debut_thc";   // v0.64
    if (carte.theme == THEME_PAQUEBOT) return "combat_debut_pqt";  // v0.63
    if (carte.theme == THEME_FETE) return "combat_debut_fet";      // v0.62
    return drapeau("jadis") ? "combat_debut_jadis" : TRIBUNAL(carte.theme) && !drapeau("gt_souffle") ? "combat_debut_gtr" : "combat_debut";
}
