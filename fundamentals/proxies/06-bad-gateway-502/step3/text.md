### Incident Ticket #603
The orders API mostly works, but some order pages return `502 Bad Gateway`. Support says: *"Order 1 and 3 load fine, 2 and 4 are broken. It's random, maybe a flaky network."* The app process never restarts and `curl http://localhost:8080/` is healthy.

**Goal:** make `http://localhost:8080/orders/1` through `/orders/4` all return `200`, and `/orders/99` return `404` (an unknown order is a *client* error, not a gateway error).

<details>
<summary>Hint 1: Is it random?</summary>
<pre><code>for i in 1 2 3 4; do curl -s -o /dev/null -w "order $i -> %{http_code}\n" http://localhost:8080/orders/$i; done
tail -n 5 /opt/prodbreak/logs/nginx-error.log
tail -n 25 /opt/prodbreak/logs/app.log</code></pre>
Is it random, or deterministic per order? Which bucket does the nginx message put you in, and what does the app log reveal?
</details>

<details>
<summary>Hint 2: Root cause</summary>
nginx says <code>upstream prematurely closed connection while reading response header</code>: the app accepted the request and then dropped the connection without replying. The app log has a Python traceback: <code>TypeError: 'NoneType' object is not subscriptable</code> on <code>order["customer"]["email"]</code>. Guest checkouts have <code>customer = None</code>. The 502 isn't flaky: the code crashes on specific data.
</details>

<details>
<summary>Solution</summary>
Handle guest orders in <code>/opt/prodbreak/app.py</code>, then restart the app:
<pre><code>python3 - &lt;&lt;'EOF'
p = "/opt/prodbreak/app.py"
s = open(p).read()
s = s.replace('email = order["customer"]["email"]',
              'email = (order["customer"] or {}).get("email", "guest")')
open(p, "w").write(s)
EOF
/opt/prodbreak/restart-app.sh
for i in 1 2 3 4; do curl -s http://localhost:8080/orders/$i; done</code></pre>
Bonus thought: wrapping the whole handler in <code>try/except</code> would turn this into a <code>500</code>. That's better for the proxy but still a bug. A 502 here was the *symptom* of an unhandled crash.
</details>
