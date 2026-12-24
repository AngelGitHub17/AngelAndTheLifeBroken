# Musiques et bruitages (v0.67)

DidiKaria a trouvé les musiques de la v0.45 « beaucoup trop 8 bits ». Elles ont toutes été réorchestrées. Les mélodies n'ont pas changé, et aucune ne vient d'ailleurs. **PROPOSITION**.

## 74 musiques
- **La valse** (v0.67) : un, deux, trois, les pieds un peu trop en dehors.
- **Le cache-cache** (v0.67) : sur la pointe des pieds.
- **La porte ouverte** (v0.67) : le générique, sur la mélodie d'Angel.
- **Le Rivage** (v0.66) : un accordéon, des bancs, et tout le monde regarde du même côté.
- **Les marées** (v0.66) : une cloche, au fond de la mer, et une autre qui répond.
- **La pleine mer** (v0.66) : elle est revenue.
- **La berceuse** (v0.66) : un piano, la fenêtre ouverte.
- **La Forêt Blanche** (v0.65) : de la neige, et rien qui bouge.
- **Dedans** (v0.65) : il n'y a pas de haut, il n'y a pas de bruit.
- **Noam** (v0.65) : une clarinette, très bas, qui dit bonjour à tout le monde.
- **Le Théâtre du Ciel** (v0.64) : les trois coups, et tout le monde cherche son chapeau.
- **La veille** (v0.64) : une lampe, une chaise, et quelqu'un qui ne dort pas.
- **Cinquième acte** (v0.64) : il commence assis, et il finit debout.
- **Le Paquebot des Nuages** (v0.63) : un petit orchestre de croisière, jamais pressé d'arriver.
- **La dérive** (v0.63) : le pont, la nuit.
- **Soren** (v0.63) : une valse lente, au piano.
- **Le Pays des Mille Fêtes** (v0.62) : une fanfare en vacances.
- **Le Grand Bal** (v0.62) : une valse, sous les lampions.
- **Le Vide** (v0.62) : presque rien. Un air de fête, auquel il manque des notes.
- **Le Grand Tribunal** (v0.61) : un choral, dans un bâtiment beaucoup plus vieux que tout le monde.
- **L'audience** (v0.61) : une pendule, des pas sur du bois, et quelqu'un qui pose une question.
- **Le Dévoreur** (v0.61) : le dernier combat ; le thème monte, et ne redescend plus.
- **L'aube** (v0.61) : un piano. On a gagné, et personne n'a envie de crier.
- **Les Terres sans Loi** (v0.60) : une guitare qui traîne les pieds, et un sifflet qui n'est d'accord avec personne.
- **Le caprice** (v0.60) : une marche de cour, un peu trop sûre d'elle.
- **La Montagne des Lampes** (v0.59) : quelqu'un monte, une lampe à la main, et il n'est pas pressé.
- **Le cœur** (v0.59) : un piano, un violon, et un battement que tout le monde attend.
- **L'École de Magie, autrefois** (v0.58) : la chanson de Seth, du temps où elle courait dans les couloirs.
- **Les quatre cents coups** (v0.58) : un basson sur la pointe des pieds.
- **Le serment** (v0.58) : la même chanson que celle de Seth, à la guitare, assise sur un toit.
- **Vitae** (v0.58) : quelque chose de très patient, et un cœur dessous.
- **Maison des Songes** (v0.57) : une berceuse que quelqu'un fredonne en faisant la vaisselle.
- **Le cauchemar** (v0.57) : la même berceuse, et quelqu'un d'autre qui la fredonne.
- **Quartier de Midi** (v0.56) : une guitare trop polie et un accordéon qui n'ose pas s'arrêter.
- **Les ombres** (v0.56) : la même idée, à voix basse, et enfin le soir.
- **Prison des âmes** (v0.55) : un célesta compte les pas, et un violoncelle répond de l'autre côté du mur.
- **Cité des Balances** (v0.54) : une petite marche très sérieuse, qui boite un peu, comme la ville.
- **Les procès** (v0.54) : ça monte, ça insiste, et ça attend la réponse.
- **Karia** (v0.53) : un club de jazz, à trois heures du matin (il aime le jazz, d'après sa fiche).
- **Seth** (v0.53) : une chanson légère, jouée très doucement.
- **La Forge** (v0.53) : un marteau qui bat la mesure.
- **La montée vers la Forge** (v0.52) : une boîte à musique qui prend son élan, et le ciel qui répond.
- **Champ des Lames** (v0.51) : un cor, très loin, et une marche qui a posé ses armes.
- **Royaume des Ronces** (v0.50) : une valse de boîte à musique, dans un palais où personne ne danse plus.
- **Vallon des Échos** (v0.49) : le cor appelle, et la flûte répond une octave plus haut. Le village de Sourdine, lui, reste sans musique jusqu'à la fin du monde.
- **Monts des Bambous** (v0.48) : cinq notes seulement, une flûte de bambou et une corde pincée.
- **La nuit des lanternes** (v0.48) : la mélodie de l'École de Magie, celle de l'adieu de Xavier, mais elle marche de nouveau.
- **Angel** (v0.47) : une seule mélodie, jouée trois fois. L'ange (flûte, harpe), le démon (violoncelle, cor, clavecin), puis les deux ensemble. Elle joue à son retour, pour son nouvel œil, dans la scène de sa rencontre avec Elior et quand il allume une lampe avec Xavier.
- **L'adieu de Xavier** (v0.47) : la mélodie de l'École de Magie, jouée très lentement.
- **Profonde-Veine** (v0.47).
- **Le thème du jeu** (écran titre), avec sa version triste et sa version d'espoir.
- **Lieux** : école, maison d'Angel, prison et Geôle, villages, moissons, nuit et forêts, eau, forges, ciel, désert, neige, jungle, laboratoires, château de Nox, carnaval, bibliothèque, mystère.
- **Combats** : combat, boss, victoire, défaite.

## Comment c'est fait
1. `outils/musiques.py` contient les partitions (4 à 25 pupitres par morceau).
2. `outils/orchestre.py` les joue avec de **vrais instruments enregistrés** (piano, cordes, harpe, flûte, cor, chœur, percussions…) : la banque libre **MuseScore General** (licence MIT), lue par FluidSynth. Il ajoute les nuances, de petites imprécisions humaines et l'écho d'une salle.
3. Le résultat est un enregistrement stéréo à 24 kHz (`nitrofs/musique/NOM.son`) que la console **lit en continu** (`source/son.c`, `source/flux.arm.c`), avec 3,4 secondes d'avance.

La ROM passe d'environ 10 Mo à 53 Mo.

Pour recompiler les musiques : `apt install fluidsynth musescore-general-soundfont ffmpeg` et `pip install numpy scipy`. Sans eux, le jeu se compile, mais sans musique.

## Bruitages
Les bruitages musicaux (coffre, objet, soin, niveau…) utilisent les mêmes instruments. Les coups et les souffles sont calculés. Chaque personnage garde sa petite voix.

## Réglages
Menu → Options : musique et bruitages, chacun coupé, doux, moyen ou fort. La musique baisse quand le micro écoute.
