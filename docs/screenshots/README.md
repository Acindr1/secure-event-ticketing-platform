# Screenshotovi za dokumentaciju

Dokument `Secure-Event-Ticketing-Dokumentacija.docx` ima 8 označenih mjesta
(`[ OVDJE UMETNI SLIKU — Slika N ]`). Snimi sljedeće prizore i ubaci ih na
odgovarajuće mjesto u Wordu. Spremi i kopije ovdje (npr. `slika-1.png`).

> Sve naredbe pokreni u WSL Ubuntu terminalu kao root: `wsl -d Ubuntu -u root`

| Slika | Što snimiti | Naredba / izvor |
|------:|-------------|-----------------|
| 1 | Pokrenuti Compose stack (5 servisa, healthy) | `cd /mnt/c/Users/Alen/Desktop/DevOPS/secure-event-ticketing && podman ps` |
| 2 | Web UI — kupnja ulaznice i JSON odgovor | preglednik: `http://localhost:3000` (odaberi event, klikni Purchase) |
| 3 | API u pregledniku: zdravlje i narudžbe | `http://localhost:8080/healthz` i `http://localhost:8080/tickets/orders` |
| 4 | K8s podovi Running/Ready | `kubectl -n ticketing get pods` |
| 5 | Rolling update + rollback | `kubectl -n ticketing rollout status deploy/api` i `kubectl -n ticketing rollout history deploy/api` |
| 6 | Ingress / pristup aplikaciji | `kubectl -n ticketing get ingress` (+ `curl -H "Host: ticketing.local" http://$(minikube ip)/api/healthz`) |
| 7 | GitHub Actions pipeline (zeleno) | GitHub → kartica **Actions** → zadnje izvođenje |
| 8 | Trivy skeniranje (0 HIGH/CRITICAL) | `trivy image --severity HIGH,CRITICAL ticketing-api:local` (ili sadržaj `docs/security/trivy-*.txt`) |

## Savjet za snimanje

- Windows: `Win + Shift + S` (Snip & Sketch) za izrezivanje dijela ekrana.
- Terminal: snimi cijeli prozor da se vidi naredba i izlaz.
- U Wordu: klikni na crveni placeholder, obriši ga i `Insert → Pictures`.
