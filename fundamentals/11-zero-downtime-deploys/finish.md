# Incident Resolved: Lab 11 Complete

Four deploys that "succeeded", four different broken promises:

1. **`kill -9` the old version:** SIGKILL cannot be caught, so every in-flight request on the old instance died with it. SIGTERM plus *wait for the process to exit* lets it drain.
2. **A wrapper that swallowed SIGTERM:** the deploy signalled the wrapper script's PID, the wrapper died, and the real app was orphaned and kept its port. The *next* deploy crashed with "address already in use". `exec` hands the PID to the real app so signals reach it.
3. **Switched at process start, not at ready:** the new version took seconds to warm up, but nginx was pointed at it half a second after launch. Every request in that gap was a 502. A readiness check fixes it, and it belongs *before* the switch.
4. **Restarting the proxy instead of reloading:** `nginx -s stop` closes live connections. `nginx -s reload` lets old workers finish their requests while new workers take over.

### The deploy checklist
> **Start beside, not on top** → **wait for ready** → **graceful switch** → **SIGTERM, then wait, then SIGKILL as a last resort**.
> And test it the only way that counts: *a request in flight and a request loop running while you deploy*.

### Interview soundbite
> *"Errors that only appear during a deploy are almost always one of three things: traffic sent to an instance that isn't ready yet, in-flight requests killed when the old instance stops, or the proxy dropping connections while it switches. So I start the new version beside the old one, gate the switch on a real readiness check, reload the proxy gracefully, and stop the old one with SIGTERM and a grace period, with SIGKILL only as a last resort. I also make sure signals actually reach the app: no shell wrapper without `exec`. In Kubernetes the same ideas are readiness probes, `maxUnavailable`, `preStop` and `terminationGracePeriodSeconds`."*

Full interview breakdown and follow-up traps: see this lab's `README.md` in the repository.

🎬 Video walkthrough of this lab: [Watch on YouTube](https://youtu.be/0bJu9XAZDxA)
