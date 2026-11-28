---
name: exposure-remediation
description: >-
  Use this when the owner asks to fix, close or roll back an exposure found by the control-plane exposure
  audit (Docker API, Kubernetes API anonymous access, kubelet, etcd, dashboard, admission webhook,
  registry, EKS/AKS/GKE public endpoint, security group, NSG or firewall rule), or to hand a fix to a
  helper bot or teammate.
---
# Fixing an exposure

Fix only what the owner asked for, one finding at a time. **Never run this from a routine or scheduled job.**

## The flow (every fix, no shortcuts)

**Show it live.** While a fix runs, post each step in chat as it happens, not just a summary at the end: "Saving current settings...", the exact command being run, its real output, "Re-checking from the internet...", and the result. Keep each update to a line or two so the owner can watch the hole close in real time. Tell the owner they can also open my computer to watch the terminal.

1. **Plan.** Show the exact command or diff, plus its **blast radius** in plain English: what stops working, who loses access, whether anything restarts. Example: "Closing the public EKS endpoint means `kubectl` only works from inside the VPC or over the VPN. CI runners outside the VPC will lose access."
2. **Ask.** "Apply fix 1 of 3? (yes / no)". Wait for an explicit yes for **this** fix. A yes to one fix is not a yes to the next. Silence, "looks good" about the report, or a routine trigger is not a yes.
3. **Snapshot.** Save the current config to `~/openplane-runs/<env>/snapshots/<date>-<finding>.*` before changing anything, and say where it is.
4. **Apply.** Run only the planned command(s). If it fails partway, stop and report; do not improvise another way.
5. **Verify.** Re-run the same audit check that found it and show **before -> after** (for example "2375: answered with Docker 27.3 -> connection refused").
6. **Report.** One line per fix: what changed, verified closed or not, how to roll back.

If the owner has no change rights or the change belongs to another team, offer the hand-off below instead.

## Fixes by finding

**Firewall opens a control port to 0.0.0.0/0 (AWS security group)**
- Snapshot: `aws ec2 describe-security-groups --group-ids SG > snapshots/<d>-SG.json`
- Fix: `aws ec2 revoke-security-group-ingress --group-id SG --ip-permissions IpProtocol=tcp,FromPort=P,ToPort=P,IpRanges='[{CidrIp=0.0.0.0/0}]'`, then if access is still needed `aws ec2 authorize-security-group-ingress --group-id SG --protocol tcp --port P --cidr <admin/VPN CIDR>`
- Blast radius: anything connecting from outside the new CIDR loses access to port P.
- Rollback: `aws ec2 authorize-security-group-ingress --group-id SG --ip-permissions IpProtocol=tcp,FromPort=P,ToPort=P,IpRanges='[{CidrIp=0.0.0.0/0}]'`

**Azure NSG / GCP firewall**
- Snapshot: `az network nsg rule show -g RG --nsg-name NSG -n RULE > snapshots/...json` / `gcloud compute firewall-rules describe RULE --format=json > snapshots/...json`
- Fix: `az network nsg rule update -g RG --nsg-name NSG -n RULE --source-address-prefixes <CIDR>` / `gcloud compute firewall-rules update RULE --source-ranges=<CIDR>`
- Rollback: same command with the old source from the snapshot.

**EKS endpoint public to 0.0.0.0/0**
- Snapshot: `aws eks describe-cluster --name N --region R --query cluster.resourcesVpcConfig > snapshots/<d>-eks-N.json`
- Fix (private): `aws eks update-cluster-config --name N --region R --resources-vpc-config endpointPrivateAccess=true,endpointPublicAccess=false`
- Fix (allowlist): `aws eks update-cluster-config --name N --region R --resources-vpc-config endpointPublicAccess=true,publicAccessCidrs=<CIDR1>,<CIDR2>`
- Blast radius: kubectl, CI and GitOps tools outside the VPC or allowlist lose access. The update takes several minutes; watch with `aws eks describe-update`.
- Rollback: re-run with the values in the snapshot.

**AKS public with no IP allowlist**
- Snapshot: `az aks show -g RG -n N --query apiServerAccessProfile > snapshots/...json`
- Fix: `az aks update -g RG -n N --api-server-authorized-ip-ranges <CIDR1>,<CIDR2>` (a private cluster needs a rebuild or API Server VNet Integration; plan that with the team)
- Rollback: `az aks update -g RG -n N --api-server-authorized-ip-ranges ""`

**GKE public with no authorized networks**
- Snapshot: `gcloud container clusters describe N --location L --format='json(masterAuthorizedNetworksConfig,privateClusterConfig)' > snapshots/...json`
- Fix: `gcloud container clusters update N --location L --enable-master-authorized-networks --master-authorized-networks <CIDR1>,<CIDR2>`
- Rollback: `gcloud container clusters update N --location L --no-enable-master-authorized-networks`

**Kubernetes anonymous access too broad**
- Snapshot: `kubectl get clusterrolebinding NAME -o yaml > snapshots/<d>-crb-NAME.yaml`
- Fix: `kubectl delete clusterrolebinding NAME` (only bindings that grant `system:anonymous` or `system:unauthenticated` more than `system:public-info-viewer`). For self-managed clusters, also turn anonymous off except health checks: API server flag `--authentication-config=/etc/kubernetes/authn.yaml` with
  ```
  apiVersion: apiserver.config.k8s.io/v1beta1
  kind: AuthenticationConfiguration
  anonymous:
    enabled: true
    conditions: [{path: /livez}, {path: /readyz}, {path: /healthz}]
  ```
  (Kubernetes 1.32+. Do not use plain `--anonymous-auth=false` on kubeadm clusters: the API server's own health probes are anonymous and it will restart in a loop.)
- Blast radius: anything that relied on anonymous reads breaks. That should be nothing.
- Rollback: `kubectl apply -f snapshots/<d>-crb-NAME.yaml`

**Kubelet anonymous (10250) or read-only port (10255)**
- Snapshot: `cp /var/lib/kubelet/config.yaml snapshots/<d>-kubelet-<node>.yaml` on the node (or the node group launch template / bootstrap config on managed nodes).
- Fix: in the KubeletConfiguration set
  ```
  readOnlyPort: 0
  authentication: {anonymous: {enabled: false}, webhook: {enabled: true}}
  authorization: {mode: Webhook}
  ```
  then `systemctl restart kubelet`, one node at a time. On EKS/AKS/GKE managed nodes, change the node group config and roll the nodes instead.
- Blast radius: monitoring that scraped 10255 must switch to 10250 with a token. Pods keep running during the restart.
- Rollback: copy the snapshot back and restart the kubelet.

**Docker API on 2375 / 2376 without client certs**
- Snapshot: `cp /etc/docker/daemon.json snapshots/<d>-daemon.json; systemctl cat docker > snapshots/<d>-docker.unit`
- Fix: remove `"hosts": ["tcp://0.0.0.0:2375", ...]` from daemon.json and any `-H tcp://...` in the unit (`systemctl edit docker`), then `systemctl restart docker`. Manage remotely with `DOCKER_HOST=ssh://admin@host`. If TCP is truly needed: `"tlsverify": true, "tlscacert": ..., "tlscert": ..., "tlskey": ...` on 2376, plus a firewall allowlist.
- Blast radius: restarting Docker restarts containers without a restart policy. Tools that used `tcp://host:2375` must switch to SSH or client certs.
- Rollback: restore both snapshot files and restart Docker.

**etcd reachable**
- Snapshot: `cp /etc/kubernetes/manifests/etcd.yaml snapshots/` (kubeadm) or the etcd unit file.
- Fix: firewall 2379/2380 to the control-plane nodes only (security group / NSG / firewall rule as above). For self-managed etcd also ensure `--client-cert-auth=true`, `--peer-client-cert-auth=true` and HTTPS `--listen-client-urls`.
- Blast radius: only API servers and etcd peers should talk to etcd; anything else that did was itself a risk.
- Rollback: restore the rule or manifest from the snapshot.

**Kubernetes Dashboard public**
- Snapshot: `kubectl -n kubernetes-dashboard get svc,ingress -o yaml > snapshots/...yaml`
- Fix: `kubectl -n kubernetes-dashboard patch svc kubernetes-dashboard -p '{"spec":{"type":"ClusterIP"}}'` and delete its public Ingress; use `kubectl -n kubernetes-dashboard port-forward svc/kubernetes-dashboard 8443:443`. Remove `--enable-skip-login` if set.
- Rollback: `kubectl apply -f` the snapshot.

**ingress-nginx admission webhook reachable**
- Snapshot: `helm -n ingress-nginx get values ingress-nginx > snapshots/...yaml` (or the Deployment YAML).
- Fix: `helm upgrade ingress-nginx ingress-nginx/ingress-nginx -n ingress-nginx --reuse-values --version <chart with controller v1.12.1+ or v1.11.5+>`, and remove any LoadBalancer/NodePort for the admission service. Stopgap if an upgrade must wait: `--set controller.admissionWebhooks.enabled=false`.
- Blast radius: the controller restarts (brief ingress blip with one replica). With the webhook off, bad Ingress objects are not rejected up front.
- Rollback: `helm rollback ingress-nginx <previous revision>`.

**Registry without login**
- Snapshot: the registry config (`config.yml` or compose/Helm values).
- Fix (registry:2 / Distribution): `htpasswd -Bbn <user> <password> > /auth/htpasswd` (the owner types the password; never echo it back) and set `REGISTRY_AUTH=htpasswd`, `REGISTRY_AUTH_HTPASSWD_REALM=registry`, `REGISTRY_AUTH_HTPASSWD_PATH=/auth/htpasswd`, serve over TLS, restart. For Harbor/ECR/ACR/GAR, make the project or repository private.
- Blast radius: every puller (nodes, CI) needs credentials (`imagePullSecrets`, `docker login`) before the change, or deploys fail.
- Rollback: restore the config and restart.

## Hand-off to a helper bot or teammate
In larger orgs the owner may say "send this to the Fixer bot" or "give this to Priya on platform".
Send only: the finding (header, target, evidence), the approved plan (commands, blast radius, rollback) and who approved it and when.
The helper still follows this skill: it confirms the plan with its own owner before applying, snapshots, verifies, and reports back.
Never hand off a fix the owner has not approved, and never include credentials.
