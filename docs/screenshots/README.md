# Vodič za slike u dokumentaciji

Dokument `Dokumentacija.docx` ima **14 označenih mjesta** (`[ OVDJE UMETNI SLIKU N ]`)
i ispod svakog piše kako ga snimiti. Ovdje je sve na jednom mjestu. Spremi slike i
ovdje (npr. `slika-1.png`) te ih u Wordu ubaci na odgovarajuće mjesto
(`Insert → Pictures`), pa obriši crveni placeholder i sivi redak s uputom.

> Terminalske naredbe pokreni u WSL-u: otvori **Ubuntu** i utipkaj `wsl -u root` nije
> potrebno — samo otvori Ubuntu terminal. Projekt je u
> `/mnt/c/Users/Alen/Desktop/DevOPS/secure-event-ticketing`. Za K8s prvo:
> `export KUBECONFIG=/root/.kube/config` (kao root: `wsl -d Ubuntu -u root`).
> Snimanje dijela ekrana na Windowsu: **Win + Shift + S**.

| Slika | Što prikazuje | Kako doći do nje |
|------:|---------------|------------------|
| 1 | Aplikacija u radu (kupnja karte) | Preglednik: `http://localhost:3000` → odaberi event → **Purchase**; snimi karticu s JSON odgovorom |
| 2 | Containerfile API-ja (multi-stage, non-root) | Otvori `api/Containerfile` u editoru (ili `cat api/Containerfile`) i snimi |
| 3 | Minimalna slika + non-root korisnik | `podman images \| grep ticketing` i `podman run --rm ticketing-api:local id` (uid=1000 node) |
| 4 | Trivy: 0 HIGH/CRITICAL na slici | `trivy image --severity HIGH,CRITICAL ticketing-api:local` (ili otvori `docs/security/trivy-api.txt`) |
| 5 | Compose stack radi (5 servisa) | `cd .../secure-event-ticketing && podman ps` |
| 6 | Uspješan CI/CD pipeline | GitHub → **Actions** → zadnje (zeleno) izvođenje |
| 7 | Objavljene slike u GHCR | GitHub → profil → **Packages** → `ticketing-api/worker/frontend` |
| 8 | Tajne nisu u repou | GitHub: prikaži da postoji `.env.example` ali ne `.env`, te `.gitignore` koji sadrži `.env` |
| 9 | Runbook na GitHubu | GitHub: otvori `docs/runbook.md` |
| 10 | K8s podovi Running/Ready | `kubectl -n ticketing get pods` |
| 11 | Probe + resource limiti | `kubectl -n ticketing describe deploy api \| grep -A3 -E "Liveness\|Readiness\|Limits\|Requests"` |
| 12 | Vanjski pristup kroz Ingress | `kubectl -n ticketing get ingress` + `curl -H "Host: ticketing.local" http://$(minikube ip):<nodeport>/api/healthz` |
| 13 | Secret + ServiceAccount + NetworkPolicy | `kubectl -n ticketing get secret,serviceaccount,networkpolicy` |
| 14 | Rolling update + rollback | `kubectl -n ticketing set image deploy/api api=ticketing-api:v2` → `... rollout status deploy/api` → `... rollout history deploy/api` → `... rollout undo deploy/api` |

## Napomena
- Slike 1, 5, 10–14 mogu se snimiti dok stack i minikube rade (trenutno su pokrenuti).
- Slike 6, 7, 8, 9 snimaju se na GitHub stranici repozitorija.
- Za nodeport u Slici 12: `kubectl -n ingress-nginx get svc ingress-nginx-controller -o jsonpath='{.spec.ports[?(@.port==80)].nodePort}'`.
