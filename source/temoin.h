// v0.54 : écouter un témoignage et trouver la phrase qui ne colle pas (chapitre 5, le procès).
// Script : « temoignage ID PHRASE PREUVE » (numéros à partir de 1) ; lève temoin_ID.
// Textes : « tm_ID » (une réplique par phrase), « tm_ID_N » (le détail de la phrase N),
// « tm_ID_d » (le dossier : [Nom de la preuve] description).
#pragma once
#include <stdbool.h>

void temoin_lancer(const char *id, int phrase, int preuve);
bool temoin_actif(void);
void temoin_dessiner(void);
// Une fois par image : 0 = en cours, 1 = réussi, -1 = laissé pour plus tard
int temoin_maj(void);
