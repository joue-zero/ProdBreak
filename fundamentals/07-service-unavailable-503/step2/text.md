### Incident Ticket #702
Right after tonight's deploy, `http://localhost:8080/` returns `503 Service Unavailable`. The deploy pipeline "failed halfway", the team re-ran the app's tests and they are green, and the health endpoint answers fine: `curl http://localhost:3000/health` returns `ok`. HAProxy config is unchanged from yesterday.

**Goal:** restore service so `curl -s http://localhost:8080/` returns `orders-api: 200 OK`. Don't just restart the whole proxy and hope: find *why* the healthy server isn't receiving traffic.

<details>
<summary>Hint 1: Ask HAProxy for the server's state, and read the deploy log</summary>
<pre><code>cat /opt/prodbreak/logs/haproxy.log | tail -n 8
cat /opt/prodbreak/deploy.log
echo "show servers state" | socat stdio /opt/prodbreak/haproxy.sock</code></pre>
In the <code>show servers state</code> output, <code>srv_admin_state</code> is <code>0</code> for a normal server. What is it here, and what did the deploy do to cause it?
</details>

<details>
<summary>Hint 2: Root cause</summary>
The deploy script drained the server, then put it into maintenance (<code>set server orders/app1 state maint</code>) through HAProxy's runtime socket, then <b>aborted</b> before its final step (<code>state ready</code>). The server is healthy, but an operator-set state overrides health checks. Runtime socket changes live only in HAProxy's memory; they aren't in <code>haproxy.cfg</code>, which is why the config "looks unchanged".
</details>

<details>
<summary>Solution</summary>
Put the server back in rotation through the runtime API:
<pre><code>echo "set server orders/app1 state ready" | socat stdio /opt/prodbreak/haproxy.sock
sleep 2
curl -s http://localhost:8080/</code></pre>
Proper fix afterwards: make the deploy script restore state in a <code>trap</code> so an aborted deploy can never leave a server out of rotation.
</details>
