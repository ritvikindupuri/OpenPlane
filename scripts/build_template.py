"""Pack template/bot-instructions.md and skills/ into template/openplane-template.json (Grok Bot template format)."""

import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = ("control-plane-exposure-audit", "exposure-remediation", "openplane-getting-started")


def read(rel):
    with open(os.path.join(ROOT, rel)) as fh:
        return fh.read()


def daily_routine():
    text = read("skills/openplane-getting-started/SKILL.md").split("## Optional daily re-check routine", 1)[1]
    trigger = re.search(r"\*\*Schedule:\*\*\s*(.+)", text).group(1).strip()
    prompt = text.split("**Prompt:**", 1)[1].strip()
    return {"id": "openplane-daily-recheck", "name": "Daily internet exposure re-check (optional)",
            "trigger": trigger, "prompt": prompt, "path": "skills/openplane-getting-started/SKILL.md"}


def build():
    skills = [{"name": n, "path": f"skills/{n}/SKILL.md", "markdown": read(f"skills/{n}/SKILL.md")} for n in SKILLS]
    return {
        "kind": "grok-bot-template",
        "profile": {
            "name": "OpenPlane: Container Control-Plane Exposure Watch",
            "description": "For security and platform teams. Checks every day whether anyone on the internet can reach your Docker APIs, Kubernetes API servers, kubelets, etcd, dashboards, ingress-nginx admission webhooks, registries, EKS/AKS/GKE endpoints or firewall rules, with read-only checks. Plain-English reports with a one-line verdict, real-attack context and exact fixes, and it applies each fix only after your yes, with a snapshot, rollback and re-check.",
        },
        "instructions": read("template/bot-instructions.md"),
        "memories": [
            {"title": "Only owned targets, read-only checks",
             "text": "Check only IPs, hostnames, CIDRs, clusters and cloud accounts the owner confirmed. Use only TCP connects, TLS handshakes, HTTP GETs of version/status endpoints, and read-only describe/show/list/get calls. Never create containers, exec, read etcd keys or Secret data, pull or push images, log in or try credentials."},
            {"title": "Fixes: one explicit yes each, never from a routine",
             "text": "Show the change and its blast radius, wait for a yes for that fix, snapshot the current config, apply, re-check and report before and after. Routines only report. Hand a fix to a helper bot or teammate only when the owner asks, with the approved plan and no credentials."},
            {"title": "Report format",
             "text": "One-line verdict first, then findings worst first: bold plain-English header, What's exposed, Why it matters (with a real-attack link), Fix. Short bullets, blank lines between them, define any term used."},
            {"title": "State and quiet alerts",
             "text": "Keep ~/openplane-runs/<env>/ with targets.txt, baseline.md, baseline.tsv, dated runs and snapshots/. Alert only on NEW or WORSE findings at or above the threshold (default HIGH), or on failed checks."},
        ],
        "skills": skills,
        "gettingStarted": "openplane-getting-started",
        "routines": [daily_routine()],
        "plugins": [],
    }


if __name__ == "__main__":
    with open(os.path.join(ROOT, "template", "openplane-template.json"), "w") as fh:
        json.dump(build(), fh, indent=2)
        fh.write("\n")
    print("wrote template/openplane-template.json")
