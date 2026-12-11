### Incident Ticket #1201
Alerting says the 5xx rate climbed about 10 minutes ago. Dashboards can't tell you which endpoint it is. All you have is `/opt/prodbreak/logs/access.log` (30 minutes of traffic).

**Goal:** write the route with the most 5xx errors and its dominant status to `/opt/prodbreak/answer.txt`, in exactly this form (one line):
```
METHOD /route/with/:id STATUS
```
Use `:id` in place of numeric ids, for example `GET /api/things/:id 500`.

<details>
<summary>Hint 1: Start with the status mix, then try grouping by raw path</summary>
<pre><code>cd /opt/prodbreak/logs
awk '{print $5}' access.log | sort | uniq -c | sort -rn
awk '$5>=500 {print $3, $4, $5}' access.log | sort | uniq -c | sort -rn | head</code></pre>
Is the top line convincing? How many <i>distinct</i> paths are in the error list, and what happens to routes that contain an id?
</details>

<details>
<summary>Hint 2: Normalise the ids, then count again</summary>
Every order id makes a different URL, so errors on <code>/api/orders/&lt;id&gt;</code> are split into thousands of groups of one or two, and a small constant source of errors with a fixed path floats to the top. Replace the ids first:
<pre><code>awk '$5>=500 {print $3, $4, $5}' access.log | sed -E 's#/[0-9]+#/:id#g' | sort | uniq -c | sort -rn | head</code></pre>
Compare the top group to the runner-up. Then check <i>rates</i> for the top route: what fraction of its requests fail, and when did that start?
</details>

<details>
<summary>Solution</summary>
<pre><code>cd /opt/prodbreak/logs
awk '$5>=500 {print $3, $4, $5}' access.log | sed -E 's#/[0-9]+#/:id#g' | sort | uniq -c | sort -rn | head -n 3
# top group is the answer; write it:
awk '$5>=500 {print $3, $4, $5}' access.log | sed -E 's#/[0-9]+#/:id#g' | sort | uniq -c | sort -rn | head -n 1 | awk '{print $2, $3, $4}' > /opt/prodbreak/answer.txt
cat /opt/prodbreak/answer.txt</code></pre>
Sanity-check the rate (errors / requests for that route) and the minute it began (<code>awk</code> on <code>substr($2,12,5)</code>) before you page the owning team.
</details>
