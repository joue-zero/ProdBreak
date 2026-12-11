### Incident Ticket #1204
Management asks one question: *"Over the last 2 hours, did we breach our 99.9% availability SLO?"* A colleague computed the 5xx rate over all log lines and says "no, it's fine". You suspect the number is flattering. The SLO is defined on **user-facing API requests** only: paths starting with `/api/`. Load balancer health checks (`/healthz`) and static files (`/static/...`) don't count. Only 5xx responses count as errors (not 4xx).

**Goal:** write the user-facing 5xx rate as a percentage with 2 decimals, and the verdict, to `/opt/prodbreak/answer.txt`:
```
0.00 OK        (rate at or below 0.10%)
0.00 BREACH    (rate above 0.10%)
```
(replace `0.00` with your number).

<details>
<summary>Hint 1: Compare the naive and the correct rate</summary>
<pre><code>cd /opt/prodbreak/logs
# naive: everything in the denominator
awk '{n++; if($5>=500) e++} END{printf "all lines: %d/%d = %.3f%%\n", e, n, 100*e/n}' access.log
# user-facing only
awk '$4 ~ /^\/api\//{n++; if($5>=500) e++} END{printf "api only: %d/%d = %.3f%%\n", e, n, 100*e/n}' access.log
awk '{split($4,a,"/"); c[a[2]]++} END{for(k in c) print k, c[k]}' access.log</code></pre>
How many of the lines are health checks and static files? What does that do to the rate?
</details>

<details>
<summary>Hint 2: Root cause</summary>
About two thirds of the lines are <code>/healthz</code> and <code>/static</code>. They almost never fail, so they dilute the rate: the naive figure looks several times better than what users actually experienced. An SLO must be measured on the traffic users care about. Also exclude 4xx (<code>404</code> on <code>/api/products</code>, <code>429</code> on <code>/api/payments</code>): those are client behaviour, not availability failures.
</details>

<details>
<summary>Solution</summary>
<pre><code>cd /opt/prodbreak/logs
RATE=$(awk '$4 ~ /^\/api\//{n++; if($5>=500) e++} END{printf "%.2f", 100*e/n}' access.log)
awk -v r="$RATE" 'BEGIN{print r, (r+0 > 0.10 ? "BREACH" : "OK")}' > /opt/prodbreak/answer.txt
cat /opt/prodbreak/answer.txt</code></pre>
Note the budget arithmetic: a 99.9% SLO allows 0.1% errors; a 2-hour window at this rate burned the budget several times over. Also note <i>when</i> the errors happened (minute 40 to 70 for <code>GET /api/orders/:id</code>): the SLO verdict and the incident timeline are different questions.
</details>
