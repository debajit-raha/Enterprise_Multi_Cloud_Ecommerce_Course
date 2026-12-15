# L03-05 — Install Docker Desktop or Compatible Engine, Buildx and Compose; Inspect Images, Volumes, Networks and Run Real Container Checks

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 03 — Developer workstation, installation and reproducible tooling
- Prerequisites: L03-01
- Code implemented by this lecture: **NONE** (workstation setup)
- Source of truth: `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv`, `tools-versions.yaml`, `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md`, official vendor documentation

## Purpose

Install Docker Desktop on macOS/Windows or Docker Engine on Linux; verify Engine, Buildx and Compose; inspect images/volumes/networks and run hello-world without cloud.

## Prerequisite check

L03-01. Complete the prerequisite checkpoints before this lecture; no cloud account is required unless an approval note explicitly says so.

## Story

A practical setup task: follow the official installer, verify the exact version, then record evidence before moving on.

## Where the analogy is not exact

The story is a teaching analogy, not a literal command. Follow the exact OS-specific commands and official installers in the steps; the matrix records candidate versions, not verified cloud results.

## Technical mapping

Blueprint Part 03 unit 5: install Docker Desktop or compatible engine, Buildx, Compose, image inspection, volumes and networks.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Docker Engine
- Docker Desktop
- Compose
- Buildx
- Image
- Container
- Volume
- Network

## Architecture explanation

Docker runs containers. Docker Desktop bundles Engine, Compose and Buildx on macOS/Windows; Linux uses Docker Engine + Compose plugin. The local candidate is Desktop 4.102.0 / Engine 29.10.2 / Compose v5.8.1 / Buildx v0.39.1; local environment has older versions and proof is blocked. Pin exact versions later; no cloud needed.

## Exact implementation steps

1. macOS Apple Silicon: download `https://desktop.docker.com/mac/main/arm64/Docker.dmg`, open, drag Docker to Applications, open Docker.app, Accept terms, wait Engine running. Verify `docker --version`, `docker compose version`, `docker buildx version`.
2. Windows 11: run `wsl --version` (update with `wsl --install`/`wsl --update` if needed), download `https://desktop.docker.com/win/main/amd64/Docker%20Desktop%20Installer.exe`, run, choose WSL 2 backend, install, close, start Docker Desktop, Accept terms, wait Engine running. Verify same commands in PowerShell.
3. Linux: install Docker Engine per official `https://docs.docker.com/engine/install/` for your distribution (Ubuntu/Debian/RHEL/Fedora), install Compose plugin (`docker compose version`), ensure `docker buildx version`; add your user to docker group only if the official docs say so and document security impact.
4. Run real container checks:
   ```bash
   docker run --rm hello-world
   docker image ls
   docker volume create ecom-lab-volume
   docker volume ls
   docker network create ecom-lab-network || true
   docker network ls
   docker run --rm -v ecom-lab-volume:/data alpine:3.20 sh -c "echo hello > /data/test.txt && cat /data/test.txt"
   docker volume rm ecom-lab-volume
   docker network rm ecom-lab-network
   ```
   If alpine image pull fails, record the error; do not fake output.
5. Inspect image history and sizes: `docker image inspect hello-world` and `docker system df`.
6. Record exact versions/digests and stop. Do not start Kafka/PostgreSQL/etc yet; those wait for Compose proof and service-specific labs.

## Full code references

- 03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv
- 03_COMPATIBILITY/README.md
- tools-versions.yaml
- 08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md

No application source code is created in this lecture unless the lecture explicitly provides a complete lab script (preflight scripts are lab scripts, not application code).

## Updated new file tree and file structure

```text
~/ecommerce-course/
08_COURSE_CONTENT/PART_03/lectures/
```

## Complete commands

```bash
docker --version
docker compose version
docker buildx version
docker info --format '{{.ServerVersion}} {{.OSType}} {{.Architecture}}'
docker run --rm hello-world
docker image ls
docker volume create ecom-lab-volume
docker volume ls
docker network create ecom-lab-network
docker network ls
docker run --rm -v ecom-lab-volume:/data alpine:3.20 sh -c "echo hello > /data/test.txt && cat /data/test.txt"
docker volume rm ecom-lab-volume
docker network rm ecom-lab-network
```

## Spoken narration

In this lecture we install Docker Desktop on macOS or Windows, or Docker Engine on Linux, and verify Engine, Compose and Buildx. We run the real hello-world container, then create and remove a real volume and network, and inspect images. We do not start application services yet because their compatibility proofs are separate. Record the exact versions; the local workspace stack is older than the candidate pins, so do not call it verified without the required upgrade/proof.

## On-screen action

- Show the official download page and exact installer.
- Show the verification command and expected version shape.

## Terminal action

- Run the OS-specific install command for your machine.
- Run the verification command captured below.

## Code action

No application code change; only tool installation/configuration files described in the steps.

## Expected output

Docker, Compose and Buildx version commands print; Engine running; hello-world prints Hello from Docker!; volume/network create/list/remove succeed; alpine container writes and reads /data/test.txt.

## Pause / checkpoint

Show `docker version`, `docker compose version`, `docker buildx version` and hello-world output; record actual versions versus candidates.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Docker engine not running | Open Docker Desktop and wait for Engine running; retry. |
| WSL error on Windows | Update WSL to 2.1.5+; restart Windows. |
| Permission denied on Linux | Check docker group/socket per official docs; do not run untrusted containers as root. |
| Image pull blocked | Check proxy/DNS/certificate from L03-10; mark BLOCKED if unresolved. |
| Port conflicts later | Stop other containers/services before Compose labs. |

## Security and cost implications

Docker Desktop licence rules apply; do not expose Docker socket publicly; never mount `/var/run/docker.sock` into untrusted containers; remove lab volume/network after test.

## Test evidence

NOT_RUN — instructor must record actual OS output before marking recording-ready.

## Exercise

Create a named volume and network, run one busybox/alpine command using the volume, inspect and remove both.

## Answer key

Use `docker volume create`, `docker run --rm -v <vol>:/data alpine:3.20 ...`, then `docker volume rm` and `docker network rm`.

## Transition

L03-06 installs Node.js pinned with a version manager for infrastructure/frontend tooling.
