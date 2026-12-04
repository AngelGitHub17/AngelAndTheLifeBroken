#include "entrees.h"

Entrees entrees;

void entrees_lire(void)
{
    scanKeys();
    entrees.appuis = keysDown();
    entrees.maintenues = keysHeld();
    entrees.stylet = entrees.maintenues & KEY_TOUCH;
    entrees.touche = entrees.appuis & KEY_TOUCH;
    if (entrees.stylet) {
        touchPosition t;
        touchRead(&t);
        entrees.tx = t.px;
        entrees.ty = t.py;
    }
}

bool entree_valider(void)
{
    return (entrees.appuis & KEY_A) || entrees.touche;
}
