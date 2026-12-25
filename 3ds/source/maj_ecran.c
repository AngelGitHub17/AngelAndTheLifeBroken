// Version 3DS : l'écran des mises à jour (le travail se fait dans maj.c).
#include <nds.h>
#include "ecran.h"
#include "entrees.h"
#include "jeu.h"
#include "maj.h"
#include "son.h"
#include "ui.h"

const char *maj_version_jeu = VERSION_JEU;
static const Bouton b_oui = { 28, 112, 200, 34, "Installer", ICONE_ETOILE }, b_non = { 28, 152, 200, 30, "Plus tard", ICONE_AUCUNE }, b_arret = { 28, 152, 200, 30, "Annuler", ICONE_AUCUNE }, b_ok = { 28, 146, 200, 34, "Continuer", ICONE_ETOILE };
static void ligne(int y, const char *t, u16 c) { texte_centre(&ecran_bas, 128, y, t, c, ui_couleur_panneau(PANNEAU_SOMBRE), 1); }
static void page(const char *titre) { ui_fond(&ecran_bas); ui_entete(&ecran_bas, titre, COUL(70, 88, 176), COUL(36, 44, 104), false); ui_panneau(&ecran_bas, 8, 32, 240, 74, PANNEAU_SOMBRE); }
static int choisir(const Bouton *a, const Bouton *b)
{
    bouton_dessiner(&ecran_bas, a, true); if (b) bouton_dessiner(&ecran_bas, b, false);
    for (;;) {
        swiWaitForVBlank(); entrees_lire(); son_maj();
        if ((entrees.appuis & KEY_A) || (entrees.touche && bouton_touche(a, entrees.tx, entrees.ty))) { SON(VALIDER); return 1; }
        if (b && ((entrees.appuis & KEY_B) || (entrees.touche && bouton_touche(b, entrees.tx, entrees.ty)))) { SON(RETOUR); return 0; }
    }
}
bool maj_proposer(void)
{
    char t[64]; unsigned octets, fait, total; unsigned long long besoin, libre;
    page("Mise à jour"); ligne(58, "Un instant...", UI_TEXTE); swiWaitForVBlank(); swiWaitForVBlank();      // (il compare 74 musiques avec la carte SD)
    if (!maj_preparer(&octets, &besoin, &libre)) return false;
    const char *version = maj_disponible();
    page("Mise à jour"); snprintf(t, sizeof(t), "La version %s est sortie !", version); ligne(40, t, UI_OR);
    snprintf(t, sizeof(t), "%u Mo à télécharger.", (octets + 0xFFFFF) >> 20); ligne(58, t, UI_TEXTE); ligne(74, "Ta sauvegarde ne change pas.", UI_TEXTE); ligne(90, "Garde la console branchée.", UI_TEXTE_DOUX);
    if (libre < besoin) { page("Mise à jour"); ligne(46, "Il manque de la place sur la carte SD.", UI_TEXTE); snprintf(t, sizeof(t), "Il faut %u Mo libres.", (unsigned)(besoin >> 20)); ligne(66, t, UI_TEXTE); choisir(&b_ok, NULL); return true; }
    if (!choisir(&b_oui, &b_non)) return true;
    maj_installer();
    int vu = -1, e = -1, etat;
    while ((etat = maj_etat()) != M_FINI && etat != M_ERREUR) {
        swiWaitForVBlank(); entrees_lire(); if (etat != M_COPIE && etat != M_INSTALLE) son_maj();
        maj_avancement(&fait, &total); int n = total ? (int)((unsigned long long)fait * 100 / total) : 0; if (n > 100) n = 100;
        if (e != etat) { e = etat; vu = -1; page("Mise à jour"); if (e == M_TELECHARGE) bouton_dessiner(&ecran_bas, &b_arret, false); }
        if (n != vu) {
            vu = n; ui_panneau(&ecran_bas, 8, 32, 240, 74, PANNEAU_SOMBRE); ligne(40, etat == M_COPIE ? "Musiques gardées sur la carte SD" : etat == M_INSTALLE ? "Installation : n'éteins pas !" : "Téléchargement", UI_OR);
            ui_jauge(&ecran_bas, 24, 62, 208, 12, n, 100); snprintf(t, sizeof(t), "%d %%  (%u / %u Mo)", n, fait >> 20, total >> 20); ligne(84, t, UI_TEXTE);
        }
        if (etat == M_TELECHARGE && ((entrees.appuis & KEY_B) || (entrees.touche && bouton_touche(&b_arret, entrees.tx, entrees.ty)))) maj_annuler();
    }
    maj_terminer();
    if (etat == M_FINI) {                       // l'ancienne version vient d'être remplacée : on n'y lit plus rien (pas même un bruitage), on ferme
        musique(-1); page("Mise à jour"); snprintf(t, sizeof(t), "Version %s installée !", version); ligne(40, t, UI_OR); ligne(60, "Le jeu va se fermer.", UI_TEXTE); ligne(78, "Rouvre-le depuis le menu HOME !", UI_TEXTE);
        for (int i = 0; i < 300; i++) { swiWaitForVBlank(); entrees_lire(); if (i > 60 && (entrees.appuis & KEY_A)) break; }
        plateforme_fermer();
    }
    page("Mise à jour"); ligne(42, maj_annulee() ? "Mise à jour annulée." : "La mise à jour n'a pas marché.", UI_OR); if (!maj_annulee()) ligne(60, maj_raison(), UI_TEXTE); 
    if (maj_reste()) { ligne(76, "Installe-la avec FBI, elle est dans", UI_TEXTE); ligne(90, "/3ds/AngelAndTheLifeBroken/maj.cia", UI_TEXTE_DOUX); } else ligne(78, "Le jeu n'a pas été modifié.", UI_TEXTE);
    choisir(&b_ok, NULL); return true;
}
