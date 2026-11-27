# Image de base
FROM python:3.10-slim

# Répertoire de travail
WORKDIR /workspace

# Copier les dépendances
COPY requirements.txt .

# Installer les bibliothèques
RUN pip install --no-cache-dir -r requirements.txt

# Corriger le problème de pile exécutable de PyTorch
RUN pip install --no-cache-dir patchelf && \
    patchelf --clear-execstack \
    /usr/local/lib/python3.10/site-packages/torch/lib/libtorch_cpu.so

# Copier le code source
COPY src/ .

# Commande par défaut
CMD ["python", "main.py"]
