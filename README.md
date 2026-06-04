# GreenOps Platform

Plateforme SaaS pedagogique pour superviser des metriques energetiques avec une architecture microservices conteneurisee, puis migrable vers Kubernetes.

## Architecture

- Frontend React servi par Nginx
- Reverse proxy Nginx
- Auth-service Flask avec JWT, roles et limitation des tentatives via Redis
- Carbon-service Flask pour les mesures energetiques et les alertes
- PostgreSQL pour la persistance
- Redis pour le cache et les alertes temporaires
- Prometheus pour les metriques
- Grafana pour les tableaux de bord

## Lancement Docker

```bash
docker compose up --build -d
```

Acces locaux :

- Frontend direct : http://localhost:8080
- Reverse proxy : http://localhost:8099
- Auth health : http://localhost:8099/api/auth/health
- Carbon health : http://localhost:8099/api/carbon/health
- Prometheus : http://localhost:9090
- Grafana : http://localhost:3000

Identifiants de test :

- Utilisateur admin : `admin`
- Mot de passe admin : `greenops2026`
- Grafana : `admin` / valeur de `GRAFANA_ADMIN_PASSWORD`

## API principales

Inscription :

```bash
curl -X POST http://localhost:8099/api/auth/register \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"demo\",\"password\":\"demo123\",\"role\":\"user\"}"
```

Connexion :

```bash
curl -X POST http://localhost:8099/api/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"demo\",\"password\":\"demo123\"}"
```

Ajout de mesure carbone :

```bash
curl -X POST http://localhost:8099/api/carbon/add \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"demo\",\"consumption\":120}"
```

## Kubernetes

Les manifests sont dans `k8s/` et couvrent :

- Namespace
- ConfigMap et Secret
- Deployments et Services
- Ingress
- PVC pour PostgreSQL, Redis et Grafana
- Probes de readiness/liveness
- Requests/limits
- HPA
- Prometheus et Grafana

Application :

```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/
```

Verifier :

```bash
kubectl get all -n greenops
kubectl get pvc -n greenops
kubectl get hpa -n greenops
```

Pour tester l'Ingress localement, ajouter `greenops.local` vers l'adresse du cluster dans le fichier hosts.

## Demonstration resilience et scaling

Suppression d'un pod :

```bash
kubectl delete pod -n greenops -l app=auth-service
kubectl get pods -n greenops -w
```

Observation du scaling :

```bash
kubectl get hpa -n greenops -w
```

## Securite

- Les secrets applicatifs sont externalises via `.env` en Docker et `Secret` en Kubernetes.
- Les services applicatifs ne sont pas exposes publiquement dans Kubernetes.
- Les images backend utilisent un utilisateur non-root pour l'auth-service.
- Les mots de passe applicatifs sont hashes avant stockage.

Avant une mise en production, remplacer toutes les valeurs de demonstration dans `.env` et `k8s/secret.yaml`.
