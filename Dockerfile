# Image de base officielle sur Docker Hub avec Python 3.7
FROM python:3.7-bullseye

# Évite la création de fichiers .pyc et force l'affichage des logs en temps réel
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Définition du répertoire de travail dans le conteneur
WORKDIR /workspace

# Copie et installation des bibliothèques Python
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r /tmp/requirements.txt

# Exposition du port par défaut de Jupyter Notebook
EXPOSE 8888

# Commande par défaut : lancer Jupyter Notebook accessible depuis l'hôte
CMD ["jupyter", "notebook", "--ip=0.0.0.0", "--port=8888", "--no-browser", "--allow-root", "--NotebookApp.token=''"]