#include <nds.h>
#include <string.h>
#include "dialogue.h"
#include "ecran.h"
#include "histoire.h"
#include "entrees.h"
#include "ui.h"

#define BOITE_X 4
#define BOITE_Y 104
#define BOITE_W 248
#define BOITE_H 84
#define TEXTE_X (BOITE_X + 8)
#define TEXTE_Y (BOITE_Y + 8)
#define TEXTE_W (BOITE_W - 16)
#define INTERLIGNE 17
#define LIGNES_PAR_PAGE 4
#define MAX_LIGNES 64

static const Replique *repliques;
static int nb_repliques, indice;
static int etiquette;
static bool actif;

// Découpage de la réplique courante en lignes (positions dans le texte exact)
static int lignes_debut[MAX_LIGNES], lignes_long[MAX_LIGNES], nb_lignes;
static int page;      // première ligne affichée
static int reveles;   // nombre de caractères visibles sur la page
static int total_page;
static int minuterie;

static const u16 C_BORD = COUL(96, 66, 44);
static const u16 C_TEXTE = COUL(46, 32, 26);

// Couleur exacte du parchemin à la ligne y (pour lisser les lettres)
static u16 fond_a(int y)
{
    return ui_melange(COUL(252, 248, 236), COUL(236, 226, 200), y - (BOITE_Y + 2),
                      BOITE_H - 5);
}

static int nb_car(const char *p, int octets)
{
    int n = 0;
    for (int i = 0; i < octets;) {
        u32 cp;
        i += utf8_lire(p + i, &cp);
        n++;
    }
    return n;
}

// Typographie française : pas de retour à la ligne devant « ! ? : ; » »
// ni juste après « (l'espace reste collé au signe, comme dans un livre).
static bool coupure_permise(const char *t, int i)
{
    u32 suivant = 0, precedent = 0;
    if (t[i + 1])
        utf8_lire(t + i + 1, &suivant);
    if (i >= 2 && (unsigned char)t[i - 2] == 0xC2 && (unsigned char)t[i - 1] == 0xAB)
        precedent = 0xAB; // «
    if (suivant == '!' || suivant == '?' || suivant == ':' || suivant == ';'
        || suivant == 0xBB || suivant == 0x2026)
        return false;
    if (precedent == 0xAB)
        return false;
    return true;
}

// Retour à la ligne automatique (le texte lui-même n'est pas modifié)
static void decouper(const char *t)
{
    nb_lignes = 0;
    int len = strlen(t);
    int debut = 0;
    while (debut < len && nb_lignes < MAX_LIGNES) {
        int dernier_espace = -1;
        int i = debut;
        int fin = len;
        while (i < len) {
            u32 cp;
            int n = utf8_lire(t + i, &cp);
            if (texte_largeur(t + debut, i + n - debut) > TEXTE_W) {
                fin = (dernier_espace > debut) ? dernier_espace : i;
                break;
            }
            if (cp == ' ' && coupure_permise(t, i))
                dernier_espace = i;
            i += n;
        }
        if (fin == debut) // sécurité : au moins un caractère par ligne
            fin = debut + utf8_lire(t + debut, &(u32){0});
        lignes_debut[nb_lignes] = debut;
        lignes_long[nb_lignes] = fin - debut;
        nb_lignes++;
        debut = fin;
        if (debut < len && t[debut] == ' ')
            debut++; // l'espace de coupure tombe en fin de ligne
    }
}

static void calculer_page(void)
{
    const char *t = repliques[indice].texte;
    total_page = 0;
    for (int l = page; l < page + LIGNES_PAR_PAGE && l < nb_lignes; l++)
        total_page += nb_car(t + lignes_debut[l], lignes_long[l]);
    reveles = 0;
    minuterie = 0;
}

static int deja_dessines; // caractères déjà affichés sur la page

// Dessine uniquement les caractères [de, a) de la page (évite tout scintillement)
static void dessiner_caracteres(int de, int a)
{
    const char *t = repliques[indice].texte;
    int k = 0;
    for (int l = page; l < page + LIGNES_PAR_PAGE && l < nb_lignes && k < a; l++) {
        const char *debut = t + lignes_debut[l];
        int y = TEXTE_Y + (l - page) * INTERLIGNE;
        for (int o = 0; o < lignes_long[l] && k < a;) {
            u32 cp;
            int n = utf8_lire(debut + o, &cp);
            if (k >= de)
                texte(&ecran_bas, TEXTE_X + texte_largeur(debut, o), y, debut + o, n,
                      C_TEXTE, fond_a(y + 6), 1);
            o += n;
            k++;
        }
    }
}

static void dessiner_fleche(bool visible)
{
    int x = BOITE_X + BOITE_W - 18, y = BOITE_Y + BOITE_H - 20;
    for (int j = 0; j < 16; j++)
        surf_rect(&ecran_bas, x, y + j, 12, 1, fond_a(y + j));
    if (visible)
        texte(&ecran_bas, x, y, "\xE2\x96\xBC", -1, C_BORD, fond_a(y + 8), 1); // ▼
}

// Redessin complet : nouvelle réplique ou nouvelle page
static void dessiner(void)
{
    Surface *s = &ecran_bas;
    const Replique *r = &repliques[indice];

    // voile sombre derrière la boîte, puis la boîte en parchemin
    ui_degrade(s, 0, BOITE_Y - 30, ECRAN_L, ECRAN_H - (BOITE_Y - 30), COUL(14, 16, 32),
               COUL(6, 6, 14));
    ui_panneau(s, BOITE_X, BOITE_Y, BOITE_W, BOITE_H, PANNEAU_CLAIR);

    if (r->nom[0]) {
        int x = BOITE_X + 6;
        int perso = ui_perso_par_nom(r->nom);
        if (perso >= 0) {
            ui_portrait(s, x + 3, BOITE_Y - 27, (Personnage)perso, true);
            x += 32;
        }
        int w = texte_largeur(r->nom, 1 << 30) + 18;
        ui_rect_arrondi(s, x, BOITE_Y - 19, w, 21, 4, COUL(10, 8, 18), COUL(10, 8, 18));
        ui_rect_arrondi(s, x + 1, BOITE_Y - 18, w - 2, 19, 3, COUL(110, 130, 220),
                        COUL(50, 60, 140));
        ui_texte_contour(s, x + 9, BOITE_Y - 16, r->nom, COUL(255, 255, 255),
                         COUL(20, 20, 50), 1);
    }
    deja_dessines = 0;
    dessiner_caracteres(0, reveles);
    deja_dessines = reveles;
}

// Mise à jour légère : seulement les nouveaux caractères et la flèche
static void rafraichir(void)
{
    if (reveles > deja_dessines) {
        dessiner_caracteres(deja_dessines, reveles);
        deja_dessines = reveles;
    }
    if (reveles >= total_page)
        dessiner_fleche((minuterie / 16) % 2 == 0);
}

static void commencer_replique(void)
{
    decouper(repliques[indice].texte);
    page = 0;
    calculer_page();
}

void dialogue_lancer(const char *scene, int etq)
{
    nb_repliques = histoire_scene(scene, &repliques);
    indice = 0;
    etiquette = etq;
    actif = nb_repliques > 0;
    if (actif) {
        commencer_replique();
        dessiner();
    }
}

bool dialogue_actif(void)
{
    return actif;
}

int dialogue_maj(void)
{
    if (!actif)
        return -1;

    minuterie++;
    bool valider = entree_valider();

    if (reveles < total_page) {
        int vitesse = (keysHeld() & KEY_B) ? 4 : 1; // B maintenu = accélère
        if (valider)
            reveles = total_page;
        else if (minuterie % 2 == 0)
            reveles += vitesse;
        if (reveles > total_page)
            reveles = total_page;
        rafraichir();
        return -1;
    }

    if (minuterie % 16 == 0)
        rafraichir(); // clignotement de ▼

    if (!valider)
        return -1;

    if (page + LIGNES_PAR_PAGE < nb_lignes) {
        page += LIGNES_PAR_PAGE;
        calculer_page();
    } else if (indice + 1 < nb_repliques) {
        indice++;
        commencer_replique();
    } else {
        actif = false;
        surf_rect(&ecran_bas, 0, BOITE_Y - 30, ECRAN_L, ECRAN_H - (BOITE_Y - 30),
                  COUL(0, 0, 0));
        return etiquette;
    }
    dessiner();
    return -1;
}
