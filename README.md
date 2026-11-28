# OpenPlane

**A Grok Bot that watches whether your container and Kubernetes controls are open to the internet. It explains what's open in plain English and closes each one once you say yes.**

## The problem
Attackers scan the internet for open container controls all day:
- New Kubernetes clusters get their first attack attempt within 18 to 28 minutes ([Wiz Kubernetes Security Report 2025](https://www.wiz.io/reports/kubernetes-security-report-2025)).
- 39% of EKS, 34% of AKS and 54% of GKE clusters expose their control API to the internet ([Datadog State of Cloud Security 2025](https://www.datadoghq.com/state-of-cloud-security-2025/)).
- Open Docker APIs are taken over for cryptomining ([Wiz on JINX-0132](https://www.wiz.io/blog/jinx-0132-cryptojacking-campaign), [Akamai 2025](https://www.akamai.com/blog/security-research/new-malware-targeting-docker-apis-akamai-hunt)).
- IngressNightmare (CVE-2025-1974) left 6,500+ ingress-nginx admission webhooks exposed to cluster takeover ([Wiz](https://www.wiz.io/blog/ingress-nginx-kubernetes-vulnerabilities)).

## What the bot does
- **Checks, read-only:** It looks at the Docker API, the Kubernetes API and anonymous access, kubelets, etcd, the Dashboard, admission webhooks, registries, EKS/AKS/GKE endpoint settings, and firewall rules. It only checks targets your organization owns.
- **Reports in plain English:** Each report opens with a one-line verdict. Then each finding, worst first, says what's exposed, why it matters (with a real attack), and the exact fix.
- **Fixes with your yes:** It shows the change and what it might break, saves the current config, applies the fix, and re-checks to prove it's closed. Each fix needs its own yes, and routines never fix anything. Larger teams can hand an approved fix to a helper bot or a teammate.
- **Keeps watching:** An optional daily re-check alerts only when something is new or got worse.

## Use it
Import the template in [`grokbot-template/`](grokbot-template/). The bot's first conversation sets up the targets, clusters, scan location, alerts and who can approve fixes.
