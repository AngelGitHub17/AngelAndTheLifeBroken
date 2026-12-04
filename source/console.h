// Détection du modèle de console et des fonctions disponibles.
#pragma once
#include <stdbool.h>

typedef enum {
    CONSOLE_INCONNUE,
    CONSOLE_DS,          // DS "Phat" (originale)
    CONSOLE_DS_LITE,
    CONSOLE_IQUE_DS,
    CONSOLE_IQUE_DS_LITE,
    CONSOLE_DSI_OU_3DS,  // en mode DS, une DSi et une 3DS sont indiscernables
} ModeleConsole;

typedef struct {
    ModeleConsole modele;
    unsigned char code_firmware; // octet brut lu (utile pour le débogage)
    bool lecture_firmware;       // la lecture du firmware a réussi
    bool mode_dsi;        // le jeu tourne en mode DSi (fonctions DSi actives)
    bool fonctions_dsi;   // caméras, SD interne, processeur plus rapide
    bool port_gba;        // port cartouche GBA (Rumble Pak...)
} InfosConsole;

extern InfosConsole console_infos;

void console_detecter(void);
const char *console_nom(void);

// Les fichiers rangés dans la ROM (NitroFS) sont-ils lisibles ? (test au démarrage)
extern bool console_fichiers_ok;
void console_tester_fichiers(void);
