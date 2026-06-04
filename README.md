# GreenOps Platform

GreenOps Platform est une plateforme SaaS pedagogique construite pour le module Docker et Kubernetes. Elle permet de superviser des metriques energetiques, d'enregistrer des donnees de consommation, de declencher des alertes et d'observer l'etat des services via Prometheus et Grafana.

Le projet respecte une architecture microservices conteneurisee avec une phase Docker Compose et une migration Kubernetes.

## Sommaire

1. Objectif du projet
2. Architecture globale
3. Technologies utilisees
4. Structure du depot
5. Prerequis
6. Configuration locale
7. Lancement avec Docker Compose
8. Acces aux services
9. Utilisation de l'API
10. Monitoring avec Prometheus et Grafana
11. Persistance des donnees
12. Securite
13. CI/CD GitHub Actions
14. Deploiement Kubernetes
15. Tests de resilience et scaling
16. Commandes de diagnostic
17. Nettoyage de l'environnement
18. Conformite au cahier des charges
19. Points d'amelioration possibles

## 1. Objectif du projet

Le projet consiste a concevoir une plateforme nommee GreenOps Platform reposant sur une architecture microservices moderne.

Elle doit demontrer :

- la conteneurisation des services avec Docker ;
- l'orchestration locale avec Docker Compose ;
- l'utilisation de PostgreSQL pour la persistance ;
- l'utilisation de Redis comme cache et stockage temporaire ;
- la mise en place d'un reverse proxy Nginx ;
- l'exposition de metriques applicatives vers Prometheus ;
- la visualisation via Grafana ;
- la migration vers Kubernetes ;
- la securisation de la configuration avec variables d'environnement, ConfigMaps et Secrets ;
- la resilience via probes, replicas et Horizontal Pod Autoscaler.

## 2. Architecture globale

```mermaid
flowchart LR
    User["Utilisateur"] --> RP["Nginx Reverse Proxy :8099"]
    RP --> FE["Frontend React / Nginx"]
    RP --> AUTH["Auth Service Flask"]
    RP --> CARBON["Carbon Service Flask"]
    AUTH --> PG["PostgreSQL"]
    AUTH --> REDIS["Redis"]
    CARBON --> PG
    CARBON --> REDIS
    PROM["Prometheus"] --> AUTH
    PROM --> CARBON
    GRAF["Grafana"] --> PROM
```

### Roles des composants

| Composant | Role |
| --- | --- |
| Frontend | Interface web React pour consulter les metriques et ajouter des consommations |
| Reverse proxy | Point d'entree HTTP unique, routage vers les microservices |
| Auth-service | Inscription, connexion JWT, roles applicatifs, limitation des tentatives |
| Carbon-service | Ajout de mesures energetiques, lecture des dernieres mesures, generation d'alertes |
| PostgreSQL | Stockage persistant des utilisateurs et mesures carbone |
| Redis | Cache et stockage temporaire des alertes |
| Prometheus | Collecte des metriques exposees par les services Flask |
| Grafana | Visualisation des metriques collectees |

## 3. Technologies utilisees

| Besoin | Technologie |
| --- | --- |
| Frontend | React + Vite |
| Backend | Python Flask |
| Authentification | JWT |
| Base de donnees | PostgreSQL 15 |
| Cache | Redis 7 |
| Reverse proxy | Nginx |
| Monitoring | Prometheus |
| Dashboard | Grafana |
| Conteneurisation | Docker |
| Orchestration locale | Docker Compose |
| Orchestration cluster | Kubernetes |
| CI/CD | GitHub Actions |

## 4. Structure du depot

```text
greenops-platform/
├── .github/
│   └── workflows/
│       └── ci.yml
├── backend/
│   ├── auth-service/
│   │   ├── app.py
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   └── carbon-service/
│       ├── app.py
│       ├── Dockerfile
│       └── requirements.txt
├── database/
│   └── init.sql
├── frontend/
│   ├── Dockerfile
│   ├── index.html
│   ├── package.json
│   └── src/
├── k8s/
│   ├── namespace.yaml
│   ├── configmap.yaml
│   ├── secret.yaml
│   ├── postgres.yaml
│   ├── redis.yaml
│   ├── auth-deployment.yaml
│   ├── auth-service.yaml
│   ├── backend-deployment.yaml
│   ├── backend-service.yaml
│   ├── frontend-deployment.yaml
│   ├── frontend-service.yaml
│   ├── ingress.yaml
│   ├── hpa.yaml
│   ├── prometheus.yaml
│   └── grafana.yaml
├── monitoring/
│   └── prometheus.yml
├── reverse-proxy/
│   └── nginx.conf
├── .env.example
├── .gitignore
├── docker-compose.yml
└── README.md
```

## 5. Prerequis

Installer ou activer :

- Docker Desktop ;
- Docker Compose ;
- Git ;
- kubectl pour la partie Kubernetes ;
- un cluster Kubernetes local, par exemple Docker Desktop Kubernetes, Minikube ou Kind ;
- un Ingress Controller Nginx pour tester l'Ingress.

Verifier les outils :

```bash
docker --version
docker compose version
git --version
kubectl version --client
```

## 6. Configuration locale

Le fichier `.env` contient les variables locales sensibles. Il n'est pas pousse sur GitHub.

Creer le fichier `.env` depuis l'exemple :

```bash
cp .env.example .env
```

Sous PowerShell :

```powershell
Copy-Item .env.example .env
```

Exemple de variables :

```env
JWT_SECRET_KEY=change-me
FLASK_ENV=development
POSTGRES_USER=greenuser
POSTGRES_PASSWORD=greenpass
POSTGRES_DB=greenops_db
REDIS_HOST=redis-cache
REDIS_PORT=6379
GRAFANA_ADMIN_PASSWORD=admin
```

Avant une vraie mise en production, changer toutes les valeurs par defaut.

## 7. Lancement avec Docker Compose

Depuis la racine du projet :

```bash
docker compose up --build -d
```

Verifier que tous les conteneurs sont demarres :

```bash
docker compose ps
```

Voir les logs :

```bash
docker compose logs -f
```

Voir les logs d'un service precis :

```bash
docker compose logs -f auth-service
docker compose logs -f carbon-service
docker compose logs -f reverse-proxy
```

## 8. Acces aux services

| Service | URL |
| --- | --- |
| Plateforme via reverse proxy | http://localhost:8099 |
| Frontend direct | http://localhost:8080 |
| Auth-service direct | http://localhost:5001 |
| Carbon-service direct | http://localhost:5002 |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |

Sur une autre machine du meme reseau local, remplacer `localhost` par l'IP de la machine qui execute Docker.

Exemple :

```text
http://10.9.2.87:8099
```

## 9. Utilisation de l'API

### Health checks

Auth-service :

```bash
curl http://localhost:8099/api/auth/health
```

Carbon-service :

```bash
curl http://localhost:8099/api/carbon/health
```

### Inscription utilisateur

```bash
curl -X POST http://localhost:8099/api/auth/register \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"demo\",\"password\":\"demo123\",\"role\":\"user\"}"
```

### Connexion utilisateur

```bash
curl -X POST http://localhost:8099/api/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"demo\",\"password\":\"demo123\"}"
```

Reponse attendue :

```json
{
  "message": "Connexion reussie",
  "token": "jwt-token"
}
```

### Connexion admin de demonstration

```bash
curl -X POST http://localhost:8099/api/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"admin\",\"password\":\"greenops2026\"}"
```

### Ajout d'une mesure carbone

```bash
curl -X POST http://localhost:8099/api/carbon/add \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"demo\",\"consumption\":120}"
```

Si la consommation est superieure ou egale a `100`, une alerte est ajoutee dans Redis.

### Lecture des dernieres mesures

```bash
curl http://localhost:8099/api/carbon/metrics/latest
```

### Lecture des alertes

```bash
curl http://localhost:8099/api/carbon/alerts
```

## 10. Monitoring avec Prometheus et Grafana

Les services Flask exposent automatiquement des metriques au format Prometheus grace a `prometheus-flask-exporter`.

Endpoints utiles :

```text
http://localhost:5001/metrics
http://localhost:5002/metrics
http://localhost:8099/metrics/auth
http://localhost:8099/metrics/carbon
```

Prometheus scrape les targets suivantes :

```yaml
auth-service:5000
carbon-service:5000
```

Dans Prometheus, verifier les targets :

```text
http://localhost:9090/targets
```

Grafana :

```text
http://localhost:3000
```

Identifiants par defaut :

```text
Utilisateur : admin
Mot de passe : valeur de GRAFANA_ADMIN_PASSWORD
```

Ajouter Prometheus comme data source Grafana :

```text
URL interne Docker : http://prometheus:9090
```

## 11. Persistance des donnees

Docker Compose declare des volumes nommes :

| Volume | Usage |
| --- | --- |
| postgres_data | Donnees PostgreSQL |
| redis_data | Donnees Redis append-only |
| prometheus_data | Donnees Prometheus |
| grafana_data | Configuration et dashboards Grafana |

Lister les volumes :

```bash
docker volume ls
```

Inspecter un volume :

```bash
docker volume inspect greenops-platform_postgres_data
```

## 12. Securite

Mesures implementees :

- `.env` ignore par Git ;
- `.env.example` fourni comme modele public ;
- JWT pour l'authentification ;
- mots de passe utilisateurs hashes avec Werkzeug ;
- limitation des tentatives de connexion via Redis ;
- variables sensibles externalisees ;
- Secret Kubernetes pour les donnees sensibles ;
- services Kubernetes exposes en interne via `ClusterIP` ;
- probes Kubernetes pour detecter les services non sains.

Points importants :

- ne jamais pousser un vrai `.env` ;
- changer `JWT_SECRET_KEY` avant production ;
- changer `POSTGRES_PASSWORD` avant production ;
- changer `GRAFANA_ADMIN_PASSWORD` avant production ;
- remplacer les secrets de demonstration dans `k8s/secret.yaml`.

## 13. CI/CD GitHub Actions

Le workflow est dans :

```text
.github/workflows/ci.yml
```

Il effectue :

- validation de la configuration Docker Compose ;
- build des images Docker ;
- validation des manifests Kubernetes.

Le workflow se lance a chaque `push`.

## 14. Deploiement Kubernetes

### Objets Kubernetes fournis

| Fichier | Role |
| --- | --- |
| namespace.yaml | Namespace logique `greenops` |
| configmap.yaml | Configuration non sensible |
| secret.yaml | Secrets applicatifs |
| postgres.yaml | PostgreSQL + PVC + Service |
| redis.yaml | Redis + PVC + Service |
| auth-deployment.yaml | Deployment auth-service |
| auth-service.yaml | Service auth-service |
| backend-deployment.yaml | Deployment carbon-service |
| backend-service.yaml | Service carbon-service |
| frontend-deployment.yaml | Deployment frontend |
| frontend-service.yaml | Service frontend |
| ingress.yaml | Routage HTTP externe |
| hpa.yaml | Autoscaling horizontal |
| prometheus.yaml | Prometheus Kubernetes |
| grafana.yaml | Grafana Kubernetes + PVC |

### Validation sans deployer

```bash
kubectl apply --dry-run=client -f k8s
```

### Deploiement

```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/
```

### Verification

```bash
kubectl get all -n greenops
kubectl get pvc -n greenops
kubectl get ingress -n greenops
kubectl get hpa -n greenops
```

### Acces aux services sans Ingress

Frontend :

```bash
kubectl port-forward -n greenops service/frontend 8080:80
```

Prometheus :

```bash
kubectl port-forward -n greenops service/prometheus 9090:9090
```

Grafana :

```bash
kubectl port-forward -n greenops service/grafana 3000:3000
```

### Acces avec Ingress

L'Ingress utilise le host :

```text
greenops.local
```

Ajouter une entree dans le fichier hosts de la machine :

```text
127.0.0.1 greenops.local
```

Selon le cluster local, remplacer `127.0.0.1` par l'adresse IP exposee par l'Ingress Controller.

## 15. Tests de resilience et scaling

### Test de redemarrage automatique

Supprimer un pod auth-service :

```bash
kubectl delete pod -n greenops -l app=auth-service
```

Observer Kubernetes recreer les pods :

```bash
kubectl get pods -n greenops -w
```

### Test de scaling manuel

```bash
kubectl scale deployment auth-service -n greenops --replicas=3
kubectl get pods -n greenops -l app=auth-service
```

Revenir a 2 replicas :

```bash
kubectl scale deployment auth-service -n greenops --replicas=2
```

### Observation HPA

```bash
kubectl get hpa -n greenops -w
```

Note : pour que le HPA fonctionne completement, le cluster doit disposer de Metrics Server.

## 16. Commandes de diagnostic

### Docker

```bash
docker compose ps
docker compose logs auth-service
docker compose logs carbon-service
docker compose logs reverse-proxy
docker exec -it greenops_db psql -U greenuser -d greenops_db
docker exec -it greenops_redis redis-cli
```

### PostgreSQL

Lister les tables :

```sql
\dt
```

Voir les utilisateurs :

```sql
SELECT id, username, role, created_at FROM users;
```

Voir les mesures carbone :

```sql
SELECT * FROM carbon_data ORDER BY id DESC;
```

### Redis

Lire les alertes :

```bash
LRANGE greenops_alerts 0 20
```

### Kubernetes

```bash
kubectl describe pod -n greenops <nom-du-pod>
kubectl logs -n greenops deployment/auth-service
kubectl logs -n greenops deployment/carbon-service
kubectl describe ingress -n greenops greenops-ingress
```

## 17. Nettoyage de l'environnement

### Arreter les conteneurs sans supprimer les volumes

```bash
docker compose down
```

### Arreter et supprimer les volumes

Attention : cette commande supprime les donnees persistantes.

```bash
docker compose down -v
```

### Supprimer Kubernetes

```bash
kubectl delete namespace greenops
```

## 18. Conformite au cahier des charges

| Exigence | Statut |
| --- | --- |
| Architecture microservices | OK |
| Frontend React ou Vue | OK, React + Vite |
| PostgreSQL obligatoire | OK |
| Redis obligatoire | OK |
| Reverse proxy Nginx ou Traefik | OK, Nginx |
| Prometheus | OK |
| Grafana | OK |
| Dockerfiles par service | OK |
| Docker Compose centralise | OK |
| Reseaux Docker segmentes | OK, frontend-net et backend-net |
| Volumes persistants | OK |
| Variables d'environnement | OK |
| Authentification JWT | OK |
| Roles applicatifs | OK |
| Metriques Prometheus | OK |
| Alertes | OK, seuil critique via Redis |
| CI/CD minimal | OK |
| Kubernetes Deployments/Services | OK |
| Namespace Kubernetes | OK |
| ConfigMap/Secret | OK |
| PVC | OK |
| Ingress | OK |
| Probes | OK |
| HPA | OK |
| Documentation | OK |

## 19. Points d'amelioration possibles

Ameliorations valorisables pour aller plus loin :

- ajouter des tests unitaires Python ;
- ajouter des tests frontend ;
- provisionner automatiquement Grafana avec une data source et un dashboard ;
- ajouter un vrai systeme de logs centralises ;
- ajouter un broker RabbitMQ ou Kafka ;
- ajouter des WebSockets pour du temps reel ;
- ajouter ArgoCD pour une approche GitOps ;
- renforcer les manifests Kubernetes avec NetworkPolicies ;
- publier les images Docker dans GitHub Container Registry ;
- ajouter un environnement de staging.

## Scenario de soutenance recommande

1. Presenter l'architecture globale et le role de chaque service.
2. Lancer `docker compose ps` pour montrer les conteneurs.
3. Ouvrir le frontend sur `http://localhost:8099`.
4. Tester `/api/auth/health` et `/api/carbon/health`.
5. Ajouter une mesure carbone depuis le frontend ou via curl.
6. Montrer l'alerte generee pour une consommation critique.
7. Ouvrir Prometheus et montrer les targets.
8. Ouvrir Grafana et expliquer la source Prometheus.
9. Montrer les manifests Kubernetes.
10. Executer `kubectl apply --dry-run=client -f k8s`.
11. Expliquer les probes, replicas, PVC, Secrets et HPA.
12. Faire une demonstration de resilience avec suppression de pod si un cluster est disponible.
