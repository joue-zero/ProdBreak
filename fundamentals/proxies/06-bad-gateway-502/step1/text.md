### Incident Ticket #601
`curl -i http://localhost:8080/` returns `502 Bad Gateway`. nginx is running. A teammate in chat insists *"the app must be down, restart everything."*

**Goal:** find out whether the app is really down, and fix it so `curl -s http://localhost:8080/` returns `orders-api: 200 OK`. Don't restart things blindly: prove the cause first.

<details>
<summary>Hint 1: Ask the proxy, then ask the app directly</summary>
<pre><code>curl -i http://localhost:8080/
tail -n 5 /opt/prodbreak/logs/nginx-error.log
ss -ltnp | grep -E '3000|3001|8080'
curl -i http://localhost:3000/</code></pre>
What address does nginx say it tried to reach? What is actually listening, and on which ports?
</details>

<details>
<summary>Hint 2: Root cause</summary>
nginx logs <code>connect() failed (111: Connection refused) while connecting to upstream</code> for <code>127.0.0.1:3001</code>. <code>ss</code> shows the app listening on <code>3000</code>. "Refused" means the operating system answered "nobody is listening on that port": the app is healthy, the proxy is just knocking on the wrong door.
</details>

<details>
<summary>Solution</summary>
Point <code>proxy_pass</code> at the real port, validate, reload (no restart needed):
<pre><code>sed -i 's/127.0.0.1:3001/127.0.0.1:3000/' /opt/prodbreak/nginx.conf
nginx -t -c /opt/prodbreak/nginx.conf
nginx -c /opt/prodbreak/nginx.conf -s reload
curl -s http://localhost:8080/</code></pre>
</details>
