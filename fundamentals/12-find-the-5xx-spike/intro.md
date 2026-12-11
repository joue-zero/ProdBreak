# Lab 12: Paged for a 5xx Spike

### The Interview Prompt
> *"You get paged: the 5xx rate is up. You have access logs and metrics. How do you find out what's wrong?"*

### Concept primer (5 minutes, read once)
A spike is a *symptom*. Your job is to narrow it down until it points at a cause, by slicing the same data along different dimensions and seeing which slice **concentrates** the problem.

```
                      ┌─ WHICH route / endpoint?    ← one broken feature, or everything?
   5xx spike  ───────▶├─ WHEN did it start?          ← line it up with a deploy, config push, cron, traffic surge
   (a symptom)        ├─ WHICH instance / region?    ← one bad node hides inside a healthy average
                      └─ HOW MUCH, really?           ← the rate depends on what you divide by
```

If errors are **spread evenly** across a dimension, that dimension isn't the cause. If they **pile up in one value** (one route, one minute, one host), you've found where to look next. That is the whole method.

| Slice | One-liner | What a hit looks like |
|:--|:--|:--|
| Status mix | `awk '{print $5}' access.log \| sort \| uniq -c \| sort -rn` | 502 vs 500 vs 504 points at a different layer (see labs 06-09) |
| By route | normalise ids, then `awk` + `sort \| uniq -c` | One route owns most 5xx |
| By minute | `awk '{print substr($2,12,5)}'` | A step change at a specific minute |
| By instance | group by `$8` | One upstream with a far higher error rate than its peers |
| Rate | errors ÷ the *right* total | Depends on what's in the denominator |

**Three habits that separate seniors from the rest:**
1. **Normalise before you group.** `/api/orders/812` and `/api/orders/813` are the same route. Replace ids: `sed -E 's#/[0-9]+#/:id#g'`.
2. **Compare rates, not counts.** A busy route has more errors than a quiet one at the same failure rate.
3. **Correlate with changes.** Most incidents begin at a deploy, a config change, a cron job or a traffic shift. Find the minute, then find what happened at that minute.

### Log format
Each line of `/opt/prodbreak/logs/access.log` has 8 space-separated fields:
```
$1 client_ip   $2 time(UTC)   $3 method   $4 path   $5 status   $6 bytes   $7 request_time(s)   $8 upstream
10.0.4.17 2026-12-11T10:41:52Z GET /api/orders/812 502 512 0.002 10.0.1.12:3000
```

### Your Mission
You are on call. Each step gives you a fresh log and a question; you answer by writing a file (`/opt/prodbreak/answer.txt`) or by making a config change, and **Check** verifies it. Every answer can be computed with a few lines of `awk`; the Solution blocks show one way.

Wait for **Incident loaded** in each step, then click **Check** when you have your answer.
