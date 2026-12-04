#include <nds.h>
#include "console.h"

InfosConsole console_infos;

void console_detecter(void)
{
    InfosConsole *c = &console_infos;
    c->mode_dsi = isDSiMode();

    // L'octet 0x1D du firmware indique le type de console.
    unsigned char code = 0;
    c->lecture_firmware = (readFirmware(0x1D, &code, 1) == 0);
    c->code_firmware = code;

    switch (code) {
        case 0xFF: c->modele = CONSOLE_DS; break;
        case 0x20: c->modele = CONSOLE_DS_LITE; break;
        case 0x43: c->modele = CONSOLE_IQUE_DS; break;
        case 0x63: c->modele = CONSOLE_IQUE_DS_LITE; break;
        case 0x57: c->modele = CONSOLE_DSI_OU_3DS; break;
        default:   c->modele = CONSOLE_INCONNUE; break;
    }
    // Si le jeu tourne en mode DSi, c'est forcément une DSi ou une 3DS.
    if (c->mode_dsi)
        c->modele = CONSOLE_DSI_OU_3DS;

    c->fonctions_dsi = c->mode_dsi;
    // Le port GBA n'existe que sur DS et DS Lite.
    c->port_gba = (c->modele == CONSOLE_DS || c->modele == CONSOLE_DS_LITE
                   || c->modele == CONSOLE_IQUE_DS
                   || c->modele == CONSOLE_IQUE_DS_LITE);

    if (c->mode_dsi)
        setCpuClock(true); // processeur à 133 MHz sur DSi/3DS
}

const char *console_nom(void)
{
    switch (console_infos.modele) {
        case CONSOLE_DS:           return "Nintendo DS";
        case CONSOLE_DS_LITE:      return "Nintendo DS Lite";
        case CONSOLE_IQUE_DS:      return "iQue DS";
        case CONSOLE_IQUE_DS_LITE: return "iQue DS Lite";
        case CONSOLE_DSI_OU_3DS:   return "Nintendo DSi ou 3DS";
        default:
            // Lecture impossible (ex. certains émulateurs) : on reste prudent.
            return console_infos.mode_dsi ? "Nintendo DSi ou 3DS"
                                          : "DS ou DS Lite (non identifiée)";
    }
}
