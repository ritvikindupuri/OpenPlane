---
name: control-plane-exposure-audit
description: >-
  Use this when checking whether an organization's Docker APIs, Kubernetes API servers, kubelets, etcd,
  dashboards, ingress-nginx admission webhooks, registries, managed-cluster endpoints or firewall rules
  are exposed to the internet, re-checking an environment, or writing the exposure report.
---
# Control-plane exposure audit

Question: **can someone on the internet reach our container or cluster controls, and would they get in?**
Only check targets the owner confirmed. Every command below is read-only. Keep status codes and counts, never response bodies with object data.

Set `T=<host or IP>` for each target from `~/openplane-runs/<env>/targets.txt`. Use `-m 5` timeouts everywhere.

## 1. Find open control ports
```
nmap -Pn -sT --max-rate 50 --open -p 443,2375,2376,2379,2380,5000,6443,8443,10250,10255 -iL targets.txt -oG - | grep Ports
```
TCP connect only: no scripts, no version probes. If `nmap` is missing, use `curl -s -m 3 -o /dev/null -w '%{http_code}' ...` per port. Then run only the checks that match the open ports.

## 2. Network checks (from outside the network)

| Service | Command | Result -> label, severity |
|---|---|---|
| Docker API 2375 | `curl -s -m 5 http://$T:2375/version \| jq -r .Version` then `curl -s -m 5 http://$T:2375/info \| jq '{Containers,Images}'` | Version returned -> PROVEN, CRITICAL |
| Docker API 2376 | `curl -sk -m 5 https://$T:2376/version` | JSON -> PROVEN, CRITICAL (TLS but no client cert). TLS alert "certificate required" -> EXPOSED, LOW |
| K8s API version | `curl -sk -m 5 https://$T:6443/version \| jq -r .gitVersion` (also 443) | Version -> PROVEN, LOW. 401 -> anonymous off; still EXPOSED, MEDIUM (endpoint public) |
| K8s API discovery | `curl -sk -m 5 -o /dev/null -w '%{http_code}' https://$T:6443/api` | 200 -> PROVEN, MEDIUM |
| Anonymous reads | for r in namespaces pods nodes secrets: `curl -sk -m 5 -o /dev/null -w '%{http_code}' -H 'Accept: application/json;as=PartialObjectMetadataList;g=meta.k8s.io;v=v1' "https://$T:6443/api/v1/$r?limit=1"` | 200 on secrets -> PROVEN, CRITICAL. 200 on others -> PROVEN, HIGH. (Status code only; metadata-only, never Secret data) |
| Kubelet 10250 | `curl -sk -m 5 -o /dev/null -w '%{http_code}' https://$T:10250/pods` | 200 -> PROVEN, CRITICAL. 401/403 -> EXPOSED, LOW |
| Kubelet 10255 | `curl -s -m 5 http://$T:10255/pods \| jq '.items \| length'` | A number -> PROVEN, HIGH |
| etcd 2379 | `curl -s -m 5 http://$T:2379/version`, then `curl -sk -m 5 https://$T:2379/version` | JSON -> PROVEN, CRITICAL. "certificate required" -> EXPOSED, MEDIUM |
| Dashboard | `curl -sk -m 5 https://$T/ \| grep -io 'kubernetes dashboard'` (also any NodePort found) | Match -> EXPOSED, HIGH |
| Admission webhook 8443 | `openssl s_client -connect $T:8443 -servername $T </dev/null 2>/dev/null \| openssl x509 -noout -subject -ext subjectAltName` | Name contains `ingress-nginx` or `-admission` -> EXPOSED, CRITICAL. Send it nothing else |
| Registry | `curl -sk -m 5 -D - -o /dev/null https://$T/v2/` (or `http://$T:5000/v2/`) | 200 with `Docker-Distribution-Api-Version` -> PROVEN, HIGH; count with `/v2/_catalog?n=100 \| jq '.repositories \| length'`. 401 -> safe |

## 3. Cloud and cluster settings (read-only credentials on the scan machine)
- **EKS:** `aws eks describe-cluster --name N --region R --query 'cluster.resourcesVpcConfig.{public:endpointPublicAccess,private:endpointPrivateAccess,cidrs:publicAccessCidrs}'`. Public with `0.0.0.0/0` -> CONFIGURED, HIGH. Public with a short CIDR list -> CONFIGURED, LOW.
- **AKS:** `az aks show -g RG -n N --query apiServerAccessProfile`. Not private and no `authorizedIpRanges` -> CONFIGURED, HIGH.
- **GKE:** `gcloud container clusters describe N --location L --format='json(privateClusterConfig,masterAuthorizedNetworksConfig)'`. No private endpoint and authorized networks off or containing 0.0.0.0/0 -> CONFIGURED, HIGH.
- **AWS security groups:** `aws ec2 describe-security-groups --region R --filters Name=ip-permission.cidr,Values=0.0.0.0/0 --query 'SecurityGroups[].{id:GroupId,name:GroupName,rules:IpPermissions[].{p:IpProtocol,from:FromPort,to:ToPort}}'` (repeat with `Name=ip-permission.ipv6-cidr,Values=::/0`). A rule covering 2375, 2379, 2380, 10250 or 10255, or protocol `-1` -> CONFIGURED, HIGH. Covering 2376, 5000, 6443 or 8443 -> CONFIGURED, MEDIUM.
- **Azure NSGs:** `az network nsg list --query "[].{nsg:name,rg:resourceGroup,rules:securityRules[?access=='Allow' && direction=='Inbound' && (sourceAddressPrefix=='*' || sourceAddressPrefix=='Internet' || sourceAddressPrefix=='0.0.0.0/0')].{name:name,ports:destinationPortRange}}"`. Same port rules.
- **GCP firewall:** `gcloud compute firewall-rules list --filter="direction=INGRESS AND sourceRanges:0.0.0.0/0 AND disabled=false" --format='table(name,network,allowed[].map().firewall_rule().list())'`. Same port rules.
- **Inside the cluster (if the owner gave a read-only kubeconfig):**
  - `kubectl get clusterrolebindings,rolebindings -A -o json | jq -r '.items[] | select(any(.subjects[]?; .name=="system:anonymous" or .name=="system:unauthenticated")) | "\(.metadata.name) -> \(.roleRef.name)"'` (anything beyond `system:public-info-viewer` -> CONFIGURED, HIGH)
  - `kubectl get svc -A -o wide | grep -Ei 'LoadBalancer|NodePort' | grep -Ei 'dashboard|admission|registry'` (dashboard, admission webhook or registry on a public Service -> CONFIGURED, HIGH)
  - `kubectl get deploy -A -o jsonpath='{range .items[*]}{.spec.template.spec.containers[*].image}{"\n"}{end}' | grep ingress-nginx/controller` (older than v1.12.1 / v1.11.5 raises the admission finding to "vulnerable to IngressNightmare")

## 4. Compare with the baseline
Write each finding as `check<TAB>target<TAB>severity<TAB>label` to `<date>/findings.tsv`, then compare with `baseline.tsv`:
NEW = key `check+target` not in the baseline. WORSE = higher severity than before. RESOLVED = in the baseline, gone now.
Scheduled runs alert only on NEW or WORSE at or above the threshold.

## 5. Write the report (always this format)

```
**Verdict: <N> things are open to the internet, <C> critical.** Scanned <targets> from <vantage> on <date, time and zone>.

**1. Anyone can take over the Docker server at 203.0.113.10 (CRITICAL, proven)**

- **What's exposed:** The Docker control port (2375) answers with no login. I checked by asking only for its version (Docker 27.3). I did not start anything.

- **Why it matters:** Anyone who finds it can start a container with full access to the server. Cryptomining crews scan for this all day ([JINX-0132](https://www.wiz.io/blog/jinx-0132-cryptojacking-campaign)).

- **Fix:** Turn off the TCP listener (remove `-H tcp://0.0.0.0:2375`), manage Docker over SSH (`DOCKER_HOST=ssh://admin@host`), and block 2375 in the firewall. I can do this for you with your yes.

**2. ...**

**Already safe:** <one line each: what asks for a login, what is private, what ports are closed>

**Terms:** <only the terms used above, one line each, e.g. "Kubelet: the agent on each server that runs the containers.">
```

Rules for the report:
- Verdict first, one line. Count findings labeled PROVEN or EXPOSED at MEDIUM or above as "open to the internet"; CONFIGURED ones as "settings allow it". If nothing is open: "**Verdict: nothing is open to the internet.**"
- Order by severity: CRITICAL, HIGH, MEDIUM, LOW. Number them.
- Bold header in plain words: who can do what, where, then (SEVERITY, proven / exposed / from settings).
- Three bullets per finding: What's exposed, Why it matters (one real-attack link from the list below), Fix (exact command or setting). Blank line between bullets and between findings.
- No jargon without a definition in "Terms". Say "the cluster's database (etcd)", not just "etcd".
- On scheduled runs, add "New since <baseline date>:" and list only NEW or WORSE findings.

## 6. Plain-English building blocks

| Finding | What's exposed | Why it matters (link) |
|---|---|---|
| Docker API open | "The Docker control port answers with no login." | Server takeover, cryptomining ([Wiz JINX-0132](https://www.wiz.io/blog/jinx-0132-cryptojacking-campaign), [Akamai](https://www.akamai.com/blog/security-research/new-malware-targeting-docker-apis-akamai-hunt)) |
| K8s API public | "The cluster's control API can be reached from the whole internet." | First attack in 18 to 28 minutes ([Wiz](https://www.wiz.io/reports/kubernetes-security-report-2025)); 34 to 54% of clusters do this ([Datadog](https://www.datadoghq.com/state-of-cloud-security-2025/)) |
| Anonymous reads / Secrets | "Anyone can list what runs in the cluster, including the names of its passwords (Secrets)." | Cluster and cloud takeover ([Wiz](https://www.wiz.io/reports/kubernetes-security-report-2025)) |
| Kubelet open | "The agent that runs containers on this server answers strangers." | Run commands in any container on the node ([Wiz](https://www.wiz.io/reports/kubernetes-security-report-2025)) |
| etcd reachable | "The cluster's database can be reached." | Every password in the cluster ([Wiz](https://www.wiz.io/reports/kubernetes-security-report-2025)) |
| Dashboard | "The cluster's admin web page is public." | Tesla's 2018 cryptojacking started here ([RedLock via Wired](https://www.wired.com/story/cryptojacking-tesla-amazon-cloud/)) |
| Admission webhook | "A cluster-internal door for checking new routes can be reached from outside." | IngressNightmare, cluster takeover ([Wiz](https://www.wiz.io/blog/ingress-nginx-kubernetes-vulnerabilities)) |
| Registry open | "Anyone can download your private container images." | Keys baked into images leak; poisoned images if pushes are open ([Datadog](https://www.datadoghq.com/state-of-cloud-security-2025/)) |
| EKS/AKS/GKE public, firewall 0.0.0.0/0 | "Your cloud settings let any IP connect to ..." | Same as the service behind it ([Datadog](https://www.datadoghq.com/state-of-cloud-security-2025/)) |

Fix wording for each finding is in the `exposure-remediation` skill. In the report, give the one-line fix and offer to apply it.

## 7. Guardrails
- If every port times out, say so once (usually a firewall dropping traffic, which is good) and confirm the vantage point.
- If a cloud CLI is missing or denied, say which check was skipped. Do not try other credentials.
