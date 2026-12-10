#!/usr/bin/env python3
"""Valide le catalogue publié : manifest cohérent, fichiers présents et lisibles.

Exécuté par la CI du dépôt à chaque push : la publication ne peut pas casser
l'API sans que la validation échoue.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[0] / 'api' / 'v1'
ID_PATTERN = re.compile(r'^[A-Za-z0-9_-]+$')
EXERCICE_KEYS = ('sousPartie', 'type', 'enonce', 'reponse', 'choix', 'correction', 'image', 'variables', 'figure', 'aide', 'tolerance')
VARIANTE_KEYS = ('enonce', 'reponse', 'choix', 'aide', 'correction')


def main() -> None:
    manifest_path = ROOT / 'manifest.json'
    assert manifest_path.exists(), 'manifest.json absent'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    assert manifest.get('schema') == 1, 'schema inattendu'
    version = manifest.get('version', '')
    assert re.match(r'^(\d{4}-\d{2}-\d{2}|site-\d+)-[0-9a-f]{8}$', version), f'version invalide : {version}'
    assert manifest.get('site') == 'site', 'le champ site doit valoir "site"'
    exercices = manifest.get('exercices', [])
    variants = manifest.get('variants', [])
    assert exercices, 'aucun exercice annoncé'
    for name in exercices + variants:
        assert ID_PATTERN.match(name), f'identifiant invalide dans le manifest : {name}'
    assert len(set(exercices)) == len(exercices), 'doublons d’exercices dans le manifest'
    assert len(set(variants)) == len(variants), 'doublons de variantes dans le manifest'

    site = json.loads((ROOT / 'site.json').read_text(encoding='utf-8'))
    assert isinstance(site.get('videos'), dict) and isinstance(site['videos'].get('chapitres'), list)
    fichiers_site = sorted(e['fichier'] for e in site['exercices'])
    assert fichiers_site == sorted(exercices), 'manifest.exercices doit correspondre exactement à site.json'

    for name in exercices:
        doc = json.loads((ROOT / 'exercices' / f'{name}.json').read_text(encoding='utf-8'))
        assert isinstance(doc.get('exercices'), list) and doc['exercices'], f'{name} vide'
        for ex in doc['exercices']:
            for key in EXERCICE_KEYS:
                assert key in ex, f'{name} : champ manquant {key}'
    for name in variants:
        doc = json.loads((ROOT / 'variants' / f'{name}.json').read_text(encoding='utf-8'))
        assert isinstance(doc, dict), f'{name} : variantes mal formées'

    # Aucun fichier publié ne doit être absent du manifest (et inversement pour variants).
    publies = {p.stem for p in (ROOT / 'exercices').glob('*.json')}
    assert publies == set(exercices), f'écart manifest/exercices : {publies ^ set(exercices)}'
    publies_v = {p.stem for p in (ROOT / 'variants').glob('*.json')}
    assert publies_v == set(variants), f'écart manifest/variants : {publies_v ^ set(variants)}'

    print(f'Catalogue valide : {len(exercices)} exercices, {len(variants)} variantes, version {version}.')


if __name__ == '__main__':
    main()
