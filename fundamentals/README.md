# Fundamentals: the ground floor under the Kubernetes labs

The Kubernetes labs ask you to debug *"Pods are `1/1 Running`, but users get 504s."* That is much easier when you already know what a 504 is, what an upstream is, what a connection reset looks like on the wire, and why a process might ignore `SIGTERM`. These labs build that background, one interview question at a time. Every lab runs on a **single Ubuntu VM** (no cluster) and follows the same format as the Kubernetes labs: a concept primer, four real failure variants with hints and solutions, and an automated **Check**.

## The ladder

[**Start the course on Killercoda**](https://killercoda.com/joue-zero/course/fundamentals) · each lab also has its own link in the [root README](../README.md#labs).

| # | Lab | Interview prompt | Failure variants you debug |
| :-- | :-- | :-- | :-- |
| 03 | [The Service That Won't Start or Won't Stay Up](03-service-wont-stay-up/README.md) | *"A service keeps crashing, or won't start. How do you investigate?"* | 1. CRLF start script (exit 127)<br>2. Port already in use (stale release)<br>3. Too many open files (`ulimit`)<br>4. Disk full but `du` empty (deleted-but-open file) |
| 04 | [Can't Connect: Refused, Timed Out, or Reset?](04-refused-timeout-reset/README.md) | *"How do you tell refused from timed out from reset?"* | 1. Bound to `127.0.0.1`<br>2. Firewall `DROP`<br>3. Allowlist reset (RST)<br>4. Stale `/etc/hosts` override |
| 05 | [HTTP by Hand: Why Is It a 400?](05-bad-request-by-hand/README.md) | *"A client gets 400 Bad Request. How do you find out why?"* | 1. Missing `Host` header<br>2. Plain HTTP to a TLS port<br>3. Oversized cookie vs header buffers<br>4. Wrong `Content-Length` |
| 06 | [Bad Gateway (502)](06-bad-gateway-502/README.md) | *"Users get 502s. What does that mean and how do you debug it?"* | 1. Refused (wrong port)<br>2. Invalid reply (HTTP to a TLS app)<br>3. Dropped (handler crash)<br>4. Stale keep-alive connection (the ALB pattern) |
| 07 | [Service Unavailable (503)](07-service-unavailable-503/README.md) | *"Users get 503s. Who is deciding to refuse them?"* | 1. Health check path mismatch<br>2. Server left in `maint`<br>3. Maintenance flag<br>4. Rate limit without burst |
| 08 | [Gateway Timeout (504)](08-gateway-timeout-504/README.md) | *"Users get 504s. Whose stopwatch fired?"* | 1. Proxy read timeout shorter than the app<br>2. Worker saturation<br>3. Timeout stack ordering<br>4. Stuck migration lock |
| 09 | [Internal Server Error (500)](09-internal-server-error-500/README.md) | *"Users get 500s. Where do you look first?"* | 1. Renamed environment variable<br>2. Dependency moved port<br>3. Permission denied on data directory<br>4. Missing column (schema drift) |
| 10 | [Containers Are Just Processes](10-containers-are-just-processes/README.md) | *"What is a container, really? Why does it stop slowly, work inside but not outside, or lose data?"* | 1. PID 1 ignores `SIGTERM`<br>2. Missing dynamic loader in the image<br>3. Bound to the container's own loopback<br>4. Data in the writable layer, no volume |
| 11 | [The Deploy That Dropped Users](11-zero-downtime-deploys/README.md) | *"Deploys succeed but users see errors during the rollout."* | 1. `kill -9` of the old version<br>2. Wrapper script swallows `SIGTERM`<br>3. Traffic switched before ready<br>4. Proxy restarted instead of reloaded |
| 12 | [Paged for a 5xx Spike](12-find-the-5xx-spike/README.md) | *"The 5xx rate is up. How do you find out why from logs?"* | 1. Which route (normalise ids)<br>2. When, and what changed<br>3. One bad instance in the pool<br>4. The SLO denominator |

Suggested order: **03 → 04 → 05 → 06–09 → 10 → 11 → 12**, then the [Kubernetes labs](../kubernetes). Labs 06–09 are best done together: they are the same proxy and four different questions about who produced the error.

## How these map to the Kubernetes labs

| You practise here | You meet it in Kubernetes as |
| :-- | :-- |
| 04: refused vs timeout vs reset | `kubectl exec` + `curl` to a Service; no endpoints = refused, NetworkPolicy/CNI = timeout |
| 06/07: 502 vs 503 at the proxy | An Ingress or gateway with no ready endpoints (503) or a closed upstream (502) |
| 08: whose timeout fired | [K8s lab 02](../kubernetes/02-healthy-pods-504/README.md): gateway timeout shorter than the endpoint's latency |
| 10: PID 1 and `SIGTERM` | `terminationGracePeriodSeconds`, the exec form of `CMD`, `tini` |
| 10: layers and volumes | `emptyDir` vs PersistentVolumeClaim |
| 11: ready before switch | `readinessProbe`, `maxUnavailable`, [K8s lab 01](../kubernetes/01-ghost-deployment/README.md) case 2 |
| 11: drain before stopping | `preStop` hook + `terminationGracePeriodSeconds` |
| 12: slice by instance | One bad pod versus every pod: `kubectl logs` per pod |

## What was and was not tested

All ten labs were replayed end to end (`tests/run-lab.sh`): every step must start broken, fail its own **Check**, then pass it after the reference solution. Hints were also compared against the real log lines, exit codes and timings. They ran on an Ubuntu 24.04 sandbox. Two limits worth knowing:
- Memory limits and OOM kills (cgroups) are explained in lab 10's README but not simulated, because cgroup v1 and v2 hosts behave differently.
- There is no Docker daemon or Kubernetes cluster in these labs: they use `unshare`, `chroot`, `ip netns`, `nginx` and `haproxy` directly, and have no new Kubernetes scenarios yet.
