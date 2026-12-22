// Musiques et bruitages (v0.45). Les fichiers viennent de outils/musiques.py ; Maxmod les joue.
#pragma once
#include <stdbool.h>
#include "soundbank.h"      // écrit par mmutil : MOD_MUS_..., SFX_SFX_...

#define SON(nom) son_jouer(SFX_SFX_##nom)

void son_init(void);
void son_maj(void);                       // une fois par image
void son_jouer(int effet);
void son_jouer_ex(int effet, int hauteur, int volume);   // hauteur : 1024 = normale ; volume : 0 à 255
void son_voix(int perso);                 // le petit « bip » des dialogues, propre à chacun
void son_doucement(bool oui);             // baisse la musique (pendant que le micro écoute)

void musique(int morceau);                // change de musique en fondu (rien si c'est déjà la bonne) ; -1 : silence
int musique_par_nom(const char *nom);     // « combat » -> MOD_MUS_COMBAT ; -1 si inconnue
void musique_lieu(int theme, const char *carte);   // la musique d'un endroit
int musique_cinematique(const char *nom); // -1 : on garde celle du lieu
void musique_combat(bool boss);
void musique_retour_lieu(void);           // après une cinématique

// Réglages (0 : coupé, 1 : doux, 2 : moyen, 3 : fort), gardés dans la sauvegarde
extern int volume_musique, volume_bruits;
void son_volumes(void);
