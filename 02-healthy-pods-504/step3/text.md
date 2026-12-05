### Incident Ticket #203
The `crypto-hasher` pod has `0` restarts and passes its health check reliably, yet every request to `http://localhost:30093/hash` times out with `504 Gateway Time-out` after 2 seconds. Direct calls to the pod are very slow too.

**Goal:** find the resource bottleneck and fix the Deployment so `curl -s http://localhost:30093/hash` returns `hash-complete:` in well under a second. Raising the gateway timeout only hides the problem, and the check will reject it.

<details>
<summary>Hint 1: Resource limits and throttling</summary>
<pre><code>kubectl describe pod -n payments -l app=crypto-hasher | grep -A6 -i 'limits'
kubectl exec -n payments deployment/crypto-hasher -- cat /sys/fs/cgroup/cpu.stat</code></pre>
Compare <code>nr_periods</code> to <code>nr_throttled</code> and <code>throttled_usec</code>.
</details>

<details>
<summary>Hint 2: Root cause</summary>
The container has <code>limits.cpu: 15m</code>, which is 1.5 ms of CPU time per 100 ms CFS period. A tiny <code>/healthz</code> fits in that budget, but the hash loop needs roughly 100-200 ms of CPU, so the kernel freezes the process for the rest of each period (<code>nr_throttled</code> climbs) and the request takes several seconds, longer than the gateway's 2 s timeout.
</details>

<details>
<summary>Solution</summary>
Give CPU-bound work a realistic CPU limit:
<pre><code>kubectl set resources deployment/crypto-hasher -n payments --requests=cpu=200m,memory=64Mi --limits=cpu=500m,memory=128Mi
kubectl rollout status deployment/crypto-hasher -n payments
curl -s -w "Time: %{time_total}s\n" http://localhost:30093/hash</code></pre>
</details>
