### Incident Ticket #1203
The 5xx rate is around 7%, but you can't pin it on anything: every route is affected a little, and there was no deploy. Routes and minutes look uniform. The service runs on four instances; the pool is configured in `/opt/prodbreak/pool.conf` (nginx `upstream` syntax). The log has the upstream address in field `$8`.

**Goal:** find the failing instance and take it out of rotation by marking it `down` in `/opt/prodbreak/pool.conf`. Leave the healthy instances active.

<details>
<summary>Hint 1: Count requests and 5xx per upstream</summary>
<pre><code>cd /opt/prodbreak/logs
awk '{n[$8]++; if($5>=500) e[$8]++} END{for(u in n) printf "%s %d %d %.1f%%\n", u, e[u]+0, n[u], 100*(e[u]+0)/n[u]}' access.log | sort
cat /opt/prodbreak/pool.conf</code></pre>
Is the error rate similar across instances? Which one stands out, and by how much?
</details>

<details>
<summary>Hint 2: Root cause</summary>
Three upstreams fail about 0.1% of the time (the normal background). <code>10.0.1.13:3000</code> fails about 45% of its requests after minute 15 of the log (about 29% over the whole log). Because the load balancer spreads traffic evenly, the bad node is a quarter of the traffic, so the overall rate is ~7% and looks "everywhere": a healthy average hiding a sick member. Its responses are also instant (<code>request_time</code> near 0.001s): it is refusing quickly, not timing out.
</details>

<details>
<summary>Solution</summary>
Take the bad node out of rotation (and keep the others active), then reload your proxy:
<pre><code>sed -i 's#^\(\s*server 10.0.1.13:3000\);#\1 down;#' /opt/prodbreak/pool.conf
cat /opt/prodbreak/pool.conf
# in production: nginx -t && nginx -s reload</code></pre>
Then investigate the node itself (logs, disk, memory, the process), and put it back only when its health check passes. Pulling it first stops the bleeding.
</details>
