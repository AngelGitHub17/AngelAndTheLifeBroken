// Angel and The Life Broken — point d'entrée du jeu
// Point d'entrée et enchaînement des écrans du jeu.
#include <nds.h>
#include <stdlib.h>
#include <time.h>
#include <stdio.h>

#include "console.h"
#include "fichiers.h"
#include "logos.h"
#include "ecran.h"
#include "entrees.h"
#include "graphismes.h"
#include "histoire.h"
#include "dialogue.h"
#include "cinematique.h"
#include "magie.h"
static int temps_global;
#include "infos.h"
#include "exploration.h"
#include "combat.h"
#include "equipe.h"
#include "jeu.h"
#include "ui.h"
#include "cloches.h"
#include "son.h"
#include "sauvegarde.h"
#ifdef __3DS__
#include "maj.h"
#endif

typedef enum { E_INTRO, E_INTRO_FIN, E_TITRE, E_EXPLORATION, E_COMBAT, E_FIN } Etat;

enum { ETQ_COMBAT_DEBUT = 1, ETQ_VICTOIRE, ETQ_DEFAITE, ETQ_FIN, ETQ_INTRO };

static Etat etat;

static const Bouton b_continuer = { 28, 32, 200, 42, "Continuer", ICONE_ETOILE };
static const Bouton b_nouvelle = { 28, 80, 200, 38, "Nouvelle partie", ICONE_BULLE };
static const Bouton b_test = { 48, 124, 160, 26, "Zone de test", ICONE_EPEE };
static bool sauvegarde_presente;
#ifdef __3DS__
static const Bouton b_maj = { 8, 154, 240, 32, "Nouvelle version !", ICONE_ETOILE };
static bool maj_vue;
#endif

static void dessiner_menu_titre(void)
{
    Surface *s = &ecran_bas;
    ui_fond(s);
    ui_entete(s, "Menu principal", COUL(70, 88, 176), COUL(36, 44, 104), true);
    sauvegarde_presente = sauvegarde_existe();
    if (sauvegarde_presente) {
        // le bouton indique le temps de jeu déjà passé dans la partie
        static char libelle[48];
        Bouton b = b_continuer;
        int chap;
        long t = exploration_temps_sauvegarde(&chap);
        if (t >= 0) {
            if (chap >= 0)
                snprintf(libelle, sizeof(libelle), "%s · %ld h %02ld",
                         exploration_nom_chapitre(chap), t / 3600, (t / 60) % 60);
            else
                snprintf(libelle, sizeof(libelle), "Continuer (%ld h %02ld)", t / 3600,
                         (t / 60) % 60);
            b.libelle = libelle;
        }
        bouton_dessiner(s, &b, true);
    }
    bouton_dessiner(s, &b_nouvelle, !sauvegarde_presente);
    bouton_dessiner(s, &b_test, false);
#ifdef __3DS__
    maj_vue = maj_disponible() != NULL;
    if (maj_vue) {
        static char t[48];
        Bouton b = b_maj;
        snprintf(t, sizeof(t), "Version %s disponible (X)", maj_disponible());
        b.libelle = t;
        bouton_dessiner(s, &b, true);
        return;
    }
#endif
    ui_panneau(s, 8, 154, 240, 32, PANNEAU_SOMBRE);
    char buf[64];
#ifdef __3DS__
    extern bool son_dsp_absent;
    if (son_dsp_absent) snprintf(buf, sizeof(buf), "Pas de son : voir le LISEZMOI (DSP)");
    else snprintf(buf, sizeof(buf), "Version 3DS · L et R : changer la vue");
#else
    snprintf(buf, sizeof(buf), "Mode %s · %s · fichiers %s", console_infos.mode_dsi ? "DSi" : "DS",
             sauvegarde_disponible() ? "SD prête" : "pas de SD",
             console_fichiers_ok ? "OK" : "illisibles");
#endif
    texte_centre(s, 128, 162, buf, UI_TEXTE_DOUX, ui_couleur_panneau(PANNEAU_SOMBRE), 1);
}

// Les personnages alignés sur l'herbe de l'écran titre (ils respirent et clignent)
static int temps_titre;

static void titre_animer(void)
{
    static const Personnage LIGNE[] = { P_KAEL, P_LEO, P_NOAM, P_XAVIER, P_ANGEL_ANGE,
                                        P_ELINA, P_SOREN };
    temps_titre++;
    persos_debut();
    for (int i = 0; i < 7; i++)
        perso_ajouter(i, LIGNE[i], VUE_FACE + pose_animee(false, temps_titre, i * 3, VUE_FACE),
                      32 + i * 32, 186, false);
    persos_fin();
}

static void ecran_titre(void)
{
    etat = E_TITRE;
    musique(MUS_TITRE);
    sprites_tout_cacher();
    lumiere_lieu(256, 256, 256);
    carte_remplir_damier(T_HERBE_1, T_HERBE_FLEURS);

    // Ciel nocturne en dégradé avec étoiles (calque bitmap, opaque jusqu'à y = 140)
    Surface *h = &ecran_haut;
    surf_effacer(h, TRANSPARENT);
    ui_degrade(h, 0, 0, ECRAN_L, 140, COUL(10, 10, 34), COUL(84, 48, 110));
    for (int i = 0; i < 70; i++) {
        int x = (i * 97 + 13) % ECRAN_L, y = (i * 53 + 7) % 120;
        u16 c = (i % 5 == 0) ? COUL(255, 240, 180) : COUL(200, 200, 240);
        h->pixels[y * ECRAN_L + x] = c;
        if (i % 9 == 0 && x > 0 && x < ECRAN_L - 1 && y > 0) {
            h->pixels[y * ECRAN_L + x - 1] = COUL(120, 120, 170);
            h->pixels[y * ECRAN_L + x + 1] = COUL(120, 120, 170);
            h->pixels[(y - 1) * ECRAN_L + x] = COUL(120, 120, 170);
            h->pixels[(y + 1) * ECRAN_L + x] = COUL(120, 120, 170);
        }
    }
    // lune
    for (int y = -12; y <= 12; y++)
        for (int x = -12; x <= 12; x++)
            if (x * x + y * y <= 144 && (x - 5) * (x - 5) + (y + 3) * (y + 3) > 100)
                h->pixels[(24 + y) * ECRAN_L + 220 + x] = COUL(250, 240, 200);

    ui_texte_contour_centre(h, 128, 30, TITRE_LIGNE_1, UI_OR, COUL(40, 16, 30), 2);
    ui_texte_contour_centre(h, 128, 62, TITRE_LIGNE_2, UI_OR, COUL(40, 16, 30), 2);
    surf_rect(h, 48, 96, 160, 1, UI_OR);
    ui_texte_contour_centre(h, 128, 102, VERSION_JEU, UI_TEXTE, COUL(10, 8, 18), 1);
    // bord de l'horizon
    ui_degrade(h, 0, 136, ECRAN_L, 4, COUL(84, 48, 110), COUL(40, 30, 60));

    titre_animer();

    dessiner_menu_titre();
}

// ---------------------------------------------------------------------------
// Prologue : cinématique d'avant l'écran titre (START ou bouton pour passer)
// ---------------------------------------------------------------------------
static const struct { const char *image, *scene; } PROLOGUE[] = {
    { "intro_ecole", "intro_1" }, { "intro_trois", "intro_2" },
    { "intro_nox_enferme", "intro_3" }, { "intro_seth_enferme", "intro_4" },
    { "intro_classe", "intro_5" },
};
#define PROLOGUE_NB (int)(sizeof(PROLOGUE) / sizeof(PROLOGUE[0]))
static int prologue_etape;
static bool prologue_texte;
static const Bouton BOUTON_PASSER = { 150, 8, 98, 24, "Passer \xC2\xBB", 0 };

static void prologue_bas(void)
{
    Surface *b = &ecran_bas;
    surf_effacer(b, COUL(0, 0, 0));
    ui_degrade(b, 0, 0, ECRAN_L, 74, COUL(10, 8, 22), COUL(0, 0, 0));
    bouton_dessiner(b, &BOUTON_PASSER, false);
    ui_texte_contour(b, 10, 14, "START : passer", COUL(150, 150, 180), COUL(0, 0, 0), 1);
}

static void prologue_demarrer(void)
{
    etat = E_INTRO;
    prologue_etape = 0;
    prologue_texte = false;
    sprites_tout_cacher();
    surf_effacer(&ecran_haut, COUL(0, 0, 0));
    prologue_bas();
    cinematique_lancer(PROLOGUE[0].image);
}

static void prologue_finir(void)
{
    dialogue_annuler();
    etat = E_INTRO_FIN;
    cinematique_finir(ecran_titre);
}

static void prologue_suivant(void)
{
    prologue_etape++;
    if (prologue_etape >= PROLOGUE_NB) {
        prologue_finir();
        return;
    }
    prologue_bas();
    prologue_texte = false;
    cinematique_lancer(PROLOGUE[prologue_etape].image);
}

static bool prologue_passer_demande(void)
{
    if (entrees.appuis & KEY_START)
        return true;
    const Bouton *b = &BOUTON_PASSER;
    return entrees.touche && entrees.tx >= b->x && entrees.tx < b->x + b->w
        && entrees.ty >= b->y && entrees.ty < b->y + b->h;
}

static void fin_dialogue(int etq)
{
    switch (etq) {
    case ETQ_COMBAT_DEBUT:
        combat_redessiner();
        break;
    case ETQ_VICTOIRE:
        if (exploration_ennemi_vaincu()) {     // v0.14 : l'histoire continue
            etat = E_EXPLORATION;
            exploration_apres_victoire();
        } else {
            dialogue_lancer("fin_demo", ETQ_FIN);
        }
        break;
    case ETQ_DEFAITE:
        equipe_soigner_tout();                 // v0.16 : on recommence, soignés
        combat_demarrer();
        exploration_fond_combat();
        break;
    case ETQ_FIN:
        ecran_titre();
        break;
    case ETQ_INTRO:
        prologue_suivant();
        break;
    default:
        if (etat == E_EXPLORATION)
            exploration_fin_dialogue(etq);
        break;
    }
}

int main(int argc, char **argv)
{
    (void)argc; (void)argv;

    console_detecter();
    ecran_init();
    graphismes_init();
    setBrightness(3, -16);         // v0.53 : noir pendant le chargement, au lieu d'un écran d'herbe
    if (!fichiers_init()) {
        setBrightness(3, 0);
        // v0.20 : l'histoire, les cartes et les images sont dans NitroFS
        ui_fond(&ecran_bas);
        texte_centre(&ecran_bas, 128, 50, "Fichiers du jeu introuvables", COUL(255, 200, 120), UI_FOND_HAUT, 1);
#ifdef __3DS__
        texte_centre(&ecran_bas, 128, 80, "Le jeu est mal installé.", UI_TEXTE, UI_FOND_HAUT, 1);
        texte_centre(&ecran_bas, 128, 122, "Réinstalle le .cia avec FBI :", UI_TEXTE, UI_FOND_HAUT, 1);
        texte_centre(&ecran_bas, 128, 136, "ta sauvegarde reste sur la carte SD.", UI_TEXTE, UI_FOND_HAUT, 1);
#else
        texte_centre(&ecran_bas, 128, 80, "Le lanceur n'a pas indiqué où", UI_TEXTE, UI_FOND_HAUT, 1);
        texte_centre(&ecran_bas, 128, 94, "se trouve le fichier du jeu (argv).", UI_TEXTE, UI_FOND_HAUT, 1);
        texte_centre(&ecran_bas, 128, 122, "Essaie TWiLight Menu++, ou le", UI_TEXTE, UI_FOND_HAUT, 1);
        texte_centre(&ecran_bas, 128, 136, "dernier noyau de ton linker R4.", UI_TEXTE, UI_FOND_HAUT, 1);
#endif
        texte_centre(&ecran_bas, 128, 166, fichiers_diagnostic(), COUL(170, 170, 190), UI_FOND_HAUT, 1);   // v0.38
        while (1)
            swiWaitForVBlank();
    }
    histoire_charger();
    exploration_preparer();
    son_init();
    cloches_init();
    sauvegarde_init();
    console_tester_fichiers();
    srand(time(NULL));

#ifdef __3DS__
    maj_chercher();            // v0.72 : une nouvelle version ?
#endif
    logos_afficher();          // v0.39 : NounoursCorp, et où trouver le jeu
    prologue_demarrer();

    while (1) {
        swiWaitForVBlank();
        sprites_envoyer();
        entrees_lire();
        cloches_maj();
        son_maj();
        cinematique_maj();
        magie_maj(temps_global++);
        if (etat == E_EXPLORATION || etat == E_COMBAT)
            exploration_compter_temps();   // dialogues et cinématiques compris

        if (etat == E_INTRO && prologue_passer_demande()) {
            prologue_finir();
            continue;
        }

        if (dialogue_actif()) {
            exploration_eclaircir();
            int etq = dialogue_maj();
            if (etq >= 0)
                fin_dialogue(etq);
            continue;
        }

        switch (etat) {
        case E_INTRO:
            // l'image est affichée : le texte de la scène commence
            if (!prologue_texte && !cinematique_en_transition()) {
                dialogue_lancer(PROLOGUE[prologue_etape].scene, ETQ_INTRO);
                prologue_texte = true;
            }
            break;
        case E_INTRO_FIN:
            break;   // ecran_titre() est appelé pendant le fondu au noir
        case E_TITRE: {
            titre_animer();
#ifdef __3DS__
            if (!maj_vue && maj_disponible()) dessiner_menu_titre();      // la réponse vient d'arriver
            if (maj_vue && ((entrees.appuis & KEY_X) || (entrees.touche && bouton_touche(&b_maj, entrees.tx, entrees.ty)))) {
                maj_proposer();
                dessiner_menu_titre();
                break;
            }
#endif
            bool continuer = sauvegarde_presente
                && ((entrees.appuis & (KEY_A | KEY_START))
                    || (entrees.touche && bouton_touche(&b_continuer, entrees.tx, entrees.ty)));
            if (continuer && exploration_charger_sauvegarde()) {
                etat = E_EXPLORATION;
                break;
            }
            bool nouvelle = (!sauvegarde_presente && (entrees.appuis & (KEY_A | KEY_START)))
                || (entrees.touche && bouton_touche(&b_nouvelle, entrees.tx, entrees.ty));
            bool test = (entrees.appuis & KEY_SELECT)
                || (entrees.touche && bouton_touche(&b_test, entrees.tx, entrees.ty));
            if (nouvelle || test) {
                etat = E_EXPLORATION;
                if (nouvelle)
                    exploration_nouvelle_partie("ecole_classe", "depart");
                else
                    exploration_nouvelle_partie("demo", "depart");
            }
            break;
        }

        case E_EXPLORATION:
            switch (exploration_maj()) {
            case EXPLO_COMBAT:
                etat = E_COMBAT;
                exploration_regler_combat();
                combat_demarrer();
                exploration_fond_combat();   // v0.41 : l'arène ressemble au lieu où l'on se trouve
                dialogue_lancer(exploration_debut_combat(), ETQ_COMBAT_DEBUT);
                break;
            case EXPLO_RETOUR_TITRE:
                ecran_titre();
                break;
            default:
                break;
            }
            break;

        case E_COMBAT:
            switch (combat_maj()) {
            case COMBAT_VICTOIRE:
                // v0.16 : l'écran de victoire est dans le combat ; on enchaîne
                etat = E_FIN;
                fin_dialogue(ETQ_VICTOIRE);
                break;
            case COMBAT_FUITE:
                etat = E_EXPLORATION;
                exploration_apres_fuite();
                break;
            case COMBAT_DEFAITE:
                musique(MUS_DEFAITE);
                dialogue_lancer("combat_defaite", ETQ_DEFAITE);
                break;
            default:
                break;
            }
            break;

        case E_FIN:
            break;
        }
    }
}
