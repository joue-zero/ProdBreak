### Incident Ticket #604
Intermittent `502`s on the orders API, and the pattern is odd: **the first request after a quiet period fails, and an immediate retry works.** During busy periods nobody complains. Nothing changed in the deploy, the app never crashes, and the app's code is fine.

For this case the front door is `edge-gw` (`/opt/prodbreak/gateway.py`), a tiny stand-in for a managed load balancer such as an AWS ALB: you can read it, but treat it as a box you don't control. It keeps a **persistent connection** to the app and reuses it (assume it's willing to keep one idle for 60s). The app listens on `127.0.0.1:3000`.

**Goal:** make requests through `http://localhost:8080/` succeed even when traffic pauses for a few seconds. The check sends requests 3 seconds apart.

<details>
<summary>Hint 1: Reproduce the pattern yourself</summary>
<pre><code>for i in 1 2 3; do curl -s -o /dev/null -w "request $i -> %{http_code}\n" http://localhost:8080/; sleep 3; done
tail -n 8 /opt/prodbreak/logs/gateway.log
tail -n 8 /opt/prodbreak/logs/app.log
cat /opt/prodbreak/app.conf</code></pre>
Notice *which* request fails and what the app logged around the same time. What number in <code>app.conf</code> is smaller than your sleep?
</details>

<details>
<summary>Hint 2: Root cause</summary>
The app closes any keep-alive connection that sits idle for <code>KEEPALIVE_TIMEOUT=2</code> seconds. The gateway doesn't know that: it still believes its pooled connection is fine (it is allowed 60s), so it writes the next request onto a socket the app already hung up. It gets an empty reply or a reset, and returns 502. The retry works because the gateway then opens a fresh connection.
<br><br>
Rule: <b>the app's idle timeout must be longer than the proxy's</b>, so the proxy always closes first and never reuses a dead socket.
</details>

<details>
<summary>Solution</summary>
Raise the app's keep-alive timeout above the gateway's 60s and restart the app:
<pre><code>sed -i 's/^KEEPALIVE_TIMEOUT=.*/KEEPALIVE_TIMEOUT=75/' /opt/prodbreak/app.conf
/opt/prodbreak/restart-app.sh
for i in 1 2 3; do curl -s -o /dev/null -w "request $i -> %{http_code}\n" http://localhost:8080/; sleep 3; done</code></pre>
(The first request after the restart may still fail once: the gateway's old pooled connection died with the old process. That's the same bug, one last time.)
<br><br>
Retries on the proxy side are a valid *mitigation*, but not a fix: a retried non-idempotent <code>POST</code> can be applied twice. Fix the timeout relationship.
</details>
