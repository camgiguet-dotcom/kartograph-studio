# Kartograph Studio
1. Lire `research/lecartographe/REGLES.md`.
2. Écrire `stories/NNN.json` (avec `outro`), photos dans `assets/food/` (crédits : `assets/food/CREDITS.json`).
3. `.venv/bin/python scripts/tts.py stories/x.json nom` → voix en une prise + minutage.
4. `K=2 FPS=60 NW=5 .venv/bin/python scripts/render.py stories/x.json nom out/x.mp4` (mixe aussi musique + bruitages via `mix.py`, ~12 min). `--still t1,t2` = planche de contrôle.
Crédits obligatoires : Sentinel-2 cloudless 2016 by EOX (CC BY 4.0), GeoBasis-DE/BKG, Natural Earth, photos Wikimedia Commons.
