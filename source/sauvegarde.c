#include <nds.h>
#include <fat.h>
#include <unistd.h>
#include "sauvegarde.h"

static bool disponible;

bool sauvegarde_init(void)
{
    // fatInitDefault() monte la carte SD et se place dans le dossier du jeu
    // quand le lanceur le permet (sinon à la racine de la carte).
    disponible = fatInitDefault();
    return disponible;
}

bool sauvegarde_disponible(void)
{
    return disponible;
}

bool sauvegarde_existe(void)
{
    return disponible && access(SAUVEGARDE_FICHIER, F_OK) == 0;
}

FILE *sauvegarde_ouvrir(bool ecriture)
{
    if (!disponible)
        return NULL;
    return fopen(SAUVEGARDE_FICHIER, ecriture ? "w" : "r");
}
