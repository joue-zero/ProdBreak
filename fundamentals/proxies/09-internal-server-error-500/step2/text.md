### Incident Ticket #902
`http://localhost:8080/orders` returns `500 Internal Server Error`; the home page works. The nginx logs are spotless. The DBA says: *"We upgraded the database last night; it's healthy, I can see it running."*

**Goal:** make `curl -s http://localhost:8080/orders` return `orders: 3 rows`. Don't touch the database: it's fine.

<details>
<summary>Hint 1: What is the app trying to reach?</summary>
<pre><code>tail -n 8 /opt/prodbreak/logs/app.log
cat /opt/prodbreak/app.conf
ss -ltnp | grep -E '5432|5433'</code></pre>
What exact error does the traceback end with? Which port does the app's config point at, and which port is the database really listening on?
</details>

<details>
<summary>Hint 2: Root cause</summary>
The traceback ends in <code>URLError: &lt;urlopen error [Errno 111] Connection refused&gt;</code>. It's the same "refused" idea as the 502 lab, one hop deeper: <code>app.conf</code> says <code>DB_PORT=5432</code>, but the upgrade moved the database to <code>5433</code>. The app caught the exception and answered 500, so *this* time the proxy received a valid response, which is why nginx logs look clean.
</details>

<details>
<summary>Solution</summary>
<pre><code>sed -i 's/^DB_PORT=.*/DB_PORT=5433/' /opt/prodbreak/app.conf
/opt/prodbreak/restart-app.sh
curl -s http://localhost:8080/orders</code></pre>
</details>
