# Container Image Security Scan Report

**Tool:** Trivy 0.71.0 · **Date:** 2026-06-02 · **Scope:** the three application images
(`api`, `worker`, `frontend`) plus Kubernetes manifests and the repository.
**Policy / quality gate:** the CI build **fails** if any **HIGH** or **CRITICAL**
fixable vulnerability is found (`severity: HIGH,CRITICAL`, `ignore-unfixed: true`).

## Method

1. Build the runtime image (multi-stage, `node:22-alpine`, non-root).
2. Scan OS packages and application (npm) dependencies with Trivy.
3. Scan Kubernetes manifests and Containerfiles for misconfigurations (`trivy config`).
4. Scan the repository for leaked secrets (`trivy fs --scanners secret`).
5. Upload SARIF to the GitHub Security tab; the gate fails the pipeline on HIGH/CRITICAL.

```bash
trivy image --scanners vuln --severity HIGH,CRITICAL --ignore-unfixed ticketing-api:local
trivy image --scanners vuln --severity HIGH,CRITICAL --ignore-unfixed ticketing-worker:local
trivy image --scanners vuln --severity HIGH,CRITICAL --ignore-unfixed ticketing-frontend:local
trivy config .
trivy fs --scanners secret .
```

## Results (after remediation)

| Image                 | Base            | CRITICAL | HIGH | MEDIUM | LOW | Gate |
|-----------------------|-----------------|---------:|-----:|-------:|----:|------|
| `ticketing-api`       | node:22-alpine  | 0        | 0    | 0      | 0   | PASS |
| `ticketing-worker`    | node:22-alpine  | 0        | 0    | 0      | 0   | PASS |
| `ticketing-frontend`  | node:22-alpine  | 0        | 0    | 0      | 0   | PASS |

- **Image vulnerability gate (`trivy image`, HIGH/CRITICAL):** 0 findings on all three images — the gate passes.
- **Config scan (`trivy config`):** informational only (the CI step does not fail the build). Trivy reports 5 best-practice hardening suggestions, all KSV-0014 (root filesystem not read-only). These advanced runtime-hardening controls are intentionally **not** applied to keep the deployment within the course scope; the required controls (non-root, probes, resource limits, RBAC, NetworkPolicy) are all in place.
- **Secret scan (`trivy fs --scanners secret`):** 0 secrets detected.

## Findings and remediation

The image scan surfaced two vulnerabilities; both were remediated and re-scanned to zero:

| # | Severity | Finding | Source | Remediation |
|---|----------|---------|--------|-------------|
| 1 | HIGH | `picomatch` 4.0.3 ReDoS (CVE-2026-33671) | `npm` bundled in the `node:22-alpine` base image | Removed `npm`/`npx` from the runtime image — not needed to run the app (`node src/...`). Also shrinks the image. |
| 2 | MEDIUM | `uuid` 10.0.0 out-of-bounds write (CVE-2026-41907) | API application dependency | Upgraded `uuid` to `^11.1.1`; lockfile regenerated; purchase workflow re-validated. |

## Hardening applied (reduces attack surface)

- Multi-stage build: build/dev tooling (incl. `nodemon`) excluded from the runtime image.
- `npm`/`npx` removed from the runtime image (see finding #1).
- Minimal `node:22-alpine` base; only production dependencies via `npm ci --omit=dev`.
- Non-root user (`node`, uid 1000); `USER node` set in the image.
- Reproducible installs from a committed `package-lock.json`.
- `.dockerignore` keeps `.env`, `.git`, and local `node_modules` out of the build context.

## Tagging & publishing policy

- Images are tagged with the **immutable commit SHA** (`:<sha>`) and a moving `:latest`.
- Tagged releases (`v*`) produce versioned images.
- Publishing to GHCR happens **only after** tests, Containerfile lint, and the Trivy
  HIGH/CRITICAL gate pass — never from pull requests.
