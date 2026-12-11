### Incident Ticket #804
`http://localhost:8080/orders` returns `504` after 5 seconds, and so does calling the app directly with `curl http://localhost:3000/orders`: it just hangs. The app process is healthy and CPU is idle. The database process is up (`curl http://localhost:5432/health` answers instantly), and the app log shows it *started* a query but never finished it. This worked fine until about an hour ago.

**Goal:** make `curl -s http://localhost:8080/orders` return `orders: 3 rows` again, **without restarting the app or the database**. Find out what the app is waiting for, and who is responsible.

<details>
<summary>Hint 1: Follow the wait</summary>
<pre><code>tail -n 5 /opt/prodbreak/logs/app.log
tail -n 8 /opt/prodbreak/logs/db.log
ss -tnp | grep 5432
curl -s -m 3 -w "\n(%{http_code})\n" http://localhost:5432/health</code></pre>
The app is connected to the db and waiting. The db log should say who holds the lock: take that client's source port, then find which process owns the other end of that connection (<code>ss -tnp</code>, then <code>ps -fp PID</code>).
</details>

<details>
<summary>Hint 2: Root cause</summary>
The db log shows <code>BEGIN: session 127.0.0.1:NNNNN holds the lock</code>. Matching that port in <code>ss -tnp</code> leads to a process running <code>/opt/prodbreak/migration.py</code>: a migration that opened a transaction, took a lock, and never finished (it's sleeping). Every query now queues behind that lock, the app has <b>no timeout</b> on its db call, so it waits forever, and nginx gives up after 5s: 504. The health check passes because it never touches the lock.
</details>

<details>
<summary>Solution</summary>
Kill the stuck migration; the db releases its lock when the session disconnects:
<pre><code>pkill -f /opt/prodbreak/migration.py
sleep 1
curl -s http://localhost:8080/orders</code></pre>
In production you'd cancel the specific session (e.g. <code>pg_terminate_backend</code>), then fix the cause: migrations get <code>lock_timeout</code>/<code>statement_timeout</code>, and the app gets a short <b>timeout on every database call</b> so a hung dependency becomes a fast, clear error instead of a pile-up.
</details>
