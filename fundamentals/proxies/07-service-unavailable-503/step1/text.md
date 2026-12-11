### Incident Ticket #701
Every request to `http://localhost:8080/` returns `503 Service Unavailable` with the body *"No server is available to handle this request."* The app process is running and `curl http://localhost:3000/` works when you call it directly. HAProxy is the front door.

**Goal:** make `curl -s http://localhost:8080/` return `orders-api: 200 OK`.

<details>
<summary>Hint 1: What does the proxy think of its backend?</summary>
<pre><code>curl -i http://localhost:8080/
curl -i http://localhost:3000/
cat /opt/prodbreak/logs/haproxy.log | grep -i -E 'DOWN|UP|server'
cat /opt/prodbreak/haproxy.cfg</code></pre>
HAProxy decided its only server is DOWN. What <b>reason</b> does it give, and which URL is it checking?
</details>

<details>
<summary>Hint 2: Root cause</summary>
The log says <code>Server orders/app1 is DOWN, reason: Layer7 wrong status, code: 404</code>. HAProxy's health check requests <code>GET /healthz</code>, but this app only serves <code>/health</code>. The app is perfectly healthy, yet by the proxy's definition of "healthy" it is not, so there are zero eligible servers and every request gets 503. Test the exact check yourself: <code>curl -i localhost:3000/healthz</code> vs <code>/health</code>.
</details>

<details>
<summary>Solution</summary>
Point the check at the real endpoint, validate, restart HAProxy:
<pre><code>sed -i 's#httpchk GET /healthz#httpchk GET /health#' /opt/prodbreak/haproxy.cfg
/opt/prodbreak/restart-haproxy.sh
sleep 3
curl -s http://localhost:8080/</code></pre>
Alternative fix: add a <code>/healthz</code> route to the app. Either is valid; what matters is that the check and the app agree.
</details>
