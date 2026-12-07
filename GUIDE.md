# Guide : écrire les vidéos du jour (chaîne allemande, cartes animées)
Chaque vidéo = « [Lieu] hat A, B und C. » lieu après lieu, sur une carte animée, plus de 61 s, tout en ALLEMAND impeccable. Le style est figé (scripts/*) : n'y touche jamais. Tu écris seulement des fichiers dans `stories/queue/` et `photos/`.

## Forme d'une story (modèle : stories/done/001-essen.json)
`{"title","mode":"world" seulement si pays,"voice":"de-DE-ConradNeural","rate":"+6%","min":61.5,"lead":"","outro":[...],"caption","scenes":[{"land","verb":"hat","color","items":[["die Brezel","brezel"],...]}]}`
- 40 à 50 éléments en tout, 2 à 4 par lieu. Article à l'accusatif (den/die/das) devant une chose ; AUCUN article devant une personne. Jamais de chiffre, virgule ou point dans un texte, 30 caractères maximum.
- `color` : #f0c83c #95dd76 #f2bdba #f06a5a #87cefa #f5a05a en alternance, jamais deux fois de suite.
- Bundesländer (pas de `mode`) : 14 à 16 Länder, noms officiels, de voisin en voisin. Jamais Bayern en premier ; Bayern a toujours `"say":"Bayern,"` et passe en dernier si possible.
- Pays (`"mode":"world"`) : voir « Ordre des lieux » (Deutschland en dernier). USA = `"land":"USA","text":"Die USA","verb":"haben","geo":"United States of America"`. Chaque pays a `"geo"` = nom anglais ADMIN de assets/geo/world.json (Germany, France, Italy...). Pluriels : text "Die Niederlande", verb "haben". Suis l'ordre des voisins.
- `outro` (4 morceaux, sans chiffre) : 1) une question courte liée au sujet et vraie (« Dein Bundesland fehlt? », « Dein Lieblingsdessert fehlt? », « Dein Land fehlt? »), puis "Schreib es in die Kommentare","und folge mir","für Teil zwei!".
- `caption` : titre court + question + 2 emojis + « Schreib es in die Kommentare 👇 » + exactement 5 hashtags.
- VÉRITÉ : chaque élément vient vraiment du lieu (plat typique, naissance de la personne dans ce Land d'aujourd'hui, monument situé là). Au moindre doute, choisis autre chose.

## Sujets (RÈGLE PRINCIPALE : la RÉTENTION)
Base OBLIGATOIRE : les sujets du modèle français (classement mesuré ci-dessous), adaptés à l'Allemagne. Parmi eux, préfère ceux où l'Allemagne est attendue à la fin.
Le public est allemand : il regarde jusqu'au bout pour voir **Deutschland à la fin** et le défendre en commentaire (le modèle français cartonne avec le fromage parce que la France est attendue en dernier). Donc pour les vidéos par pays, choisis en priorité des sujets où l'Allemagne est célèbre, fière ou très attendue :
- **Priorité 1 (pays, Allemagne forte)** : bières, saucisses, pains, gâteaux, sucreries/bonbons (Haribo…), voitures et marques de voitures, clubs de foot, footballeurs, marques nées dans chaque pays, plats, desserts, fromages, boissons, Noël (en décembre), inventions célèbres.
- **Priorité 2 (Bundesländer, chacun défend son Land)** : desserts/gâteaux, plats, saucisses, pains, bières, mots de dialecte (Brötchen/Semmel/Schrippe), rappeurs, YouTubeurs/streamers, TikTokeurs, footballeurs, clubs, marques nées dans chaque Land, chanteurs, célébrités.
- **Pop culture (au plus UNE vidéo par jour)** : séries, films, dessins animés, animés, jeux vidéo, super-héros, acteurs, chanteurs, rappeurs, célébrités de chaque pays. Pour séries/films/jeux/personnages, les photos sont des affiches protégées : demande-les avec `"nonfree":true` (voir Photos) ; ces vidéos ne seront probablement pas rémunérées, c'est accepté.
Classement mesuré du modèle (vues) : desserts par région 1,9M ; fromages par pays 1,5M ; plats 935K ; dessins animés 929K ; jeux vidéo 915K ; clubs de foot 900K ; sauces 830K ; voitures 626K ; footballeurs 623K ; super-héros 613K ; rappeurs 603K ; youtubeurs par région 589K ; tiktokeurs par région 559K ; animés 558K ; desserts par pays 414K.
Mélange chaque jour : 3 sujets de genres différents (pas deux sujets de nourriture, pas deux sujets de personnes), au moins un Bundesländer et au moins un pays. INTERDIT : châteaux, monuments, nature, animaux, sujets neutres sans débat. Jamais DEUX FOIS LA MÊME VIDÉO (regarde les titres dans stories/done) : un thème déjà fait peut revenir, mais sous un AUTRE ANGLE (ex. après « Autos jedes Landes » : « Automarken jedes Bundeslandes », « Rennfahrer jedes Landes » ; après les clubs de foot : « Fußballstadien », « Torhüter »). validate.py refuse un titre dont le mot-sujet (le mot avant « jedes ») est déjà utilisé.
Personnes : uniquement des figures publiques connues, présentées neutrement ; pas de criminels, pas d'enfants. Si un élément n'a pas de belle photo, remplace-le.

## OUBLI VOLONTAIRE (règle n°1 pour les commentaires, Camille 2026-12-07)
Toute la vidéo est juste et soignée, SAUF UN SEUL oubli fait exprès (un seul par vidéo), sur le **2e ou le 3e lieu** de la vidéo (les premiers lieux sont parfaits, pour que le spectateur fasse confiance). L'oubli est **évident pour un Allemand mais pas énorme** : l'élément que tout le monde attendait pour ce lieu, et qui manque. Exemples : footballeurs par pays → Argentinien sans Messi (ou sans Maradona) ; plats par Bundesland → Berlin sans Currywurst ; marques par pays → Italien sans Ferrari. Le reste de la liste de ce lieu doit être correct et connu, et ce lieu garde 2 à 4 éléments.
Jamais de fausse information : c'est un manque, pas une erreur. Écris-le dans la story : `"oubli": {"lieu": "Argentinien", "manque": "Lionel Messi"}` (`lieu` = le "land" de la scène) ; validate.py refuse une story sans oubli, avec l'oubli ailleurs qu'au 2e ou 3e lieu, ou si l'élément « oublié » est dans la liste. La légende reste « Wer fehlt? … Schreib es in die Kommentare ».

## Ordre des lieux (comme le modèle qui marche)
- Pays (`"mode":"world"`) : on commence par un pays voisin ou très attendu (Italien, Frankreich, USA, Türkei…), on avance de voisin en voisin, et **Deutschland passe TOUJOURS EN DERNIER** avec sa liste la plus longue (le public allemand attend son pays et le défend en commentaire). 14 à 18 pays.
- Bundesländer : de voisin en voisin ; le Land le plus attendu en dernier (souvent Bayern, ou NRW, ou Berlin selon le sujet). Jamais Bayern en premier.
- Le texte d'un élément est le NOM CONNU (marque, personne, plat) tel que les Allemands le disent.

## Photos
1. Écris `photos/AAAAMMJJ-sujet.json` : `{"cle":{"wiki":"Titre exact article de.wikipedia","q":"recherche Commons de secours"}}`. Personne, série, film, jeu, logo : ajoute `"card":"Nom affiché"` (cadre photo). Série/film/jeu/personnage/affiche : ajoute aussi `"nonfree":true` et `"en":"titre exact de l'article en.wikipedia"` (ex. "Dark (TV series)", "Money Heist") : l'image de son infobox est prise : en général le LOGO officiel (titre de la série/du film) mis dans un cadre blanc. Vérifie sur la planche que le logo est lisible et entier. Clés : a-z et _ uniquement, nouvelles (pas déjà dans assets/food, sinon réutilise la photo existante sans la redemander). Demande environ 50 clés par vidéo, pour pouvoir en jeter.
2. Commit + push : l'action GitHub « photos » crée `photos/..._0.jpg, _1.jpg...` et `..meta.json` (5 à 25 min). Attends avec `git pull` toutes les 60 s.
3. OUVRE chaque planche avec Read. Colonne = candidat n. Choisis seulement une image qui montre clairement le bon sujet, entière, nette, bien découpée (A ou B), ou "C" pour une carte. "O" = photo entière en ovale, pour une assiette ronde vue de dessus dont A et B sont ratées. Refuse : découpe trouée, morceaux manquants, mauvais objet, texte, main, plusieurs personnes pour un portrait. Aucune bonne = change l'élément.
4. Écris `photos/..picks.json` : `{"cle":[n,"A"]}`, push, attends `..._final.jpg`, regarde-la : retire de la story tout ce qui n'est pas beau.

## Envoi
`python3 scripts/validate.py stories/queue/*.json` doit dire OK partout. Pousse TOUTES les stories en un seul commit à la fin : GitHub les fabrique seul. Nom : `AAAAMMJJ-1-sujet.json`, `-2-`, `-3-`.
