# AI4Industry 2027 — Environnement de développement Docker

## 1. Présentation du projet

Ce projet a été réalisé dans le cadre du TP **Microservices with Docker**, en ING3 à CY Tech.

L'objectif est de préparer un environnement de développement Python pour **AI4Industry 2027**, qui se déroulera du 18 au 22 janvier 2027.

L'environnement utilise Docker afin de permettre à plusieurs étudiants de travailler avec les mêmes bibliothèques et les mêmes versions.

Le code est développé sur l'ordinateur de l'étudiant, puis exécuté dans un conteneur Docker grâce à un volume partagé.

## 2. Technologies utilisées

| Technologie | Version |
|---|---|
| Python | 3.10 |
| PyTorch | 1.12.1 |
| TensorFlow | 2.11.0 |
| NumPy | 1.23.5 |
| Pandas | 1.3.5 |
| Scikit-learn | 1.0.2 |
| Jupyter | 1.0.0 |
| ipykernel | 6.16.2 |
| Docker | Docker Engine |
| Docker Compose | V2 |

Les versions des bibliothèques sont définies dans `requirements.txt`.

L'environnement fonctionne sur CPU. L'utilisation d'un GPU NVIDIA n'est pas configurée par défaut.

## 3. Organisation du projet

```text
Exo3/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── README.md
└── src/
    ├── main.py
    ├── test_volume.py
    └── test_ai4industry.ipynb
```

### Description des fichiers

- **Dockerfile** : définit l'image Python et installe les dépendances.
- **docker-compose.yml** : configure le conteneur, le volume partagé et les ports.
- **requirements.txt** : contient les bibliothèques Python et leurs versions.
- **src/main.py** : vérifie que les bibliothèques fonctionnent.
- **src/test_volume.py** : teste le partage des fichiers entre l'hôte et le conteneur.
- **src/test_ai4industry.ipynb** : teste PyTorch et TensorFlow dans Jupyter.

## 4. Prérequis

Pour utiliser ce projet, il faut disposer de :

- Docker ;
- Docker Compose V2 ;
- Git ;
- un navigateur web ;
- une connexion Internet pour construire l'image.

Il n'est pas nécessaire d'installer Python, PyTorch ou TensorFlow directement sur l'ordinateur.

## 5. Installation

### 5.1. Récupérer le projet

Cloner le dépôt Git :

```bash
git clone <URL_DU_DEPOT>
cd <DOSSIER_DU_PROJET>
```

L'URL sera renseignée lorsque le projet aura été publié sur GitLab ou GitHub.

### 5.2. Construire et démarrer l'environnement

```bash
docker compose up -d --build
```

Cette commande :

1. Construit l'image à partir du Dockerfile.
2. Installe les bibliothèques Python.
3. Crée le conteneur.
4. Configure le volume partagé.
5. Démarre le conteneur en arrière-plan.

La première construction peut prendre plusieurs minutes en raison de la taille des bibliothèques d'intelligence artificielle.

## 6. Tester l'environnement Python

Exécuter :

```bash
docker compose exec dev python main.py
```

Le programme affiche :

- la version de Python ;
- la version de PyTorch ;
- la version de TensorFlow ;
- les versions de NumPy, Pandas et Scikit-learn ;
- le résultat de calculs simples avec NumPy et PyTorch ;
- la disponibilité éventuelle de CUDA.

### Exemple de résultat

```text
=== ENVIRONNEMENT AI4INDUSTRY ===

Python : 3.10.22
PyTorch : 1.12.1+cu102
TensorFlow : 2.11.0
NumPy : 1.23.5
Pandas : 1.3.5
Scikit-learn : 1.0.2

Moyenne NumPy : 30.0
Tensor PyTorch : tensor([2., 4., 6.])
GPU CUDA disponible : False

=== TEST TERMINE ===
```

Le test est réussi si les bibliothèques sont importées et si les calculs s'exécutent sans erreur.

## 7. Utiliser Jupyter Notebook

### 7.1. Démarrer le serveur

```bash
docker compose exec dev jupyter notebook --ip=0.0.0.0 --port=8888 --no-browser --allow-root
```

Ouvrir ensuite dans un navigateur :

http://localhost:8888

Un token d'authentification est demandé lors de la connexion.

Il apparaît dans le terminal qui a lancé Jupyter.

Il peut également être récupéré depuis un autre terminal :

```bash
docker compose exec dev jupyter server list
```

### 7.2. Créer un notebook

Dans l'interface Jupyter :

1. Cliquer sur **New → Python 3 (ipykernel)**.
2. Créer un notebook.
3. Ajouter du code Python.
4. Exécuter les cellules avec `Shift + Entrée`.
5. Enregistrer le notebook dans `/workspace`.

### Exemple de test

```python
import torch
import tensorflow as tf
import numpy as np

print("PyTorch :", torch.__version__)
print("TensorFlow :", tf.__version__)
print("NumPy :", np.__version__)

x = torch.tensor([1, 2, 3])
print(x * 10)
```

Résultat attendu :

```text
PyTorch : 1.12.1+cu102
TensorFlow : 2.11.0
NumPy : 1.23.5
tensor([10, 20, 30])
```

Les notebooks enregistrés dans `/workspace` sont également disponibles dans le dossier `src/` de l'ordinateur.

### 7.3. Arrêter Jupyter

Dans le terminal qui exécute Jupyter :

```text
Ctrl + C
```

Cela arrête le serveur Jupyter, mais pas le conteneur Docker.

## 8. Partage du code avec Docker

Le fichier `docker-compose.yml` contient un volume partagé :

```yaml
volumes:
  - ./src:/workspace
```

Ce volume associe :

- `./src` : dossier situé sur l'ordinateur ;
- `/workspace` : dossier accessible dans le conteneur.

Ainsi, le code peut être écrit avec un éditeur installé sur l'ordinateur, puis exécuté dans Docker.

### Exemple

Créer le fichier `src/test_volume.py` :

```python
print("Bonjour depuis mon ordinateur Ubuntu !")
print("Ce fichier est exécuté dans Docker !")
```

Puis exécuter :

```bash
docker compose exec dev python test_volume.py
```

Résultat attendu :

```text
Bonjour depuis mon ordinateur Ubuntu !
Ce fichier est exécuté dans Docker !
```

Cela démontre que le code présent sur l'ordinateur est accessible dans le conteneur.

Les modifications effectuées dans `src/` sont immédiatement visibles dans Docker.

Il n'est donc pas nécessaire de reconstruire l'image après chaque modification du code Python.

## 9. Compatibilité PyTorch

Lors des premiers tests, une erreur concernant `libtorch_cpu.so` empêchait l'importation de PyTorch :

```text
ImportError: libtorch_cpu.so: cannot enable executable stack
```

Le problème a été corrigé avec `patchelf`, en supprimant l'indicateur de pile exécutable de cette bibliothèque.

Le Dockerfile doit intégrer ce correctif afin qu'il soit appliqué automatiquement lors de la reconstruction de l'image :

```dockerfile
RUN pip install --no-cache-dir patchelf && \
    patchelf --clear-execstack \
    /usr/local/lib/python3.10/site-packages/torch/lib/libtorch_cpu.so
```

Des avertissements liés à CUDA ou TensorRT peuvent apparaître lors du chargement de TensorFlow.

Ils ne sont pas bloquants pour une utilisation sur CPU.

## 10. Arrêter et redémarrer l'environnement

### Arrêter les conteneurs

```bash
docker compose down
```

### Redémarrer les conteneurs

```bash
docker compose up -d
```

### Reconstruire l'image

Après modification du Dockerfile ou de `requirements.txt` :

```bash
docker compose up -d --build
```

### Vérifier les conteneurs

```bash
docker compose ps
```

### Consulter les logs

```bash
docker compose logs
```

## 11. Reproductibilité et travail de groupe

Tous les fichiers nécessaires à la reconstruction de l'environnement doivent être conservés dans un dépôt Git partagé.

Chaque membre du groupe doit pouvoir :

1. Cloner le dépôt Git.
2. Construire l'image avec Docker Compose.
3. Exécuter `main.py`.
4. Lancer Jupyter Notebook.
5. Modifier le code dans `src/`.
6. Exécuter ce code dans le conteneur.

Le but est d'obtenir un environnement reproductible, utilisable sur différents ordinateurs sans installation locale des bibliothèques Python.

### Procédure de vérification

Sur un autre ordinateur équipé de Docker :

```bash
git clone <URL_DU_DEPOT>
cd <DOSSIER_DU_PROJET>
docker compose up -d --build
docker compose exec dev python main.py
```

Si le programme s'exécute correctement, l'environnement a été reproduit avec succès.

Cette vérification doit être réalisée par au moins un autre membre du groupe avant de considérer la reproductibilité comme validée.

## 12. Références

- TP Microservices with Docker — CY Tech, ING3-HPDA, 2026–2027.
- Document `ai4industry-prerequis-informatiques.pdf`.
- Documentation officielle Docker : https://docs.docker.com/
- Documentation officielle Jupyter : https://docs.jupyter.org/

## 13. Auteurs

Projet réalisé dans le cadre du TP de Cloud for Data Analytics — CY Tech.

**Membres du groupe :** Antoine, Nathan, Thierry, Alexis et Juan
