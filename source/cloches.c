#include <nds.h>
#include <time.h>
#include "cloches.h"
#include "gen/sons.h"

#define ECART_COUPS 140   // images entre deux coups (environ 2,3 s)

static int coups_restants, minuterie;
static int dernier_jour_sonne = -1;
static int verif;

void cloches_init(void)
{
    soundEnable();
    DC_FlushRange(son_cloche, sizeof(son_cloche));
}

static void un_coup(void)
{
    soundPlaySample(son_cloche, SoundFormat_8Bit, sizeof(son_cloche), SONS_FREQUENCE,
                    127, 64, false, 0);
}

void cloches_sonner(int coups)
{
    coups_restants = coups;
    minuterie = 0;
    // si c'est déjà la sonnerie de 18h00, elle ne se répétera pas dans la minute
    time_t t = time(NULL);
    struct tm *tm = localtime(&t);
    if (tm && tm->tm_hour == 18 && tm->tm_min == 0)
        dernier_jour_sonne = tm->tm_yday;
}

bool cloches_en_cours(void)
{
    return coups_restants > 0;
}

bool heure_est(int heure, int minute)
{
    time_t t = time(NULL);
    struct tm *tm = localtime(&t);
    return tm && tm->tm_hour == heure && tm->tm_min == minute;
}

void cloches_maj(void)
{
    if (coups_restants > 0) {
        if (minuterie == 0) {
            un_coup();
            coups_restants--;
            minuterie = ECART_COUPS;
        } else {
            minuterie--;
        }
    }
    // une vérification de l'horloge par seconde suffit
    if (++verif < 60)
        return;
    verif = 0;
    time_t t = time(NULL);
    struct tm *tm = localtime(&t);
    if (tm && tm->tm_hour == 18 && tm->tm_min == 0 && dernier_jour_sonne != tm->tm_yday) {
        dernier_jour_sonne = tm->tm_yday;
        cloches_sonner(6);
    }
}
