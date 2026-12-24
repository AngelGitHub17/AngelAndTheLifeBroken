// Musiques et bruitages. Les fichiers viennent de outils/musiques.py ; les musiques sont lues en continu
// depuis la carte (flux.arm.c), les bruitages restent en mémoire.
#pragma once
#include <stdbool.h>
#include "soundbank.h"      // écrit par mmutil : SFX_SFX_...

#define MUSIQUES(X) X(titre, TITRE) X(triste, TRISTE) X(espoir, ESPOIR) X(angel, ANGEL) X(ecole, ECOLE) X(maison, MAISON) X(prison, PRISON) X(village, VILLAGE) X(moissons, MOISSONS) \
    X(nuit, NUIT) X(eau, EAU) X(forge, FORGE) X(ciel, CIEL) X(desert, DESERT) X(neige, NEIGE) X(jungle, JUNGLE) X(labo, LABO) X(chateau, CHATEAU) X(masques, MASQUES) \
    X(livres, LIVRES) X(mine, MINE) X(adieu, ADIEU) X(bambous, BAMBOUS) X(lanternes, LANTERNES) X(echos, ECHOS) X(ronces, RONCES) X(lames, LAMES) X(etoiles, ETOILES) X(enclume, ENCLUME) X(seth, SETH) X(karia, KARIA) X(balances, BALANCES) X(proces, PROCES) X(ames, AMES) X(midi, MIDI) X(ombres, OMBRES) X(songes, SONGES) X(cauchemar, CAUCHEMAR) X(jadis, JADIS) X(complices, COMPLICES) X(serment, SERMENT) X(vitae, VITAE) X(lampes, LAMPES) X(coeur, COEUR) X(sansloi, SANSLOI) X(caprice, CAPRICE) X(tribunal, TRIBUNAL) X(audience, AUDIENCE) X(devoreur, DEVOREUR) X(aube, AUBE) X(fete, FETE) X(bal, BAL) X(vide, VIDE) X(paquebot, PAQUEBOT) X(derive, DERIVE) X(soren, SOREN) X(theatre, THEATRE) X(veille, VEILLE) X(acte5, ACTE5) X(blanche, BLANCHE) X(dedans, DEDANS) X(noam, NOAM) X(rivage, RIVAGE) X(maree, MAREE) X(pleinemer, PLEINEMER) X(berceuse, BERCEUSE) X(valse, VALSE) X(cachecache, CACHECACHE) X(porte, PORTE) X(mystere, MYSTERE) X(combat, COMBAT) X(boss, BOSS) X(victoire, VICTOIRE) X(defaite, DEFAITE)
enum {
#define X(a, b) MUS_##b,
    MUSIQUES(X)
#undef X
    MUS_NB
};

#define SON(nom) son_jouer(SFX_SFX_##nom)

void son_init(void);
void son_maj(void);                       // une fois par image
void son_avance(void);                    // pendant un long chargement : garde de la musique d'avance
void son_jouer(int effet);
void son_jouer_ex(int effet, int hauteur, int volume);   // hauteur : 1024 = normale ; volume : 0 à 255
void son_voix(int perso);                 // le petit « bip » des dialogues, propre à chacun
void son_doucement(bool oui);             // baisse la musique (pendant que le micro écoute)

void musique(int morceau);                // change de musique en fondu (rien si c'est déjà la bonne) ; -1 : silence
int musique_par_nom(const char *nom);     // « combat » -> MUS_COMBAT ; -1 si inconnue
void musique_lieu(int theme, const char *carte);   // la musique d'un endroit
int musique_cinematique(const char *nom); // -1 : on garde celle du lieu
void musique_combat(bool boss);
void musique_retour_lieu(void);           // après une cinématique

// Réglages (0 : coupé, 1 : doux, 2 : moyen, 3 : fort), gardés dans la sauvegarde
extern int volume_musique, volume_bruits;
void son_volumes(void);
