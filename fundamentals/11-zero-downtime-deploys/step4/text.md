### Incident Ticket #1104
After the previous fixes, the app side of deploys is clean: new versions are gated on readiness and the old one is stopped with SIGTERM and drained. But customers *still* occasionally get an empty reply or a broken page during a deploy, specifically long-running requests. The app logs show nothing wrong. This time the app is innocent: it finishes the work, then has nobody to hand the answer to.

**Goal:** a request in flight while `deploy.sh` runs must complete with `200`. Check starts a 3-second request, deploys `v3`, and requires `200`.

<details>
<summary>Hint 1: Who closes the connection?</summary>
<pre><code>cd /tmp
curl -s -o /dev/null -m 10 -w "slow request: %{http_code}\n" http://localhost:8080/slow &
sleep 0.4
/opt/prodbreak/bin/deploy.sh v2
wait
sed -n '/switching nginx/,/current.port/p' /opt/prodbreak/bin/deploy.sh
grep -E 'draining|Broken|drained' /opt/prodbreak/logs/app-9001.log</code></pre>
What did <code>curl</code> print for the slow request (<code>000</code> means it never received an HTTP response at all, and the background job exits with code 52, "empty reply")? Did the app drain properly? What does the script do to nginx when it switches?
</details>

<details>
<summary>Hint 2: Root cause</summary>
To switch the upstream, the script runs <code>nginx -s stop</code> followed by a fresh <code>nginx</code> start. <code>-s stop</code> is a <b>fast shutdown</b>: nginx closes every live connection immediately, including the client's half-finished <code>/slow</code> request. The old app received SIGTERM, drained and finished the work (its log shows <code>draining</code>, then a <code>BrokenPipeError</code> when it tried to write the answer to a connection nobody was on the other end of any more, then <code>drained, exiting</code>), but the client was already disconnected. There is also a short window with <i>no</i> proxy listening, so brand-new connections get refused. A <b>reload</b> keeps the listening socket, starts new workers with the new config, and lets old workers finish their requests before they exit.
</details>

<details>
<summary>Solution</summary>
Replace the stop/sleep/start lines with a graceful reload:
<pre><code>nginx -c /opt/prodbreak/nginx.conf -s reload</code></pre>
(Validate first with <code>nginx -t -c /opt/prodbreak/nginx.conf</code>.) <code>-s quit</code> is the graceful *stop* equivalent when you really do want to shut nginx down.
</details>
