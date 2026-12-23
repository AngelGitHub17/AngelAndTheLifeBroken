// Lecture du fichier d'histoire (histoire/*.txt), intégré tel quel dans la ROM.
// v0.50 : chaque scène est lue au moment voulu ; les quatre dernières demandées restent valables.
// Le texte n'est jamais modifié : on ne fait que le découper en répliques.
#pragma once

typedef struct {
    const char *nom;     // "" pour la narration
    const char *texte;   // réplique exacte, UTF-8
    const char *expression; // facultatif : [Nom|sourire] -> "sourire" ; "" sinon
} Replique;

void histoire_charger(void);

// Renvoie le nombre de répliques de la scène et remplit *out (pointeur interne).
// Renvoie 0 si la scène n'existe pas.
int histoire_scene(const char *identifiant, const Replique **out);
const char *histoire_premiere_ligne(const char *identifiant);

// v0.50 : outils partagés avec cartes/evenements.txt (blocs « == nom »)
unsigned texte_hache(const char *s, int n);          // n < 0 : jusqu'au zéro
const char *texte_bloc(const char *p, const char **nom, int *l, const char **fin);
