# Exposure report

> EXAMPLE SKELETON. Every address, version and count below is a placeholder (documentation IP ranges). These are not results from any real network.

**Verdict: 3 things are open to the internet, 1 is critical.** Scanned 6 prod addresses from outside the network on <date, time and zone>.

**1. Anyone can take over the Docker server at 203.0.113.10 (CRITICAL, proven)**

- **What's exposed:** EXAMPLE. The Docker control port (2375) answers with no login. I only asked it for its version (Docker 27.3). I did not start anything.

- **Why it matters:** Anyone who finds it can start a container with full access to the server. Cryptomining crews scan for this all day ([JINX-0132](https://www.wiz.io/blog/jinx-0132-cryptojacking-campaign)).

- **Fix:** Turn off the TCP listener (remove `-H tcp://0.0.0.0:2375`), manage Docker over SSH (`DOCKER_HOST=ssh://admin@host`), and block 2375 in the firewall. Say "fix 1" and I'll show the exact change first.

**2. The node agent on 198.51.100.20 answers strangers (HIGH, proven)**

- **What's exposed:** EXAMPLE. The kubelet's read-only port (10255) listed 12 pods with no login.

- **Why it matters:** Anyone can read every pod's settings, including passwords put in environment variables ([Wiz](https://www.wiz.io/reports/kubernetes-security-report-2025)).

- **Fix:** Set `readOnlyPort: 0` in the kubelet config and restart the kubelet on each node.

**3. Your EKS cluster's control API accepts any IP (HIGH, from settings)**

- **What's exposed:** EXAMPLE. `payments-prod` has a public endpoint with `publicAccessCidrs = 0.0.0.0/0`.

- **Why it matters:** 39% of EKS clusters are set up this way, and new clusters see their first attack within 18 to 28 minutes ([Datadog](https://www.datadoghq.com/state-of-cloud-security-2025/), [Wiz](https://www.wiz.io/reports/kubernetes-security-report-2025)).

- **Fix:** `aws eks update-cluster-config --name payments-prod --resources-vpc-config endpointPrivateAccess=true,endpointPublicAccess=false`, or limit `publicAccessCidrs` to your VPN.

**Already safe:** The registry asks for a login. etcd on the control plane requires a client certificate. Ports 2376, 2379 and 8443 are closed.

**Terms:** Kubelet: the agent on each server that runs the containers. EKS: Amazon's managed Kubernetes.
