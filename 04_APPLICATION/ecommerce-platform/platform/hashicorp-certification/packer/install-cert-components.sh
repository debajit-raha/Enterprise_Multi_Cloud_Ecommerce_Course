#!/usr/bin/env bash
# Reference 59 Packer provisioner for the isolated EC2-hosted certification lab.
# Downloads official release archives, verifies pinned SHA-256 checksums and
# installs binaries plus disabled-by-default systemd units. Run only inside an
# approved disposable Packer build with verified official release sources.
# No credentials or runtime configuration values belong in this script.
set -euo pipefail

: "${CONSUL_VERSION:?CONSUL_VERSION is required}"
: "${CONSUL_SHA256:?CONSUL_SHA256 is required}"
: "${BOUNDARY_VERSION:?BOUNDARY_VERSION is required}"
: "${BOUNDARY_SHA256:?BOUNDARY_SHA256 is required}"
: "${NOMAD_VERSION:?NOMAD_VERSION is required}"
: "${NOMAD_SHA256:?NOMAD_SHA256 is required}"
: "${ARTIFACT_BASE_URL:=https://releases.hashicorp.com}"

for checksum in "$CONSUL_SHA256" "$BOUNDARY_SHA256" "$NOMAD_SHA256"; do
  if [[ ! "$checksum" =~ ^[0-9a-f]{64}$ ]]; then
    echo "checksum must be 64 lowercase hex characters" >&2
    exit 1
  fi
done

if ! command -v unzip >/dev/null 2>&1; then
  sudo dnf install -y unzip
fi

tmp_dir="$(mktemp -d)"
trap 'rm -rf "$tmp_dir"' EXIT

install_cert_binary() {
  local product="$1" version="$2" checksum="$3"
  local archive="$tmp_dir/${product}_${version}_linux_amd64.zip"
  curl --fail --silent --show-error --location \
    "${ARTIFACT_BASE_URL}/${product}/${version}/${product}_${version}_linux_amd64.zip" \
    --output "$archive"
  printf '%s  %s\n' "$checksum" "$archive" | sha256sum --check --status -
  unzip -q "$archive" -d "$tmp_dir/$product"
  sudo install -m 0755 "$tmp_dir/$product/$product" "/usr/local/bin/$product"
}

install_cert_binary consul "$CONSUL_VERSION" "$CONSUL_SHA256"
install_cert_binary boundary "$BOUNDARY_VERSION" "$BOUNDARY_SHA256"
install_cert_binary nomad "$NOMAD_VERSION" "$NOMAD_SHA256"

sudo useradd --system --home-dir /var/lib/ecom-cert-consul --shell /sbin/nologin cert-consul 2>/dev/null || true
sudo useradd --system --home-dir /var/lib/ecom-cert-boundary --shell /sbin/nologin cert-boundary 2>/dev/null || true
sudo useradd --system --home-dir /var/lib/ecom-cert-nomad --shell /sbin/nologin cert-nomad 2>/dev/null || true
sudo install -d -m 0750 -o cert-consul -g cert-consul /var/lib/ecom-cert-consul /etc/ecom-cert-consul.d
sudo install -d -m 0750 -o cert-boundary -g cert-boundary /var/lib/ecom-cert-boundary /etc/ecom-cert-boundary.d
sudo install -d -m 0750 -o cert-nomad -g cert-nomad /var/lib/ecom-cert-nomad /etc/ecom-cert-nomad.d
sudo install -d -m 0750 -o root -g root /opt/hashicorp-cert-lab

write_cert_unit() {
  local name="$1" description="$2" user="$3" command="$4" config_arg="$5"
  sudo tee "/etc/systemd/system/${name}.service" >/dev/null <<UNIT
[Unit]
Description=${description}
After=network-online.target
Wants=network-online.target

[Service]
User=${user}
Group=${user}
ExecStart=${command} ${config_arg}
Restart=on-failure
RestartSec=5
LimitNOFILE=65536

[Install]
WantedBy=multi-user.target
UNIT
}

write_cert_unit "ecom-cert-consul" "HashiCorp Consul server (certification practice AMI)" "cert-consul" "/usr/local/bin/consul" "agent -config-dir=/etc/ecom-cert-consul.d"
write_cert_unit "ecom-cert-boundary-controller" "HashiCorp Boundary controller (certification practice AMI)" "cert-boundary" "/usr/local/bin/boundary" "server -config=/etc/ecom-cert-boundary.d/controller.hcl"
write_cert_unit "ecom-cert-boundary-worker" "HashiCorp Boundary worker (certification practice AMI)" "cert-boundary" "/usr/local/bin/boundary" "server -config=/etc/ecom-cert-boundary.d/worker.hcl"
write_cert_unit "ecom-cert-nomad" "HashiCorp Nomad comparison-only agent (certification practice AMI)" "cert-nomad" "/usr/local/bin/nomad" "agent -config-dir=/etc/ecom-cert-nomad.d"

sudo systemctl daemon-reload
sudo systemctl disable ecom-cert-consul ecom-cert-boundary-controller ecom-cert-boundary-worker ecom-cert-nomad >/dev/null 2>&1 || true
