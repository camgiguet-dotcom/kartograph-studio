# Guide : écrire les vidéos du jour (chaîne allemande, cartes animées)
Chaque vidéo = « [Lieu] hat A, B und C. » lieu après lieu, sur une carte animée, plus de 61 s, tout en ALLEMAND impeccable. Le style est figé (scripts/*) : n'y touche jamais. Tu écris seulement des fichiers dans `stories/queue/` et `photos/`.

## Forme d'une story (modèle : stories/done/001-essen.json)
`{"title","mode":"world" seulement si pays,"voice":"en-US-AndrewMultilingualNeural","rate":"+6%","min":61.5,"lead":"","outro":[...],"caption","scenes":[{"land","verb":"hat","color","items":[["die Brezel","brezel"],...]}]}`
- 40 à 50 éléments en tout, 2 à 4 par lieu. Article à l'accusatif (den/die/das) devant une chose ; AUCUN article devant une personne. Jamais de chiffre, virgule ou point dans un texte, 30 caractères maximum.
- `color` : #f0c83c #95dd76 #f2bdba #f06a5a #87cefa #f5a05a en alternance, jamais deux fois de suite.
- Bundesländer (pas de `mode`) : 14 à 16 Länder, noms officiels, de voisin en voisin. Jamais Bayern en premier ; Bayern a toujours `"say":"Bayern,"` et passe en dernier si possible.
- Pays (`"mode":"world"`) : 1er = Deutschland (3-4 éléments), 2e = les USA (`"land":"USA","text":"Die USA","verb":"haben","geo":"United States of America"`), puis environ 14 pays. Chaque pays a `"geo"` = nom anglais ADMIN de assets/geo/world.json (Germany, France, Italy...). Pluriels : text "Die Niederlande", verb "haben". Suis l'ordre des voisins.
- `outro` (4 morceaux, sans chiffre) : 1) une question courte liée au sujet et vraie (« Dein Bundesland fehlt? », « Dein Lieblingsdessert fehlt? », « Dein Land fehlt? »), puis "Schreib es in die Kommentare","und folge mir","für Teil zwei!".
- `caption` : titre court + question + 2 emojis + « Schreib es in die Kommentare 👇 » + exactement 5 hashtags.
- VÉRITÉ : chaque élément vient vraiment du lieu (plat typique, naissance de la personne dans ce Land d'aujourd'hui, monument situé là). Au moindre doute, choisis autre chose.

## Sujets
Varie chaque jour : au maximum UNE vidéo nourriture sur 3 (sauf la 1re journée). Nourriture, desserts, fromages, saucisses, pains ; personnalités nées là (écrivains, compositeurs, scientifiques, sportifs, acteurs, chanteurs) ; monuments, châteaux, animaux, inventions, voitures anciennes, fêtes, instruments, sports. Au moins une vidéo Bundesländer et une vidéo pays par jour. Jamais un sujet déjà dans stories/done ou stories/queue.
Évite affiches de film, logos, pochettes, personnages de BD/jeu (droits) : pour le cinéma, prends les acteurs ou réalisateurs. Personnes : uniquement figures publiques connues, présentées de façon neutre ; pas de criminels, pas de dictateurs, pas d'enfants.

## Photos
1. Écris `photos/AAAAMMJJ-sujet.json` : `{"cle":{"wiki":"Titre exact article de.wikipedia","q":"recherche Commons de secours"}}`. Personne ou monument/paysage : ajoute `"card":"Nom affiché"` (cadre photo). Clés : a-z et _ uniquement, nouvelles (pas déjà dans assets/food, sinon réutilise la photo existante sans la redemander). Demande environ 50 clés par vidéo, pour pouvoir en jeter.
2. Commit + push : l'action GitHub « photos » crée `photos/..._0.jpg, _1.jpg...` et `..meta.json` (5 à 25 min). Attends avec `git pull` toutes les 60 s.
3. OUVRE chaque planche avec Read. Colonne = candidat n. Choisis seulement une image qui montre clairement le bon sujet, entière, nette, bien découpée (A ou B), ou "C" pour une carte. "O" = photo entière en ovale, pour une assiette ronde vue de dessus dont A et B sont ratées. Refuse : découpe trouée, morceaux manquants, mauvais objet, texte, main, plusieurs personnes pour un portrait. Aucune bonne = change l'élément.
4. Écris `photos/..picks.json` : `{"cle":[n,"A"]}`, push, attends `..._final.jpg`, regarde-la : retire de la story tout ce qui n'est pas beau.

## Envoi
`python3 scripts/validate.py stories/queue/*.json` doit dire OK partout. Pousse TOUTES les stories en un seul commit à la fin : GitHub les fabrique seul. Nom : `AAAAMMJJ-1-sujet.json`, `-2-`, `-3-`.
