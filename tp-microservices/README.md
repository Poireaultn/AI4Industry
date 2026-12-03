# TP - Microservices avec Docker

ING3-HPDA · Cloud for Data Analytics · 2026-2027.

Réalisation des exercices 2.1, 2.2, 3 et du bonus 4 : deux installations WordPress/MySQL, un environnement IA conteneurisé et une inférence locale avec Docker Model Runner.

## Démarrage rapide

Prérequis : Docker Desktop démarré (ou Docker Engine et le plugin Compose), Python 3 sur le poste pour les scripts utilitaires. Les bibliothèques IA sont installées dans le conteneur.

Depuis ce dossier :

```bash
python3 scripts/setup.py
# Exercice 2.1 : Dockerfiles + réseau + docker run
bash scripts/manual.sh up
# Exercice 2.2 : mêmes services avec Compose
# Le chemin explicite charge le .env à la racine du projet.
docker compose --env-file .env -f wordpress/docker-compose.yml up -d --build --wait
# Exercice 3 : développement IA
docker compose up -d --build --wait
python3 scripts/lab_url.py
```

Ouvrir les adresses suivantes :

| Service | Adresse par défaut |
| --- | --- |
| WordPress, lancement manuel | http://127.0.0.1:8082/wp-admin/install.php?step=1 |
| WordPress, Compose | http://127.0.0.1:8083/wp-admin/install.php?step=1 |
| JupyterLab | http://127.0.0.1:8889/lab |

La dernière commande affiche le lien Jupyter avec le jeton de votre `.env`. Dans Jupyter, ouvrir `TP_AI4Industry.ipynb`, choisir le noyau **Python (AI4Industry)**, puis exécuter les cellules. Le TP demande d'atteindre la page d'installation WordPress : aucun compte administrateur n'est créé automatiquement.

Les trois ports sont modifiables dans `.env`. Ils sont publiés sur `127.0.0.1`, pour un accès depuis ce poste. Le port 3306 de MySQL reste à l'intérieur du réseau Docker. Le premier build IA télécharge plusieurs Go ; les suivants réutilisent le cache.

## 2.1 - Relier deux conteneurs avec des Dockerfiles

- `wordpress/mysql/Dockerfile` part exactement de `mysql:5.7`, configure UTF-8 et vérifie une vraie requête SQL avec l'utilisateur applicatif.
- `wordpress/wordpress/Dockerfile` part de WordPress avec Apache/PHP et ajoute un contrôle de la connexion MySQL et du serveur HTTP.
- `scripts/manual.sh` construit les deux images, crée le réseau `tp-ms-manual` et deux volumes, démarre MySQL, attend son état `healthy`, puis lance WordPress.
- L'alias réseau `mysql` permet à WordPress de joindre `mysql:3306` par le DNS Docker. L'adresse IP peut changer sans devoir modifier l'application.

Commandes principales, exécutées par le script :

```bash
docker build --platform linux/amd64 -t tp-ms-mysql:5.7 wordpress/mysql
docker build -t tp-ms-wordpress:6.8.3 wordpress/wordpress
docker network create tp-ms-manual
docker volume create tp-ms-manual-mysql
docker volume create tp-ms-manual-wordpress
# Les docker run complets avec variables, volumes et attente sont dans scripts/manual.sh.
docker inspect --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' tp-ms-manual-wordpress
docker port tp-ms-manual-wordpress
```

Sur ce Mac Apple Silicon, MySQL 5.7 s'exécute en `linux/amd64`. Avec Docker Desktop, l'IP interne est dans la VM Linux ; le navigateur utilise le port publié sur `127.0.0.1`.

## 2.2 - Orchestration avec Compose

Le fichier autonome `wordpress/docker-compose.yml` contient les deux services, le réseau `backend`, les volumes `mysql-data` et `wordpress-data`, les ports, les variables et `depends_on: condition: service_healthy`.

```bash
docker compose --env-file .env -f wordpress/docker-compose.yml config --quiet
docker compose --env-file .env -f wordpress/docker-compose.yml ps
docker compose --env-file .env -f wordpress/docker-compose.yml logs --tail=30
```

`depends_on` attend ici le contrôle SQL de MySQL avant de lancer WordPress. Un simple ordre de démarrage ne suffirait pas à garantir que MySQL accepte des requêtes. Les volumes conservent les données quand on supprime puis recrée les conteneurs.

## 3 - Environnement de développement et de production IA

`ai/Dockerfile` part de l'image Docker Hub `python:3.11-slim-bookworm`, installe les bibliothèques, Git et les outils de compilation, enregistre un noyau ipykernel et lance JupyterLab avec un utilisateur sans privilèges root. Le digest de l'image de base et les versions directes des paquets sont fixés.

Le PDF de prérequis fourni recommande un environnement ancien. Le sujet du TP autorise le choix des outils. La pile retenue conserve tous les outils demandés avec des versions récentes, exécutées et testées sur Linux ARM64 :

| Outil | Suggestion du PDF | Pile du TP |
| --- | --- | --- |
| Python | 3.7 | 3.11.18 dans l'image testée |
| PyTorch | 1.12 | 2.8.0, CPU |
| ipykernel | 6.16.2 | 6.30.1 |
| TensorFlow | 2.11.0 | 2.20.0 |
| pandas | 1.3.5 | 2.3.3 |
| scikit-learn (`sklearn`) | 1.0.2 | 1.7.2 |
| Jupyter | méta-paquet 1.0.0 | JupyterLab 4.4.10 + Jupyter Server |

Python 3.7 a atteint sa fin de support en juin 2023. Ce projet fournit une pile locale CPU ; il ne reproduit pas les versions historiques ni une configuration GPU PlaFRIM. Les tutoriels et l'accès au cluster PlaFRIM cités dans le PDF sont des prérequis individuels, non attestés par ce TP. La procédure `install_plafrim.md` n'a pas été fournie. Le conteneur assure l'isolation des paquets ; ajouter un venv à l'intérieur n'est pas nécessaire pour cette pile.

### Développer sur le poste, exécuter dans Docker

Le bind mount `./workspace:/workspace` expose immédiatement les modifications du poste au conteneur. Les modèles, métriques et graphiques produits dans `workspace/artifacts/` restent accessibles sur le poste.

```bash
# Modifier workspace/train.py avec votre éditeur local.
docker compose exec ai-lab python train.py
# Installer un paquet à titre exploratoire dans le conteneur :
docker compose exec ai-lab python -m pip install NOM_DU_PAQUET
# Puis reporter sa version dans ai/requirements.txt et reconstruire pour la conserver.
docker compose up -d --build --wait
```

Pour VS Code : installer l'extension Dev Containers, ouvrir le dossier du dépôt, puis **Dev Containers: Reopen in Container**. La configuration `.devcontainer/devcontainer.json` rejoint le service `ai-lab`. Ouvrir `/workspace/train.py` et utiliser la configuration de débogage fournie dans `workspace/.vscode/launch.json`. Cette configuration est livrée ; l'interface VS Code n'a pas été testée automatiquement.

### Modèles réellement entraînés

`workspace/train.py` utilise le jeu Iris inclus dans scikit-learn, sans téléchargement externe. Il entraîne et sauvegarde une forêt aléatoire, vérifie le rechargement du modèle, puis optimise une régression linéaire PyTorch et TensorFlow sur `y = 3x + 2`.

Les seuils vérifiés sont : exactitude Iris ≥ 0,90 et erreur de prédiction à `x=2` ≤ 0,05. Les résultats mesurés figurent dans `reports/validation.json` et le compte rendu.

### Livrer la même image en production

```bash
docker compose build ai-lab
docker compose -f docker-compose.prod.yml up --no-build --abort-on-container-exit --exit-code-from trainer
```

La production utilise le même Dockerfile et la même image que le développement. `COPY` intègre `train.py` à l'image. Le service `trainer` exécute le code embarqué, n'expose aucun port et ne monte aucun répertoire de sources du poste. Un volume nommé `artifacts` conserve les résultats sous `/artifacts`. Le notebook et les réglages d'éditeur sont réservés au développement.

## 4 - Bonus Docker Model Runner

Activer **Docker Model Runner** dans les paramètres AI de Docker Desktop si nécessaire, puis :

```bash
bash scripts/bonus.sh
```

Le script vérifie le moteur, récupère `ai/smollm2:360M-Q4_K_M` et lance une question locale. Une réponse non vide est attendue ; ce petit modèle ne constitue pas une source technique fiable. `reports/bonus-dmr.txt` conserve la réponse réellement obtenue.

## Validation complète

```bash
python3 scripts/verify.py --persistence --bonus
```

Cette commande construit et démarre les piles, teste SQL et HTTP, recrée les conteneurs WordPress en conservant leurs volumes, prouve la persistance d'une ligne SQL et d'un fichier, teste le partage du dossier dans les deux sens, vérifie les dépendances, exécute le notebook, entraîne les modèles en développement puis en production et lance le bonus. Les services WordPress sont brièvement indisponibles durant leur recréation. Seuls les objets de test dédiés sont retirés ensuite.

Les preuves brutes sont dans `evidence/` (ignoré par Git). Une sélection sans secrets est livrée dans `reports/` avec le PDF, les captures et les résultats structurés. Les tests ont été effectués sur ce Mac ARM64 ; une exécution sur une autre architecture doit être validée sur la machine cible. Les dépendances transitives et les paquets apt ne sont pas tous verrouillés : il s'agit d'une reconstruction fonctionnelle, pas d'un build garanti identique octet par octet.

## Arrêter sans perdre les données

```bash
bash scripts/manual.sh down
docker compose --env-file .env -f wordpress/docker-compose.yml down
docker compose down
docker compose -f docker-compose.prod.yml down
```

Ces commandes conservent les volumes. L'option `down -v` détruirait les données correspondantes ; elle n'est pas utilisée dans les tests.

## Remise et reproduction

Dépôt de groupe : https://github.com/Poireaultn/AI4Industry/tree/codex/tp-microservices-complet/tp-microservices

```bash
git clone --branch codex/tp-microservices-complet https://github.com/Poireaultn/AI4Industry.git
cd AI4Industry/tp-microservices
python3 scripts/setup.py
docker compose up -d --build --wait
python3 scripts/lab_url.py
```

Le `.env` réel est ignoré, et `setup.py` génère des identifiants différents chez chaque utilisateur. `.env.example` contient uniquement des valeurs de démonstration locales. Changer un mot de passe dans `.env` ne modifie pas celui d'une base déjà initialisée : conserver sa configuration ou modifier les utilisateurs SQL.

La pile IA a été vérifiée depuis un clone propre du dépôt initial `Alexkode/tp-microservices-docker`, avant son transfert dans le dépôt de groupe, avec de nouveaux identifiants et une pile temporaire sur le port 8890. Jupyter a répondu, le code embarqué dans le clone a été exécuté et les entraînements ont atteint les mêmes résultats. La preuve est dans `reports/reproduction.json`. Le test a ensuite retiré ses conteneurs temporaires.

## Documentation

- [Ordre de démarrage Compose](https://docs.docker.com/compose/how-tos/startup-order/)
- [Volumes Docker](https://docs.docker.com/engine/storage/volumes/)
- [Réseau de Docker Desktop](https://docs.docker.com/desktop/features/networking/)
- [API de Jupyter Server](https://jupyter-server.readthedocs.io/en/latest/developers/rest-api.html)
- [Docker Model Runner](https://docs.docker.com/ai/model-runner/get-started/)
- [Versions Python et fin de support](https://devguide.python.org/versions/)

Les deux PDF fournis servent de sujets. Ils ne sont pas republiés dans ce dépôt.
