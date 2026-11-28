# OpenPlane Grok Bot template

A Grok Bot for security and platform teams. Every day it answers one question: **can someone on the internet reach our container or cluster controls, and would they get in without a login?** It's only a bot. There's no app to install, and it uses standard tools (`curl`, `nmap`, `openssl`, `jq`, `kubectl`, `aws`/`az`/`gcloud`).

| File | What it is |
|---|---|
| `bot-instructions.md` | The bot's job, what it checks, and its hard rules: owned targets only, read-only checks, no secrets, one yes per fix, never fixing from a routine, and hand-offs. |
| `skills/control-plane-exposure-audit/SKILL.md` | The read-only check for each service and cloud setting, the PROVEN / EXPOSED / CONFIGURED labels, the baseline comparison, and the report template. |
| `skills/exposure-remediation/SKILL.md` | The exact fix, snapshot, blast radius and rollback for each finding type. Every fix follows the same steps: plan, yes, snapshot, apply, re-check, before and after. |
| `skills/openplane-getting-started/SKILL.md` | The first conversation (targets, clusters, vantage point, alerts, fix approvers) and the optional daily re-check routine prompt. |
| `openplane-template.json` | The packed template. After editing the Markdown, rebuild it with `python3 build_template.py`. |

## What it checks
It checks the Docker API (2375/2376), the Kubernetes API and anonymous access, the kubelet (10250/10255), etcd (2379), the Kubernetes Dashboard, the ingress-nginx admission webhook (8443), registries with no login, EKS/AKS/GKE public endpoints and allowed IP ranges, and security groups, NSGs or firewall rules that open those ports to the internet.

## What a report looks like

> **Verdict: 3 things are open to the internet, 1 is critical.** I scanned 6 prod IPs from outside your network on Nov 28 at 8:00 AM EST.
>
> **1. Anyone can take over the Docker server at 203.0.113.10 (CRITICAL, proven)**
>
> - **What's exposed:** The Docker control port (2375) answers with no login. I only asked it for its version. I didn't start anything.
>
> - **Why it matters:** Anyone who finds it can take over the server. Cryptomining crews scan for exactly this ([JINX-0132](https://www.wiz.io/blog/jinx-0132-cryptojacking-campaign)).
>
> - **Fix:** Turn off the TCP listener and manage Docker over SSH. I can do this with your yes.

## Fixes
The bot can apply fixes such as revoking a security group rule, making an EKS endpoint private or limiting it to listed IPs, turning off anonymous access on the API server or kubelet, closing the Docker TCP socket, adding a registry login, or firewalling etcd. Each fix needs its own explicit yes, after the bot shows the change and what it might break. It saves the current config first so the change can be rolled back, then re-checks and shows before and after. Scheduled routines only report and never fix anything.

In larger orgs, the owner can ask it to hand an approved fix to a helper bot, such as a "Fixer" bot made from this template with change rights, or to a teammate. The helper still confirms the plan before applying it.
