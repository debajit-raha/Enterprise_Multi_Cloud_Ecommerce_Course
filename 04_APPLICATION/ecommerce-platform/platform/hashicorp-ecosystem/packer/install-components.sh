#!/usr/bin/env bash
# Packer provisioner for the isolated EC2-hosted HashiCorp comparison lab.
# Downloads official release archives, verifies pinned SHA-256 checksums and
# installs binaries plus systemd units. Run only inside an approved disposable
# Packer build with network access to releases.hashicorp.com. No secrets here.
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

install_binary() {
  local product="$1" version="$2" checksum="$3"
  local archive="$tmp_dir/${product}_${version}_linux_amd64.zip"
  curl --fail --silent --show-error --location \
    "${ARTIFACT_BASE_URL}/${product}/${version}/${product}_${version}_linux_amd64.zip" \
    --output "$archive"
  printf '%s  %s\n' "$checksum" "$archive" | sha256sum --check --status -
  unzip -q "$archive" -d "$tmp_dir/$product"
  sudo install -m 0755 "$tmp_dir/$product/$product" "/usr/local/bin/$product"
}

install_binary consul "$CONSUL_VERSION" "$CONSUL_SHA256"
install_binary boundary "$BOUNDARY_VERSION" "$BOUNDARY_SHA256"
install_binary nomad "$NOMAD_VERSION" "$NOMAD_SHA256"

sudo useradd --system --home-dir /opt/consul --shell /sbin/nologin consul 2>/dev/null || true
sudo useradd --system --home-dir /opt/boundary --shell /sbin/nologin boundary 2>/dev/null || true
sudo useradd --system --home-dir /opt/nomad --shell /sbin/nologin nomad 2>/dev/null || true
sudo install -d -m 0750 -o consul -g consul /opt/consul /etc/consul.d
sudo install -d -m 0750 -o boundary -g boundary /opt/boundary /etc/boundary.d
sudo install -d -m 0750 -o nomad -g nomad /opt/nomad /etc/nomad.d
sudo install -d -m 0750 -o root -g root /opt/hashicorp-lab

write_unit() {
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

write_unit "consul" "HashiCorp Consul server (isolated lab AMI)" "consul" "/usr/local/bin/consul" "agent -config-dir=/etc/consul.d"
write_unit "boundary-controller" "HashiCorp Boundary controller (isolated lab AMI)" "boundary" "/usr/local/bin/boundary" "server -config=/etc/boundary.d/controller.hcl"
write_unit "boundary-worker" "HashiCorp Boundary worker (isolated lab AMI)" "boundary" "/usr/local/bin/boundary" "server -config=/etc/boundary.d/worker.hcl"
write_unit "nomad" "HashiCorp Nomad agent (isolated comparison lab AMI)" "nomad" "/usr/local/bin/nomad" "agent -config-dir=/etc/nomad.d"

sudo systemctl daemon-reload
sudo systemctl disable consul boundary-controller boundary-worker nomad >/dev/null 2>&1 || true
