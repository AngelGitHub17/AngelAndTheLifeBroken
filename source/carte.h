// Cartes du jeu, décrites dans cartes/*.txt (voir cartes/LISEZMOI.txt).
#pragma once
#include <stdbool.h>

#define CARTE_MAX 32        // 32 x 32 cases de 16 px au maximum (512 x 512 px)
#define NOM_MAX 32
#define CARTE_MAX_PNJ 12
#define CARTE_MAX_SORTIES 32   // v0.23 : 8 ne suffisait pas (sorties perdues dans les villages)
#define CARTE_MAX_ENTREES 16
#define CARTE_MAX_DECL 24
#define CARTE_MAX_OBJETS 40

typedef enum { HAUT, BAS, GAUCHE, DROITE } Direction;

enum { THEME_PRISON, THEME_ECOLE, THEME_MANOIR, THEME_BRUMEVENT, THEME_CENDRELUNE, THEME_REFLETS, THEME_SOURCES, THEME_BASALTE, THEME_ORAGES,
       THEME_REMPARTS, THEME_SABLIER,    // v0.23 : mondes 7 et 8
       THEME_CHATEAU,                    // v0.25 : le château de Nox
       THEME_LABO,                       // v0.26 : les laboratoires d'Angel
       THEME_ARCHIPEL,                   // v0.31 : dimension 1, l'Archipel Suspendu
       THEME_VERRE,                      // v0.32 : dimension 2, la Forêt de Verre
       THEME_ETOILES,                    // v0.33 : dimension 3, le Désert des Étoiles
       THEME_GEANT,                      // v0.34 : dimension 4, le Pays Géant
       THEME_SEUIL,                      // v0.35 : dimension 5, le Seuil Blanc
       THEME_ABYSSES,                    // v0.36 : chapitre 3, monde 1, les Abysses de Corail
       THEME_GLACE,                      // v0.37 : chapitre 3, monde 2, Glacebrume
       THEME_ROUAGES,                    // v0.38 : chapitre 3, monde 3, Rouages
       THEME_LUCIOLES,                   // v0.39 : chapitre 3, monde 4, le Marais des Lucioles
       THEME_JUNGLE,                     // v0.40 : chapitre 3, monde 5, la Jungle des Titans
       THEME_CANYON,                     // v0.41 : chapitre 3, monde 6, les Canyons Rouges
       THEME_GEOLE,                      // v0.43 : chapitre 3, la Geôle d'Obsidienne
       THEME_MOISSON,                    // v0.44 : chapitre 4, monde 1, les Moissons d'Or
       THEME_MASQUES,                    // v0.45 : chapitre 4, monde 2, la Cité des Masques
       THEME_LIVRES,                     // v0.46 : chapitre 4, monde 3, la Grande Bibliothèque
       THEME_MINE,                       // v0.47 : chapitre 4, monde 4, Profonde-Veine
       THEME_BAMBOU,                     // v0.48 : chapitre 4, monde 5, les Monts des Bambous
       THEME_ECHO,                       // v0.49 : chapitre 4, monde 6, le Vallon des Échos
       THEME_RONCE,                      // v0.50 : chapitre 4, monde 7, le Royaume des Ronces
       THEME_LAME,                       // v0.51 : chapitre 4, monde 8, le Champ des Lames
       THEME_CIEL,                       // v0.52 : chapitre 4, la montée vers la Forge des Étoiles
       THEME_FORGE,                      // v0.53 : chapitre 4, la Forge des Étoiles
       THEME_BALANCE,                    // v0.54 : chapitre 5, monde 1, la Cité des Balances
       THEME_AMES,                       // v0.55 : chapitre 5, monde 2, la Prison des âmes
       THEME_MIDI,                       // v0.56 : chapitre 5, monde 3, le Quartier des Ombres volées
       THEME_SONGE,                      // v0.57 : chapitre 5, monde 4, la Maison des Songes
       THEME_JADIS,                      // v0.58 : chapitre 5, monde 5, l'École de Magie, autrefois
       THEME_LAMPES,                     // v0.59 : chapitre 5, monde 6, la Montagne des Lampes
       THEME_SANSLOI,                    // v0.60 : chapitre 5, monde 7, les Terres sans Loi
       THEME_TRIBUNAL,                   // v0.61 : chapitre 5, lieu final, le Grand Tribunal
       THEME_RIVAGE,                     // v0.66 : chapitre 6, monde 5, le Rivage
       THEME_BLANCHE,                    // v0.65 : chapitre 6, monde 4, la Forêt Blanche
       THEME_THEATRE,                    // v0.64 : chapitre 6, monde 3, le Théâtre du Ciel
       THEME_PAQUEBOT,                   // v0.63 : chapitre 6, monde 2, le Paquebot des Nuages
       THEME_FETE,                       // v0.62 : chapitre 6, monde 1, le Pays des Mille Fêtes
       THEME_PESEE };                    // v0.61 : ses salles de pesée (une banque de tuiles pour les nombres)
#define TRIBUNAL(t) ((t) == THEME_TRIBUNAL || (t) == THEME_PESEE)
enum { AMB_AUTO, AMB_AUCUNE, AMB_POUSSIERE, AMB_LUCIOLES, AMB_PETALES, AMB_AMES, AMB_NEIGE, AMB_VENT, AMB_PLUIE };   // v0.37 : neige

typedef enum { PNJ_RIEN, PNJ_PARLER, PNJ_EVENEMENT } ActionPnj;

typedef struct {
    char id[16];
    int perso;                // Personnage (gen/gfx_personnages.h)
    int x, y;
    Direction dir;
    ActionPnj action;
    char cible[NOM_MAX];      // scène (PARLER) ou événement (EVENEMENT)
    bool visible;
} PnjCarte;

typedef struct {
    int x, y;
    char carte[NOM_MAX];
    char entree[16];
} Sortie;

typedef struct {
    char nom[16];
    int x, y;
    Direction dir;
} Entree;

typedef struct {
    int x, y;
    char evenement[NOM_MAX];
} Declencheur;

typedef enum { OBJ_COFFRE, OBJ_PANNEAU, OBJ_PORTE_HEURE, OBJ_PORTE_CODE, OBJ_CACHETTE,
               OBJ_PORTAIL, OBJ_MOULIN, OBJ_EXAMINER } TypeObjet;

typedef struct {
    TypeObjet type;
    char id[16];
    int x, y;
    char scene[NOM_MAX];      // texte affiché (coffre, panneau, porte fermée)
    char evenement[NOM_MAX];  // événement lancé à l'ouverture (portes)
    char objet[48];           // objet obtenu (coffre)
    int heure, minute;        // porte à heure
    char code[8];             // porte à code
    int num;                  // cachette : numéro (1 à cachettes_total)
} ObjetCarte;

typedef struct {
    char nom[NOM_MAX];        // nom du fichier (sans .txt)
    char lieu[64];            // nom affiché du lieu
    int w, h;
    char grille[CARTE_MAX][CARTE_MAX + 1];
    PnjCarte pnj[CARTE_MAX_PNJ];
    int nb_pnj;
    Sortie sorties[CARTE_MAX_SORTIES];
    int nb_sorties;
    Entree entrees[CARTE_MAX_ENTREES];
    int nb_entrees;
    Declencheur decl[CARTE_MAX_DECL];
    int nb_decl;
    char au_chargement[NOM_MAX];   // événement lancé à l'arrivée sur la carte
    ObjetCarte objets[CARTE_MAX_OBJETS];
    int nb_objets;
    int cachettes_total;      // maison d'Angel : nombre total de cachettes (v0.12)
    char ennemi_nom[24];      // v0.14 : nom et points de vie de l'adversaire
    int ennemi_pv;
    char ennemi_vaincu[NOM_MAX];   // événement lancé après la victoire
    // énigme des interrupteurs (zone de test)
    char enigme_ordre[8];
    int porte_x, porte_y;
    char scene_ok[NOM_MAX], scene_erreur[NOM_MAX];
    // apparence (v0.10)
    int theme;                // THEME_PRISON, THEME_ECOLE
    bool exterieur;           // lumière qui suit l'heure réelle
    int ambiance;             // AMB_AUTO, AMB_AUCUNE, AMB_POUSSIERE, AMB_LUCIOLES, ...
    int teinte[3];            // v0.42 : lumière propre à la carte, en centièmes (100 100 100 : neutre)
    // v0.42 : souvenirs à trouver (« souvenir ID X Y »)
    int nb_souvenirs;
    struct { int x, y; char id[24]; } souvenirs[2];
    // v0.43 : yeux de surveillance de la Geôle (« oeil X Y PERIODE DIRECTIONS », ex. oeil 8 5 70 BDHG)
    int nb_yeux;
    // v0.44 : champ à faucher d'un seul passage (drapeau champ_ID) ; aide : le début d'une solution
    char champ[16], champ_ev[NOM_MAX], champ_aide[NOM_MAX];
    int champ_x, champ_y;
    struct { int x, y, periode; char dirs[9]; } yeux[8];
    // ennemi (zone de test)
    bool a_ennemi;
    int ennemi_x, ennemi_y;
    // v0.16 : jusqu'à 6 rencontres par carte (« rencontre X Y GROUPE [EVENEMENT] »)
    int nb_rencontres;
    struct {
        int x, y;
        char groupe[16];
        char evenement[NOM_MAX];
    } rencontres[6];
    // v0.19 : Cité des Reflets — rayons de lumière et miroirs (« / » et « \ »)
    //   prisme X Y DIRECTION   : source d'un rayon
    //   cible ID X Y EVENEMENT : quand le rayon l'atteint, drapeau cible_ID + événement
    int nb_prismes, nb_cibles;
    struct { int x, y, dir; } prismes[4];
    struct { int x, y; char id[16]; char evenement[NOM_MAX]; } cibles[4];
    // v0.20 : Vallée des Sources — rochers à pousser sur des plaques
    //   plaques ID EVENEMENT : quand il ne reste plus de plaque libre (« 9 »),
    //                          drapeau plaques_ID + événement
    //   sol_rocher C         : case laissée derrière un rocher poussé (« , » par défaut)
    char plaques_id[16], plaques_evenement[NOM_MAX], sol_rocher;
    // v0.47 : Profonde-Veine — rails (« T »), wagonnet et aiguillages
    //   wagon X Y                    : bout de voie où le wagonnet peut attendre (le plus proche de l'arrivée)
    //   aiguillage X Y TRONC D0 D1   : à la fourche, le wagonnet venu du tronc part vers D0 ou D1
    //   levier X Y N...              : change les aiguillages N (0, 1, 2... dans l'ordre du fichier)
    int nb_quais, nb_aiguillages, nb_leviers;
    struct { int x, y; } quais[6];
    struct { int x, y; Direction tronc, d[2]; } aiguillages[8];
    struct { int x, y; unsigned masque; } leviers[8];
    // v0.51 : Champ des Lames — egarement ID SUITE EVENEMENT : une plaine sans fin. SUITE : des paires
    //   genre + sens (« AHRGCD ») : épée claire (A : on la suit), rouillée (R : à l'opposé), brisée (C : un quart
    //   de tour à droite) ; sens H, B, G ou D. Au bout de la suite : drapeau egarement_ID + événement.
    char egare_id[16], egare_suite[24], egare_evenement[NOM_MAX];
    // v0.49 : Vallon des Échos — colonnes ID : tant que colonnes_ID n'est pas levé, les pierres « _ $ * »
    //   font monter ou descendre les colonnes de leur couleur (« ( ) ; » levées, « + C P » baissées)
    char colonnes_id[16];
    // v0.55 : la Prison des âmes — epoques ID : la Lanterne des âmes montre la salle le jour de l'évasion.
    //   « ( » fermé aujourd'hui (« + » : ouvert ce jour-là), « ) » fermé ce jour-là (« C » : ouvert aujourd'hui),
    //   « P » : un sol muet, la lanterne n'y marche pas. Drapeau epoques_ID : tout reste ouvert.
    //   Les personnages dont le nom commence par « ec_ » ne se voient que ce jour-là.
    char epoques_id[16];
    // v0.56 : le Quartier des Ombres volées — jumelle ID X Y EVENEMENT : une ombre part de X Y et fait les mêmes pas que
    //   le chef, mais en miroir (gauche et droite échangées). Lui sur « P », elle sur « C » : drapeau jumelle_ID + événement.
    // v0.57 : la Maison des Songes — reves ID NOMBRE X Y : « Se rendormir » ramène en X Y, et celui qu'on était refait ses pas
    //   (NOMBRE fois au plus). Coussins « 1 2 3 » ; rideaux « ( ) ; » fermés, « + C P » ouverts. Drapeau reves_ID : tout reste ouvert.
    // v0.59 : la Montagne des Lampes — lampes ID EVENEMENT : « u » éteinte, « o » allumée ; en toucher une change aussi ses voisines
    //   (à trois cases). Toutes allumées : drapeau lampes_ID, puis l'événement.
    char lampes_id[16], lampes_ev[NOM_MAX];
    // v0.60 : les Terres sans Loi — regle ID TYPE X Y HAUT BAS : entre ces deux rangées, aux carrefours, on ne tourne pas à gauche (g),
    //   pas à droite (d), ou on ne va pas tout droit aux dalles « + » (t) ; jamais de demi-tour. « Recommencer » ramène en X Y. Drapeau regle_ID.
    // v0.61 : le Grand Tribunal — pesee ID EVENEMENT, et poids X Y NOMBRE [scelle] : « _ » pour, « $ » contre ; toucher un poids le change de
    //   côté (sauf s'il est scellé). Les deux côtés égaux : drapeau pesee_ID, puis l'événement.
    // v0.62 : la piste de danse — danse ID EVENEMENT MIN MAX : dalles « 1 » à « 4 », rosace « + » au milieu ; la piste montre une suite, on la refait
    //   en s'arrêtant sur chaque dalle ; elle s'allonge d'un pas à chaque fois, de MIN à MAX. Puis drapeau danse_ID, et l'événement.
    // v0.63 : le roulis — roulis ID EVENEMENT : leviers « ^ _ ( ) » et cloche « ! » ; caisses « b » (« B » sur une croix), croix « x », fond « y ».
    //   Toutes les caisses glissent ensemble jusqu'au bout. Une caisse sur chaque croix : drapeau roulis_ID, puis l'événement.
    // v0.64 : la poursuite — poursuite ID EVENEMENT PAS RYTHME : marque « + », planches « m » ; le projecteur éclaire 3 x 3 cases, il part quand on
    //   marche sur la marque, et il avance d'une case toutes les RYTHME images ; il faut rester dedans pendant PAS pas. Puis drapeau poursuite_ID, et l'événement.
    // v0.65 : les ombres — ombres ID EVENEMENT SENS LONGUEUR : arbres « A », blanc « v », cadrans « * », arrivée « + ». La lumière vient d'un côté (SENS : où
    //   vont les ombres, 0 haut, 1 droite, 2 bas, 3 gauche) ; un cadran la tourne d'un quart de tour ; on marche sur le blanc là où il y a une ombre.
    // v0.66 : les marées — marees ID EVENEMENT NIVEAU : cloches « * », arrivée « + » ; « 1 » se passe à basse mer (sable), « 2 » à mi-marée (barques),
    //   « 3 » à pleine mer (pontons). Une cloche fait passer au niveau suivant (1, 2, 3, 1…).
    // v0.67 : le cache-cache — tiede X Y DRAPEAU : quelqu'un est caché là ; le jeu dit froid, tiède, chaud, brûlant, tant que DRAPEAU n'est pas levé
    char tiede_f[NOM_MAX]; int tiede_x, tiede_y;
    char marees_id[16], marees_ev[NOM_MAX]; int marees_niveau;
    char ombres_id[16], ombres_ev[NOM_MAX]; int ombres_sens, ombres_long;
    char suivre_id[16], suivre_ev[NOM_MAX]; int suivre_pas, suivre_rythme;
    char roulis_id[16], roulis_ev[NOM_MAX];
    char danse_id[16], danse_ev[NOM_MAX]; int danse_min, danse_max;
    char pesee_id[16], pesee_ev[NOM_MAX]; int nb_poids; struct { unsigned char x, y, n, scelle; } poids[10];
    char regle_id[16], regle_type; int regle_x, regle_y, regle_h, regle_b;
    char reves_id[16]; int reves_max, reves_x, reves_y;
    // v0.58 : l'École de Magie, autrefois — trio ID X Y X0 Y0 X1 Y1 EVENEMENT : les amis se séparent (départ X Y) et doivent se
    //   retrouver tous dans le rectangle. Dalles « 1 2 3 », portes « ( ) ; » / « + C P » ; « E » Seth, « N » Angel, « R » Nox. Drapeau trio_ID.
    char trio_id[16], trio_ev[NOM_MAX]; int trio_x, trio_y, trio_x0, trio_y0, trio_x1, trio_y1;
    char jumelle_id[16], jumelle_evenement[NOM_MAX]; int jumelle_x, jumelle_y;
    // v0.48 : Monts des Bambous — une flamme à porter sous la pluie
    //   flamme ID PAS EVENEMENT : la flamme tient PAS cases (pas de perte sur « m », à l'abri) ; quand toutes
    //                             les lanternes brûlent, drapeau flamme_ID + événement
    //   foyer X Y               : un feu où prendre une flamme
    //   lanterne X Y RAYON      : à allumer ; elle chasse la brume (« % ») autour d'elle
    char flamme_id[16], flamme_evenement[NOM_MAX];
    int flamme_pas, nb_foyers, nb_lanternes;
    struct { int x, y; } foyers[4];
    struct { int x, y, rayon; } lanternes[10];
} Carte;

// Charge une carte par son nom. Les lignes « si DRAPEAU ... » ne sont
// appliquées que si le drapeau est levé (« si_pas » : s'il ne l'est pas).
bool carte_charger(Carte *c, const char *nom);

int carte_perso_par_nom(const char *nom); // "P_XAVIER" -> P_XAVIER, -1 sinon
bool direction_lire(const char *mot, Direction *d);

// Drapeaux de l'histoire (événements déjà vus...)
bool drapeau(const char *nom);
void drapeau_lever(const char *nom);
void drapeau_baisser(const char *nom);
void drapeaux_effacer(void);
int drapeaux_nb(void);
const char *drapeau_n(int i);

// Objets du sac
#define MAX_OBJETS_SAC 128   // v0.19 : 32 ne suffisait plus (objets perdus)
void sac_ajouter(const char *nom);
int sac_nb(void);
const char *sac_objet(int i);
void sac_vider(void);
bool sac_contient(const char *nom);
void sac_retirer(const char *nom);
int drapeaux_compter(const char *prefixe);   // drapeaux qui commencent par ce préfixe

// Comptage des secrets et coffres sur toutes les cartes (pour le menu)
void carte_compter_secrets(int *passages, int *coffres);
