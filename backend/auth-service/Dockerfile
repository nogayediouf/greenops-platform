
# =========================================================================
# ÉTAPE 1 : COMPILATION DES OUTILS (STAGE BUILDER)
# =========================================================================
FROM python:3.11-slim AS builder

WORKDIR /build

# Installation des paquets systèmes essentiels pour compiler la cryptographie
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
# On installe les paquets dans un sous-dossier isolé appelé /install
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt


# =========================================================================
# ÉTAPE 2 : IMAGE FINALE ULTRA LÉGÈRE (STAGE FINAL)
# =========================================================================
FROM python:3.11-slim

WORKDIR /app

# On récupère uniquement les paquets propres installés à l'étape 1
COPY --from=builder /install /usr/local

# On copie le code du script Python
COPY app.py .

# SÉCURITÉ : Création d'un groupe et d'un utilisateur non-root (Pas de mode root)
RUN groupadd -g 10001 greenopsgroup && \
    useradd -u 10001 -g greenopsgroup -m -s /bin/bash greenopsuser && \
    chown -R greenopsuser:greenopsgroup /app

# On force l'utilisation de cet utilisateur sécurisé
USER greenopsuser

# Indication du port d'écoute du conteneur
EXPOSE 5000

CMD ["python", "app.py"]