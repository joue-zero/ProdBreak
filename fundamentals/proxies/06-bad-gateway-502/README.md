# Lab 06: Bad Gateway - The Proxy That Got a Bad Answer

> **Interview prompt:** *"Users are getting 502 Bad Gateway. The proxy is up and the app process is running. Walk me through how you troubleshoot it."*

**Run it:** open the scenario on Killercoda (single Ubuntu VM, no cluster needed). Four cases, each with hints and a solution.

## 60-second answer
"A 502 means the proxy is alive but the connection *to the app* produced something unusable. There are only three buckets: refused (nothing listening at that address), dropped (connection opened then closed or reset before a full reply), or invalid (the reply isn't valid HTTP, usually a protocol mismatch). I read the proxy's error log to tell which bucket, then curl the app directly to bypass the proxy. Refused: wrong port or app down. Invalid: HTTP vs HTTPS mismatch or an oversized header. Dropped: app crash, OOM kill, restart during a deploy, or a keep-alive timeout shorter than the proxy's. Then I fix the root cause and add a gate so it can't ship silently again."

## Investigation order
| # | Step | Command | Decisive signal |
|---|------|---------|-----------------|
| 1 | Confirm and scope | `curl -i` through the proxy | `502` with the proxy's `Server:` header = proxy generated it |
| 2 | Proxy's own words | `tail` the proxy error log | The bucket: `Connection refused` / `prematurely closed` / `invalid header` |
| 3 | Bypass the proxy | `curl` the app's address directly | Works = the problem is on connection B; fails = the app itself |
| 4 | Is anything listening? | `ss -ltnp` | Nothing on the expected port = refused |
| 5 | App's own log | `tail` app log | Traceback (crash), TLS error (protocol), idle timeout (keep-alive) |
| 6 | Pattern | Which requests fail? When? | One endpoint/input = crash; first request after idle = stale socket; all = address/protocol |

## What each case teaches
| Case | Bucket | Root cause | The clue that gives it away |
|------|--------|-----------|------------------------------|
| 1 | Refused | `proxy_pass` port (3001) != app port (3000) | `connect() failed (111: Connection refused)`, `ss` shows only `3000` |
| 2 | Invalid | HTTP spoken to a TLS port | App log: `TLS handshake failed: HTTP_REQUEST`. nginx's log alone is ambiguous |
| 3 | Dropped | Unhandled exception on guest orders | `upstream prematurely closed connection` + a traceback in the app log; only `/orders/2` and `/orders/4` fail |
| 4 | Dropped | App idle timeout (2s) < proxy's pooled-connection reuse | First request after a pause fails, the retry works. App log shows idle timeouts |

## Follow-up traps
- **502 vs 503 vs 504?** 502: proxy *tried*, got a broken answer. 503: proxy had *nowhere healthy to send it* (or is deliberately shedding load). 504: proxy sent it and the app *never answered in time*.
- **Intermittent 502 right after idle, or during deploys?** Suspect keep-alive timeout mismatch (ALB 60s vs app 5s) or pods/instances that die with requests still **in flight** (no graceful shutdown).
- **Does nginx retry?** By default only idempotent requests, and only if there is another server to try. With a single upstream, the user sees the 502.
- **Where is the 502 generated: ALB or target?** On AWS, `HTTPCode_ELB_502_Count` vs `HTTPCode_Target_5XX_Count` separate "the ALB couldn't use the target's answer" from "the app itself returned a 5xx".
- **Header too large?** `upstream sent too big header` is the Invalid bucket again: raise `proxy_buffer_size` or stop setting giant cookies.
- **Prevent it:** post-deploy smoke test against the real path, readiness checks that gate traffic, graceful shutdown, alert on 5xx rate with auto-rollback.
