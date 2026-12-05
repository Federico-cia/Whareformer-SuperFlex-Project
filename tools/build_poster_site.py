"""Package only the public poster map and its figures for static hosting."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
FIGURES = (
    'superflex_tagliere_poster.png', 'fusione_tagliere.png',
    'scelta_memoria_sviluppo.png', 'protocollo.png',
    'ranking_test.png', 'tracking_test.png', 'bank_qualitative.png',
)
MAP_FIGURES = ('view_bank.png', 'matcher_integration.png', 'calibration_loss.png')
HISTORY = 'https://github.com/Federico-cia/Whareformer-SuperFlex-Project/tree/pipeline-finale/mappa_interattiva'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / '_site')
    destination = parser.parse_args().output.resolve()
    # Refuse reuse rather than deleting an existing folder or including stale files.
    if destination.exists() and any(destination.iterdir()):
        raise SystemExit('Output must be an empty or new directory')
    map_destination = destination / 'mappa_poster'
    map_destination.mkdir(parents=True, exist_ok=True)
    for name in ('index.html', 'app.js', 'content.js', 'style.css'):
        source = ROOT / 'mappa_poster' / name
        if name == 'index.html':
            html = source.read_text(encoding='utf-8')
            html = html.replace('href="../mappa_interattiva/index.html"', f'href="{HISTORY}"')
            for asset in ('app.js', 'content.js', 'style.css'):
                version = hashlib.sha256((ROOT / 'mappa_poster' / asset).read_bytes()).hexdigest()[:12]
                html = html.replace(f'"{asset}"', f'"{asset}?v={version}"')
            (map_destination / name).write_text(html, encoding='utf-8', newline='\n')
        else:
            shutil.copyfile(source, map_destination / name)
    assets = destination / 'assets' / 'readme'
    assets.mkdir(parents=True, exist_ok=True)
    for name in FIGURES:
        shutil.copyfile(ROOT / 'assets' / 'readme' / name, assets / name)
    map_assets = destination / 'assets' / 'map'
    map_assets.mkdir(parents=True, exist_ok=True)
    for name in MAP_FIGURES:
        shutil.copyfile(ROOT / 'assets' / 'map' / name, map_assets / name)
    (destination / '.nojekyll').write_text('', encoding='utf-8')
    (destination / 'index.html').write_text('''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Geometric View Memory - Interactive Map</title>
<meta http-equiv="refresh" content="0;url=mappa_poster/index.html"></head>
<body><p><a href="mappa_poster/index.html">Open the interactive research map</a></p>
<script>location.replace('mappa_poster/index.html'+location.search+location.hash);</script></body></html>
''', encoding='utf-8', newline='\n')
    print(json.dumps({'files': len(list(p for p in destination.rglob('*') if p.is_file())),
                      'figures': len(FIGURES) + len(MAP_FIGURES), 'entry': 'index.html'}))


if __name__ == '__main__':
    main()
