# SRE Operations Platform

A hands-on advanced Flask application for learning Docker, PostgreSQL, Redis, Kubernetes and Helm.

## Features

- JWT login and role claims (admin, sre, viewer)
- Incident CRUD and severity/status lifecycle
- Service inventory
- Alert rule management and threshold evaluation
- Metric collection endpoint (CPU and memory values are synthetic; disk is container filesystem usage)
- Dashboard with summary cards and incident table
- PostgreSQL persistence and Redis dashboard caching
- Docker Compose local environment
- Helm chart with app replicas, PostgreSQL PVC, Redis, probes, resources, NodePort and optional HPA/Ingress

## 1. Run locally with Docker Compose

Requirements: Docker Engine and Docker Compose plugin.

```bash
docker compose up --build -d
docker compose ps
docker compose logs -f app
```

Open `http://localhost:5000/api/dashboard`.

Default local bootstrap login:
- Username: `admin`
- Password: `Admin123!`

Change these credentials and secrets before exposing the app outside a local lab.

Stop:
```bash
docker compose down
```

Remove local database/cache data too (destructive):
```bash
docker compose down -v
```

## 2. Test the API

```bash
# Login and save the JWT
TOKEN=$(curl -s -X POST http://localhost:5000/api/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"username":"admin","password":"Admin123!"}' | python -c 'import sys,json; print(json.load(sys.stdin)["access_token"])')

# Dashboard summary
curl -H "Authorization: Bearer $TOKEN" http://localhost:5000/api/dashboard/summary

# Create incident
curl -X POST http://localhost:5000/api/incidents \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"title":"Checkout latency elevated","description":"p95 latency above SLO","severity":"SEV2"}'

# List incidents
curl -H "Authorization: Bearer $TOKEN" http://localhost:5000/api/incidents

# Collect metrics (admin or sre)
curl -X POST -H "Authorization: Bearer $TOKEN" http://localhost:5000/api/metrics/collect

# Create alert rule (admin or sre)
curl -X POST http://localhost:5000/api/alerts \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"name":"High CPU","metric":"cpu","operator":">","threshold":80,"severity":"SEV2"}'
```

## 3. Build image

From the project root:

```bash
docker build -t sre-platform:1.0.0 .
```

For a remote registry, tag and push:
```bash
docker tag sre-platform:1.0.0 YOUR_REGISTRY/sre-platform:1.0.0
docker push YOUR_REGISTRY/sre-platform:1.0.0
```

## 4. Deploy with Helm to Minikube

The chart creates the Flask app, PostgreSQL, Redis, a PostgreSQL PVC and a NodePort service.
The default chart image is `sre-platform:1.0.0`; make it available to Minikube first.

Option A - build directly into Minikube's Docker daemon:
```bash
eval $(minikube docker-env)
docker build -t sre-platform:1.0.0 .
```

Option B - load a locally built image:
```bash
docker build -t sre-platform:1.0.0 .
minikube image load sre-platform:1.0.0
```

Install:
```bash
helm lint ./helm/sre-platform
helm template sre-lab ./helm/sre-platform
helm install sre-lab ./helm/sre-platform
kubectl get pods,pvc,svc
kubectl rollout status deployment/sre-lab-sre-platform
```

Open:
```bash
minikube service sre-lab-sre-platform --url
```
Or browse `http://MINIKUBE_IP:30050`.

## 5. Helm exercises

```bash
# Inspect chart and rendered manifests
helm show values ./helm/sre-platform
helm get manifest sre-lab
helm list

# Scale from 2 to 3 replicas
helm upgrade sre-lab ./helm/sre-platform --set replicaCount=3
kubectl get pods -l app=sre-lab-sre-platform

# Change app version/environment label for an upgrade exercise
helm upgrade sre-lab ./helm/sre-platform --set app.version=1.1.0 --set image.tag=1.0.0

# Inspect revisions and rollback
helm history sre-lab
helm rollback sre-lab 1
kubectl rollout status deployment/sre-lab-sre-platform

# Enable HPA (requires metrics-server)
helm upgrade sre-lab ./helm/sre-platform --set autoscaling.enabled=true
kubectl get hpa

# Uninstall app resources (PVC may remain depending on cluster policy)
helm uninstall sre-lab
```

## Important lab limitations

This is an advanced learning starter, not a production-certified platform:
- Metric collection is a manual API-triggered sample. CPU/memory values are synthetic, not host telemetry.
- Alert evaluation records the last-triggered timestamp; it does not yet create incidents or send notifications.
- PostgreSQL and Redis are single-replica in-chart lab workloads, not HA production services.
- Chart secrets in `values.yaml` are demonstration values. Override them securely; use a secret manager for real environments.
- `db.create_all()` bootstraps tables for the lab. Use Flask-Migrate migrations for schema changes in a team/production workflow.
- Public registration creates viewer users only. Promote a user to `sre` or `admin` through a controlled administrative process.
- Add rate limiting, CSRF protection for browser sessions, audit logging, backups, TLS, and proper secret management before production use.
