# Lab 08: Gateway Timeout - Who Ran Out of Patience?

> **Interview prompt:** *"Users are getting 504 Gateway Timeout, but the app looks healthy. Walk me through your troubleshooting flow."*

**Run it:** open the scenario on Killercoda (single Ubuntu VM, no cluster needed). Four cases, each with hints and a solution.

## 60-second answer
"A 504 means the proxy connected to the upstream, forwarded the request, and gave up waiting for the reply. The process hasn't crashed: something is slow. So I find *where* the time goes. I check the proxy's log for the elapsed time and `upstream_response_time`; failures at exactly N seconds point at a configured timeout. Then I bypass the proxy and curl the app directly. Fast directly means the proxy layer or a timeout mismatch; slow directly means the app or its dependencies (saturated workers, a lock, an exhausted pool, a slow downstream). I fix the cause rather than only raising the timeout, and I keep timeouts decreasing inward so the true failure surfaces."

## Investigation order
| # | Step | Command | Decisive signal |
|---|------|---------|-----------------|
| 1 | Which clock? | proxy error log + access log timing | `upstream timed out (110)` and `request_time` of exactly N.00 |
| 2 | Time each hop | `curl -w '%{time_total}'` via proxy, then direct to the app | The hop where the time jumps |
| 3 | Which layer made the 504? | `$upstream_status` in each proxy's access log | A proxy whose `upstream_status=504` is relaying, not originating |
| 4 | Is the app saturated? | thread count (`ps -o nlwp`), listen queue (`ss -ltn` Recv-Q), logs | One worker, queue building, fast endpoints slow |
| 5 | What does the app wait on? | `ss -tnp`, app log, the dependency's own log | Open connection to a dependency that never answers |
| 6 | Who holds it up? | `ps -fp <pid>`, dependency log | A stuck job holding a lock |

## What each case teaches
| Case | Root cause | The clue that gives it away |
|------|-----------|------------------------------|
| 1 | Proxy `proxy_read_timeout 2s` < the endpoint's real 4s | Failures at exactly 2.00s; app logs a `200` anyway |
| 2 | Single-threaded app queues fast requests behind slow ones | `/` is slow only while the batch job runs; 1 thread; raising the timeout "fixes" it but everything takes 3s |
| 3 | Inner gateway timeout (3s) < app work (5s); the edge just relays | Edge log: `upstream_status=504`; inner log is where `request_time=3.00` was *generated* |
| 4 | A stuck migration holds a DB lock; the app has no timeout | App log: "querying db" with no "done"; `ss -tnp` shows who is connected; DB log names the lock holder |

## Follow-up traps
- **502 vs 504?** 502 fails *fast* (refused, reset, invalid reply). 504 means the connection succeeded and then stalled, so look for latency, queueing, and locks rather than dead processes.
- **Should I just raise the timeout?** Only if the work is legitimately that long (case 1). For saturation or hung dependencies it hides the problem and holds connections open longer, which makes the pile-up worse.
- **AWS version:** ALB idle timeout (default 60s) fires as a 504 when the target doesn't respond in time. API Gateway has a hard ~29s integration limit, which no setting can raise. Long jobs need async patterns (return 202 + poll or callback).
- **Kubernetes version:** pods `1/1 Running` but 504s: probe is shallow, an egress `NetworkPolicy` blackholes the DB, or CPU throttling stalls real work (see the Kubernetes lab 02).
- **Retries:** retrying a timed-out request against a saturated service multiplies the load (retry storms). Use timeouts, jittered backoff, and budgets.
- **Why timeouts must decrease inward:** if the edge has the *smallest* timeout, it cuts connections while inner layers keep working and logging success, so the error you see is a lie about where the failure is.
