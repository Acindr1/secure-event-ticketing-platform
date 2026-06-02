#!/usr/bin/env bash
# One-time tooling bootstrap for live validation inside WSL Ubuntu 24.04.
# Installs: podman + podman-compose, kubectl, minikube, helm, trivy, jq.
# Run once:   bash scripts/wsl-bootstrap.sh
set -euo pipefail

echo "==> apt packages (podman, jq, pip)…"
sudo apt-get update -y
sudo apt-get install -y podman python3-pip jq curl uidmap slirp4netns fuse-overlayfs

echo "==> rootless podman subuid/subgid for $USER…"
if ! grep -q "^${USER}:" /etc/subuid; then
  sudo usermod --add-subuids 100000-165535 --add-subgids 100000-165535 "$USER"
fi
podman system migrate 2>/dev/null || true

echo "==> podman-compose…"
sudo apt-get install -y podman-compose || pip3 install --user --break-system-packages podman-compose

echo "==> kubectl…"
if ! command -v kubectl >/dev/null; then
  KV=$(curl -fsSL https://dl.k8s.io/release/stable.txt)
  curl -fsSLo /tmp/kubectl "https://dl.k8s.io/release/${KV}/bin/linux/amd64/kubectl"
  sudo install -m 0755 /tmp/kubectl /usr/local/bin/kubectl
fi

echo "==> minikube…"
if ! command -v minikube >/dev/null; then
  curl -fsSLo /tmp/minikube https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64
  sudo install -m 0755 /tmp/minikube /usr/local/bin/minikube
fi

echo "==> helm…"
command -v helm >/dev/null || curl -fsSL https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash

echo "==> trivy…"
if ! command -v trivy >/dev/null; then
  curl -fsSL https://raw.githubusercontent.com/aquasecurity/trivy/main/contrib/install.sh | sudo sh -s -- -b /usr/local/bin
fi

echo
echo "Versions:"
for t in podman kubectl minikube helm trivy; do
  printf '  %-9s %s\n' "$t" "$($t version 2>/dev/null | head -1 || echo missing)"
done
echo "==> Bootstrap complete."
