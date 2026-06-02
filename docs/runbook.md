# Incident Runbook — Secure Event Ticketing Platform

Systematic troubleshooting for the most likely delivery/runtime incidents.
General method for every incident: **Observe → Diagnose → Fix → Validate**.

## Quick triage commands

```bash
kubectl -n ticketing get pods -o wide
kubectl -n ticketing get events --sort-by=.lastTimestamp | tail -20
kubectl -n ticketing logs deploy/<name> --tail=100
kubectl -n ticketing describe pod <pod>
kubectl -n ticketing rollout status deploy/<name>
```

---

## Incident 1 — Database is down / unreachable

**Symptoms:** `api` `/readyz` returns 503; worker logs `Worker loop error`; orders
stay queued and are never persisted.

**Diagnose**
```bash
kubectl -n ticketing get pods -l app.kubernetes.io/name=postgres
kubectl -n ticketing logs deploy/postgres --tail=50
kubectl -n ticketing describe pvc postgres-data        # storage bound?
```
**Root causes & fixes**
- PVC unbound / no storage → check StorageClass; `kubectl get pvc -n ticketing`.
- Wrong password → Secret mismatch (see Incident 3).
- Pod CrashLoop → inspect logs; if data dir corrupt, restore volume from backup.

**Validate**
```bash
kubectl -n ticketing exec deploy/postgres -- pg_isready -U ticketing_user -d ticketing
curl http://ticketing.local/api/readyz     # back to {"status":"ready"}
```
> No data is lost while the DB is down: orders accumulate in the Redis queue and the
> worker drains them once PostgreSQL is healthy again.

---

## Incident 2 — Bad image tag / failing rollout

**Symptoms:** new pods `ImagePullBackOff` or `ErrImagePull`, or CrashLoopBackOff after deploy.

**Diagnose**
```bash
kubectl -n ticketing get pods
kubectl -n ticketing describe pod <pod> | grep -A5 Events
kubectl -n ticketing rollout status deploy/api
```
**Fix — roll back immediately**
```bash
kubectl -n ticketing rollout undo deploy/api
kubectl -n ticketing rollout status deploy/api
```
Because `maxUnavailable: 0`, the old ReplicaSet keeps serving while the broken one
never becomes Ready, so there is no outage. Fix the tag/registry and redeploy.

---

## Incident 3 — Invalid / missing Secret

**Symptoms:** `api`/`worker` log `password authentication failed`; `/readyz` 503.

**Diagnose**
```bash
kubectl -n ticketing get secret ticketing-secret -o jsonpath='{.data.POSTGRES_PASSWORD}' | base64 -d; echo
kubectl -n ticketing logs deploy/api --tail=30
```
**Fix**
```bash
kubectl -n ticketing create secret generic ticketing-secret \
  --from-literal=POSTGRES_PASSWORD='<correct-password>' \
  --dry-run=client -o yaml | kubectl apply -f -
kubectl -n ticketing rollout restart deploy/api deploy/worker
```
> The PostgreSQL password is set at first init. If you changed it after the volume
> was created, either reset it inside the DB or recreate the volume in non-prod.

**Validate:** `curl http://ticketing.local/api/readyz`.

---

## Incident 4 — Ingress / app not reachable

**Diagnose**
```bash
kubectl -n ticketing get ingress
kubectl get pods -n ingress-nginx
getent hosts ticketing.local        # /etc/hosts entry present?
```
**Fixes:** enable the ingress addon; add the `minikube ip` → `ticketing.local`
hosts entry; confirm the `allow-frontend-ingress` / `allow-api-ingress`
NetworkPolicies permit the ingress-nginx namespace.

---

## Incident 5 — Orders queued but never processed

**Symptoms:** `POST /tickets/purchase` returns `202 queued`, but `/tickets/orders` stays empty.

**Diagnose**
```bash
kubectl -n ticketing get pods -l app.kubernetes.io/name=worker
kubectl -n ticketing logs deploy/worker --tail=50
kubectl -n ticketing exec deploy/redis -- redis-cli LLEN ticket_orders   # backlog size
```
**Fixes:** worker crashed → check logs / restart; worker can't reach Postgres →
Incident 1/3; queue name mismatch → verify `QUEUE_NAME` in the ConfigMap.

---

## Compose (local) equivalents

```bash
podman compose ps
podman compose logs -f <service>
podman compose exec postgres pg_isready -U ticketing_user
podman compose exec redis redis-cli ping
podman compose restart <service>
```
