// Angel and The Life Broken — point d'entrée du jeu
// Point d'entrée et enchaînement des écrans du jeu.
#include <nds.h>
#include <stdlib.h>
#include <time.h>
#include <stdio.h>

#include "console.h"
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
#include "jeu.h"
#include "ui.h"
#include "cloches.h"
#include "sauvegarde.h"

typedef enum { E_TITRE, E_EXPLORATION, E_COMBAT, E_FIN } Etat;

enum { ETQ_COMBAT_DEBUT = 1, ETQ_VICTOIRE, ETQ_DEFAITE, ETQ_FIN };

static Etat etat;

static const Bouton b_continuer = { 28, 32, 200, 42, "Continuer", ICONE_ETOILE };
static const Bouton b_nouvelle = { 28, 80, 200, 38, "Nouvelle partie", ICONE_BULLE };
static const Bouton b_test = { 48, 124, 160, 26, "Zone de test", ICONE_EPEE };
static bool sauvegarde_presente;

static void dessiner_menu_titre(void)
{
    Surface *s = &ecran_bas;
    ui_fond(s);
    ui_entete(s, "Menu principal", COUL(70, 88, 176), COUL(36, 44, 104), true);
    sauvegarde_presente = sauvegarde_existe();
    if (sauvegarde_presente)
        bouton_dessiner(s, &b_continuer, true);
    bouton_dessiner(s, &b_nouvelle, !sauvegarde_presente);
    bouton_dessiner(s, &b_test, false);
    ui_panneau(s, 8, 154, 240, 32, PANNEAU_SOMBRE);
    char buf[64];
    snprintf(buf, sizeof(buf), "Mode %s · %s", console_infos.mode_dsi ? "DSi" : "DS",
             sauvegarde_disponible() ? "carte SD prête" : "pas de carte SD");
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
    sprites_tout_cacher();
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

static void fin_dialogue(int etq)
{
    switch (etq) {
    case ETQ_COMBAT_DEBUT:
        combat_redessiner();
        break;
    case ETQ_VICTOIRE:
        exploration_ennemi_vaincu();
        dialogue_lancer("fin_demo", ETQ_FIN);
        break;
    case ETQ_DEFAITE:
        combat_demarrer();
        break;
    case ETQ_FIN:
        ecran_titre();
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
    histoire_charger();
    cloches_init();
    sauvegarde_init();
    srand(time(NULL));

    ecran_titre();

    while (1) {
        swiWaitForVBlank();
        sprites_envoyer();
        entrees_lire();
        cloches_maj();
        cinematique_maj();
        magie_maj(temps_global++);

        if (dialogue_actif()) {
            int etq = dialogue_maj();
            if (etq >= 0)
                fin_dialogue(etq);
            continue;
        }

        switch (etat) {
        case E_TITRE: {
            titre_animer();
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
                    exploration_nouvelle_partie("prison_1_parvis", "depart");
                else
                    exploration_nouvelle_partie("demo", "depart");
            }
            break;
        }

        case E_EXPLORATION:
            switch (exploration_maj()) {
            case EXPLO_COMBAT:
                etat = E_COMBAT;
                combat_demarrer();
                dialogue_lancer("combat_debut", ETQ_COMBAT_DEBUT);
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
                etat = E_FIN;
                dialogue_lancer("combat_victoire", ETQ_VICTOIRE);
                break;
            case COMBAT_DEFAITE:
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
