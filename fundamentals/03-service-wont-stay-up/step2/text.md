### Incident Ticket #302
Release v2 of orders was deployed an hour ago. The supervisor shows it crashing and restarting every few seconds, yet `curl localhost:8080` still returns *something*, and it isn't v2. The deploy script reported success.

**Goal:** make `curl -s http://localhost:8080/` return `orders-api: 200 OK (v2)`. Don't change the new release's port.

<details>
<summary>Hint 1: Read the crash, then find who is in the way</summary>
<pre><code>tail -n 4 /opt/prodbreak/logs/supervisor.log
tail -n 5 /opt/prodbreak/logs/orders.log
curl -s localhost:8080/
ss -ltnp 'sport = :8080'</code></pre>
What does the traceback end with? Which process does <code>ss</code> say owns port 8080, and is it the supervised service?
</details>

<details>
<summary>Hint 2: Root cause</summary>
The log ends with <code>OSError: [Errno 98] Address already in use</code> and exit code 1. The v2 app is healthy but cannot bind: a stale process from the previous release still owns port 8080 and answers the requests. <code>ss -ltnp</code> prints its PID (<code>pid=NNNN</code>). Check what it is with <code>ps -fp NNNN</code>: it is <code>/opt/prodbreak/old/orders-v1.py</code>, started by the old deploy and never stopped.
</details>

<details>
<summary>Solution</summary>
Stop the stale process by PID (not <code>pkill python</code>), then let the supervisor start v2:
<pre><code>PID=$(ss -ltnp 'sport = :8080' | grep -o 'pid=[0-9]*' | head -n1 | cut -d= -f2)
ps -fp $PID
kill $PID
sleep 3
curl -s http://localhost:8080/</code></pre>
Use SIGTERM first (<code>kill</code>); escalate to <code>kill -9</code> only if it ignores it. Then fix the deploy script so the old release is stopped *before* the new one starts.
</details>
