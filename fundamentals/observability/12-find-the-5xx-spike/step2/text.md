### Incident Ticket #1202
The 5xx rate is high *now* and has been for a while. You need the start of the problem so you can name the change that caused it. You have 3 hours of access logs (`access.log`) and the change history in `/opt/prodbreak/logs/changes.log`.

**Goal:** write the minute from which the 5xx rate **jumped and stayed high**, and the version deployed right before it, to `/opt/prodbreak/answer.txt`:
```
HH:MM vX.Y
```
Be careful: there are other events in the change log, and one of them also caused a brief error blip that *recovered*.

<details>
<summary>Hint 1: Bucket the 5xx rate by minute</summary>
<pre><code>cd /opt/prodbreak/logs
cat changes.log
awk '{t=substr($2,12,5); n[t]++; if($5>=500) e[t]++} END{for(t in n) printf "%s %d %d %.1f%%\n", t, e[t]+0, n[t], 100*(e[t]+0)/n[t]}' access.log | sort | awk '$4+0 > 1' | head -n 15</code></pre>
Ignore isolated 1-2% minutes (with only 180 requests a minute, two stray errors look like 1.1%: that's noise). Which minutes stand out, and is it a run that ends or one that never ends?
</details>

<details>
<summary>Hint 2: Two candidate events, one real cause</summary>
There are two periods with elevated errors. The one around 09:31 is a short blip during deploy <code>v2.13</code> (under 2% for under a minute, barely above noise), after which the rate returns to the 0.1% baseline. The one starting at 10:41 never recovers: that minute is already about 5%, and every minute until the end of the log is 15-18%. The deploy that finished immediately before <b>that</b> minute is the cause. The 11:10 cron job slows requests down but produces no errors, so it is a distractor.
</details>

<details>
<summary>Solution</summary>
<pre><code>cd /opt/prodbreak/logs
# per-minute 5xx rate; look for where it jumps and never comes back down
awk '{t=substr($2,12,5); n[t]++; if($5>=500) e[t]++} END{for(t in n) printf "%s %.1f\n", t, 100*(e[t]+0)/n[t]}' access.log | sort | awk '$2 >= 4' | head -n 3
grep -n 'finished' changes.log
echo "10:41 v2.14" > /opt/prodbreak/answer.txt</code></pre>
Mitigation, then root cause: roll back to <code>v2.13</code> first (the last known-good), and only then dig into what <code>v2.14</code> changed.
</details>
