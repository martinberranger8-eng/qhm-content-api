# API de contenu — Le Quart d'Heure Maths (phase A)

Catalogue public (chapitres, exercices, variantes) servi en fichiers JSON statiques
par GitHub Pages et téléchargé par l'application. Aucun compte, aucune donnée
personnelle, aucun secret : uniquement du contenu destiné à être public.

- Manifest : <https://martinberranger8-eng.github.io/qhm-content-api/api/v1/manifest.json>
- Site : <https://martinberranger8-eng.github.io/qhm-content-api/api/v1/site.json>
- Exercices : `…/api/v1/exercices/<identifiant>.json`
- Variantes : `…/api/v1/variants/<identifiant>.json`

## Format du manifest

```json
{
  "schema": 1,
  "version": "2026-12-10-a8e3ce42",
  "site": "site",
  "exercices": ["6e-n1-nombres-entiers", "…"],
  "variants": ["6e-n1-nombres-entiers", "…"]
}
```

- `schema` : version du format du manifest (l'app refuse proprement ce qu'elle ne sait pas lire).
- `version` : date + hash du contenu ; change dès qu'un fichier change ; l'app ne télécharge
  les fichiers que si la version diffère de celle de son cache.
- `site`, `exercices`, `variants` : **identifiants sans l'extension `.json`** ; l'app ajoute
  elle-même `.json` et les sous-dossiers `exercices/` et `variants/`.
- Les images du catalogue restent embarquées dans l'application.

## Procédure de mise à jour du contenu

La source de vérité est le dossier `Content/` du dépôt `martinberranger8-eng/quart-heure-maths`.

```bash
# 1. Mettre à jour Content/ dans quart-heure-maths, puis :
git clone https://github.com/martinberranger8-eng/qhm-content-api.git
git -C quart-heure-maths pull
python3 quart-heure-maths/tools/publish_catalog.py \
  --content quart-heure-maths/Content --out qhm-content-api/api/v1

# 2. Vérifier le diff, puis publier :
cd qhm-content-api && git add -A && git commit -m "Catalogue <date>" && git push
```

La CI du dépôt exécute `validate.py` à chaque push : manifest cohérent, identifiants uniques,
fichiers présents et schémas conformes à ce que l'application sait décoder. GitHub Pages
republie automatiquement ; l'application télécharge la nouvelle version à sa prochaine
ouverture, sans nouvelle publication sur l'App Store.

Pour contrôler avant un push : `python3 quart-heure-maths/tools/publish_catalog.py --content … --out … --check`

## Règles

- Ne jamais publier de données personnelles, de code élève ou de secret.
- Le manifest n'annonce jamais un fichier absent : `validate.py` échoue sinon.
- Chaque publication reste dans Git : toute version peut être restaurée.
- L'application doit rester utilisable si cette API est indisponible : elle garde son
  dernier catalogue valide ou son contenu embarqué.
