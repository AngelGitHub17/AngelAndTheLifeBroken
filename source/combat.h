// Combat au tour par tour avec actions en rythme.
#pragma once

typedef enum {
    COMBAT_EN_COURS,
    COMBAT_VICTOIRE,
    COMBAT_DEFAITE,
    COMBAT_FUITE,       // v0.16 : l'équipe a pris la fuite
} ResultatCombat;

#include "graphismes.h"
void combat_regler(const char *nom, int pv); // avant combat_demarrer (v0.14)
void combat_regler_groupe(const char *groupe); // groupe d'ennemis (v0.16), après combat_regler
void combat_regler_equipe(const Personnage *equipe, int nb);
void combat_demarrer(void);
ResultatCombat combat_maj(void);
int combat_apparence(const char *groupe);   // v0.42 : S16_x : l'allure de ce groupe sur la carte
void combat_redessiner(void); // après un dialogue par-dessus l'écran du bas

