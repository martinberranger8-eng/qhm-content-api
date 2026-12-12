#!/usr/bin/env python3
"""Synchronise l'API avec les données publiées du site lequartheuremaths.fr.

Exécutée régulièrement par la CI (cron) : télécharge les données publiées du site,
les normalise pour l'application, retire les variantes des fichiers modifiés
(elles sont indexées par position), met à jour le manifest et valide le tout.
Aucune intervention manuelle : quand le site change, l'API change au prochain passage.

Sortie : 0 si l'API est à jour ou publiée avec succès, 1 en cas d'erreur ou de
validation impossible (aucun contenu cassé n'est jamais poussé).
"""
import hashlib
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

BASE = 'https://lequartheuremaths.fr/donnees/publie/'
ROOT = Path(__file__).resolve().parent / 'api' / 'v1'
# Champs que le décodeur de l'application exige comme chaînes.
REQUIRED_STRINGS = ('sousPartie', 'type', 'enonce', 'reponse', 'choix', 'correction', 'image', 'variables', 'figure', 'aide', 'tolerance')


def fetch(name: str) -> bytes:
    return fetch_url(BASE + name)


def fetch_url(url: str) -> bytes:
    request = urllib.request.Request(url, headers={'User-Agent': 'qhm-content-sync/1.0'})
    with urllib.request.urlopen(request, timeout=90) as response:
        return response.read()


def normalize_exercise(exercise: dict) -> dict:
    out = dict(exercise)
    for key in REQUIRED_STRINGS:
        if key not in out or out[key] is None:
            out[key] = ''
    return out


def write_if_changed(path: Path, data: bytes) -> bool:
    if path.exists() and path.read_bytes() == data:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return True


def main() -> None:
    (ROOT / 'exercices').mkdir(parents=True, exist_ok=True)
    (ROOT / 'variants').mkdir(parents=True, exist_ok=True)
    changed = []

    site_raw = fetch('site.json')
    site = json.loads(site_raw)
    # Annonce du bandeau « Quoi de neuf ? » (publie/) et documents par chapitre
    # (donnees/documents.json) : servis tels quels ; l'application les relit à
    # chaque ouverture, sans dépendre du manifest.
    sources = [('annonce.json', BASE), ('documents.json', 'https://lequartheuremaths.fr/donnees/documents.json')]
    for nom, url_base in sources:
        try:
            raw = fetch_url(url_base + nom)
            json.loads(raw)
        except Exception as erreur:
            print(nom, ': indisponible sur le site (', erreur, ') — conservé en l état.')
        else:
            if write_if_changed(ROOT / nom, raw):
                changed.append(nom)
    files = [entry['fichier'] for entry in site['exercices']]
    assert len(set(files)) == len(files), 'doublons de fichiers dans site.json du site'
    assert files, 'site.json du site : aucun exercice'

    if write_if_changed(ROOT / 'site.json', site_raw):
        changed.append('site.json')

    for file_id in files:
        raw = fetch(f'exercices/{file_id}.json')
        doc = json.loads(raw)
        doc['exercices'] = [normalize_exercise(e) for e in doc['exercices']]
        data = (json.dumps(doc, ensure_ascii=False, indent=1) + '\n').encode('utf-8')
        if write_if_changed(ROOT / 'exercices' / f'{file_id}.json', data):
            changed.append(file_id)

    publies = {p.stem for p in (ROOT / 'exercices').glob('*.json')}
    for extra in sorted(publies - set(files)):
        (ROOT / 'exercices' / f'{extra}.json').unlink()
        changed.append(extra + ' (retiré)')

    # Les variantes sont indexées par position d'exercice : un fichier du site qui
    # change invalide ses variantes. Elles restent valables pour les fichiers stables.
    for file_id in changed:
        path = ROOT / 'variants' / f'{file_id}.json'
        if path.exists():
            path.unlink()

    variants = sorted(p.stem for p in (ROOT / 'variants').glob('*.json'))
    digest = hashlib.sha256()
    digest.update((ROOT / 'site.json').read_bytes())
    for file_id in files:
        digest.update((ROOT / 'exercices' / f'{file_id}.json').read_bytes())
    version = 'site-' + str(site.get('version')) + '-' + digest.hexdigest()[:8]
    manifest = {'schema': 1, 'version': version, 'site': 'site', 'exercices': files, 'variants': variants}

    manifest_path = ROOT / 'manifest.json'
    if manifest_path.exists() and json.loads(manifest_path.read_text(encoding='utf-8')) == manifest:
        print('API déjà à jour avec le site (version', version, ') : rien à publier.')
        return

    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    result = subprocess.run([sys.executable, str(Path(__file__).resolve().parent / 'validate.py')],
                            capture_output=True, text=True)
    print(result.stdout.strip())
    if result.returncode != 0:
        print(result.stderr.strip())
        sys.exit('Validation impossible : publication annulée (le manifest local reste en place).')

    print('Synchronisé depuis le site : version', version, '| exercices :', len(files),
          '| variantes conservées :', len(variants), '| changements :', len(changed))


if __name__ == '__main__':
    main()
