#include <stdio.h>
#include <time.h>
#include "infos.h"
#include "console.h"
#include "ui.h"

static void ligne(Surface *s, int y, const char *nom, const char *valeur, u16 coul, u16 fond)
{
    texte(s, 18, y, nom, -1, UI_TEXTE_DOUX, fond, 1);
    texte(s, 120, y, valeur, -1, coul, fond, 1);
}

void infos_dessiner(Surface *s, const char *pied)
{
    const u16 ok = COUL(130, 230, 130);
    const u16 non = COUL(240, 130, 120);
    const u16 gris = UI_TEXTE_DOUX;
    char buf[64];
    InfosConsole *c = &console_infos;

    ui_fond(s);
    ui_entete(s, "Console détectée", COUL(70, 88, 176), COUL(36, 44, 104), true);
    ui_panneau(s, 6, 30, 244, 126, PANNEAU_SOMBRE);
    u16 fond = ui_couleur_panneau(PANNEAU_SOMBRE);

    ui_texte_contour(s, 18, 38, console_nom(), UI_OR, COUL(10, 8, 18), 1);
    surf_rect(s, 18, 55, 220, 1, COUL(100, 112, 180));

    ligne(s, 60, "Mode", c->mode_dsi ? "DSi (TWL)" : "DS (NTR)", UI_TEXTE, fond);
    ligne(s, 74, "Fonctions DSi", c->fonctions_dsi ? "actives" : "inactives",
          c->fonctions_dsi ? ok : non, fond);
    if (c->modele == CONSOLE_INCONNUE && !c->mode_dsi)
        ligne(s, 88, "Port GBA", "non vérifié", gris, fond);
    else
        ligne(s, 88, "Port GBA", c->port_gba ? "présent" : "absent",
              c->port_gba ? ok : non, fond);

    time_t t = time(NULL);
    struct tm *tm = localtime(&t);
    if (tm) {
        snprintf(buf, sizeof(buf), "%02d/%02d/%04d  %02d:%02d", tm->tm_mday, tm->tm_mon + 1,
                 tm->tm_year + 1900, tm->tm_hour, tm->tm_min);
        ligne(s, 102, "Horloge", buf, UI_TEXTE, fond);
    }
    if (c->lecture_firmware)
        snprintf(buf, sizeof(buf), "0x%02X", c->code_firmware);
    else
        snprintf(buf, sizeof(buf), "lecture impossible");
    ligne(s, 116, "Code firmware", buf, gris, fond);
    // Fichiers rangés dans la ROM (NitroFS) : indispensables pour les prochains
    // chapitres (cinématiques et portraits lus à la demande, sans saturer la mémoire)
    ligne(s, 130, "Fichiers du jeu", console_fichiers_ok ? "lisibles (NitroFS)" : "illisibles",
          console_fichiers_ok ? ok : non, fond);

    if (!c->mode_dsi && c->modele == CONSOLE_DSI_OU_3DS)
        texte(s, 18, 144, "Mode DS (ex. R4) : caméras et SD indisponibles", -1,
              gris, fond, 1);

    if (pied) {
        ui_panneau(s, 14, 162, 228, 24, PANNEAU_SOMBRE);
        texte_centre(s, 128, 167, pied, UI_OR, ui_couleur_panneau(PANNEAU_SOMBRE), 1);
    }
}
