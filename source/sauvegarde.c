#include <nds.h>
#include <fat.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include "sauvegarde.h"

static bool disponible;
// Chemin complet du fichier : NitroFS change ensuite le lecteur courant, donc on
// ne s'appuie jamais sur un chemin relatif.
static char chemin[300] = SAUVEGARDE_FICHIER;

bool sauvegarde_init(void)
{
    // fatInitDefault() monte la carte SD et se place dans le dossier du jeu
    // quand le lanceur le permet (sinon à la racine de la carte).
    disponible = fatInitDefault();
    if (disponible) {
        char dossier[256];
        if (getcwd(dossier, sizeof(dossier))) {
            size_t n = strlen(dossier);
            snprintf(chemin, sizeof(chemin), "%s%s%s", dossier,
                     (n && dossier[n - 1] == '/') ? "" : "/", SAUVEGARDE_FICHIER);
        }
    }
    return disponible;
}

bool sauvegarde_disponible(void)
{
    return disponible;
}

bool sauvegarde_existe(void)
{
    return disponible && access(chemin, F_OK) == 0;
}

FILE *sauvegarde_ouvrir(bool ecriture)
{
    if (!disponible)
        return NULL;
    return fopen(chemin, ecriture ? "w" : "r");
}
