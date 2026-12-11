### Incident Ticket #801
Users calling the report endpoint (`http://localhost:8080/report`) get `504 Gateway Time-out` after about 2 seconds. The app process is running, shows no errors, and its own log says the requests returned `200`.

**Goal:** work out whether the app or the proxy is at fault, then fix it so `curl -s http://localhost:8080/report` returns `report-generated: 200 OK`. You can't make the report faster: it's a legitimately slow job.

<details>
<summary>Hint 1: Read the clock, then time each hop</summary>
<pre><code>curl -s -o /dev/null -w "via proxy: %{http_code} in %{time_total}s\n" http://localhost:8080/report
curl -s -o /dev/null -w "direct:    %{http_code} in %{time_total}s\n" http://localhost:3000/report
tail -n 3 /opt/prodbreak/logs/nginx-error.log
tail -n 3 /opt/prodbreak/logs/nginx-access.log</code></pre>
How long does the app *really* take? At what exact time does the proxy give up, and is that a coincidence?
</details>

<details>
<summary>Hint 2: Root cause</summary>
Directly, the app answers in about 4 seconds. Through the proxy the request dies at exactly 2.00 seconds with <code>upstream timed out (110: Connection timed out) while reading response header</code>. nginx's <code>proxy_read_timeout</code> is 2s, shorter than the endpoint's real latency, so nginx abandons the request while the app is still working (and then happily logs a 200 nobody receives).
</details>

<details>
<summary>Solution</summary>
Raise the read timeout above the endpoint's real latency, validate, reload:
<pre><code>sed -i 's/proxy_read_timeout 2s;/proxy_read_timeout 10s;/' /opt/prodbreak/nginx.conf
nginx -t -c /opt/prodbreak/nginx.conf
nginx -c /opt/prodbreak/nginx.conf -s reload
curl -s http://localhost:8080/report</code></pre>
</details>
