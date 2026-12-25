// v0.39 : logos de démarrage, comme sur les vrais jeux DS — qui a fait le jeu, et où le trouver.
// Deux cartons en fondu ; A, B, START ou un toucher les passent.
#include <nds.h>
#include "ecran.h"
#include "ui.h"
#include "logos.h"
#include "logo_icone.h"

static void icone(Surface *s, int cx, int cy, int echelle)
{
    int x0 = cx - 16 * echelle, y0 = cy - 16 * echelle;
    for (int y = 0; y < 32 * echelle; y++)
        for (int x = 0; x < 32 * echelle; x++) {
            u16 c = LOGO_ICONE[(y / echelle) * 32 + x / echelle];
            int px = x0 + x, py = y0 + y;
            if (c && px >= 0 && px < ECRAN_L && py >= 0 && py < ECRAN_H)
                s->pixels[py * ECRAN_L + px] = c;
        }
}

// Fondu d'entrée, attente, fondu de sortie ; renvoie vrai si le joueur a tout passé.
static bool carton(int duree)
{
    for (int i = 16; i >= 0; i--) {
        setBrightness(3, -i);
        swiWaitForVBlank();
    }
    bool passe = false;
    for (int t = 0; t < duree && !passe; t++) {
        swiWaitForVBlank();
        scanKeys();
        if (keysDown() & (KEY_A | KEY_B | KEY_START | KEY_TOUCH))
            passe = true;
    }
    for (int i = 0; i <= 16; i++) {
        setBrightness(3, -i);
        swiWaitForVBlank();
    }
    return passe && (keysHeld() & KEY_START);
}

void logos_afficher(void)
{
    const u16 FOND = COUL(14, 10, 26), OR = COUL(232, 190, 90), TEXTE = COUL(230, 226, 240),
              DOUX = COUL(160, 150, 190);
    Surface *h = &ecran_haut, *b = &ecran_bas;
    setBrightness(3, -16);

    // 1. NounoursCorp présente
    surf_effacer(h, FOND);
    surf_effacer(b, FOND);
    icone(h, 128, 74, 3);
    texte_centre(h, 128, 138, "NounoursCorp", OR, FOND, 2);
    texte_centre(h, 128, 168, "présente", DOUX, FOND, 1);
    texte_centre(b, 128, 84, "Un jeu créé par DidiKaria", TEXTE, FOND, 1);
    bool tout_passer = carton(150);

    // 2. Où trouver le jeu
    if (!tout_passer) {
        surf_effacer(h, FOND);
        surf_effacer(b, FOND);
        icone(h, 128, 60, 2);
        texte_centre(h, 128, 104, "Angel and The Life Broken", TEXTE, FOND, 1);
        texte_centre(h, 128, 124, 
#ifdef __3DS__
                     "Un jeu homebrew pour Nintendo 3DS",
#else
                     "Un jeu homebrew pour Nintendo DS",
#endif
                     DOUX, FOND, 1);
        texte_centre(h, 128, 150, "NounoursCorp · DidiKaria", OR, FOND, 1);
        texte_centre(b, 128, 26, "Le jeu et ses mises à jour :", TEXTE, FOND, 1);
        texte_centre(b, 128, 54, "didikaria.fr/logiciel", OR, FOND, 1);
        texte_centre(b, 128, 80, "github.com/AngelGitHub17/", OR, FOND, 1);
        texte_centre(b, 128, 96, "AngelAndTheLifeBroken", OR, FOND, 1);
#ifdef __3DS__
        texte_centre(b, 128, 140, "Fait avec devkitPro", DOUX, FOND, 1);
#else
        texte_centre(b, 128, 140, "Fait avec BlocksDS", DOUX, FOND, 1);
#endif
        carton(210);
    }
    surf_effacer(h, TRANSPARENT);
    surf_effacer(b, FOND);
    setBrightness(3, 0);
}
