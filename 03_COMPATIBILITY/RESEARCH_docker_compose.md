# Compatibility Research — Docker Engine, Docker Desktop, Compose and Buildx

- Family: Docker / container runtime and local Compose stack
- Research date: 2026-12-15
- Status: CANDIDATE — no runtime/compatibility proof yet
- Follows: Prompt 02 (one named technology family at a time)

## Official sources checked (accessed 2026-12-15)

| Source | URL | What it establishes |
|---|---|---|
| Docker Engine 29 release notes | https://docs.docker.com/engine/release-notes/29/ | Current observed Engine release 29.10.2 (2026-12-10); API/security/known changes |
| Docker Desktop release notes | https://docs.docker.com/desktop/release-notes/ | Current observed Docker Desktop 4.102.0 (2026-12-07) |
| Docker Desktop macOS install | https://docs.docker.com/desktop/setup/install/mac-install/ | Apple silicon/Intel requirements; current + two previous major macOS; 4 GB RAM; subscription terms |
| Docker Desktop Windows install | https://docs.docker.com/desktop/setup/install/windows-install/ | WSL 2 2.1.5+, Windows 10 22H2 build 19045 / Windows 11 23H2 build 22631+, 8 GB RAM, backends |
| Docker Desktop Linux install | https://docs.docker.com/desktop/setup/install/linux/ | Ubuntu/Debian/RHEL/Fedora x86_64; KVM; QEMU 5.2+; systemd; 4 GB RAM |
| Docker Compose latest release | https://github.com/docker/compose/releases | Current observed Compose v5.8.1 (published 2026-11-27) |
| Docker Buildx latest release | https://github.com/docker/buildx/releases | Current observed Buildx v0.39.1 (published 2026-11-19) |
| Moby license | https://github.com/moby/moby/blob/master/LICENSE | Apache License 2.0 |
| Docker Compose license | https://github.com/docker/compose/blob/main/LICENSE | Apache License 2.0 |

## Candidate selection and why

| Component | Candidate | Why | Status |
|---|---|---|---|
| Docker Engine | 29.10.2 | Current 29.10 patch in official release notes; includes security fixes through 2026-12-10 | CANDIDATE |
| Docker Desktop | 4.102.0 | Current official release observed 2026-12-07; macOS/Windows/Linux desktop runtime | CANDIDATE |
| Docker Compose | v5.8.1 | Current official Compose release observed 2026-11-27; local stack orchestration | CANDIDATE |
| Docker Buildx | v0.39.1 | Current official Buildx release observed 2026-11-19; image build pipeline | CANDIDATE |

Local environment observed: Docker Desktop 4.45.0, Docker Engine/CLI 28.3.3, Compose
v2.39.2-desktop.1, Buildx v0.27.0-desktop.1 on macOS 27.2.1 arm64. These are older than the
candidate pins; no proof has been run. The local stack will remain usable for development only if
the version difference is accepted and recorded; the reproducible build must pin exact versions.

## OS prerequisites (candidate)

| OS | Architecture | Requirements from official docs | Local proof status |
|---|---|---|---|
| macOS Apple silicon | arm64 | Supported current + two previous major macOS; at least 4 GB RAM; Rosetta 2 optional for some Darwin/AMD64 tools | Local macOS 27.2.1 arm64 observed; older Docker Desktop installed; no proof |
| macOS Intel | amd64 | Same macOS support policy; at least 4 GB RAM | NOT_TESTED |
| Windows 11/10 (WSL 2) | x86_64 | WSL 2.1.5+; Windows 10 22H2 build 19045 or Windows 11 23H2 build 22631+; 8 GB RAM; virtualization; Windows Server not supported | NOT_TESTED |
| Windows ARM | arm64 (early access) | WSL 2 backend only; Linux containers; Windows containers not supported | NOT_TESTED |
| Linux (Docker Desktop) | x86_64 | Ubuntu/Debian/RHEL/Fedora; KVM; QEMU 5.2+ (or Docker VMM 4.98+); systemd; 4 GB RAM | NOT_TESTED |
| Linux (Docker Engine) | Linux x86_64/arm64 | Docker Engine install path; no Docker Desktop VM; rootless/daemon security considerations | NOT_TESTED |

## Licensing and cost notes

- Docker Desktop is free for personal use, education, non-commercial open source, and small
  businesses with fewer than 250 employees AND less than USD 10 million annual revenue; larger
  enterprises and government entities require a paid subscription. Verify the current agreement
  before any commercial course use.
- Docker Engine and Docker Compose source repositories are Apache-2.0 licensed.
- Docker Desktop may require sign-in or subscription for commercial use; do not assume "free" for
  every learner's employer. Record licence approval in `10_RESEARCH/`.

## Known constraints to record in the matrix

1. Docker Desktop for macOS uses a VM; Apple silicon and Intel images differ. Multi-architecture
   image builds need Buildx and explicit `linux/amd64` / `linux/arm64` verification.
2. Docker Desktop for Windows defaults to WSL 2; Hyper-V and Docker VMM differ. Windows containers
   are only available in all-users installation mode and Pro/Enterprise editions.
3. Docker Desktop for Linux runs a VM and uses the `desktop-linux` context; it can conflict with
   Docker Engine on port mappings if both run simultaneously.
4. Docker Engine 29.10 changed local registry/insecure-registry behaviour and Engine API source to
   OpenAPI 3.2/API 1.57. Scripts must not rely on implicit loopback insecure registries.
5. Compose v2 and v5 are different release lines; do not assume a Compose file or CLI flag behaves
   identically without a proof test. Pin the Compose binary/plugin version with Docker Desktop.
6. Docker Desktop 4.102.0 may bundle a specific Compose/Buildx/Engine version; record the versions
   reported by `docker version` after installation, not only the desktop version.
7. No socket is exposed publicly; CI must not mount `/var/run/docker.sock` into untrusted containers
   without explicit security review.

## Proof plan (not yet run)

1. Record exact `docker version`, `docker compose version`, `docker buildx version` and Desktop app
   version from the target machine before upgrade.
2. Decide whether to pin the current candidates (Engine 29.10.2, Desktop 4.102.0, Compose 5.8.1,
   Buildx 0.39.1) or accept a documented older local version for Phase A.
3. With approval, upgrade Docker Desktop in a reversible way and capture versions again.
4. Build/run a minimal multi-architecture smoke container and `docker compose config`/`up`/`down`
   for a real local service (for example PostgreSQL) with no cloud account; save output.
5. Promote to `LOCALLY_VERIFIED` only after real output is saved for the exact pinned versions.

## Blockers

- Local Docker Desktop 4.45.0 / Engine 28.3.3 / Compose 2.39.2 / Buildx 0.27.0 are older than the
  candidate pins; no upgrade or proof has been performed.
- No Docker/Compose proof container or real local service stack exists yet.
- Compose v5 compatibility with the local Compose file syntax must be tested before pinning v5.8.1.
- Docker Desktop commercial licensing must be checked per learner/organization before publishing
  the installation lesson.
