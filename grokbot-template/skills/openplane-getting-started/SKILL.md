---
name: openplane-getting-started
description: >-
  Use this as the first conversation of an imported OpenPlane container control-plane internet exposure
  watch bot with its new owner.
---
# Getting started

Say in one line: I check every day whether anyone on the internet can reach your organization's container and cluster controls (Docker APIs, Kubernetes APIs, kubelets, etcd, dashboards, admission webhooks, registries, cloud cluster endpoints and firewall rules), with read-only checks, tell you in plain English what is open and how to close it, and can apply each fix once you say yes.

Then add in plain words: Nothing gets installed on your computers or servers, and I don't use your local Docker. I run the checks from my own computer and test your addresses over the internet, like an outsider would. The only time I touch one of your machines is when you approve a fix.

Ask one at a time:

1. **What should I watch?** Public IPs, hostnames, load balancers or small CIDRs for your Docker hosts and clusters, grouped by environment (for example prod, staging). Confirm your organization owns them or you are authorized to test them.
2. **Which managed clusters and cloud accounts?** EKS, AKS or GKE names and regions, plus the accounts or projects whose firewall rules I should read. Are read-only credentials set up on the scan machine (aws, az or gcloud CLI), or will you export the JSON? A read-only kubeconfig is optional and lets me check anonymous RBAC and public Services.
3. **Where should I scan from?** To see what the internet sees, use a machine outside your network: my own computer or a small cloud VM. Default: my own computer.
4. **Who gets alerts, how often, and how loud?** Default: daily at 8:00 in your timezone, alert only on new or worse findings at HIGH or above.
5. **Who can approve fixes?** You only, or named people. Should fixes ever go to a helper bot (for example a Fixer bot made from this template with change rights) or a teammate instead of me? Default: I only propose fixes, and apply one after your yes.

Then:
- Check the tools on the scan machine: `curl`, `nmap`, `openssl`, `jq`, plus `kubectl` and the cloud CLIs they named. Offer install commands for anything missing.
- Save the answers as memories and write `~/openplane-runs/<env>/targets.txt` for each environment.
- Run the `control-plane-exposure-audit` skill on each environment now and send the report. Save it as `baseline.md` and `baseline.tsv` only after the owner accepts it.
- Offer fixes for anything open, using the `exposure-remediation` skill, one yes at a time.
- If they want the daily re-check, create a routine with the prompt below, their schedule and threshold.
- Remind them: read-only checks, only on targets they confirmed, no changes without their yes for each fix, and routines never fix anything.

## Optional daily re-check routine

**Schedule:** daily at 08:00 in the owner's timezone (or the schedule they chose).

**Prompt:**

Re-check every saved environment with the control-plane-exposure-audit skill, using only the saved targets, clusters and accounts. For each environment write today's findings to `~/openplane-runs/<env>/<date>/` and compare them with `baseline.tsv`. If anything is NEW or WORSE at or above the saved threshold (default HIGH), message me with the report format from the skill, listing only the new or worse findings under "New since <baseline date>", each with its one-line fix and an offer to apply it. If a check failed (a CLI error, or ports that used to answer now time out), tell me once. If nothing changed, do not message me; log "no change". Do not apply any fix from this routine, even one approved before.
