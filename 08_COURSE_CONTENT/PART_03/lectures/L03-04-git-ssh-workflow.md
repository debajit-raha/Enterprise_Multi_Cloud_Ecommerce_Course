# L03-04 — Install Git; Configure SSH Authentication/Signing, Branches, Remotes, Tags, Rebase and Conflict Recovery

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 03 — Developer workstation, installation and reproducible tooling
- Prerequisites: L03-01
- Code implemented by this lecture: **NONE** (workstation setup)
- Source of truth: `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv`, `tools-versions.yaml`, `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md`, official vendor documentation

## Purpose

Install Git on macOS, Windows and Linux; configure user identity; create SSH key for authentication and signing; practise branch, remote, tag, rebase and conflict recovery in a local synthetic repo.

## Prerequisite check

L03-01. Complete the prerequisite checkpoints before this lecture; no cloud account is required unless an approval note explicitly says so.

## Story

A practical setup task: follow the official installer, verify the exact version, then record evidence before moving on.

## Where the analogy is not exact

The story is a teaching analogy, not a literal command. Follow the exact OS-specific commands and official installers in the steps; the matrix records candidate versions, not verified cloud results.

## Technical mapping

Blueprint Part 03 unit 4: install Git, configure SSH signing/authentication, branches, remotes, tags, rebases and conflict recovery.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Git
- SSH key
- SSH signing
- Branch
- Remote
- Tag
- Rebase
- Merge conflict

## Architecture explanation

Git tracks text changes. Authentication proves who may push; SSH signing proves a commit was made by a key holder. Never commit private keys or personal tokens. Practise in a disposable folder; the real application repo is bootstrapped later.

## Exact implementation steps

1. Install Git:
   - macOS: `xcode-select --install` (or `brew install git`), verify `git --version`.
   - Windows: install Git for Windows from `https://git-scm.com/download/win`, accept defaults with **Git from command line and also from 3rd-party software**, reopen PowerShell, verify `git --version`.
   - Linux Debian/Ubuntu: `sudo apt update && sudo apt install git`, verify `git --version`.
2. Configure identity (use your own course identity, not a real secret):
   ```bash
   git config --global user.name "Your Name"
   git config --global user.email "you@example.com"
   git config --global init.defaultBranch main
   git config --global --list
   ```
3. Create an SSH key for GitHub/GitLab authentication (ed25519):
   ```bash
   ssh-keygen -t ed25519 -C "you@example.com" -f "$HOME/.ssh/id_ed25519_course"
   # optional signing key: use same key or a separate key
   ```
   Copy only the `.pub` public key to your Git hosting account; never share the private key.
4. Configure Git to use the key for signing (optional but required course skill):
   ```bash
   git config --global gpg.format ssh
   git config --global user.signingkey "$HOME/.ssh/id_ed25519_course.pub"
   git config --global commit.gpgsign true
   ```
   On Windows PowerShell use the actual path, for example `$HOME/.ssh/id_ed25519_course.pub`.
5. Practise in a disposable local repo (no remote needed):
   ```bash
   mkdir -p "$HOME/ecommerce-course/git-lab" && cd "$HOME/ecommerce-course/git-lab"
   git init
   printf "line 1\n" > file.txt
   git add file.txt && git commit -m "initial"
   git switch -c feature/demo
   printf "line 1\nfeature change\n" > file.txt && git commit -am "feature change"
   git switch main
   printf "line 1\nmain change\n" > file.txt && git commit -am "main change"
   git merge feature/demo  # observe conflict
   ```
   Resolve conflict by editing `file.txt`, then `git add file.txt && git commit`.
6. Practise tag and rebase on a clean branch:
   ```bash
   git tag v0.0.1
   git switch -c feature/rebase-demo
   printf "rebase line\n" >> file.txt && git commit -am "rebase demo"
   git switch main
   printf "main second\n" >> file.txt && git commit -am "main second"
   git switch feature/rebase-demo
   git rebase main
   git log --oneline --decorate --graph --all
   ```
7. Authentication/remote: when the real remote exists later, add `git remote add origin <ssh-url>` and use `ssh -T git@github.com` (or your host) to test key authentication. Do not create a remote in this lecture.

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
git --version
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
git config --global init.defaultBranch main
git config --global --list
ssh-keygen -t ed25519 -C "you@example.com" -f "$HOME/.ssh/id_ed25519_course"
git config --global gpg.format ssh
git config --global user.signingkey "$HOME/.ssh/id_ed25519_course.pub"
git config --global commit.gpgsign true
mkdir -p "$HOME/ecommerce-course/git-lab" && cd "$HOME/ecommerce-course/git-lab" && git init
```

## Spoken narration

We install Git and configure identity, SSH authentication and optional SSH commit signing. Then we practise branches, tags, rebase and a merge conflict in a disposable local repository. Never share your private key; only the public key goes to the hosting account. This lecture uses a synthetic lab folder, not the application repository. At the checkpoint you should show a clean log graph and explain how you resolved the conflict.

## On-screen action

- Show the official download page and exact installer.
- Show the verification command and expected version shape.

## Terminal action

- Run the OS-specific install command for your machine.
- Run the verification command captured below.

## Code action

No application code change; only tool installation/configuration files described in the steps.

## Expected output

Git version prints; global identity/config lists; public key exists; disposable repo has commits, branch, tag and conflict resolution; signed commit is created if signing key configured.

## Pause / checkpoint

Show `git config --global --list`, public key path (never private key), and `git log --show-signature` on your lab commit.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Permission denied (publickey) | Add the `.pub` key to host; run `ssh -T` with verbose `-v`; do not expose private key. |
| Signing failed | Check `gpg.format ssh`, signing key path and file permissions; Windows path quoting. |
| Rebase conflict | Resolve file, `git add`, `git rebase --continue`; use `git rebase --abort` to restart. |
| Wrong default branch | Set `init.defaultBranch main` and re-init the lab folder if needed. |

## Security and cost implications

Never commit private SSH keys, tokens or passwords. Use synthetic repo files; do not run commands against a production remote.

## Test evidence

NOT_RUN — instructor must record actual OS output before marking recording-ready.

## Exercise

Create a commit with a merged conflict and a signed commit; show the log graph.

## Answer key

Conflict commit appears after resolution; `git log --show-signature` shows a good signature if SSH signing is configured.

## Transition

L03-05 installs Docker Desktop/Engine, Buildx and Compose and verifies image inspection, volumes and networks.
