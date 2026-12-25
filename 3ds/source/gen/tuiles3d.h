// Généré par outils/tuiles3d.py — ne pas modifier
#pragma once
enum { V_SOL, V_BAS, V_BORD, V_MUR, V_DESSUS, V_OBJET, V_BLOC, V_PLAT, V_HAUT, V_PORTE, V_MEUBLE, V_RIEN };
typedef struct { unsigned char classe; short sous; unsigned char pied; unsigned short lueur; unsigned char moy[3], dessus[3], cote[3], cadre[4], forme; unsigned short famille; } Tuile3D;
enum { F_ROND = 1, F_ORGANIQUE = 2, F_CUBE = 4, F_FONTAINE = 8, F_PLANCHE = 16 };
#define TUILES3D_NB 2301
extern const Tuile3D tuiles3d[TUILES3D_NB];
#define TUILES3D_COMMUNES 155
extern const unsigned short banque_debut[45];   // première tuile de chaque banque
