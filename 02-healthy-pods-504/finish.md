# Incident Resolved: Lab 02 Complete

You found three different reasons for 504s behind healthy-looking pods:

1. **Proxy timeout mismatch:** the gateway gave up at `2s`; the endpoint legitimately takes `4s`. The pod was fine and logged `200`.
2. **Shallow `/healthz` + silent egress drop:** a `NetworkPolicy` with `policyTypes: [Egress]` and no rules blackholed DNS and DB traffic. Readiness only checked "is the process alive", not "can it do its job".
3. **CFS CPU throttling:** a `15m` CPU limit froze the process for most of every 100 ms window. Tiny probes slip through; real work blows the timeout.

### Interview soundbite
> *"A 504 means the gateway connected but timed out waiting. I check gateway logs for the elapsed time, curl the Pod IP directly to split proxy from app, then inspect the pod: egress policy and DNS, downstream dependencies, and cgroup throttling. Then I fix readiness so it reflects the ability to serve, not just liveness."*

Full interview breakdown and follow-up traps: see this lab's `README.md` in the repository.
