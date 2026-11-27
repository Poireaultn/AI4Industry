# Stack de Développement Docker – AI4Industry'27

## Présentation
Ce dépôt contient l'environnement de développement, de test et de production conteneurisé avec Docker et Docker Compose, préparé pour l'événement **AI4Industry'27** (18–22 janvier 2027).

Il embarque une distribution Python 3.7 ainsi que les bibliothèques Data Science et IA recommandées (`torch`, `tensorflow`, `pandas`, `scikit-learn`, `jupyter`, `ipykernel`).

## Prérequis sur la machine hôte
- [Docker](https://docs.docker.com/get-docker/) et le plugin **Docker Compose** (`docker compose`)
- Git
- Un éditeur de code local (ex. Visual Studio Code)

## Architecture du dépôt
- `Dockerfile` : Recette de construction de l'image basée sur `python:3.7-bullseye`.
- `requirements.txt` : Liste figée des dépendances Python.
- `docker-compose.yml` : Configuration du service, des ports et du volume partagé.
- `src/` : Dossier contenant le code source, monté dans `/workspace` à l'intérieur du conteneur.

## Installation et utilisation

### 1. Cloner le dépôt
```bash
git clone <URL_DE_TON_DEPOT>
cd ai4industry-dev-stack
