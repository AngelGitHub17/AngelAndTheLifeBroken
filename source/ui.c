#include <nds.h>
#include <string.h>
#include <stdio.h>
#include <time.h>
#include "ui.h"
#include "carte.h"

#define VUE_FACE_PORTRAIT 0  // image de face, immobile

// ---------------------------------------------------------------------------
// Couleurs
// ---------------------------------------------------------------------------
u16 ui_melange(u16 a, u16 b, int t, int max)
{
    if (max <= 0) return a;
    int ra = a & 31, ga = (a >> 5) & 31, ba = (a >> 10) & 31;
    int rb = b & 31, gb = (b >> 5) & 31, bb = (b >> 10) & 31;
    int r = ra + (rb - ra) * t / max;
    int g = ga + (gb - ga) * t / max;
    int bl = ba + (bb - ba) * t / max;
    return BIT(15) | r | (g << 5) | (bl << 10);
}

void ui_degrade(Surface *s, int x, int y, int w, int h, u16 haut, u16 bas)
{
    for (int j = 0; j < h; j++)
        surf_rect(s, x, y + j, w, 1, ui_melange(haut, bas, j, h - 1));
}

// Retrait horizontal des coins arrondis (rayons 0 à 6)
static int retrait(int rayon, int j, int h)
{
    static const u8 T[7][6] = {
        { 0 }, { 1 }, { 1, 0 }, { 2, 1, 0 }, { 2, 1, 0, 0 }, { 3, 2, 1, 0, 0 },
        { 4, 2, 1, 1, 0, 0 },
    };
    if (rayon > 6) rayon = 6;
    if (j < rayon) return T[rayon][j];
    if (j >= h - rayon) return T[rayon][h - 1 - j];
    return 0;
}

void ui_rect_arrondi(Surface *s, int x, int y, int w, int h, int rayon, u16 haut, u16 bas)
{
    for (int j = 0; j < h; j++) {
        int r = retrait(rayon, j, h);
        surf_rect(s, x + r, y + j, w - 2 * r, 1, ui_melange(haut, bas, j, h - 1));
    }
}

// ---------------------------------------------------------------------------
// Fond, en-tête, panneaux
// ---------------------------------------------------------------------------
void ui_fond(Surface *s)
{
    ui_degrade(s, 0, 0, ECRAN_L, ECRAN_H, UI_FOND_HAUT, UI_FOND_BAS);
    // motif discret de petits losanges
    u16 motif = COUL(40, 46, 86);
    for (int y = 6; y < ECRAN_H; y += 12)
        for (int x = (y / 12) % 2 ? 6 : 0; x < ECRAN_L; x += 12)
            s->pixels[y * ECRAN_L + x] = ui_melange(motif, UI_FOND_BAS, y, ECRAN_H * 2);
}

void ui_entete(Surface *s, const char *titre, u16 c1, u16 c2, bool horloge)
{
    ui_degrade(s, 0, 0, ECRAN_L, 22, c1, c2);
    surf_rect(s, 0, 0, ECRAN_L, 1, ui_melange(c1, COUL(255, 255, 255), 2, 5));
    surf_rect(s, 0, 22, ECRAN_L, 1, UI_OR);
    surf_rect(s, 0, 23, ECRAN_L, 1, COUL(8, 8, 16));
    ui_icone(s, 6, 5, ICONE_ETOILE, UI_OR);
    ui_texte_contour(s, 22, 4, titre, UI_TEXTE, COUL(10, 10, 20), 1);
    if (horloge) {
        time_t t = time(NULL);
        struct tm *tm = localtime(&t);
        if (tm) {
            char buf[8];
            snprintf(buf, sizeof(buf), "%02d:%02d", tm->tm_hour, tm->tm_min);
            int w = texte_largeur(buf, 8);
            ui_texte_contour(s, ECRAN_L - 8 - w, 4, buf, UI_OR, COUL(10, 10, 20), 1);
        }
    }
}

static void couleurs_panneau(StylePanneau st, u16 *haut, u16 *bas, u16 *bord, u16 *lum)
{
    switch (st) {
    case PANNEAU_CLAIR:
        *haut = COUL(252, 248, 236); *bas = COUL(236, 226, 200);
        *bord = COUL(96, 66, 44); *lum = COUL(255, 255, 255);
        break;
    case PANNEAU_ROUGE:
        *haut = COUL(84, 34, 52); *bas = COUL(44, 18, 32);
        *bord = COUL(220, 120, 110); *lum = COUL(140, 70, 90);
        break;
    default:
        *haut = COUL(52, 62, 116); *bas = COUL(26, 30, 62);
        *bord = COUL(150, 164, 230); *lum = COUL(90, 104, 170);
        break;
    }
}

u16 ui_couleur_panneau(StylePanneau st)
{
    u16 h, b, bo, l;
    couleurs_panneau(st, &h, &b, &bo, &l);
    return ui_melange(h, b, 1, 2);
}

void ui_panneau(Surface *s, int x, int y, int w, int h, StylePanneau st)
{
    u16 haut, bas, bord, lum;
    couleurs_panneau(st, &haut, &bas, &bord, &lum);
    ui_rect_arrondi(s, x + 2, y + 2, w, h, 4, COUL(4, 4, 12), COUL(4, 4, 12)); // ombre
    ui_rect_arrondi(s, x, y, w, h, 4, COUL(10, 8, 18), COUL(10, 8, 18));        // contour
    ui_rect_arrondi(s, x + 1, y + 1, w - 2, h - 2, 3, bord, bord);
    ui_rect_arrondi(s, x + 2, y + 2, w - 4, h - 4, 3, haut, bas);
    surf_rect(s, x + 5, y + 2, w - 10, 1, lum);                                  // reflet
}

// ---------------------------------------------------------------------------
// Icônes (12 x 12) : '#' = couleur, '+' = couleur éclaircie, 'o' = contour
// ---------------------------------------------------------------------------
static const char *const ICONES[] = {
    [ICONE_BULLE] =
        "............"
        ".oooooooooo."
        "o##########o"
        "o#+########o"
        "o##########o"
        "o##########o"
        "o##########o"
        ".oo###ooooo."
        "...o##o....."
        "...o#o......"
        "...oo......."
        "............",
    [ICONE_INFO] =
        "....oooo...."
        "..oo####oo.."
        ".o###oo###o."
        ".o###oo###o."
        "o##########o"
        "o####oo####o"
        "o####oo####o"
        "o####oo####o"
        ".o###oo###o."
        ".o########o."
        "..oo####oo.."
        "....oooo....",
    [ICONE_EPEE] =
        ".........ooo"
        "........o++o"
        ".......o++o."
        "......o++o.."
        ".....o++o..."
        "..o.o++o...."
        "..oo++o....."
        "...o#o......"
        "..o#oo......"
        ".o#o.oo....."
        "o#o........."
        "oo..........",
    [ICONE_BOUCLIER] =
        ".oooooooooo."
        "o####++####o"
        "o####++####o"
        "o####++####o"
        "o++++++++++o"
        "o####++####o"
        ".o###++###o."
        ".o###++###o."
        "..o##++##o.."
        "...o#++#o..."
        "....o++o...."
        ".....oo.....",
    [ICONE_ESQUIVE] =
        "......oo...."
        ".....o##o..."
        "....o####o.."
        "...o##oo##o."
        "..o##o..o##o"
        "..o#o....o#o"
        "..o#o......."
        "..o##o......"
        "...o##oooo.."
        "....o#####o."
        ".....ooooo.."
        "............",
    [ICONE_ETOILE] =
        ".....oo....."
        ".....o#o...."
        "....o###o..."
        "oooo#+++#ooo"
        "o###++++###o"
        ".o###++###o."
        "..o#######o."
        "..o##ooo##o."
        ".o##o...o##o"
        ".o#o.....o#o"
        ".oo.......oo"
        "............",
};

void ui_icone(Surface *s, int x, int y, Icone icone, u16 coul)
{
    if (icone == ICONE_AUCUNE || icone >= (int)(sizeof(ICONES) / sizeof(ICONES[0]))
        || !ICONES[icone])
        return;
    const char *m = ICONES[icone];
    u16 clair = ui_melange(coul, COUL(255, 255, 255), 1, 2);
    for (int j = 0; j < 12; j++)
        for (int i = 0; i < 12; i++) {
            char c = m[j * 12 + i];
            u16 v = c == '#' ? coul : c == '+' ? clair : c == 'o' ? COUL(10, 10, 20) : 0;
            if (v && x + i >= 0 && x + i < ECRAN_L && y + j >= 0 && y + j < ECRAN_H)
                s->pixels[(y + j) * ECRAN_L + x + i] = v;
        }
}

// ---------------------------------------------------------------------------
// Texte avec contour (lisible sur n'importe quel fond)
// ---------------------------------------------------------------------------
void ui_texte_contour(Surface *s, int x, int y, const char *t, u16 coul, u16 contour,
                      int echelle)
{
    static const s8 D[8][2] = { {-1,-1},{0,-1},{1,-1},{-1,0},{1,0},{-1,1},{0,1},{1,1} };
    for (int k = 0; k < 8; k++)
        texte(s, x + D[k][0], y + D[k][1], t, -1, contour, TRANSPARENT, echelle);
    texte(s, x, y, t, -1, coul, TRANSPARENT, echelle);
}

void ui_texte_contour_centre(Surface *s, int cx, int y, const char *t, u16 coul,
                             u16 contour, int echelle)
{
    int w = texte_largeur(t, 1 << 30) * echelle;
    ui_texte_contour(s, cx - w / 2, y, t, coul, contour, echelle);
}

// ---------------------------------------------------------------------------
// Portraits : le haut de l'image de face du personnage (24 x 22)
// ---------------------------------------------------------------------------
static int pixel_perso(Personnage p, int image, int x, int y)
{
    // 256 couleurs : un octet par pixel, tuiles 8x8 rangées 4 par ligne
    const u8 *d = gfx_personnages_tiles + (p * PERSO_IMAGES + image) * PERSO_OCTETS_IMAGE;
    int tuile = (y / 8) * 4 + (x / 8);
    return d[tuile * 64 + (y % 8) * 8 + (x % 8)];
}

void ui_portrait(Surface *s, int x, int y, Personnage p, bool cadre)
{
    // première ligne non vide = haut de la tête (cornes et mèches comprises)
    int haut = 0;
    for (int yy = 0; yy < 64 && !haut; yy++)
        for (int xx = 0; xx < 32; xx++)
            if (pixel_perso(p, VUE_FACE_PORTRAIT, xx, yy)) { haut = yy; break; }
    if (cadre) {
        ui_rect_arrondi(s, x - 3, y - 3, 30, 28, 3, COUL(10, 8, 18), COUL(10, 8, 18));
        ui_rect_arrondi(s, x - 2, y - 2, 28, 26, 3, COUL(130, 146, 214), COUL(70, 80, 140));
        ui_rect_arrondi(s, x - 1, y - 1, 26, 24, 2, COUL(64, 76, 140), COUL(30, 34, 70));
    }
    const u16 *pal = gfx_personnages_pal[p];
    for (int j = 0; j < 22; j++)
        for (int i = 0; i < 24; i++) {
            int v = pixel_perso(p, VUE_FACE_PORTRAIT, 4 + i, haut + j);
            if (v && y + j < ECRAN_H)
                s->pixels[(y + j) * ECRAN_L + x + i] = pal[v] | BIT(15);
        }
}

// ---------------------------------------------------------------------------
// Jauge (points de vie...)
// ---------------------------------------------------------------------------
void ui_jauge(Surface *s, int x, int y, int w, int h, int val, int max)
{
    if (val < 0) val = 0;
    ui_rect_arrondi(s, x - 1, y - 1, w + 2, h + 2, 2, COUL(10, 8, 18), COUL(10, 8, 18));
    ui_rect_arrondi(s, x, y, w, h, 2, COUL(40, 40, 56), COUL(60, 60, 80));
    int l = max ? val * w / max : 0;
    u16 c1, c2;
    if (val * 4 <= max) { c1 = COUL(250, 120, 100); c2 = COUL(190, 40, 40); }
    else if (val * 2 <= max) { c1 = COUL(250, 220, 110); c2 = COUL(210, 150, 40); }
    else { c1 = COUL(150, 240, 130); c2 = COUL(50, 160, 70); }
    if (l > 0)
        ui_rect_arrondi(s, x, y, l, h, l >= 4 ? 2 : 0, c1, c2);
    if (l > 2)
        surf_rect(s, x + 1, y + 1, l - 2, 1, ui_melange(c1, COUL(255, 255, 255), 1, 2));
}

// ---------------------------------------------------------------------------
// Noms des personnages (pour afficher le bon portrait dans les dialogues)
// ---------------------------------------------------------------------------
// v0.42 : le visage d'un habitant d'après son nom (outils/habitants.py lit ces listes pour les cartes)
static const char *const H_ENFANT = "|Petite Bernique|Petit Hoquet|Petite Rappel|Petit Hublot|Petite Pétard|Gamin sans nom|Petit Barnabé|Petite Insomnie|Petit Lazare|Petite Fanette|Petite Clavette|Petit Alinéa|Escarbille|Flammèche|Petite Nova|Tambour Lucien|Page Florimond|Petite Pivoine|Petite Croche|Petite Ondée|Bambin|Nino|Petite Brée|Plumette|Petite au masque|Margot|Lison|Petit |Petite |Enfant|Lisette|Milo|Pépin|Garçon|Fillette|Tipo|Tidi|Pipa|Lise|Plume|Bouton|Apprenti|Chat des|";
static const char *const H_ANCIEN = "|Capitaine Coquille|Herboriste Achillée|Souffleur Murmure|Madame Valse|Vieux Pomme|Veilleur Almanach|Grand-mère Dentelle|Barnabé|Veilleur Anselme|Bibliothécaire Chut|Montreur Ficelin|Marchand de sable|Docteur Vesper|Vieux Sixcoups|Vieux Plaideur|Greffier Paraphe|Vieux Tison|Maître Azimut|Vieux Cadran|Général Basile|Vieux Soldat|Vieux Jardinier|Maître Archet|Vieux Souffleur|Maître Filigrane|Vieux Pêcheur|Odilon|Vieil|Vieux|Bourdon|Odo|Ozias|Barnabé|Sélim|Veilleur Ambroise|Maître Corentin|Conteur|Astronome|Azur|Ermite de|";
static const char *const H_ANCIENNE = "|Mère de Soren|Baronne Caprice|Mère Névé|Directrice Aubépin|Vieille Berceuse|Raccommodeuse Nuitée|Juge Balancine|La Forgeronne|Dame Zénith|Générale Ortie|Nourrice Aubépine|Mère Ritournelle|Mère Osier|Galine|Octavie|Mère Gerbaude|Vieille|Doyenne|Mère Saule|Mère Ondine|Myrtha|Ysolde|Ermite Sélène|Mabel|Bobine|Meunière Aude|";
static const char *const H_FEMME = "|Madame Galet|Conserveuse Sardine|Pêcheuse Palourde|Voilière Drisse|Madame Migraine|Directrice Rideau|Comédienne Tirade|Habilleuse Paillette|Commandante Boussole|Mécanicienne Bielle|Lingère Savonnette|Mairesse Guirlande|Couturière Popeline|Marchande Trouvetout|Dame Bougie|Buvetière Ciboulette|Fille de Solange|Fermière Zoé|Doctoresse Taillefer|Guide Rosalie|Cuisinière Louchette|Infirmière Compresse|Confiseuse Praline|Dame Plumeau|Dormeuse Ninon|Lavandière Crépine|Maîtresse Zénobie|Marchande Rosalba|Directrice Ferrane|Gardienne Isaure|Bibliothécaire Ombrine|Blanchisseuse Savine|Détenue Célestine|Maître Virgule|Dame Solange|Aubergiste Colette|Cuisinière Cendrine|Pêcheuse Lyra|Allumeuse|Infirmière Mauve|Cantinière|Éclaireuse|Reine Églantine|Cuisinière|Dame d'honneur|Dame Bémol|Aubergiste Chut|Dame Théière|Papetière|Planteuse|Mineuse|Dame Hourque|Sauline|Lectrice|Miette|Pervenche|Chanteuse|Danseuse|Spectatrice|Dame au|Chouette|Moissonneuse|Vigneronne|Cueilleuse|Habitante|Ventoise|Nahia|Amaya|Maëva|Marchande|Opaline|Gardienne|Mira|Chasseuse|Soigneuse|Tisseuse|Cristelle|Lyse|Lumen|Aëlle|Agathe|Archère|Armurière|Bibliothécaire|Capitaine|Guetteuse|Guérisseuse|Jardinière|Mère de|Passante|Réfugiée|Soldate|Tisserande|Voyageuse|Zahra|Ombeline|Aubergiste Hortense|Aubergiste Rosine|Fermière|Zélie|Maîtresse|Lucie|Veilleuse|Prospectrice|Clémence|Pêcheuse|Miroitière|Cliente|Bergère|Sourcière|Forgeronne|Herboriste|Nour|";
static const char *const H_HOMME = "|Gardien Fanal|Glacier Sorbet|Baigneur Rayure|Charpentier Bordage|Chef de gare Quai|Marchand Filet|Garde Perce-Neige|Monsieur Atchoum|Infirmier Tilleul|Bûcheron Copeau|Grandiloque|Machiniste Poulie|Babiole|Monsieur Entracte|Docteur Tisane|Steward Plumeau|Chef Louche|Monsieur Terminus|Guetteur Longue-Vue|Boulanger Brioche|Chef Tralala|Monsieur Goutte|Forain Tourniquet|Artificier Mèche|Huissier Talon|Marchand Sanprix|Brigand Peut-être|Crieur Ouï-dire|Prisonnier volontaire|Courtisan Tout-à-fait|Inspecteur Tampon|Surveillant Patrouille|Jardinier Terreau|Somnambule Gustave|Rêveur Placide|Berger Traversin|Allumeur Hélio|Cafetier Siméon|Gardien Théodule|Cuistot Marmite|Détenu Goupil|Détenu Ragot|Maître Quignon|Gardien Fulgence|Marchand Pourtant|Maître Laiton|Veilleur|Passeur Altaïr|Cuistot Nadir|Archiviste Éphémère|Forgeron Aldo|Porte-étendard|Sapeur|Garde endormi|Palefrenier|Couturier du roi|Valet|Berger Tobie|Crieur Hugon|Veilleur Sol|Porteur de|Planteur|Baigneur|Tobin|Vieux Mineur|Anselme|Lecteur|Commandant|Crispin|Régisseur|Portier|Passant|Homme au|Renard|Chat|Cerf|Firmin|Moissonneur|Batteur|Cidrier|Apiculteur|Violoneux|Marchand|Gardien du phare|Pêcheur|Aubergiste|Client|Garde|Meunier|Guérisseur|Sourcier|Voyageur|Kalo|Oren|Calen|Garen|Père|Berger|Veilleur|Horloger|Jardinier|Forgeron|Fondeur|Mineur|Maître|Gédéon|Guetteur|Instructeur|Porteur|Potier|Sergent|Soldat|Tavernier|Chamelier|Crieur|Maçon|Passeur|Allumeur|Musicien|Peintre|Baigneur|Éclaireur|Voisin|Réfugié|Poète|";

static bool dans_liste(const char *liste, const char *nom)
{
    // vrai si l'un des mots de la liste est le début du nom
    for (const char *p = liste + 1; *p; ) {
        const char *f = strchr(p, '|');
        int l = f - p;
        if (l && !strncmp(p, nom, l)) return true;
        p = f + 1;
    }
    return false;
}

static int perso_du_nom(const char *nom);

int ui_perso_par_nom(const char *nom)
{
    if (!strcmp(nom, "Karia")) return P_KARIA;                                    // v0.53
    if (!strcmp(nom, "Léo (frère)") || !strcmp(nom, "Voix de Léo")) return P_LEO_FRERE;
    int p = perso_du_nom(nom);
    if (drapeau("jadis")) p = p == P_SETH ? P_SETH_ELEVE : p == P_ANGEL_ANGE ? P_ANGEL_ELEVE : p == P_NOX ? P_NOX_ELEVE : p;      // v0.58 : autrefois
    if (p == P_ELIOR && drapeau("elior_oeil")) return P_ELIOR_OEIL;
    if (p == P_ELIOR && drapeau("elior_blesse")) return P_ELIOR_BLESSE;       // v0.43 : fin du chapitre 3
    if (p == P_ANGEL_ANGE && drapeau("angel_demon") && !drapeau("angel_bloque")) return P_ANGEL_DEMON;    // v0.44 : la forme choisie
    if (p != P_HABITANT) return p;
    if (dans_liste(H_ENFANT, nom)) return P_ENFANT;
    if (dans_liste(H_ANCIENNE, nom)) return P_ANCIENNE;
    if (dans_liste(H_ANCIEN, nom)) return P_ANCIEN;
    if (dans_liste(H_FEMME, nom)) return P_HABITANTE;
    if (dans_liste(H_HOMME, nom)) return P_HOMME;
    return p;
}

static int perso_du_nom(const char *nom)
{
    static const struct { const char *nom; Personnage p; } T[] = {
        { "Xavier", P_XAVIER }, { "Kaël", P_KAEL }, { "Léo", P_LEO },
        { "Noam", P_NOAM }, { "Élina", P_ELINA }, { "Soren", P_SOREN },
        { "Angel", P_ANGEL_ANGE }, { "Elior", P_ELIOR }, { "Nox", P_NOX },
        { "Seth", P_SETH }, { "Gardien", P_GARDIEN }, { "Détenu", P_DETENU },
        { "Élève", P_ELEVE }, { "Habitant", P_HABITANT }, { "Habitante", P_HABITANT },
        // Archipel de Brumevent (monde 1) : les Ventois partagent le portrait générique
        { "Meunière Aude", P_HABITANT }, { "Vieux Firmin", P_HABITANT },
        { "Marchand Tobias", P_HABITANT }, { "Petite Lili", P_HABITANT },
        { "Gardien du phare", P_HABITANT }, { "Pêcheur de nuages", P_HABITANT },
        { "Doyenne Maëlle", P_HABITANT }, { "Ventois", P_HABITANT },
        { "Aubergiste Basile", P_HABITANT }, { "Client de l'auberge", P_HABITANT },
        { "Petit Nino", P_HABITANT }, { "Ventoise", P_HABITANT },
        // Forêt de Cendrelune (monde 2)
        { "Veilleur Ambroise", P_HABITANT }, { "Forgeronne Brune", P_HABITANT },
        { "Herboriste Iris", P_HABITANT }, { "Petit Tim", P_HABITANT },
        { "Conteur Gaspard", P_HABITANT }, { "Veilleur", P_HABITANT },
        { "Ermite Sélène", P_HABITANT }, { "Pêcheur Odon", P_HABITANT },
        // Cité des Reflets (monde 3)
        { "Miroitière Opaline", P_HABITANT }, { "Apprenti Jules", P_HABITANT },
        { "Petite Lison", P_HABITANT }, { "Clémence", P_HABITANT },
        { "Vieil Anselme", P_HABITANT }, { "Allumeur de réverbères", P_HABITANT },
        { "Garde Hector", P_HABITANT }, { "Marchande Rosalie", P_HABITANT },
        { "Passant", P_HABITANT }, { "Enfant", P_HABITANT },
        { "Passeur Ilian", P_HABITANT }, { "Maître Corentin", P_HABITANT },
        { "Aubergiste Bastien", P_HABITANT }, { "Cliente", P_HABITANT },
        { "Musicien", P_HABITANT }, { "Jardinier", P_HABITANT },
        { "Pêcheuse Coralie", P_HABITANT }, { "Reflet de Noam", P_NOAM },
        // Vallée des Sources (monde 4)
        { "Sourcière Maud", P_HABITANT }, { "Sourcier", P_HABITANT },
        { "Guérisseur Basile", P_HABITANT }, { "Petit Nino", P_HABITANT },
        { "Mère Ondine", P_HABITANT }, { "Aubergiste Rosine", P_HABITANT },
        { "Voyageur", P_HABITANT }, { "Vieil Anatole", P_HABITANT },
        { "Petite Nina", P_HABITANT }, { "Marchand Ferdinand", P_HABITANT },
        { "Meunier", P_HABITANT }, { "Bergère Capucine", P_HABITANT },
        { "Pêcheur Ernest", P_HABITANT },
        // Château de Nox (v0.25) : sa voix sort des ombres
        { "Voix de Nox", P_NOX }, { "Voix d'Angel", P_ANGEL_ANGE }, { "Aëlle", P_HABITANT }, { "Doyenne Céleste", P_HABITANT }, { "Plume", P_HABITANT }, { "Cristelle", P_HABITANT }, { "Bourdon", P_HABITANT }, { "Lyse", P_HABITANT }, { "Azur", P_HABITANT }, { "Pépin", P_HABITANT }, { "Bobine", P_HABITANT }, { "Lumen", P_HABITANT }, { "Calen", P_HABITANT }, { "Milo", P_HABITANT }, { "Nahia", P_HABITANT }, { "Oren", P_HABITANT }, { "Doyenne", P_HABITANT }, { "Éclaireur", P_HABITANT }, { "Tisseuse", P_HABITANT }, { "Père de famille", P_HABITANT }, { "Berger", P_HABITANT }, { "Kalo", P_HABITANT }, { "Amaya", P_HABITANT }, { "Pépin", P_HABITANT }, { "Mère Saule", P_HABITANT }, { "Maëva", P_HABITANT }, { "Tipo", P_HABITANT }, { "Marchande", P_HABITANT }, { "Opaline", P_HABITANT }, { "Bouton", P_HABITANT }, { "Lisette", P_HABITANT }, { "Horloger", P_HABITANT }, { "Marchand", P_HABITANT }, { "Gardienne", P_HABITANT }, { "Jardinier", P_HABITANT }, { "Ysolde", P_HABITANT }, { "Pipa", P_HABITANT }, { "Garen", P_HABITANT }, { "Mira", P_HABITANT }, { "Odo", P_HABITANT }, { "Veilleur", P_HABITANT }, { "Apprenti", P_HABITANT }, { "Chasseuse", P_HABITANT }, { "Baigneur", P_HABITANT }, { "Tidi", P_HABITANT }, { "Garde", P_HABITANT }, { "Myrtha", P_HABITANT }, { "Peintre", P_HABITANT }, { "Pêcheur", P_HABITANT }, { "Soigneuse", P_HABITANT }, { "Chaos", P_CHAOS }, { "Inconnu", P_CHAOS },
        // Bastion des Remparts (monde 7) et Ruines du Sablier (monde 8), v0.23
        { "Agathe", P_HABITANT }, { "Apprenti", P_HABITANT }, { "Archère", P_HABITANT },
        { "Armurière", P_HABITANT }, { "Astronome", P_HABITANT }, { "Barnabé l'archiviste", P_HABITANT },
        { "Bibliothécaire", P_HABITANT }, { "Capitaine Ysolde", P_HABITANT }, { "Chamelier", P_HABITANT },
        { "Chat des ruelles", P_HABITANT }, { "Chien", P_HABITANT }, { "Crieur", P_HABITANT },
        { "Fillette", P_HABITANT }, { "Forgeron", P_HABITANT }, { "Garde de la Porte", P_HABITANT },
        { "Garde du faubourg", P_HABITANT }, { "Garçon", P_HABITANT }, { "Guetteuse", P_HABITANT },
        { "Guérisseuse", P_HABITANT }, { "Instructeur", P_HABITANT }, { "Jardinière", P_HABITANT },
        { "Lise", P_HABITANT }, { "Mabel la couturière", P_HABITANT }, { "Marchand de tapis", P_HABITANT },
        { "Marchande de tissus", P_HABITANT }, { "Maçon", P_HABITANT }, { "Mère de Lise", P_HABITANT },
        { "Mère de famille", P_HABITANT }, { "Nour", P_HABITANT }, { "Ozias l'horloger", P_HABITANT },
        { "Passante", P_HABITANT }, { "Petit réfugié", P_HABITANT }, { "Porteur", P_HABITANT },
        { "Potier", P_HABITANT }, { "Poète", P_HABITANT }, { "Réfugié", P_HABITANT },
        { "Réfugiée", P_HABITANT }, { "Sergent", P_HABITANT }, { "Soldat", P_HABITANT },
        { "Soldate", P_HABITANT }, { "Sélim l'ermite", P_HABITANT }, { "Tavernier", P_HABITANT },
        { "Tisserande", P_HABITANT }, { "Vieil homme", P_HABITANT }, { "Vieille dame", P_HABITANT },
        { "Voisin", P_HABITANT }, { "Voix sur le rempart", P_HABITANT }, { "Zahra la caravanière", P_HABITANT },
        // Profonde-Veine (chapitre 4, monde 4)
        { "Boulanger Brioche", P_HABITANT }, { "Chef Tralala", P_HABITANT }, { "Vieux Pomme", P_HABITANT }, { "Monsieur Goutte", P_HABITANT }, { "Forain Tourniquet", P_HABITANT }, { "Artificier Mèche", P_HABITANT }, { "Veilleur Almanach", P_HABITANT }, { "Mairesse Guirlande", P_HABITANT }, { "Couturière Popeline", P_HABITANT }, { "Grand-mère Dentelle", P_HABITANT }, { "Marchande Trouvetout", P_HABITANT }, { "Dame Bougie", P_HABITANT }, { "Petite Pétard", P_HABITANT }, { "Steward Plumeau", P_HABITANT }, { "Chef Louche", P_HABITANT }, { "Monsieur Terminus", P_HABITANT }, { "Guetteur Longue-Vue", P_HABITANT }, { "Commandante Boussole", P_HABITANT }, { "Mécanicienne Bielle", P_HABITANT }, { "Lingère Savonnette", P_HABITANT }, { "Madame Valse", P_HABITANT }, { "Petit Hublot", P_HABITANT }, { "Grandiloque", P_HABITANT }, { "Machiniste Poulie", P_HABITANT }, { "Babiole", P_HABITANT }, { "Monsieur Entracte", P_HABITANT }, { "Docteur Tisane", P_HABITANT }, { "Directrice Rideau", P_HABITANT }, { "Comédienne Tirade", P_HABITANT }, { "Habilleuse Paillette", P_HABITANT }, { "Souffleur Murmure", P_HABITANT }, { "Petite Rappel", P_HABITANT }, { "Garde Perce-Neige", P_HABITANT }, { "Monsieur Atchoum", P_HABITANT }, { "Infirmier Tilleul", P_HABITANT }, { "Bûcheron Copeau", P_HABITANT }, { "Madame Migraine", P_HABITANT }, { "Herboriste Achillée", P_HABITANT }, { "Petit Hoquet", P_HABITANT }, { "Gardien Fanal", P_HABITANT }, { "Glacier Sorbet", P_HABITANT }, { "Baigneur Rayure", P_HABITANT }, { "Charpentier Bordage", P_HABITANT }, { "Chef de gare Quai", P_HABITANT }, { "Marchand Filet", P_HABITANT }, { "Madame Galet", P_HABITANT }, { "Conserveuse Sardine", P_HABITANT }, { "Pêcheuse Palourde", P_HABITANT }, { "Voilière Drisse", P_HABITANT }, { "Capitaine Coquille", P_HABITANT }, { "Petite Bernique", P_HABITANT }, { "Mère de Soren", P_HABITANT }, { "Huissier Talon", P_HABITANT }, { "Buvetière Ciboulette", P_HABITANT }, { "Fille de Solange", P_HABITANT }, { "Côme", P_COME }, { "Gamin sans nom", P_HABITANT }, { "Barnabé", P_HABITANT }, { "Baronne Caprice", P_HABITANT }, { "Fermière Zoé", P_HABITANT }, { "Doctoresse Taillefer", P_HABITANT }, { "Marchand Sanprix", P_HABITANT }, { "Brigand Peut-être", P_HABITANT }, { "Crieur Ouï-dire", P_HABITANT }, { "Prisonnier volontaire", P_HABITANT }, { "Courtisan Tout-à-fait", P_HABITANT },
        { "Veilleur Anselme", P_HABITANT }, { "Mère Névé", P_HABITANT }, { "Guide Rosalie", P_HABITANT }, { "Inspecteur Tampon", P_HABITANT },
        { "Petit Barnabé", P_HABITANT }, { "Bibliothécaire Chut", P_HABITANT }, { "Montreur Ficelin", P_HABITANT }, { "Directrice Aubépin", P_HABITANT }, { "Cuisinière Louchette", P_HABITANT }, { "Infirmière Compresse", P_HABITANT }, { "Confiseuse Praline", P_HABITANT }, { "Surveillant Patrouille", P_HABITANT }, { "Jardinier Terreau", P_HABITANT },
        { "Chaos (dans le rêve)", P_CHAOS }, { "Petite Insomnie", P_HABITANT }, { "Marchand de sable", P_HABITANT }, { "Vieille Berceuse", P_HABITANT }, { "Dame Plumeau", P_HABITANT }, { "Dormeuse Ninon", P_HABITANT }, { "Somnambule Gustave", P_HABITANT }, { "Rêveur Placide", P_HABITANT }, { "Berger Traversin", P_HABITANT },
        { "Ombre de Lazare", P_OMBRE }, { "Petite ombre", P_OMBRE }, { "Grande ombre", P_OMBRE }, { "Ombre", P_OMBRE },
        { "Petit Lazare", P_HABITANT }, { "Petite Fanette", P_HABITANT }, { "Docteur Vesper", P_HABITANT }, { "Raccommodeuse Nuitée", P_HABITANT }, { "Lavandière Crépine", P_HABITANT }, { "Maîtresse Zénobie", P_HABITANT }, { "Marchande Rosalba", P_HABITANT }, { "Allumeur Hélio", P_HABITANT }, { "Cafetier Siméon", P_HABITANT },
        { "Petite Clavette", P_HABITANT }, { "Vieux Sixcoups", P_HABITANT }, { "Directrice Ferrane", P_HABITANT }, { "Gardienne Isaure", P_HABITANT }, { "Bibliothécaire Ombrine", P_HABITANT }, { "Blanchisseuse Savine", P_HABITANT }, { "Détenue Célestine", P_HABITANT }, { "Gardien Théodule", P_HABITANT }, { "Cuistot Marmite", P_HABITANT }, { "Détenu Goupil", P_HABITANT }, { "Détenu Ragot", P_HABITANT },
        { "Petit Alinéa", P_HABITANT }, { "Vieux Plaideur", P_HABITANT }, { "Greffier Paraphe", P_HABITANT }, { "Juge Balancine", P_HABITANT }, { "Maître Virgule", P_HABITANT }, { "Dame Solange", P_HABITANT }, { "Aubergiste Colette", P_HABITANT }, { "Maître Quignon", P_HABITANT }, { "Gardien Fulgence", P_HABITANT }, { "Marchand Pourtant", P_HABITANT },
        { "Escarbille", P_HABITANT }, { "Flammèche", P_HABITANT }, { "Vieux Tison", P_HABITANT }, { "La Forgeronne", P_HABITANT }, { "Cuisinière Cendrine", P_HABITANT }, { "Maître Laiton", P_HABITANT },
        { "Petite Nova", P_HABITANT }, { "Maître Azimut", P_HABITANT }, { "Vieux Cadran", P_HABITANT }, { "Dame Zénith", P_HABITANT }, { "Pêcheuse Lyra", P_HABITANT }, { "Allumeuse", P_HABITANT }, { "Veilleur", P_HABITANT }, { "Passeur Altaïr", P_HABITANT }, { "Cuistot Nadir", P_HABITANT }, { "Archiviste Éphémère", P_HABITANT },
        { "Tambour Lucien", P_HABITANT }, { "Général Basile", P_HABITANT }, { "Vieux Soldat", P_HABITANT }, { "Générale Ortie", P_HABITANT }, { "Infirmière Mauve", P_HABITANT }, { "Cantinière", P_HABITANT }, { "Éclaireuse", P_HABITANT }, { "Forgeron Aldo", P_HABITANT }, { "Porte-étendard", P_HABITANT }, { "Sapeur", P_HABITANT },
        { "Page Florimond", P_HABITANT }, { "Petite Pivoine", P_HABITANT }, { "Vieux Jardinier", P_HABITANT }, { "Nourrice Aubépine", P_HABITANT }, { "Reine Églantine", P_HABITANT }, { "Cuisinière", P_HABITANT }, { "Dame d'honneur", P_HABITANT }, { "Garde endormi", P_HABITANT }, { "Palefrenier", P_HABITANT }, { "Couturier du roi", P_HABITANT }, { "Valet", P_HABITANT },
        { "Petite Croche", P_HABITANT }, { "Maître Archet", P_HABITANT }, { "Vieux Souffleur", P_HABITANT }, { "Mère Ritournelle", P_HABITANT }, { "Dame Bémol", P_HABITANT }, { "Aubergiste Chut", P_HABITANT }, { "Berger Tobie", P_HABITANT }, { "Crieur Hugon", P_HABITANT }, { "Veilleur Sol", P_HABITANT },
        { "Mère Osier", P_HABITANT }, { "Maître Filigrane", P_HABITANT }, { "Dame Théière", P_HABITANT }, { "Petite Ondée", P_HABITANT }, { "Bambin", P_HABITANT }, { "Papetière", P_HABITANT }, { "Planteuse", P_HABITANT }, { "Planteur", P_HABITANT }, { "Porteur de pierres", P_HABITANT }, { "Vieux Pêcheur", P_HABITANT }, { "Dormeuse", P_HABITANT }, { "Baigneur", P_HABITANT },
        { "Dame Hourque", P_HABITANT }, { "Tobin", P_HABITANT }, { "Galine", P_HABITANT }, { "Nino", P_HABITANT }, { "Petite Brée", P_HABITANT },
        { "Mineuse", P_HABITANT }, { "Mineur", P_HABITANT }, { "Sauline", P_HABITANT }, { "Marchande de clous", P_HABITANT }, { "Vieux Mineur", P_HABITANT },
        // Grande Bibliothèque (chapitre 4, monde 3)
        { "Octavie", P_HABITANT }, { "Anselme", P_HABITANT }, { "Lecteur", P_HABITANT }, { "Lectrice", P_HABITANT }, { "Commandant Houle", P_HABITANT },
        { "Plumette", P_HABITANT }, { "Miette", P_HABITANT }, { "Petit Jo", P_HABITANT }, { "Petite Lou", P_HABITANT },
        // Cité des Masques (chapitre 4, monde 2)
        { "Pervenche", P_HABITANT },
        { "Crispin", P_HABITANT },
        { "Odilon", P_HABITANT },
        { "Petite au masque", P_HABITANT },
        { "Margot", P_HABITANT },
        { "Régisseur", P_HABITANT },
        { "Portier", P_HABITANT },
        { "Passant", P_HABITANT },
        { "Chanteuse", P_HABITANT },
        { "Danseuse", P_HABITANT },
        { "Spectatrice", P_HABITANT },
        { "Dame au loup", P_HABITANT },
        { "Homme au loup", P_HABITANT },
        { "Renard", P_HABITANT },
        { "Chouette", P_HABITANT },
        { "Chat", P_HABITANT },
        { "Cerf", P_HABITANT },
        // Moissons d'Or (chapitre 4, monde 1)
        { "Mère Gerbaude", P_HABITANT },
        { "Firmin", P_HABITANT },
        { "Lison", P_HABITANT },
        { "Moissonneur", P_HABITANT },
        { "Moissonneuse", P_HABITANT },
        { "Batteur", P_HABITANT },
        { "Vigneronne", P_HABITANT },
        { "Cueilleuse", P_HABITANT },
        { "Cidrier", P_HABITANT },
        { "Apiculteur", P_HABITANT },
        { "Violoneux", P_HABITANT },
        // Plateau des Orages (monde 6)
        { "Ombeline la guetteuse", P_HABITANT }, { "Gédéon le chaudronnier", P_HABITANT },
        { "Petit Tomas", P_HABITANT }, { "Aubergiste Hortense", P_HABITANT },
        { "Fermière Anouk", P_HABITANT }, { "Guetteur", P_HABITANT },
        { "Zélie", P_HABITANT }, { "Voyageuse", P_HABITANT },
        // Forges de Basalte (monde 5)
        { "Maîtresse Garance", P_HABITANT }, { "Maître Tobias", P_HABITANT },
        { "Petite Pia", P_HABITANT }, { "Aubergiste Marcel", P_HABITANT },
        { "Vieux Barnabé", P_HABITANT }, { "Fondeur", P_HABITANT },
        { "Lucie", P_HABITANT }, { "Veilleuse du foyer", P_HABITANT },
        { "Mineur", P_HABITANT }, { "Prospectrice Lou", P_HABITANT },
        { "Ermite de la crête", P_HABITANT },
    };
    for (unsigned i = 0; i < sizeof(T) / sizeof(T[0]); i++)
        if (strcmp(nom, T[i].nom) == 0)
            return T[i].p;
#ifdef TEST_PORTRAIT   // uniquement pour les versions de test
    if (strcmp(nom, "Personnage 1") == 0)
        return P_ANGEL_ANGE;
#endif
    return -1;
}
