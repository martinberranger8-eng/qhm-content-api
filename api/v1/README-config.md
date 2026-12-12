# config.json — configuration ajustable de l'app (phase 1)

Ce fichier est lu par l'app à chaque démarrage (et à chaque actualisation).
Tout ce qui s'y trouve peut être modifié **sans republier l'app**.

## Format

```json
{
  "version": 1,
  "defis": {}
}
```

## `defis` — remplacer les défis du jour

Clés = identifiants de niveau : `6e`, `5e`, `4e`, `3e`, `2nd`, `1ere`, `Terminale`.
Valeurs = liste de problèmes statiques (le tirage du jour reste déterministe : chaque
jour, l'app choisit le problème de la liste selon la date — le même pour tout le monde).
Si un niveau n'est pas listé (ou liste vide), l'app utilise sa banque intégrée.

Chaque problème :

```json
{
  "enonce": "Énoncé complet du problème.",
  "reponse": "42",
  "indice": "Astuce pour aider (affiché après 2 essais).",
  "explication": "Solution détaillée (facultatif)."
}
```

- `reponse` : nombre (point ou virgule accepté) ou texte (oui/non…), comparaison tolérante.
- `indice` et `explication` sont facultatifs.
- Pour retirer une surcharge et revenir à la banque intégrée : liste `[]` ou clé absente.

Exemple (remplacer les 2 défis de 6e) :

```json
{
  "version": 1,
  "defis": {
    "6e": [
      {"enonce": "Problème A…", "reponse": "24", "indice": "…", "explication": "…"},
      {"enonce": "Problème B…", "reponse": "oui", "indice": "…", "explication": "…"}
    ]
  }
}
```

## Extension prévue

Les prochaines phases pourront ajouter des sections (annonces spéciales, réglages de
célébration, paliers…) : une section inconnue de l'app actuelle est simplement ignorée.
