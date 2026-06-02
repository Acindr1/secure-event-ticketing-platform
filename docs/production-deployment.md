# Production Deployment Guide (Kubernetes)

This guide deploys the Secure Event Ticketing Platform to a Kubernetes cluster.
Examples use **minikube**, but the manifests are vanilla Kubernetes and work on any
conformant cluster (OpenShift: replace the Ingress with a Route).

## 1. Cluster prerequisites

NetworkPolicies require a CNI that enforces them (Calico). Start minikube with:

```bash
minikube start --cni=calico --memory=4096 --cpus=4
minikube addons enable ingress          # nginx ingress controller
```

Verify the ingress namespace carries the expected label (used by the NetworkPolicy):
```bash
kubectl get ns ingress-nginx --show-labels   # expect kubernetes.io/metadata.name=ingress-nginx
```

## 2. Build images into the cluster

The manifests reference local image tags (`ticketing-*:local`, `imagePullPolicy: IfNotPresent`).
Build them straight into minikube's runtime:

```bash
minikube image build -t ticketing-api:local ./api
minikube image build -t ticketing-worker:local ./worker
minikube image build -t ticketing-frontend:local ./frontend
```

> In real production the images come from GHCR (built and pushed by CI). Point the
> Deployments at them after deploying, e.g.:
> ```bash
> kubectl -n ticketing set image deploy/api api=ghcr.io/OWNER/ticketing-api:<tag>
> kubectl -n ticketing set image deploy/worker worker=ghcr.io/OWNER/ticketing-worker:<tag>
> kubectl -n ticketing set image deploy/frontend frontend=ghcr.io/OWNER/ticketing-frontend:<tag>
> ```

## 3. Provide the database secret (production)

For a real environment do **not** use the committed placeholder Secret. Create it
out-of-band before deploying:

```bash
kubectl create namespace ticketing
kubectl -n ticketing create secret generic ticketing-secret \
  --from-literal=POSTGRES_PASSWORD="$(openssl rand -base64 24)"
```
Then skip applying `20-secret.yaml` (or delete it) so it does not overwrite the real one.

## 4. Deploy

```bash
kubectl apply -f k8s/
kubectl -n ticketing get pods -w
```
Wait until all pods are `Running`/`Ready`. Expected: `postgres` (1), `redis` (1),
`api` (2), `worker` (1), `frontend` (2).

## 5. Access the application

```bash
echo "$(minikube ip) ticketing.local" | sudo tee -a /etc/hosts
```
Open <http://ticketing.local>. API directly: <http://ticketing.local/api/healthz>.

## 6. Rolling update & rollback (zero downtime)

```bash
# Build a new version and roll it out
minikube image build -t ticketing-api:v2 ./api
kubectl -n ticketing set image deploy/api api=ticketing-api:v2
kubectl -n ticketing rollout status deploy/api      # RollingUpdate: maxUnavailable=0

# Inspect history and roll back if needed
kubectl -n ticketing rollout history deploy/api
kubectl -n ticketing rollout undo deploy/api
```

## 7. Scaling

```bash
kubectl -n ticketing scale deploy/api --replicas=4
```

## 8. Security controls in this deployment

| Control                 | Where                                                        |
|-------------------------|--------------------------------------------------------------|
| No hardcoded secrets    | `20-secret.yaml` / imperative Secret; app reads from env     |
| Config/secret split     | `10-configmap.yaml` + `ticketing-secret`                     |
| Liveness/readiness      | All services (httpGet for api/frontend, exec for db/worker)  |
| Resource requests/limits| Every container                                              |
| Least privilege         | `ticketing-app` SA, token automount disabled; read-only RBAC |
| Network segmentation    | `95-networkpolicy.yaml` (default-deny + explicit allows)     |
| Non-root containers     | runAsNonRoot / image USER node (uid 1000), postgres/redis uid 999 |
| Image scanning          | Trivy gate in CI before push (see security report)           |

## 9. Teardown

```bash
kubectl delete -f k8s/
```
