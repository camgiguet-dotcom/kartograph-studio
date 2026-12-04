# Guide : écrire les vidéos du jour (chaîne allemande, cartes animées)
Chaque vidéo = « [Lieu] hat A, B und C. » lieu après lieu, sur une carte animée, plus de 61 s, tout en ALLEMAND impeccable. Le style est figé (scripts/*) : n'y touche jamais. Tu écris seulement des fichiers dans `stories/queue/` et `photos/`.

## Forme d'une story (modèle : stories/done/001-essen.json)
`{"title","mode":"world" seulement si pays,"voice":"en-US-AndrewMultilingualNeural","rate":"+6%","min":61.5,"lead":"","outro":[...],"caption","scenes":[{"land","verb":"hat","color","items":[["die Brezel","brezel"],...]}]}`
- 40 à 50 éléments en tout, 2 à 4 par lieu. Article à l'accusatif (den/die/das) devant une chose ; AUCUN article devant une personne. Jamais de chiffre, virgule ou point dans un texte, 30 caractères maximum.
- `color` : #f0c83c #95dd76 #f2bdba #f06a5a #87cefa #f5a05a en alternance, jamais deux fois de suite.
- Bundesländer (pas de `mode`) : 14 à 16 Länder, noms officiels, de voisin en voisin. Jamais Bayern en premier ; Bayern a toujours `"say":"Bayern,"` et passe en dernier si possible.
- Pays (`"mode":"world"`) : voir « Ordre des lieux » (Deutschland en dernier). USA = `"land":"USA","text":"Die USA","verb":"haben","geo":"United States of America"`. Chaque pays a `"geo"` = nom anglais ADMIN de assets/geo/world.json (Germany, France, Italy...). Pluriels : text "Die Niederlande", verb "haben". Suis l'ordre des voisins.
- `outro` (4 morceaux, sans chiffre) : 1) une question courte liée au sujet et vraie (« Dein Bundesland fehlt? », « Dein Lieblingsdessert fehlt? », « Dein Land fehlt? »), puis "Schreib es in die Kommentare","und folge mir","für Teil zwei!".
- `caption` : titre court + question + 2 emojis + « Schreib es in die Kommentare 👇 » + exactement 5 hashtags.
- VÉRITÉ : chaque élément vient vraiment du lieu (plat typique, naissance de la personne dans ce Land d'aujourd'hui, monument situé là). Au moindre doute, choisis autre chose.

## Sujets (RÈGLE PRINCIPALE : des sujets où les gens réagissent, débattent et défendent leur pays/région)
Choisis UNIQUEMENT dans cette banque, classée du plus fort au moins fort (vues mesurées d'un format identique qui cartonne en France). Prends surtout le haut de la liste ; un sujet déjà fait (stories/done, stories/queue) peut revenir en « Teil 2 » au bout de 10 jours avec des éléments différents.
1. Desserts / gâteaux de chaque Bundesland (le plus fort) — 2. Fromages de chaque pays — 3. Plats de chaque pays — 4. Clubs de foot de chaque pays (logos libres sur Commons seulement) — 5. Sauces de chaque pays (« welche nimmst du zu Pommes? ») — 6. Voitures / marques de voitures de chaque pays — 7. Footballeurs de chaque pays — 8. Rappeurs de chaque pays — 9. YouTubeurs / streamers de chaque Bundesland — 10. TikTokeurs / influenceurs de chaque Bundesland — 11. Desserts de chaque pays — 12. Rappeurs de chaque Bundesland — 13. Langues de chaque pays (« wie viele sprichst du? ») — 14. Fromages / saucisses / pains de chaque Bundesland — 15. Marques nées dans chaque Bundesland (Adidas, Haribo, Nivea... photo du siège ou du produit si libre) — 16. Acteurs de chaque pays — 17. Chocolats / sucreries de chaque pays — 18. Mots de dialecte de chaque Bundesland (Brötchen/Semmel/Schrippe) — 19. Chanteurs de chaque pays / Bundesland — 20. Boissons de chaque pays — 21. Célébrités / stars de chaque pays — 22. Sportifs de chaque pays — 23. Plats de chaque Bundesland — 24. Spécialités de Noël de chaque Bundesland (en décembre).
Mélange chaque jour : 3 sujets DIFFÉRENTS de genre (pas deux sujets de nourriture le même jour, pas deux sujets de personnes le même jour), au moins un Bundesländer et au moins un pays. INTERDIT désormais : châteaux, monuments, nature, animaux, sujets « culture générale » sans débat.
Impossible faute d'image libre (ne pas faire) : séries, films, dessins animés, animés, jeux vidéo, super-héros, personnages (affiches et captures protégées). Personnes : uniquement des figures publiques connues avec une photo libre sur Commons, présentées neutrement ; pas de criminels, pas d'enfants. Si un élément n'a pas de belle photo libre, remplace-le.

## Ordre des lieux (comme le modèle qui marche)
- Pays (`"mode":"world"`) : on commence par un pays voisin ou très attendu (Italien, Frankreich, USA, Türkei…), on avance de voisin en voisin, et **Deutschland passe EN DERNIER** avec sa liste la plus longue (le public allemand attend son pays et le défend en commentaire). 14 à 18 pays.
- Bundesländer : de voisin en voisin ; le Land le plus attendu en dernier (souvent Bayern, ou NRW, ou Berlin selon le sujet). Jamais Bayern en premier.
- Le texte d'un élément est le NOM CONNU (marque, personne, plat) tel que les Allemands le disent.

## Photos
1. Écris `photos/AAAAMMJJ-sujet.json` : `{"cle":{"wiki":"Titre exact article de.wikipedia","q":"recherche Commons de secours"}}`. Personne ou monument/paysage : ajoute `"card":"Nom affiché"` (cadre photo). Clés : a-z et _ uniquement, nouvelles (pas déjà dans assets/food, sinon réutilise la photo existante sans la redemander). Demande environ 50 clés par vidéo, pour pouvoir en jeter.
2. Commit + push : l'action GitHub « photos » crée `photos/..._0.jpg, _1.jpg...` et `..meta.json` (5 à 25 min). Attends avec `git pull` toutes les 60 s.
3. OUVRE chaque planche avec Read. Colonne = candidat n. Choisis seulement une image qui montre clairement le bon sujet, entière, nette, bien découpée (A ou B), ou "C" pour une carte. "O" = photo entière en ovale, pour une assiette ronde vue de dessus dont A et B sont ratées. Refuse : découpe trouée, morceaux manquants, mauvais objet, texte, main, plusieurs personnes pour un portrait. Aucune bonne = change l'élément.
4. Écris `photos/..picks.json` : `{"cle":[n,"A"]}`, push, attends `..._final.jpg`, regarde-la : retire de la story tout ce qui n'est pas beau.

## Envoi
`python3 scripts/validate.py stories/queue/*.json` doit dire OK partout. Pousse TOUTES les stories en un seul commit à la fin : GitHub les fabrique seul. Nom : `AAAAMMJJ-1-sujet.json`, `-2-`, `-3-`.
