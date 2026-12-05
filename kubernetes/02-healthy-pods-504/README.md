# Lab 02: Healthy Pods, 504 Timeouts - The Lying `1/1 Running`

> **Interview prompt:** *"A Kubernetes app is healthy according to `kubectl get pods`, but users report 504 errors. Walk me through your troubleshooting flow."*

**Run it:** open the scenario on Killercoda (2-node kubeadm cluster). Three cases, each with hints and a solution.

## 60-second answer
"A 504 means a gateway connected to a backend but timed out waiting for the response, so the process hasn't crashed; the request is stalling somewhere. I find *where* by splitting the path: gateway logs for the elapsed time and whether it reached the pod, then curl the Pod IP directly from inside the cluster. Fast direct call means the proxy or network layer; slow means the app is saturated or blocked on a dependency (egress policy, DNS, DB pool, CPU throttling). Then I fix readiness so it reflects the ability to serve, not just that the process is alive."

## Investigation order
| # | Hop | What to check | Decisive signal |
|---|-----|---------------|-----------------|
| 1 | Edge / gateway | access + error logs, `upstream_response_time` | Failure at exactly `2.0s` = a configured timeout |
| 2 | Bypass the gateway | `curl` Pod IP, then Service ClusterIP | Pod IP fast + ClusterIP slow = kube-proxy/CNI; both slow = app side |
| 3 | Inside the pod | CPU throttling (`cpu.stat`), thread/connection state, app logs | `nr_throttled` climbing; workers blocked |
| 4 | Dependencies | NetworkPolicy egress, DNS, DB reachability | `/healthz` fast but real endpoints hang |

## What each case teaches
| Case | Root cause | Why `kubectl get pods` lies |
|------|-----------|-----------------------------|
| 1 | Gateway `proxy_read_timeout 2s` < endpoint's real 4s | The pod is fine and logs a `200` |
| 2 | Egress NetworkPolicy with no rules drops DNS + DB traffic | `/healthz` returns `200` from memory and never touches the DB |
| 3 | `limits.cpu: 15m` throttles real work via CFS | Tiny probes fit in the 1.5 ms/100 ms budget; real requests don't |

## Follow-up traps
- **502 vs 504?** 502 fails fast (connection refused/reset, crashed pod, bad response). 504 means the connection succeeded and then stalled, so look for latency, queueing, throttling, or silent drops rather than dead processes.
- **Shallow readiness probes without restart storms?** Keep **liveness** cheap (restart only if the process is wedged) so a slow DB can't trigger a cluster-wide restart loop. Make **readiness** reflect capacity to serve (dependency reachability, free workers) so traffic is withheld from an overloaded pod instead of timing out.
- **Everything is fast by Pod IP but slow via the Service?** Suspect node-level networking: stale kube-proxy rules, conntrack table full, MTU mismatch on the overlay.
- **Other classic causes:** `ndots:5` DNS amplification, thread-pool or DB-connection-pool exhaustion, an ALB idle timeout lower than the backend's.
