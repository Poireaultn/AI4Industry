"""Affiche l'URL locale authentifiée sans enregistrer le jeton dans le dépôt."""
from pathlib import Path
from urllib.parse import urlencode

root = Path(__file__).resolve().parents[1]
config = {}
if (root / '.env').exists():
    config = dict(line.split('=', 1) for line in (root / '.env').read_text().splitlines()
                  if line and not line.startswith('#') and '=' in line)
port = config.get('JUPYTER_PORT', '8889')
token = config.get('JUPYTER_TOKEN', 'tp-microservices-local')
print(f'http://127.0.0.1:{port}/lab?' + urlencode({'token': token}))
