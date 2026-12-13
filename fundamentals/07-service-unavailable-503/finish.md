# Incident Resolved: Lab 07 Complete

Four different deciders behind the same status code:

1. **Health check mismatch:** HAProxy probed `/healthz`, the app serves `/health`. The app was fine, but its health check said otherwise, so there were zero eligible servers. *"Healthy" is defined by the check, not by the app.*
2. **Drained and forgotten:** a deploy put the server in `maint` through the runtime socket and died before putting it back. Runtime state lives in memory and was not in any config file.
3. **Maintenance flag left behind:** a deploy script created `maintenance.flag` and exited early. The nginx error log was *clean*, because the 503 was deliberate.
4. **Rate limiting:** `limit_req` with no burst turned a normal spike into 503s, even though the app was idle. 503 is nginx's default status for this. `429 Too Many Requests` is the honest one.

### Interview soundbite
> *"A 503 means the proxy is alive but has no backend it will send traffic to, so I ask who made that decision. I bypass the proxy and hit the app directly. If the app is fine, I look at health-check results (are servers marked down, and why), whether servers were drained or put in maintenance by a deploy, whether a maintenance flag or rule is returning 503 on purpose, and whether rate limits or queues are shedding load. The fix depends on the decider: correct the health check, restore the server's state, remove the flag, or tune the limits. Then I make the deploy tooling clean up after itself even when it fails."*

Full interview breakdown and follow-up traps: see this lab's `README.md` in the repository.

🎬 Video walkthrough of this lab: [Watch on YouTube](https://youtu.be/xAeXEwpphCY)
