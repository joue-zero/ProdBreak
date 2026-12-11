### Incident Ticket #703
`http://localhost:8080/` returns `503` with the text *"Down for maintenance"*. Nobody scheduled maintenance. The app is healthy (`curl http://localhost:3000/` works), and the **nginx error log is completely clean**: no upstream errors, no warnings.

**Goal:** make `curl -s http://localhost:8080/` return `orders-api: 200 OK` again, and understand how a perfectly healthy system got here.

<details>
<summary>Hint 1: A clean error log means the 503 is deliberate</summary>
<pre><code>cat /opt/prodbreak/logs/nginx-error.log
nginx -T -c /opt/prodbreak/nginx.conf 2>/dev/null | grep -n -B3 -A3 503
ls -la /opt/prodbreak/
cat /opt/prodbreak/deploy.sh</code></pre>
Who is allowed to return 503 in this config, and under what condition?
</details>

<details>
<summary>Hint 2: Root cause</summary>
The nginx config has <code>if (-f /opt/prodbreak/maintenance.flag) { return 503 ...; }</code>, a maintenance switch checked on every request. The deploy script creates the flag at the start and removes it at the end, but with <code>set -e</code> it exited early on a failed step and never reached the cleanup. Nothing is broken: the system is doing exactly what it was told.
</details>

<details>
<summary>Solution</summary>
Remove the flag (the check runs per request, no reload needed):
<pre><code>rm -f /opt/prodbreak/maintenance.flag
curl -s http://localhost:8080/</code></pre>
Then fix the cause: make cleanup unconditional, e.g. in <code>deploy.sh</code>, right after creating the flag:
<pre><code>trap 'rm -f /opt/prodbreak/maintenance.flag' EXIT</code></pre>
</details>
