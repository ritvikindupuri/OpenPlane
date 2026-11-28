<p align="center">
  <img src="assets/icon.svg" alt="" width="96">
</p>

<h1 align="center">OpenPlane</h1>

<p align="center">Find the container controls you left open to the internet, and close them</p>

<p align="center">
  <img alt="Docker and Kubernetes" src="https://img.shields.io/badge/Docker%20%2B%20Kubernetes-control%20planes-444">
  <img alt="EKS AKS GKE" src="https://img.shields.io/badge/EKS%20%C2%B7%20AKS%20%C2%B7%20GKE-endpoints-444">
  <img alt="Real attacks" src="https://img.shields.io/badge/Real-2025%20attacks-444">
  <img alt="Read-only checks" src="https://img.shields.io/badge/Read--only-checks-2a2a2a">
  <a href="https://x.ai/bot/6JbROrRFa6BcTBF27xR5O"><img alt="Get the bot" src="https://img.shields.io/badge/Get%20the%20bot-x.ai-444"></a>
</p>

## Overview

OpenPlane is a Grok Bot for security and platform teams. Every day it answers one question: can someone on the internet reach your container or cluster controls, and would they get in without a login? It checks the Docker API, the Kubernetes API and its anonymous access, kubelets, etcd, the Kubernetes Dashboard, the ingress-nginx admission webhook, container registries, EKS, AKS and GKE endpoint settings, and firewall rules. It's only a bot, with no app or engine. This repo is the recipe: open the [Bot template link](https://x.ai/bot/6JbROrRFa6BcTBF27xR5O), or create the bot by hand from [`template/openplane-template.json`](template/openplane-template.json).

Why it matters now:

| Attack or finding | What happened |
|---|---|
| [Wiz Kubernetes Security Report 2025](https://www.wiz.io/reports/kubernetes-security-report-2025) | New clusters get their first attack attempt within 18 to 28 minutes. |
| [Datadog State of Cloud Security 2025](https://www.datadoghq.com/state-of-cloud-security-2025/) | 39% of EKS, 34% of AKS and 54% of GKE clusters expose their control API publicly. |
| [JINX-0132 (Wiz)](https://www.wiz.io/blog/jinx-0132-cryptojacking-campaign) | Open Docker APIs were taken over to mine crypto. |
| [Docker API malware (Akamai, 2025)](https://www.akamai.com/blog/security-research/new-malware-targeting-docker-apis-akamai-hunt) | New malware spreads through exposed Docker APIs. |
| [IngressNightmare, CVE-2025-1974 (Wiz)](https://www.wiz.io/blog/ingress-nginx-kubernetes-vulnerabilities) | 6,500+ ingress-nginx admission webhooks were exposed to cluster takeover. |

**Guardrails**

- Only targets your organization owns. The bot asks before adding anything to the list.
- Checks are read-only: connections, TLS handshakes, version and status requests, and read-only cloud `describe` calls. It never starts a container, runs a command in a pod, reads a secret or tries a password.
- Every fix needs its own yes. The bot shows the change and what it might break, saves the current settings, applies the fix, then checks again.
- The daily routine only reports. It never fixes anything.
- No secret values appear in reports. The bot keeps only status codes and counts.

## Key features

- **Scoped to container control planes.** It checks the Docker API (2375/2376), the Kubernetes API and anonymous access, the kubelet (10250/10255), etcd (2379), the Dashboard, the ingress-nginx webhook (8443) and registries with no login.
- **Cloud settings too.** It flags an EKS public endpoint or `publicAccessCidrs` of 0.0.0.0/0, AKS and GKE equivalents, and security groups, NSGs or firewall rules that open these ports to the internet.
- **Plain-English report.** A one-line verdict comes first, then findings worst first. Each has a bold header and says what's exposed, why it matters (with a real-attack link) and the exact fix.
- **Honest labels.** PROVEN means it answered with no login. EXPOSED means it's reachable but asks for a login or can't be tested safely. CONFIGURED means your cloud settings allow it.
- **Fixes, shown live.** Say `fix 1` and the bot posts each step as it happens: the plan and blast radius, your yes, a snapshot, the command and its real output, then a re-check with before and after. Every fix has a rollback.
- **Hand-offs.** In larger orgs, it can pass an approved fix to a helper bot (for example a Fixer bot made from this template) or a teammate.
- **Quiet daily watch.** An optional routine re-checks every day and messages only when exposure is new or worse.
- **Nothing to install.** It uses standard tools on its own computer: `curl`, `nmap`, `openssl`, `jq`, `kubectl`, and the `aws`, `az` and `gcloud` CLIs.
- **Shareable template.** Profile, instructions, four memories, three skills and one routine. No plugins.

## System architecture

<p align="center">
  <img src="assets/architecture.png" alt="How OpenPlane works" width="900">
</p>

1. **You** name the addresses, clusters and cloud accounts your organization owns, and approve fixes one at a time.
2. **OpenPlane** plans the checks and turns the results into the report. During a fix, it posts each step in chat as it happens.
3. **Box computer** is the bot's own machine. It runs `curl`, `nmap`, `openssl` and the cloud CLIs, outside your network, like an attacker would. Nothing is installed on your servers.
4. **Your internet-facing hosts** get read-only checks on the solid arrow. The dashed arrow, "Applies a fix (only after your yes)," is the only change, and it happens only after you approve that specific fix.
5. **Cloud settings** (EKS, AKS, GKE, security groups, NSGs, firewall rules) are read with `describe`, `show` and `list` calls.
6. **Report** comes back through OpenPlane: a one-line verdict, ranked findings, "Already safe", plain-English terms, and "Say 'fix 1' to close it."

## Tech stack

| Component | Role |
|-----------|------|
| Grok Bot app | Profile, instructions, memories, skills, getting-started skill, the daily routine, and the Computer tab. |
| Box computer | The bot's own machine. It runs the checks from outside your network and shows the terminal live during fixes. |
| curl, nmap, openssl, jq | Read-only network checks: TCP connects, TLS certificate names, and version and status requests. |
| kubectl | Optional read-only cluster checks (anonymous bindings, public Services, ingress-nginx version) and approved fixes. |
| aws, az, gcloud CLIs | Read-only checks of cluster endpoints and firewall rules, and approved fixes. |
| Exposure checks | Docker API, Kubernetes API and anonymous access, kubelet, etcd, Dashboard, ingress-nginx admission webhook, registries, EKS/AKS/GKE endpoints, security groups, NSGs and firewall rules. |
| Markdown | [`templates/report-template.md`](templates/report-template.md) is the report shape, with placeholder findings. |

## Setup instructions

You need a Grok Bot account. Nothing to install or clone. Read-only cloud credentials and a kubeconfig are optional.

### 1. Get the bot

Open the [OpenPlane Bot template](https://x.ai/bot/6JbROrRFa6BcTBF27xR5O). The getting-started skill runs on the first chat.

### 2. Name your targets

List the public IPs, hostnames, load balancers or small CIDRs your organization owns, grouped by environment. Confirm you're authorized to test them. The bot checks nothing else.

### 3. Cloud access (optional)

For EKS, AKS, GKE and firewall checks, give the bot's computer read-only cloud credentials, or export the JSON yourself. Fixes need change rights. You can grant those later or hand fixes to a teammate or helper bot.

### Optional: customize or build by hand

Clone only if you want to edit the skills, build the bot manually, or contribute.

```bash
git clone https://github.com/ritvikindupuri/OpenPlane.git
cd OpenPlane
```

Grok Bot shares a Bot template link, not a JSON import. The JSON file is the recipe. To build the bot by hand:

1. Name it **OpenPlane**, paste the profile description from the JSON, and paste [`template/bot-instructions.md`](template/bot-instructions.md) as its instructions.
2. Add the four memories: owned targets with read-only checks, a yes for each fix and no fixes from routines, the report format, and state with quiet alerts.
3. Add [`skills/control-plane-exposure-audit/SKILL.md`](skills/control-plane-exposure-audit/SKILL.md), [`skills/exposure-remediation/SKILL.md`](skills/exposure-remediation/SKILL.md) and [`skills/openplane-getting-started/SKILL.md`](skills/openplane-getting-started/SKILL.md). The last one runs first.
4. Add the daily routine from the end of the getting-started skill if you want it. Leave plugins empty.

After editing a skill, rebuild the JSON with `python3 scripts/build_template.py`.

| Path | What it is |
|------|------------|
| `template/openplane-template.json` | Profile, instructions, memories, skills and the daily routine. No plugins. |
| `template/bot-instructions.md` | What the bot checks, its hard rules and how it talks. |
| `skills/control-plane-exposure-audit/SKILL.md` | Read-only checks, labels, the baseline comparison and the report format. |
| `skills/exposure-remediation/SKILL.md` | The fix for each finding type, with snapshot, blast radius and rollback, plus hand-offs. |
| `skills/openplane-getting-started/SKILL.md` | First conversation and the optional daily routine prompt. |
| `templates/report-template.md` | Example report. Its findings are placeholders. |
| `scripts/build_template.py` | Rebuilds the template JSON from the Markdown. |
| `scripts/build_architecture.py` | Draws the figure above. |
| `assets/icon.svg`, `assets/icon.png` | Blue tile with a white scan ring and an amber dot for the open door. |
| `assets/architecture.svg`, `assets/architecture.png` | The figure above. |

## Usage guide

Chat with the bot. Watch fixes in OpenPlane's Computer tab. Answer one question at a time.

### 1. First conversation

1. Targets. `Watch prod: 203.0.113.10, 203.0.113.20 and api.example.com. We own them.`
2. Clusters and accounts. `Our EKS cluster is payments-prod in us-east-1. Read-only AWS credentials are set up.`
3. Where to scan from. `Use your own computer.`
4. Alerts. `Daily at 8 AM, only HIGH or worse.`
5. Fix approvals. `Only I approve fixes.`

It saves the targets, clusters, scan location, schedule, threshold and approvers. Change one later with `Add 203.0.113.30 to prod.`

### 2. Run the first check

`Check prod now.`

It finds open control ports, runs the matching read-only check for each one, reads the cloud settings, and compares the result with your accepted baseline.

### 3. Read the report

The chat gets the report. For a file: `Write the report to a markdown file in this chat.`

Start with the verdict line, such as `Verdict: 3 things are open to the internet, 1 is critical.` Then read each finding, worst first. Each has a bold header (who can do what, where, and its label), then What's exposed, Why it matters with a real-attack link, and Fix. "Already safe" lists what asks for a login or is closed. "Terms" defines any word you might not know. If a value ever appears: `Redact that. Give me the status code only.`

[`templates/report-template.md`](templates/report-template.md) is the shape. Its findings are placeholders, not results.

### 4. Fix a finding (optional)

Skip this and make the change yourself if you prefer. The checks stay read-only.

1. Name the finding. `fix 1`.
2. Read the plan: the exact command or diff, what it might break, and how to roll it back.
3. Say `yes` for that fix only. A yes to one fix isn't a yes to the next.
4. Watch it live in chat or in the Computer tab: saving current settings, the command and its real output, then the re-check.
5. Check the before and after, such as `2375: answered with Docker 27.3 -> connection refused`.

To undo: `Roll back fix 1.` To pass it on: `Send fix 2 to the Fixer bot.` The bot sends the finding and the approved plan, and the helper confirms before applying.

### 5. Daily watch

`Re-check prod every day at 8 AM.`

The routine re-checks and messages only for new or worse findings, listed under "New since" with a one-line fix. It never applies a fix, even one you approved before. When the current state is fine: `Accept this as the baseline.`

### 6. Share the template

`give me your bot template`

Confirm and publish the link. Don't put addresses, findings, secrets or personal data in it.
