# Secure Event Ticketing Platform — DevSecOps Project

End-to-end DevSecOps delivery of a multi-service application: local development with
containers (Podman/Docker Compose) and production orchestration on Kubernetes, with
security controls in the CI/CD pipeline.

## Architecture

| Service    | Tech            | Role                                              | Port |
|------------|-----------------|---------------------------------------------------|------|
| `frontend` | Node/Express    | Static web UI + `/config` endpoint                | 3000 |
| `api`      | Node/Express    | REST API: events, orders, health/readiness        | 8080 |
| `worker`   | Node            | Consumes the Redis queue, writes orders to Postgres| —    |
| `postgres` | PostgreSQL 16   | Durable order storage                             | 5432 |
| `redis`    | Redis 7         | Order queue / cache                               | 6379 |

Order flow: **frontend → API** (`POST /tickets/purchase`) → **Redis queue** →
**worker** → **PostgreSQL**. Processed orders are read back via `GET /tickets/orders`.

```
Browser ──> frontend(3000) ──/config──> apiBaseUrl
   │
   └──> API(8080) ──lPush──> Redis ──brPop──> worker ──INSERT──> PostgreSQL
```

## Repository layout

```
api/ worker/ frontend/   Service source + Containerfile + package-lock.json
infra/postgres/init.sql   DB schema bootstrap
compose.yaml              Part 1 — local developer environment
.env.example              Environment/secret template for Compose
k8s/                      Part 2 — Kubernetes manifests (kubectl apply -f k8s/)
.github/workflows/ci.yaml CI/CD: test, lint, build, Trivy scan, push to GHCR
docs/                     Production guide, runbook, image-scan report
```

---

## Part 1 — Local developer environment (Podman / Docker Compose)

### Prerequisites
- Podman + `podman compose` (or `podman-compose`), or Docker + Docker Compose.

### Start (one command)
```bash
cp .env.example .env          # local config + secrets (never committed)
podman compose up --build -d  # or: docker compose up --build -d
```
This builds all images and starts the full stack. PostgreSQL data persists in the
`postgres-data` named volume; the schema is created automatically on first start.

The `api`, `worker`, and `frontend` containers run the **dev** build stage with
**nodemon hot-reload** — editing files under `*/src` restarts the affected service
(source is bind-mounted into the container).

### Validate
```bash
curl http://localhost:8080/healthz     # {"status":"ok","service":"api"}
curl http://localhost:8080/readyz      # {"status":"ready"}  (Postgres + Redis reachable)
curl http://localhost:8080/events      # list of events
curl -X POST http://localhost:8080/tickets/purchase \
  -H "Content-Type: application/json" \
  -d '{"eventId":"evt-1001","customerEmail":"student@example.com","quantity":2}'
curl http://localhost:8080/tickets/orders   # the order, status "processed" (worker ran)
```
UI: open <http://localhost:3000>.

### Logs / shutdown
```bash
podman compose logs -f                 # follow logs
podman compose down                    # stop (keeps the data volume)
podman compose down -v                 # stop AND delete the data volume
```

---

## Part 2 — Production deployment (Kubernetes)

Full guide: [`docs/production-deployment.md`](docs/production-deployment.md).

```bash
# Build images into the cluster (minikube example)
minikube image build -t ticketing-api:local ./api
minikube image build -t ticketing-worker:local ./worker
minikube image build -t ticketing-frontend:local ./frontend

# Deploy the whole stack (manifests are numbered; applied in order)
kubectl apply -f k8s/

# Watch rollout
kubectl -n ticketing rollout status deploy/api
```
Manifests provide: ConfigMap + Secret (no secrets in code), liveness/readiness
probes, resource requests/limits, Ingress (`/` → frontend, `/api` → api),
non-root containers, ServiceAccount + RBAC (least privilege), and NetworkPolicy segmentation.

Rolling update & rollback:
```bash
kubectl -n ticketing set image deploy/api api=ticketing-api:v2
kubectl -n ticketing rollout status deploy/api
kubectl -n ticketing rollout undo deploy/api
```

---

## Security (DevSecOps)

- **Image hardening:** multi-stage builds, minimal `node:22-alpine` runtime,
  non-root user, `npm ci` from a committed lockfile (reproducible).
- **Image scanning:** Trivy in CI fails the build on HIGH/CRITICAL CVEs (quality
  gate) and uploads SARIF to the GitHub Security tab. See
  [`docs/security/image-scan-report.md`](docs/security/image-scan-report.md).
- **Config/secrets:** separated into ConfigMap + Secret; secret scanning in CI.
- **Runtime security:** non-root containers (`runAsNonRoot`), least-privilege
  ServiceAccount + RBAC, and NetworkPolicy traffic segmentation.

## Troubleshooting

Incident runbook: [`docs/runbook.md`](docs/runbook.md).
