"""Create local credentials once; never overwrite an existing configuration."""
import secrets
from pathlib import Path

root = Path(__file__).resolve().parents[1]
target = root / '.env'
if target.exists():
    print('Existing .env preserved.')
else:
    text = (root / '.env.example').read_text()
    for example in ('local-root-demo', 'local-wordpress-demo', 'tp-microservices-local'):
        text = text.replace(example, secrets.token_hex(24))
    with target.open('x') as stream:
        stream.write(text)
    target.chmod(0o600)
    print('Created .env with random local credentials (excluded from Git).')
