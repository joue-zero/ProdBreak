# Lab 07: Service Unavailable - The Proxy With Nowhere to Send You

> **Interview prompt:** *"Users are getting 503 Service Unavailable. Walk me through what that means and how you investigate."*

**Run it:** open the scenario on Killercoda (single Ubuntu VM, no cluster needed). Four cases, each with hints and a solution.

## 60-second answer
"A 503 means the server in front is alive but is unwilling or unable to send the request anywhere right now. Unlike a 502, it's usually a *decision*, so I ask who made it. I bypass the proxy and call the app directly to see if the app is healthy. If it is, I look at the proxy's view of its backends: failing health checks, servers drained or in maintenance, a deliberate maintenance rule, or load shedding from rate limits and full queues. Each has a different fix, and the log is often a state change or nothing at all, so I search the config for who can return 503."

## Investigation order
| # | Step | Command | Decisive signal |
|---|------|---------|-----------------|
| 1 | Confirm who answered | `curl -i` through the proxy | The body/headers identify the decider (HAProxy's "No server is available", nginx's custom text) |
| 2 | Bypass the proxy | `curl -i` the app directly | App fine = the decision was made in front of it |
| 3 | Backend state | HAProxy log / `show servers state` / target health | `DOWN`, `MAINT`, `DRAIN`, "0 active servers left" |
| 4 | Why is the check failing | The log's `reason:` text; `curl` the exact check URL | `Layer7 wrong status, code: 404` = wrong check path |
| 5 | Deliberate rules | `grep -rn 503` in the proxy config | `return 503`, `limit_req`, maintenance flag |
| 6 | Load | Request rate, queue, `limiting requests` log lines | `excess: N by zone` = rate limited |

## What each case teaches
| Case | Decider | Root cause | The clue that gives it away |
|------|---------|-----------|------------------------------|
| 1 | Health check | Check path `/healthz` does not exist on the app (`/health` does) | HAProxy log: `Server orders/app1 is DOWN, reason: Layer7 wrong status, code: 404` |
| 2 | Operator/script | Server left in `maint` after a failed deploy | `show servers state` shows `srv_admin_state` non-zero; `deploy.log` ends in an error |
| 3 | Maintenance mode | `maintenance.flag` left by a deploy that exited early | Clean nginx error log; `nginx -T | grep 503` finds the `return` |
| 4 | Load shedding | `limit_req` with no `burst` | `limiting requests, excess: ... by zone "api"` in the error log; low traffic works, bursts fail |

## Follow-up traps
- **503 vs 502 vs 504?** 502: the proxy tried, the answer was broken. 503: nowhere (healthy/willing) to send it. 504: sent it, the app never answered in time.
- **Kubernetes version?** A `Service` with no *ready* endpoints (selector mismatch, failing readiness probe) makes the ingress return 503. `kubectl get endpoints` is the first check.
- **AWS version?** ALB with no healthy targets returns 503. Check the target group's health-check path, port, and the security group between the ALB and the targets.
- **Which status should rate limiting use?** `429 Too Many Requests` with a `Retry-After` header, so clients and dashboards can tell throttling from an outage. nginx defaults to 503; set `limit_req_status 429`.
- **Rate limit per IP behind NAT?** A whole office or mobile carrier can share one IP. Limit on an API key or user id when you can.
- **Maintenance mode done right:** return `503` *with* `Retry-After`, serve a static page, and make the flag removal part of a `trap`/`finally` so a failed deploy cannot leave it on.
- **Runtime vs config:** `set server ... state maint` is not in any file and is lost on restart. Your deploy tool needs a reliable "restore" path.
