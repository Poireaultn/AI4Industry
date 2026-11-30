"""Validation d'intégration du TP ; preuves sans mots de passe dans evidence/.

Usage : python3 scripts/verify.py [--persistence] [--bonus]
--persistence recrée les conteneurs WordPress du TP, en conservant leurs volumes.
"""
import argparse
import json
import os
import platform
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / 'evidence'
EVIDENCE.mkdir(exist_ok=True)
CONFIG = dict(line.split('=', 1) for line in (ROOT / '.env').read_text().splitlines()
              if line and not line.startswith('#') and '=' in line) if (ROOT / '.env').exists() else {}
ENV = dict(os.environ, **CONFIG)
WP = ['docker', 'compose', '--env-file', str(ROOT / '.env'), '-f', 'wordpress/docker-compose.yml']
AI = ['docker', 'compose']
PROD = ['docker', 'compose', '-f', 'docker-compose.prod.yml']
LOG = []


def clean(text):
    for key, value in CONFIG.items():
        if value and ('PASSWORD' in key or 'TOKEN' in key):
            text = text.replace(value, '<redacted>')
    return text


def run(args, *, timeout=1200):
    print('+', ' '.join(args), flush=True)
    process = subprocess.run(args, cwd=ROOT, env=ENV, text=True,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
    LOG.append('$ ' + ' '.join(args) + '\n' + clean(process.stdout))
    (EVIDENCE / 'validation.log').write_text('\n'.join(LOG))
    if process.returncode:
        raise RuntimeError(clean(process.stdout[-6000:]))
    return process.stdout.strip()


def inspect(name):
    return json.loads(run(['docker', 'inspect', '--format', '{{json .}}', name]))


def healthy(name):
    for _ in range(120):
        value = run(['docker', 'inspect', '--format', '{{.State.Status}}:{{.State.Health.Status}}', name])
        if value == 'running:healthy':
            return
        if value.startswith(('exited:', 'dead:')) or value.endswith(':unhealthy'):
            raise RuntimeError(f'{name}: {value}')
        time.sleep(2)
    raise RuntimeError(f'{name}: délai de démarrage dépassé')


def sql(name, query):
    return run(['docker', 'exec', name, 'sh', '-c',
                'MYSQL_PWD="$MYSQL_PASSWORD" exec mysql --protocol=TCP -h127.0.0.1 '
                '-u"$MYSQL_USER" "$MYSQL_DATABASE" --batch --skip-column-names -e "$1"',
                'tp-check', query])


def http(url, token=None):
    headers = {'Authorization': 'token ' + token} if token else {}
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=20) as response:
        return response.status, response.read().decode()


def persistence(mysql, wordpress, recreate):
    marker = 'volume-proof-' + str(time.time_ns())
    # A dedicated table and file are the only test data changed.
    sql(mysql, 'CREATE TABLE IF NOT EXISTS tp_volume_probe '
               '(id INT PRIMARY KEY, marker VARCHAR(100)); '
               f"REPLACE INTO tp_volume_probe VALUES (1, '{marker}');")
    run(['docker', 'exec', wordpress, 'sh', '-c',
         'printf "%s" "$1" > /var/www/html/tp-volume-proof.txt', 'probe', marker])
    before = inspect(mysql)['Id']
    recreate()
    healthy(mysql)
    healthy(wordpress)
    assert inspect(mysql)['Id'] != before, 'Le conteneur MySQL doit avoir été recréé'
    assert sql(mysql, 'SELECT marker FROM tp_volume_probe WHERE id=1') == marker
    assert run(['docker', 'exec', wordpress, 'cat', '/var/www/html/tp-volume-proof.txt']) == marker
    sql(mysql, 'DROP TABLE tp_volume_probe')
    run(['docker', 'exec', wordpress, 'php', '-r', 'unlink("/var/www/html/tp-volume-proof.txt");'])
    return {'container_recreated': True, 'mysql_row_preserved': True, 'wordpress_file_preserved': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--persistence', action='store_true')
    parser.add_argument('--bonus', action='store_true')
    args = parser.parse_args()
    assert (ROOT / '.env').exists(), 'Lancer python3 scripts/setup.py avant la validation'
    result = {'checked_at_utc': datetime.now(timezone.utc).isoformat(),
              'host': platform.system() + '/' + platform.machine(), 'wordpress': {}}
    result['docker'] = json.loads(run(['docker', 'version', '--format', '{{json .}}']))['Server']['Version']
    run(WP + ['config', '--quiet'])
    run(AI + ['config', '--quiet'])
    run(PROD + ['config', '--quiet'])
    run(['bash', 'scripts/manual.sh', 'up'])
    run(WP + ['up', '-d', '--build', '--wait', '--wait-timeout', '240'])

    for label, mysql, wordpress, port in [
        ('manual', 'tp-ms-manual-mysql', 'tp-ms-manual-wordpress', CONFIG.get('MANUAL_WORDPRESS_PORT', '8082')),
        ('compose', 'tp-ms-wordpress-mysql-1', 'tp-ms-wordpress-wordpress-1', CONFIG.get('WORDPRESS_PORT', '8083')),
    ]:
        healthy(mysql)
        healthy(wordpress)
        run(['docker', 'exec', wordpress, 'php', '/usr/local/bin/check-db.php'])
        status, body = http(f'http://127.0.0.1:{port}/wp-admin/install.php?step=1')
        assert status == 200 and 'name="weblog_title"' in body, 'Formulaire d’installation WordPress absent'
        assert 'Error establishing a database connection' not in body
        (EVIDENCE / f'wordpress-{label}.html').write_text(body)
        data = inspect(wordpress)
        result['wordpress'][label] = {
            'mysql_version_database': sql(mysql, 'SELECT VERSION(), DATABASE(), @@character_set_server'),
            'http_status': status, 'installation_form': True, 'database_connection': True,
            'networks': {name: value['IPAddress'] for name, value in data['NetworkSettings']['Networks'].items()},
            'port': port,
        }
        if args.persistence:
            if label == 'manual':
                def recreate():
                    run(['bash', 'scripts/manual.sh', 'down'])
                    run(['bash', 'scripts/manual.sh', 'up'])
            else:
                def recreate():
                    run(WP + ['down'])
                    run(WP + ['up', '-d', '--wait', '--wait-timeout', '240'])
            result['wordpress'][label]['persistence'] = persistence(mysql, wordpress, recreate)

    run(AI + ['up', '-d', '--build', '--force-recreate', '--wait', '--wait-timeout', '120'])
    base = f'http://127.0.0.1:{CONFIG.get("JUPYTER_PORT", "8889")}'
    status, content = http(base + '/api')
    assert status == 200 and json.loads(content)['version']
    status, content = http(base + '/api/contents/train.py?content=0', CONFIG['JUPYTER_TOKEN'])
    assert status == 200 and json.loads(content)['name'] == 'train.py'
    # A host edit is visible inside the container, and a container write on the host.
    probe = ROOT / 'workspace/.tp-bind-proof'
    try:
        probe.write_text('host-to-container')
        assert run(AI + ['exec', '-T', 'ai-lab', 'cat', '/workspace/.tp-bind-proof']) == 'host-to-container'
        run(AI + ['exec', '-T', 'ai-lab', 'python', '-c',
                  'from pathlib import Path; Path(".tp-bind-proof").write_text("container-to-host")'])
        assert probe.read_text() == 'container-to-host'
    finally:
        probe.unlink(missing_ok=True)
    run(AI + ['exec', '-T', 'ai-lab', 'python', '-m', 'pip', 'check'])
    run(AI + ['exec', '-T', 'ai-lab', 'python', 'train.py'])
    metrics = json.loads((ROOT / 'workspace/artifacts/metrics.json').read_text())
    (EVIDENCE / 'metrics-development.json').write_text(json.dumps(metrics, indent=2) + '\n')
    freeze = run(AI + ['exec', '-T', 'ai-lab', 'python', '-m', 'pip', 'freeze'])
    (EVIDENCE / f'dependencies-linux-{metrics["architecture"]}.txt').write_text(freeze + '\n')
    run(AI + ['exec', '-T', 'ai-lab', 'jupyter', 'nbconvert', '--to', 'notebook', '--execute',
              'TP_AI4Industry.ipynb', '--inplace', '--ExecutePreprocessor.timeout=240'])
    notebook = json.loads((ROOT / 'workspace/TP_AI4Industry.ipynb').read_text())
    code_cells = [cell for cell in notebook['cells'] if cell['cell_type'] == 'code']
    assert all(cell['execution_count'] and not any(o['output_type'] == 'error' for o in cell['outputs'])
               for cell in code_cells)
    result['ai'] = {'jupyter_api_status': status, 'authenticated_contents': True,
                    'bind_mount_both_directions': True, 'pip_check': True,
                    'notebook_code_cells_executed': len(code_cells), 'metrics': metrics}

    run(PROD + ['up', '--no-build', '--force-recreate', '--abort-on-container-exit', '--exit-code-from', 'trainer'])
    trainer_id = run(PROD + ['ps', '-a', '-q', 'trainer'])
    data = inspect(trainer_id)
    assert data['State']['ExitCode'] == 0
    assert not any(m['Type'] == 'bind' for m in data['Mounts'])
    run(['docker', 'cp', trainer_id + ':/artifacts/metrics.json', str(EVIDENCE / 'metrics-production.json')])
    prod_metrics = json.loads((EVIDENCE / 'metrics-production.json').read_text())
    ai_id = run(AI + ['ps', '-q', 'ai-lab'])
    assert inspect(ai_id)['Image'] == data['Image'], 'Dev et production doivent utiliser la même image'
    result['production'] = {'exit_code': 0, 'source_bind_mount': False, 'same_image_as_dev': True,
                            'artifacts_volume': True, 'metrics': prod_metrics}

    if args.bonus:
        version = run(['docker', 'model', 'version'])
        run(['docker', 'model', 'pull', 'ai/smollm2:360M-Q4_K_M'])
        prompt = 'Explain in one sentence what a Docker container is.'
        answer = run(['docker', 'model', 'run', 'ai/smollm2:360M-Q4_K_M', prompt])
        assert answer.strip()
        (EVIDENCE / 'bonus-dmr.txt').write_text(version + '\n\nPrompt: ' + prompt + '\n\n' + answer + '\n')
        result['bonus'] = {'model': 'ai/smollm2:360M-Q4_K_M', 'local_inference': True, 'response': answer}

    result['status'] = 'passed'
    (EVIDENCE / 'validation.json').write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        print('VALIDATION FAILED:', clean(str(error)), file=sys.stderr)
        sys.exit(1)
