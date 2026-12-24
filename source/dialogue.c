#include <nds.h>
#include <string.h>
#include "dialogue.h"
#include "carte.h"
#include "son.h"
#include "ecran.h"
#include "histoire.h"
#include "entrees.h"
#include "ui.h"
#include "portrait.h"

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
#define MAX_FILTRE 48
static Replique filtre[MAX_FILTRE];

// Découpage de la réplique courante en lignes (positions dans le texte exact)
static int lignes_debut[MAX_LIGNES], lignes_long[MAX_LIGNES], nb_lignes;
static int page;      // première ligne affichée
static int reveles;   // nombre de caractères visibles sur la page
static int total_page;
static int minuterie;

// Portrait de celui qui parle (au-dessus de la boîte, à gauche)
#define PORTRAIT_X 12
#define PORTRAIT_Y (BOITE_Y - PORTRAIT_T - 4)
static int perso = -1, expr, yeux, bouche, souffle, prochain_clin, clin;
static int voile_min = ECRAN_H;   // plus haute ligne couverte pendant la scène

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

    perso = r->nom[0] ? ui_perso_par_nom(r->nom) : -1;
    expr = portrait_expression(r->expression);

    // voile sombre derrière la boîte (plus haut quand un portrait est affiché)
    int haut_voile = perso >= 0 ? 0 : BOITE_Y - 30;
    if (voile_min < haut_voile)
        haut_voile = voile_min;   // efface aussi le portrait de la réplique d'avant
    voile_min = haut_voile;
    ui_degrade(s, 0, haut_voile, ECRAN_L, ECRAN_H - haut_voile, COUL(14, 16, 32),
               COUL(6, 6, 14));
    ui_panneau(s, BOITE_X, BOITE_Y, BOITE_W, BOITE_H, PANNEAU_CLAIR);

    if (perso >= 0)
        portrait_dessiner(s, PORTRAIT_X, PORTRAIT_Y, (Personnage)perso, expr, yeux, bouche,
                          souffle);
    if (r->nom[0]) {
        int x = perso >= 0 ? PORTRAIT_X + PORTRAIT_T + PORTRAIT_CADRE + 6 : BOITE_X + 6;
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

// Le visage s'anime : la bouche suit le texte qui s'écrit, les yeux clignent de
// temps en temps, la poitrine se soulève doucement (respiration).
static void animer_portrait(void)
{
    if (perso < 0)
        return;
    static const u8 PAROLE[4] = { 1, 2, 1, 0 };
    Surface *s = &ecran_bas;
    Personnage p = (Personnage)perso;

    int b = reveles < total_page ? PAROLE[(minuterie / 4) % 4] : 0;

    int y = 0;
    if (prochain_clin <= 0) {
        clin++;
        static const u8 CLIN[7] = { 1, 2, 2, 2, 1, 0, 0 };
        y = clin < 7 ? CLIN[clin] : 0;
        if (clin >= 7) {
            clin = 0;
            prochain_clin = 110 + (minuterie * 37 + perso * 53) % 150;
        }
    } else
        prochain_clin--;

    int sf = (minuterie / 48) % 2;
    if (sf != souffle) {
        souffle = sf;
        yeux = y;
        bouche = b;
        portrait_dessiner(s, PORTRAIT_X, PORTRAIT_Y, p, expr, yeux, bouche, souffle);
        return;
    }
    if (y != yeux) {
        yeux = y;
        portrait_yeux(s, PORTRAIT_X, PORTRAIT_Y, p, expr, yeux, souffle);
    }
    if (b != bouche) {
        bouche = b;
        portrait_bouche(s, PORTRAIT_X, PORTRAIT_Y, p, expr, bouche, souffle);
    }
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
    // v0.47 : après la mort de Xavier, il ne parle plus dans les scènes qu'on n'avait pas encore vues
    // ailleurs (les souvenirs, « sv_ », gardent sa voix)
    if (nb_repliques > 0 && nb_repliques <= MAX_FILTRE && strncmp(scene, "sv_", 3) && drapeau("xavier_mort")) {
        int n = 0;
        for (int i = 0; i < nb_repliques; i++) if (strcmp(repliques[i].nom, "Xavier")) filtre[n++] = repliques[i];
        repliques = filtre;
        nb_repliques = n;
    }
    if (nb_repliques > 0 && nb_repliques <= MAX_FILTRE && strncmp(scene, "sv_", 3) && drapeau("seth_mort")) {      // v0.53 : Seth, de même
        int n = 0;
        for (int i = 0; i < nb_repliques; i++) if (strcmp(repliques[i].nom, "Seth")) filtre[n++] = repliques[i];
        repliques = filtre;
        nb_repliques = n;
    }
    if (nb_repliques > 0 && nb_repliques <= MAX_FILTRE && strncmp(scene, "sv_", 3) && drapeau("soren_mort") && !drapeau("jadis")) {      // v0.63
        int n = 0;
        for (int i = 0; i < nb_repliques; i++) if (strcmp(repliques[i].nom, "Soren")) filtre[n++] = repliques[i];
        repliques = filtre;
        nb_repliques = n;
    }
    if (nb_repliques > 0 && nb_repliques <= MAX_FILTRE && strncmp(scene, "sv_", 3) && drapeau("noam_mort") && !drapeau("jadis")) {      // v0.65
        int n = 0;
        for (int i = 0; i < nb_repliques; i++) if (strcmp(repliques[i].nom, "Noam")) filtre[n++] = repliques[i];
        repliques = filtre;
        nb_repliques = n;
    }
    if (nb_repliques > 0 && nb_repliques <= MAX_FILTRE && strncmp(scene, "sv_", 3) && drapeau("angel_mort") && !drapeau("jadis")) {      // v0.66
        int n = 0;
        for (int i = 0; i < nb_repliques; i++) if (strcmp(repliques[i].nom, "Angel")) filtre[n++] = repliques[i];
        repliques = filtre;
        nb_repliques = n;
    }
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

// Interrompt le dialogue (ex. : START pendant le prologue)
void dialogue_annuler(void)
{
    if (!actif)
        return;
    actif = false;
    surf_rect(&ecran_bas, 0, voile_min, ECRAN_L, ECRAN_H - voile_min, COUL(0, 0, 0));
    voile_min = ECRAN_H;
    perso = -1;
}

int dialogue_maj(void)
{
    if (!actif)
        return -1;

    minuterie++;
    animer_portrait();
    bool valider = entree_valider();

    if (reveles < total_page) {
        int vitesse = (keysHeld() & KEY_B) ? 4 : 1; // B maintenu = accélère
        if (valider)
            reveles = total_page;
        else if (minuterie % 2 == 0)
            reveles += vitesse;
        if (minuterie % 6 == 0 && reveles < total_page) son_voix(perso);      // v0.45
        if (reveles > total_page)
            reveles = total_page;
        rafraichir();
        return -1;
    }

    if (minuterie % 16 == 0)
        rafraichir(); // clignotement de ▼

    if (!valider)
        return -1;
    SON(CURSEUR);

    if (page + LIGNES_PAR_PAGE < nb_lignes) {
        page += LIGNES_PAR_PAGE;
        calculer_page();
    } else if (indice + 1 < nb_repliques) {
        indice++;
        commencer_replique();
    } else {
        actif = false;
        surf_rect(&ecran_bas, 0, voile_min, ECRAN_L, ECRAN_H - voile_min, COUL(0, 0, 0));
        voile_min = ECRAN_H;
        perso = -1;
        return etiquette;
    }
    dessiner();
    return -1;
}
