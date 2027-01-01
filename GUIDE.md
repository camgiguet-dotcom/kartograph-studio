# Guide : écrire les vidéos du jour (chaîne allemande, cartes animées)
Chaque vidéo = « [Lieu] hat A, B und C. » lieu après lieu, sur une carte animée, plus de 61 s, tout en ALLEMAND impeccable. Le style est figé (scripts/*) : n'y touche jamais. Tu écris seulement des fichiers dans `stories/queue/` et `photos/`.

## NOUVEAU (analyse du 2027-01-01, prioritaire sur le reste)
Le format marche, on le garde. Trois réglages :
- **2 vidéos Bundesländer + 1 vidéo pays par jour** (Instagram : 1 232 vues médianes par Bundesland contre 291 par pays).
- **Titres variés** : « Die berühmtesten X jedes Y » une seule fois par jour. Pour les autres, une formule différente, toujours avec « X jedes Bundeslandes / jedes Landes » : « Der größte Stolz… : die X jedes Bundeslandes », « Diese X kennt jeder: … », « Typisch! Die X jedes Bundeslandes ». Jamais deux titres de suite qui commencent par les mêmes deux mots.
- **Test 👑, un jour sur deux** : une vidéo Bundesländer « Das Beste aus jedem Land » : titre « Die besten X jedes Bundeslandes 👑 », 2 à 3 éléments par lieu, le plus connu en premier, et légende qui lance le débat (« Nummer eins in deinem Bundesland: richtig oder falsch? »). Le reste des règles ne change pas.

## Forme d'une story (modèle : stories/done/001-essen.json)
`{"title","mode":"world" seulement si pays,"voice":"de-DE-ConradNeural","rate":"+6%","min":61.5,"lead":"","outro":[...],"caption","scenes":[{"land","verb":"hat","color","items":[["die Brezel","brezel"],...]}]}`
- 40 à 50 éléments en tout, 2 à 4 par lieu. Article à l'accusatif (den/die/das) devant une chose ; AUCUN article devant une personne. Jamais de chiffre, virgule ou point dans un texte, 30 caractères maximum.
- `color` : #f0c83c #95dd76 #f2bdba #f06a5a #87cefa #f5a05a en alternance, jamais deux fois de suite ; le 1er lieu change de couleur à chaque vidéo (avant : toujours jaune).
- Bundesländer (pas de `mode`) : 14 à 16 Länder, noms officiels, de voisin en voisin. Jamais Bayern en premier ; Bayern a toujours `"say":"Bayern,"` et passe en dernier si possible.
- Pays (`"mode":"world"`) : voir « Ordre des lieux » (Deutschland en dernier). USA = `"land":"USA","text":"Die USA","verb":"haben","geo":"United States of America"`. Chaque pays a `"geo"` = nom anglais ADMIN de assets/geo/world.json (Germany, France, Italy...). Pluriels : text "Die Niederlande", verb "haben". Suis l'ordre des voisins.
- `outro` (4 morceaux, sans chiffre) : 1) une question courte liée au sujet et vraie (« Dein Bundesland fehlt? », « Dein Lieblingsdessert fehlt? », « Dein Land fehlt? »), puis "Schreib es in die Kommentare","und folge mir","für Teil zwei!".
- `caption` : titre court + question + 2 emojis + « Schreib es in die Kommentare 👇 » + exactement 5 hashtags.
- VÉRITÉ : chaque élément vient vraiment du lieu (plat typique, naissance de la personne dans ce Land d'aujourd'hui, monument situé là). Au moindre doute, choisis autre chose.

## BANQUE D'IDÉES PRIORITAIRE (Camille, 2026-12-20 : « il a de putains d'idées ») — relevé complet des 97 vidéos du modèle français le 2026-12-20
On reprend ses IDÉES DE SUJETS, adaptées au public allemand. JAMAIS ses listes, ses textes, ses photos ni ses couvertures : nos éléments sont choisis pour l'Allemagne, avec nos cartes et des photos libres.
**Chaque jour, au moins 2 des 3 vidéos viennent de cette banque, en commençant par le haut.** Un sujet fait est rayé (il est dans stories/done). Chiffre = vues chez lui.
Par PAYS (Deutschland en dernier) :
1. Die Spezialeinheiten jedes Landes (1,1M) : KSK, GSG neun -> écrire sans chiffre, Navy Seals, SAS, GIGN ; unités et insignes, jamais de violence
2. Die Superhelden jedes Landes (775K)
3. Die besten Rapper jedes Landes (675K)
4. Die Brotsorten jedes Landes (627K) : l'Allemagne est LE pays du pain, fin parfaite ; éléments différents de « Backwaren »
5. Die Anime und Comics jedes Landes (566K)
6. Die Fabelwesen jedes Landes (566K) : Yeti, Nessie, Drache, Wolpertinger
7. Die Gruselgeschichten jedes Landes (475K) : légendes urbaines, jamais de vraie victime
8. Die Sprachen jedes Landes (472K)
9. Die Kampfsportarten jedes Landes (430K)
10. Die Apps jedes Landes (426K)
11. Die Katzenrassen jedes Landes (392K), plus tard Pferderassen (247K), Hunderassen (107K) : Schäferhund et Dackel à la fin
12. Die Götter jedes Landes (391K) : mythologies antiques seulement (Zeus, Odin, Ra), aucune religion pratiquée aujourd'hui
13. Die legendären Krieger jedes Landes (345K) : Samurai, Wikinger, Spartaner
14. Die KIs jedes Landes (334K)
15. Die Disneyfilme jedes Landes (281K) : le pays où se passe l'histoire
16. Die Schokoladen jedes Landes (278K)
17. Die Trachten jedes Landes (209K) : Dirndl et Lederhose à la fin
18. Die Bösewichte jedes Landes (182K) : personnages de fiction
19. Die Modemarken jedes Landes (168K), Die Videospielfiguren jedes Landes (136K)
Par BUNDESLAND :
1. Die TikToker jedes Bundeslandes (651K)
2. Die YouTuber und Streamer jedes Bundeslandes (592K)
3. Die Rapper jedes Bundeslandes (414K en novembre, et son « meilleur rappeur » de décembre : 320K en un jour)
4. Die Käsesorten jedes Bundeslandes (396K)
5. Die Dialektwörter jedes Bundeslandes (217K) : Brötchen, Semmel, Schrippe, Moin
6. Die Städte jedes Bundeslandes (215K) : « Fehlt deine Stadt? »
7. Die Musiker jedes Bundeslandes (147K)
8. Die Models und Schönheitsköniginnen jedes Bundeslandes (son « Miss France » : 825K)
9. Die Realitystars jedes Bundeslandes (125K)
10. Die Würste jedes Bundeslandes (118K), Die Skigebiete jedes Bundeslandes (111K)
11. Avant le 24/12 seulement : Die Weihnachtsplätzchen jedes Bundeslandes (ses spécialités de Noël : 82K)
Ses flops, à ne pas prendre (moins de 25K) : soupes, instruments, villages, animaux dangereux, lieux interdits, rois, repas de Noël par pays, TikTokeurs par pays, fast-foods.
Interdits chez nous même s'ils marchent chez lui : armes à feu, politique, origines des habitants.

## NOS PROPRES STATS (analyse du 2026-12-20, 49 vidéos YouTube + 50 Instagram) — PRIORITAIRE sur la liste du modèle plus bas
- **Problème n°1 : LA RÉPÉTITION.** Du 15 au 20/12 : Promis, Stars, Persönlichkeiten Teil 2, Persönlichkeiten Teil 3 (4 fois la même idée), Traditionsvereine + Sportvereine, Getränke puis Biere und Spirituosen (81 % d'éléments identiques), Nordrhein-Westfalen en ouverture presque à chaque fois, toujours en jaune. Les vues YouTube médianes sont passées de 1 900-3 500 (4-7/12) à 1 000-1 300.
- **CHAQUE VIDÉO DOIT ÊTRE NEUVE** (validate.py le vérifie) : thème différent des 5 dernières vidéos, 20 % d'éléments déjà vus au maximum, 1er lieu différent des 4 dernières vidéos Bundesländer (2 dernières pour les pays), couleur du 1er lieu différente des 3 dernières vidéos.
- **Ce qui a le mieux marché** (Instagram / YouTube) : Essen jedes Bundeslandes 27 000 / 1 500 ; Fußballvereine jedes Bundeslandes 19 000 / 6 500 ; Fußballstadien jedes Landes 9 200 / 1 200 ; Persönlichkeiten jedes Bundeslandes 1 400 / 8 100 ; Sportler jedes Bundeslandes 7 900 / 2 000 ; Biere jedes Landes 6 200 / 1 400 ; Automarken jedes Landes 4 400 / 2 300 ; Süßigkeiten jedes Landes 3 800 / 1 900 ; Videospiele jedes Landes 3 300 / 2 100 ; Feste jedes Bundeslandes 2 100 (IG). Point commun : une idée nouvelle sur la chaîne, concrète, que chacun peut contester.
- **Les « Teil 2 / Teil 3 » ne marchent pas** : Essen Teil 2 = 235 / 1 400 (contre 27 000 / 1 500), Persönlichkeiten Teil 2 = 190 / 1 400, Teil 3 = 900 / 1 200 (contre 1 400 / 8 100). Jamais de Teil 3, une Teil 2 par semaine au plus, seulement si les éléments sont aussi connus que dans la partie 1. Mieux : un ANGLE neuf (mots de dialecte, snacks d'enfance, humoristes, chansons, produits nés dans chaque Land, plats que les autres détestent, inventions, jouets, émissions de télé, surnoms...).
- **Bundesländer ou pays** : pas de différence nette sur YouTube. Chaque jour 2 Bundesländer et 1 pays (2027-01-01).
- Instagram est une loterie (la même qualité fait 200 ou 5 000 vues) : ne jamais juger un sujet sur une seule vidéo.

## Sujets (RÈGLE PRINCIPALE : la RÉTENTION)
Base OBLIGATOIRE : les sujets du modèle français (classement mesuré ci-dessous), adaptés à l'Allemagne. Parmi eux, préfère ceux où l'Allemagne est attendue à la fin.
Le public est allemand : il regarde jusqu'au bout pour voir **Deutschland à la fin** et le défendre en commentaire (le modèle français cartonne avec le fromage parce que la France est attendue en dernier). Donc pour les vidéos par pays, choisis en priorité des sujets où l'Allemagne est célèbre, fière ou très attendue :
- **Priorité 1 (pays, Allemagne forte)** : bières, saucisses, pains, gâteaux, sucreries/bonbons (Haribo…), voitures et marques de voitures, clubs de foot, footballeurs, marques nées dans chaque pays, plats, desserts, fromages, boissons, Noël (en décembre), inventions célèbres.
- **Priorité 2 (Bundesländer, chacun défend son Land)** : desserts/gâteaux, plats, saucisses, pains, bières, mots de dialecte (Brötchen/Semmel/Schrippe), rappeurs, YouTubeurs/streamers, TikTokeurs, footballeurs, clubs, marques nées dans chaque Land, chanteurs, célébrités.
- **Pop culture (au plus UNE vidéo par jour)** : séries, films, dessins animés, animés, jeux vidéo, super-héros, acteurs, chanteurs, rappeurs, célébrités de chaque pays. Pour séries/films/jeux/personnages, les photos sont des affiches protégées : demande-les avec `"nonfree":true` (voir Photos) ; ces vidéos ne seront probablement pas rémunérées, c'est accepté.
Ancien classement du modèle (début décembre, remplacé par la BANQUE D'IDÉES en haut) : desserts par région 1,9M ; fromages par pays 1,5M ; plats 935K ; dessins animés 929K ; jeux vidéo 915K ; clubs de foot 900K ; sauces 830K ; voitures 626K ; footballeurs 623K ; super-héros 613K ; rappeurs 603K ; youtubeurs par région 589K ; tiktokeurs par région 559K ; animés 558K ; desserts par pays 414K.
Mélange chaque jour : 3 sujets de genres différents (pas deux sujets de nourriture, pas deux sujets de personnes), au moins 1 Bundesländer et au moins 1 pays. INTERDIT : châteaux, monuments, nature, animaux sauvages, sujets neutres sans débat (les races de chats, chiens et chevaux sont permises, voir la banque). Jamais DEUX FOIS LA MÊME VIDÉO (regarde les titres dans stories/done) : un thème déjà fait peut revenir, mais sous un AUTRE ANGLE (ex. après « Autos jedes Landes » : « Automarken jedes Bundeslandes », « Rennfahrer jedes Landes » ; après les clubs de foot : « Fußballstadien », « Trikotsponsoren »). validate.py refuse un titre dont le mot-sujet (le mot avant « jedes ») est déjà utilisé.
Personnes : uniquement des figures publiques connues, présentées neutrement ; pas de criminels, pas d'enfants. Si un élément n'a pas de belle photo, remplace-le.

## OUBLI VOLONTAIRE (règle n°1 pour les commentaires, Camille 2026-12-07)
Toute la vidéo est juste et soignée, SAUF UN SEUL oubli fait exprès (un seul par vidéo), sur le **2e ou le 3e lieu** de la vidéo (les premiers lieux sont parfaits, pour que le spectateur fasse confiance). L'oubli est **évident pour un Allemand mais pas énorme** : l'élément que tout le monde attendait pour ce lieu, et qui manque. Exemples : footballeurs par pays → Argentinien sans Messi (ou sans Maradona) ; plats par Bundesland → Berlin sans Currywurst ; marques par pays → Italien sans Ferrari. Le reste de la liste de ce lieu doit être correct et connu, et ce lieu garde 2 à 4 éléments.
Jamais de fausse information : c'est un manque, pas une erreur. Écris-le dans la story : `"oubli": {"lieu": "Argentinien", "manque": "Lionel Messi"}` (`lieu` = le "land" de la scène) ; validate.py refuse une story sans oubli, avec l'oubli ailleurs qu'au 2e ou 3e lieu, ou si l'élément « oublié » est dans la liste. La légende reste « Wer fehlt? … Schreib es in die Kommentare ».

## Ordre des lieux (comme le modèle qui marche)
- **PREMIER LIEU = LE PLUS CONNU SUR LE SUJET (Camille 2026-12-09, règle n°1 de l'ordre)** : la 1re image de la vidéo est sa cover TikTok (render.py met le 1er lieu rempli en image 0). Le spectateur doit comprendre le sujet en 1 seconde grâce à des visages/objets qu'il connaît tous. Donc on ouvre sur le pays le plus célèbre pour CE sujet, avec ses 3-4 éléments les plus connus au monde, le plus connu en premier : acteurs/chanteurs/rappeurs/films/séries/youtubeurs → USA (Brad Pitt, Leonardo DiCaprio…) ; footballeurs → Argentinien (Messi, Maradona) ou Brasilien ; clubs → Spanien (Real Madrid, Barcelona) ou England ; voitures → Italien (Ferrari, Lamborghini) ; animés/jeux vidéo → Japan ; fromages/desserts → Frankreich ou Italien ; bières → Belgien ou Irland. JAMAIS un pays « moyen » (Frankreich pour des acteurs, Italien pour des chanteurs) en premier. Même logique pour les Bundesländer : le 1er Land a les éléments que TOUTE l'Allemagne connaît (pas Thüringen avec des inconnus).
- Dans CHAQUE lieu, l'élément le plus connu passe en premier.
- Pays (`"mode":"world"`) : après ce 1er pays star, on avance de voisin en voisin, et **Deutschland passe TOUJOURS EN DERNIER** avec sa liste la plus longue (le public allemand attend son pays et le défend en commentaire). 14 à 18 pays. L'oubli volontaire reste au 2e ou 3e lieu, jamais sur ce 1er pays.
- Bundesländer : de voisin en voisin ; le Land le plus attendu en dernier (souvent Bayern, ou NRW, ou Berlin selon le sujet). Jamais Bayern en premier.
- Le texte d'un élément est le NOM CONNU (marque, personne, plat) tel que les Allemands le disent.

## Photos
1. Écris `photos/AAAAMMJJ-sujet.json` : `{"cle":{"wiki":"Titre exact article de.wikipedia","q":"recherche Commons de secours"}}`. Personne, série, film, jeu, logo : ajoute `"card":"Nom affiché"` (cadre photo). Série/film/jeu/personnage/affiche : ajoute aussi `"nonfree":true` et `"en":"titre exact de l'article en.wikipedia"` (ex. "Dark (TV series)", "Money Heist") : l'image de son infobox est prise : en général le LOGO officiel (titre de la série/du film) mis dans un cadre blanc. Vérifie sur la planche que le logo est lisible et entier. Clés : a-z et _ uniquement, nouvelles (pas déjà dans assets/food, sinon réutilise la photo existante sans la redemander). Demande environ 50 clés par vidéo, pour pouvoir en jeter.
2. Commit + push : l'action GitHub « photos » crée `photos/..._0.jpg, _1.jpg...` et `..meta.json` (5 à 25 min). Attends avec `git pull` toutes les 60 s.
3. OUVRE chaque planche avec Read. Colonne = candidat n. Choisis seulement une image qui montre clairement le bon sujet, entière, nette, bien découpée (A ou B), ou "C" pour une carte. "O" = photo entière en ovale, pour une assiette ronde vue de dessus dont A et B sont ratées. Refuse : découpe trouée, morceaux manquants, mauvais objet, texte, main, plusieurs personnes pour un portrait. Aucune bonne = change l'élément.
4. Écris `photos/..picks.json` : `{"cle":[n,"A"]}`, push, attends `..._final.jpg`, regarde-la : retire de la story tout ce qui n'est pas beau.

## Envoi
`python3 scripts/validate.py stories/queue/*.json` doit dire OK partout. Pousse TOUTES les stories en un seul commit à la fin : GitHub les fabrique seul. Nom : `AAAAMMJJ-1-sujet.json`, `-2-`, `-3-`.
