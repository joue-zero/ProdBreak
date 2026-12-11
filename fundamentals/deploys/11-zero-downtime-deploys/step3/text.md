### Incident Ticket #1103
For a couple of seconds after every deploy, a stream of users gets `502 Bad Gateway`, then everything is fine. The new version needs about 3 seconds to warm up (loading config and caches). The deploy script has a pause that was added "to give it time". Last month's version started in 200ms, so it worked.

**Goal:** a deploy must not produce a single non-200 response for traffic that is flowing the whole time. Check runs a request loop (10 per second) while it deploys `v3` and requires zero failures.

<details>
<summary>Hint 1: Look at the traffic while you deploy</summary>
<pre><code>cd /tmp
( for i in $(seq 1 60); do curl -s -o /dev/null -m 2 -w "%{http_code} " http://localhost:8080/; sleep 0.1; done; echo ) &
sleep 0.5
/opt/prodbreak/bin/deploy.sh v2
wait
sed -n '/starting/,/switching/p' /opt/prodbreak/bin/deploy.sh
grep -i refused /opt/prodbreak/logs/nginx-error.log | tail -n 2 | cut -c1-200</code></pre>
When do the non-200s occur: before, during or after the switch? What does nginx say about the upstream? What does the script do between "start" and "switch"?
</details>

<details>
<summary>Hint 2: Root cause</summary>
The script starts the new version and waits a fixed <code>sleep 0.5</code>, then points nginx at it. With a 3-second warm-up, the new process does not yet listen on its port, so for about 2.5 seconds nginx's <code>connect()</code> to it is refused and every request becomes <code>502</code> (the nginx error log shows <code>connect() failed (111: Connection refused) while connecting to upstream</code>). A process existing is not the same as a process being <i>ready</i>. A fixed sleep is a guess that goes stale.
</details>

<details>
<summary>Solution</summary>
Replace the sleep with a real readiness gate: poll the new version's <code>/health</code> until it returns <code>ok &lt;version&gt;</code>, abort the deploy (leaving the old version live) if it never does:
<pre><code>for i in $(seq 1 60); do
  [ "$(curl -s -m 1 http://127.0.0.1:$NEW/health)" = "ok $VER" ] && break
  sleep 0.25
  if [ "$i" = 60 ]; then echo "deploy: $VER never became healthy on :$NEW, aborting (old version stays live)"; exit 1; fi
done</code></pre>
Put it exactly where <code>sleep 0.5</code> is now (before the nginx switch). Matching the version in the health response also protects you from a stale instance answering on that port.
</details>
