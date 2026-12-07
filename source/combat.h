// Combat au tour par tour avec actions en rythme.
#pragma once

typedef enum {
    COMBAT_EN_COURS,
    COMBAT_VICTOIRE,
    COMBAT_DEFAITE,
} ResultatCombat;

void combat_regler(const char *nom, int pv); // avant combat_demarrer (v0.14)
void combat_demarrer(void);
ResultatCombat combat_maj(void);
void combat_redessiner(void); // après un dialogue par-dessus l'écran du bas

