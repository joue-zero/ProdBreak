### Incident Ticket #1101
Every time we deploy, a few customers whose orders were *being processed at that moment* see an error page (`502 Bad Gateway`). The new version is fine, and orders placed after the deploy work perfectly. Engineering says *"the app handles SIGTERM, I wrote that myself."*

**Goal:** a deploy must not interrupt a request that is already being served. Check starts a 3-second request, deploys `v3` while it is running, and requires that request to complete with `200`.

<details>
<summary>Hint 1: Reproduce it, then read how the old version is stopped</summary>
<pre><code>cd /tmp
curl -s -o /dev/null -m 10 -w "slow request: %{http_code}\n" http://localhost:8080/slow &
sleep 0.4
/opt/prodbreak/bin/deploy.sh v2
wait
cat /opt/prodbreak/bin/deploy.sh | sed -n '/stopping old/,$p'
tail -n 5 /opt/prodbreak/logs/app-9001.log</code></pre>
What status did the slow request get? How does the script stop the old instance, and did the old app log that it was draining?
</details>

<details>
<summary>Hint 2: Root cause</summary>
The deploy script runs <code>kill -9</code> on the old PID. <b>SIGKILL cannot be caught</b>: the kernel removes the process instantly, so the app's SIGTERM handler (which drains in-flight requests) never runs. The old app's log has no "SIGTERM received, draining" line. nginx had already forwarded the slow request to that instance; when the process vanished, nginx reported <code>502</code>.
</details>

<details>
<summary>Solution</summary>
Send SIGTERM, then <i>wait</i> for the process to exit, escalating to SIGKILL only after a grace period. Replace the <code>kill -9</code> line in <code>deploy.sh</code> with:
<pre><code>  kill -TERM "$OLDPID" 2>/dev/null
  for i in $(seq 1 100); do kill -0 "$OLDPID" 2>/dev/null || break; sleep 0.2; done
  if kill -0 "$OLDPID" 2>/dev/null; then echo "old version still running after 20s, SIGKILL"; kill -KILL "$OLDPID"; fi</code></pre>
For example with <code>sed</code>: first make <code>kill -9 "$OLDPID" 2>/dev/null</code> into the block above using an editor (<code>nano /opt/prodbreak/bin/deploy.sh</code>), then re-run the reproduction. You should see <code>200</code> and, in the old app's log, <code>draining</code> followed by <code>drained, exiting</code>.
</details>
