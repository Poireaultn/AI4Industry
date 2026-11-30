# Exercice 3 — Environnement de développement AI4Industry

Cette branche contient la pile IA conteneurisée de l’exercice 3. Elle utilise Python 3.11, PyTorch 2.8 et TensorFlow 2.20 sur CPU. La fiche AI4Industry recommande Python 3.7 et des versions antérieures des bibliothèques. Cette variante a été conçue pour le développement local sur Apple Silicon.

## Démarrage

Installez Docker avec Compose et utilisez Python 3 sur l’hôte pour générer les identifiants locaux.

```bash
git clone --branch codex/ai4industry-exercice-3 https://github.com/Poireaultn/AI4Industry.git
cd AI4Industry
python3 scripts/setup.py
docker compose up -d --build --wait
python3 scripts/lab_url.py
```

Ouvrez le lien affiché pour accéder à JupyterLab, puis lancez `TP_AI4Industry.ipynb` avec le noyau **Python (AI4Industry)**. Docker publie Jupyter sur le port local 8891 par défaut. Vous pouvez choisir un autre port dans `.env`. La première construction peut télécharger plusieurs Go.

## Développement et tests

Modifiez les fichiers dans `workspace/` avec votre éditeur. Compose monte ce dossier dans `/workspace` et les résultats restent accessibles sur le poste.

```bash
docker compose exec -T ai-lab python -m pip check
docker compose exec -T ai-lab python train.py
docker compose exec -T ai-lab jupyter nbconvert --to notebook --execute TP_AI4Industry.ipynb --output-dir=/tmp --ExecutePreprocessor.timeout=240
```

Le script entraîne un classifieur Iris et deux régressions avec PyTorch et TensorFlow. Il vérifie les résultats et enregistre les métriques dans `workspace/artifacts/metrics.json`. Pour VS Code, la configuration Dev Containers est fournie dans `.devcontainer/`.

## Production

Après avoir construit l’image de développement, exécutez le même programme avec cette image. Compose utilise la copie des sources incluse dans l’image et conserve les résultats dans le volume nommé `artifacts`.

```bash
docker compose -f docker-compose.prod.yml up --no-build --abort-on-container-exit --exit-code-from trainer
```

Pour arrêter les conteneurs de développement et de production :

```bash
docker compose down
docker compose -f docker-compose.prod.yml down
```
