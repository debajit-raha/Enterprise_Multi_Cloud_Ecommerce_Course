# L03-10 — Certificate Stores, Local DNS, Proxy Settings, VPN, Firewall, Ports and Trust-Store Troubleshooting

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 03 — Developer workstation, installation and reproducible tooling
- Prerequisites: L03-01
- Code implemented by this lecture: **NONE** (workstation setup)
- Source of truth: `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv`, `tools-versions.yaml`, `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md`, official vendor documentation

## Purpose

Diagnose TLS trust, DNS, proxy, VPN, firewall and local port problems on macOS, Windows and Linux using read-only commands.

## Prerequisite check

L03-01. Complete the prerequisite checkpoints before this lecture; no cloud account is required unless an approval note explicitly says so.

## Story

A practical setup task: follow the official installer, verify the exact version, then record evidence before moving on.

## Where the analogy is not exact

The story is a teaching analogy, not a literal command. Follow the exact OS-specific commands and official installers in the steps; the matrix records candidate versions, not verified cloud results.

## Technical mapping

Blueprint Part 03 unit 10: certificate stores, local DNS, proxy settings, VPN, firewall, ports and trust-store troubleshooting.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- TLS certificate
- Trust store
- DNS
- Proxy
- VPN
- Firewall
- Port
- Loopback

## Architecture explanation

Installers and Docker pulls fail for network reasons more often than code reasons. We check DNS, proxy env vars, OS trust stores, listening ports and VPN/firewall state with read-only commands before changing anything. Never disable TLS verification or firewall globally to make a lab pass.

## Exact implementation steps

1. DNS checks:
   - macOS/Linux: `nslookup example.com`, `dig example.com +short` if installed; Windows: `Resolve-DnsName example.com`.
   - Verify localhost resolution: `ping -c 1 127.0.0.1` or `Test-NetConnection 127.0.0.1 -Port 8080`.
2. Proxy environment checks:
   - macOS/Linux: `env | grep -i proxy`; Windows PowerShell: `Get-ChildItem Env: | Where-Object Name -match proxy`.
   Do not print proxy credentials; if a proxy URL contains user:password, do not screenshot it.
3. Certificate/trust store inspection:
   - macOS: `security find-certificate -a -c "ISRG Root X1" ~/Library/Keychains/login.keychain-db` (or use Keychain Access UI: Applications > Utilities > Keychain Access > System/Login > Certificates).
   - Windows: `certutil -store Root` or `Get-ChildItem Cert:\LocalMachine\Root`.
   - Linux: `ls /usr/local/share/ca-certificates/` and `sudo update-ca-certificates --dry-run` (read-only preview).
   If corporate TLS inspection is present, ask IT for the approved root CA path; never disable verification.
4. Port checks:
   - macOS/Linux: `lsof -nP -iTCP -sTCP:LISTEN`; Windows: `Get-NetTCPConnection -State Listen`.
   - Test a local port: `nc -zv 127.0.0.1 8080` (macOS/Linux) or `Test-NetConnection 127.0.0.1 -Port 8080`.
5. Firewall/VPN check (read-only): macOS System Settings > Network > VPN/Firewall; Windows `Get-NetFirewallProfile`; Linux `sudo ufw status` or `firewall-cmd --state`. Do not change settings without instructor approval.
6. Record findings and remediation owner; no certificate bypass, no `curl -k` in reproducible commands, no disabling SELinux/firewall.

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
# macOS/Linux
nslookup example.com
env | grep -i proxy
security find-certificate -a -c "ISRG Root X1" ~/Library/Keychains/login.keychain-db
lsof -nP -iTCP -sTCP:LISTEN
# Windows PowerShell
Resolve-DnsName example.com
Get-ChildItem Env: | Where-Object Name -match proxy
certutil -store Root
Get-NetTCPConnection -State Listen
Test-NetConnection 127.0.0.1 -Port 8080
```

## Spoken narration

When a download or installer fails, the cause is often DNS, proxy, certificate trust, VPN or a busy port. In this lecture we run read-only checks on macOS, Windows and Linux. We inspect certificate stores, DNS, proxy variables, firewall state and listening ports without exposing credentials. We never disable TLS verification to make a lab work. Record the diagnosis and the owner who must fix corporate settings.

## On-screen action

- Show the official download page and exact installer.
- Show the verification command and expected version shape.

## Terminal action

- Run the OS-specific install command for your machine.
- Run the verification command captured below.

## Code action

No application code change; only tool installation/configuration files described in the steps.

## Expected output

You can identify DNS resolution, proxy variables (without exposing credentials), trust store presence, listening ports and firewall/VPN status; no settings changed.

## Pause / checkpoint

Explain why disabling TLS verification is never an acceptable fix and show a port/DNS check output.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| DNS fails | Check VPN, hosts file, DNS server, proxy; record error. |
| TLS trust error | Import approved corporate root CA via official OS tool; never use -k. |
| Port already in use | Identify process with lsof/Get-NetTCPConnection; stop only your own service. |
| Proxy issues | Check HTTPS_PROXY/NO_PROXY; do not paste credentials into notes. |

## Security and cost implications

Do not disable TLS verification, firewall, or certificate validation. Redact proxy credentials and VPN details from recordings.

## Test evidence

NOT_RUN — instructor must record actual OS output before marking recording-ready.

## Exercise

Run DNS, proxy, trust-store and port checks and write a short diagnosis without changing settings.

## Answer key

DNS resolves; proxy vars known; expected root cert present; listening ports identified; no insecure bypass used.

## Transition

L03-11 performs IDE navigation and console click-by-click setup and verifies project SDK/menu items.
