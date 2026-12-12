### Incident Ticket #803
`http://localhost:8080/export` returns `504 Gateway Time-out` after about 3 seconds. The platform team swears *"the edge proxy's timeout is a generous 60s, so it can't be us."* There are two nginx layers in front of the app:

![Two nginx layers: edge, gateway and app with their timeouts](https://raw.githubusercontent.com/joue-zero/ProdBreak/main/fundamentals/08-gateway-timeout-504/assets/two-layers.png)

The export is legitimately slow (about 5 seconds).

**Goal:** make `curl -s http://localhost:8080/export` return `export-ready`. Find out **which layer actually produced the 504** before you change anything. Each proxy has its own config under `/opt/prodbreak/` and its own logs.

<details>
<summary>Hint 1: Whose 504 is it? Read both access logs</summary>
<pre><code>curl -s -o /dev/null -w "edge: %{http_code} in %{time_total}s\n" http://localhost:8080/export
curl -s -o /dev/null -w "gateway: %{http_code} in %{time_total}s\n" http://localhost:8081/export
curl -s -o /dev/null -w "app: %{http_code} in %{time_total}s\n" http://localhost:3000/export
tail -n 2 /opt/prodbreak/logs/edge-access.log
tail -n 2 /opt/prodbreak/logs/gateway-access.log
grep -n timeout /opt/prodbreak/edge.conf /opt/prodbreak/gateway.conf</code></pre>
In the <b>edge</b> log, what is <code>upstream_status</code>? Which layer's error log says <code>upstream timed out</code>?
</details>

<details>
<summary>Hint 2: Root cause</summary>
The edge's log shows <code>upstream_status=504</code>: the edge got a 504 from the gateway and simply relayed it. The gateway is the layer whose own timer fired (<code>proxy_read_timeout 3s</code>), while the app needs about 5s. The edge's generous 60s never mattered. Timeouts must be ordered <code>app work &lt; gateway &lt; edge</code>.
</details>

<details>
<summary>Solution</summary>
Raise the gateway's timeout above the app's work time and keep it below the edge's 60s:
<pre><code>sed -i 's/proxy_read_timeout 3s;/proxy_read_timeout 30s;/' /opt/prodbreak/gateway.conf
nginx -t -c /opt/prodbreak/gateway.conf
nginx -c /opt/prodbreak/gateway.conf -s reload
curl -s http://localhost:8080/export</code></pre>
The check also enforces the ordering rule: the inner timeout must not exceed the outer one.
</details>
