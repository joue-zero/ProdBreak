# Lab 12: Paged for a 5xx Spike - Find It in the Logs

> **Interview prompt:** *"You get paged: the 5xx rate is up. You have access logs and metrics. How do you find out what's wrong?"*

**Run it:** open the scenario on Killercoda (single Ubuntu VM, no cluster needed). Four investigations over generated access logs; each ends with an answer file or a config change that Check verifies.

## 60-second answer
"I treat the page as a symptom and narrow it by slicing the same data along different dimensions. Status mix first, since 502, 500 and 504 point at different layers. Then by route, with ids normalised so `/orders/1` and `/orders/2` group together, then by minute to find when it started, and what changed at that minute: a deploy, a config push, a cron job, a traffic change. Then by instance, to catch a single bad node hiding in a healthy average. If errors are spread evenly across a dimension, it isn't the cause. I compare rates, not counts, and I'm careful about the denominator. When I know where, I mitigate first, rollback or pull the node, and root-cause afterwards."

## Investigation order
| # | Question | Command (fields: `$2` time, `$4` path, `$5` status, `$7` request_time, `$8` upstream) | Decisive signal |
|---|----------|---------|-----------------|
| 1 | What kind of errors? | `awk '{print $5}' access.log \| sort \| uniq -c \| sort -rn` | A dominant 5xx code |
| 2 | Which route? | `awk '$5>=500{print $3, $4, $5}' \| sed -E 's#/[0-9]+#/:id#g' \| sort \| uniq -c \| sort -rn` | One route owns the errors |
| 3 | When? | `awk '{t=substr($2,12,5); n[t]++; if($5>=500)e[t]++} END{for(t in n)print t, e[t]+0, n[t]}' \| sort` | A step change at one minute |
| 4 | What changed then? | the deploy log, config history, cron schedule, traffic graph | A change within seconds of the step |
| 5 | Which instance? | the same count/rate, grouped by `$8` | One upstream far above its peers |
| 6 | How bad, really? | errors ÷ user-facing requests | The rate against the SLO |

## What each case teaches
| Case | Question | Root cause | The slice that gives it away |
|------|----------|-----------|------------------------------|
| 1 | Which route is failing? | `GET /api/orders/:id` returns 502 for ~25% of requests | Grouping by *normalised* route. By raw path, a decoy wins |
| 2 | When did it start, and what changed? | Deploy `v2.14` at 10:41 broke it, and errors never recovered | Per-minute error rate against the deploy log |
| 3 | Where is it failing? | One upstream (`10.0.1.13`) fails ~45% of its requests | Grouping by upstream. Routes and minutes look uniform |
| 4 | Is the SLO breached? | User-facing 5xx rate is above 0.1% | Excluding health checks and static files from the denominator |

## Follow-up traps
- **Mean vs percentile:** averages hide tails. Report p50, p95, p99. In `awk`, sort the values and index at `0.99*N`. A 504 spike usually shows up first as p99 latency climbing toward the timeout.
- **Counts vs rates:** "route A has 500 errors, route B has 50" means nothing until you know A has 500,000 requests and B has 100. Always divide.
- **Retries inflate everything:** a client that retries 3 times turns one failure into 3 log lines (and a retry storm can *cause* the next failure).
- **Sampling and aggregation:** metrics (Prometheus, CloudWatch) tell you *that* and *when* cheaply; logs tell you *which request*; traces tell you *where in the call chain*. Start with metrics for the shape, drop into logs for the slice.
- **Error budgets:** a 99.9% availability SLO allows 0.1% errors. At 0.3% you burn budget 3x as fast as allowed. Burn-rate alerts (fast and slow windows) page on speed of burn instead of raw error counts.
- **4xx are not your 5xx:** 404s and 429s are usually client behaviour. Don't let them into the 5xx rate, but do watch for a 4xx surge after a deploy (a broken client contract).
- **Mitigate first:** rollback, pull the bad instance, shed load. Root-cause after the bleeding stops. Write down the timeline as you go.
- **Kubernetes version:** the same slices apply, with `kubectl logs` per pod instead of per upstream: *one* pod bad (a node problem, a stuck process) vs *all* pods bad (a bad release, a shared dependency).
