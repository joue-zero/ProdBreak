# Lab 11: The Deploy That Dropped Users (Zero-Downtime Deploys)

> **Interview prompt:** *"Our deploys succeed, but users see errors during the rollout. What's going wrong and how do you fix it?"*

**Run it:** open the scenario on Killercoda (single Ubuntu VM, no cluster needed). Four cases, each with hints and a solution.

## 60-second answer
"Errors that appear only during a deploy come from three places. One: traffic reaches an instance that isn't ready, so the switch must be gated by a real readiness check, not a sleep. Two: in-flight requests are killed when the old instance stops, so I stop it with SIGTERM, let the app drain, wait for it to exit, and use SIGKILL only after a grace period. Three: the proxy drops connections while switching, so I reload rather than restart. I also check that signals reach the real process (no shell wrapper without `exec`), and I verify by deploying under load, with a long request in flight and a request loop running. In Kubernetes this maps to readiness probes, rolling-update `maxUnavailable`, `preStop` hooks and `terminationGracePeriodSeconds`."

## Investigation order
| # | Step | Command | Decisive signal |
|---|------|---------|-----------------|
| 1 | Reproduce under load | request loop + a slow request while deploying | Which requests fail, and exactly *when* |
| 2 | Read the deploy script | `cat bin/deploy.sh` | Order of start, switch, stop; `kill -9`; fixed `sleep`; `nginx -s stop` |
| 3 | Timing of the errors | `awk` on the access log | Errors at the start of the deploy = readiness. At the end = old instance killed. Everywhere = proxy restart |
| 4 | Did the old app drain? | the old app's log | "SIGTERM received, draining" then "drained, exiting". Missing = it was killed or never got the signal |
| 5 | Is anything leaked? | `pgrep -af app.py`, `ss -ltnp` | Two copies of the app, a port that should be free |
| 6 | Signals | `ps -ef --forest` | A shell wrapper above the python process |

## What each case teaches
| Case | Failure | Root cause | The clue that gives it away |
|------|---------|-----------|------------------------------|
| 1 | In-flight request dropped | `kill -9` on the old version | Old app log never says "draining"; the slow request returns 502 |
| 2 | Deploy fails, "address in use" | Wrapper script has no `exec`; SIGTERM kills the shell and orphans the app | `ps` shows `python3` with PPID 1 on the port the deploy wants |
| 3 | A burst of 502s right after the switch | nginx switched before the new version was listening | 502s in the first seconds; `/health` only succeeds later |
| 4 | In-flight request dropped by the proxy | `nginx -s stop` + start instead of reload | The slow request gets an empty reply while the app is fine |

## Follow-up traps
- **SIGTERM isn't enough on its own:** the app must *handle* it. A process with no handler dies immediately (default action), which still drops in-flight work. Frameworks need an explicit graceful shutdown (`server.shutdown()`, `app.close()`, `--graceful-timeout`).
- **PID 1 in containers:** the first process in a container gets no default signal handling. Use the exec form (`CMD ["app"]`, not `CMD app`) or an init like `tini`. Shell form wraps your app in `sh -c`, exactly this lab's case 2.
- **`nginx -s reload` returns immediately:** it only *signals* the master. If you stop the old app in the very next line, a few requests can still be routed by the old config to a dying upstream. The deploy script here waits a second after the reload for exactly that reason; stricter setups poll until the old worker processes are gone.
- **Why not just `sleep 5` before switching?** It works until the warm-up takes 6 seconds. A readiness check waits exactly as long as needed and fails loudly when it never comes up.
- **Long-lived connections (WebSocket, streaming, keep-alive):** draining takes as long as the longest connection. Set a deadline, tell clients to reconnect, and keep the grace period longer than the longest request.
- **Load balancers have their own delay:** a target removed from an ALB keeps receiving requests until deregistration delay ends. Hence the Kubernetes `preStop: sleep 5` trick.
- **Database migrations:** a deploy where old and new versions run at once needs backward-compatible schema changes (expand, migrate, contract).
- **Kubernetes version:** rolling updates do steps 1-4 for you if the pieces are right: a real `readinessProbe` gates traffic, `terminationGracePeriodSeconds` bounds the drain, the app handles SIGTERM, and a `preStop` sleep covers endpoint propagation delay.
