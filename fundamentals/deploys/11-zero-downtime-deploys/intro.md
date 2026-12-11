# Lab 11: The Deploy That Dropped Users

### The Interview Prompt
> *"Our deploys succeed, but users see errors during the rollout. What's going wrong and how do you fix it?"*

### Concept primer (4 minutes, read once)
Zero-downtime deploys are not magic: they are **three promises**, and breaking any one of them produces errors that appear *only while a deploy runs*.

```
 users ─▶ nginx ─┬─▶ OLD version  (serving, with requests IN FLIGHT)
                 └─▶ NEW version  (starting up...)

 The safe order:
  1. START the new version beside the old one
  2. WAIT until it is READY            ← promise 1: never send traffic to something that isn't listening yet
  3. SWITCH traffic (graceful reload)  ← promise 2: the proxy itself must not drop connections while switching
  4. DRAIN and stop the old version    ← promise 3: let in-flight requests finish before it dies
```

| Term | Meaning | Breaks when... |
|:--|:--|:--|
| **In flight** | A request already accepted but not yet answered | The process that owns it is killed |
| **Graceful shutdown** | On `SIGTERM`: stop accepting, finish in-flight work, exit | Someone sends `SIGKILL` (9), which can't be caught |
| **Readiness** | "I can serve traffic *now*", different from "my process exists" | Traffic is switched at process start, not at ready |
| **Signal delivery** | A signal goes to *one PID*. A wrapper script that doesn't `exec` swallows it | The real app never receives the `SIGTERM` |
| **Graceful reload** | The proxy starts new workers with the new config and lets old workers finish their requests | You *restart* the proxy instead of reloading it |

**The signal ladder:** `SIGTERM` (15) = "please finish and exit", the app decides. `SIGKILL` (9) = the kernel ends it *right now*, no cleanup, no goodbye. Orchestrators use the same ladder: SIGTERM, wait the grace period, then SIGKILL.

### Your Mission
`/opt/prodbreak/bin/deploy.sh <version>` does a blue/green deploy of the `orders` app (slots `:9001` and `:9002`) behind nginx on `:8080`. Logs: `/opt/prodbreak/logs/`. A request to `/slow` takes 3 seconds, so there is always something in flight to protect. Four incidents, four broken promises.

**Golden rule:** reproduce the deploy-time failure with a load running *while* you deploy. A health check taken after the deploy proves nothing.

Wait for **Incident loaded** in each step, then click **Check** when you think it's fixed. (Check runs a real deploy of a new version under load.)
