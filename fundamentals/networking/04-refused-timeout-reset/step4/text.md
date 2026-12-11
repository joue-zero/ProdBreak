### Incident Ticket #404
The orders *client* library is configured with the hostname `orders.internal` and reports `Connection refused` on `http://orders.internal:8080/`. But you're sure the service is healthy: `curl http://127.0.0.1:8080/` works, the service listens on `127.0.0.1:8080`, and nothing changed in the app. Another team says *"DNS must be broken."*

**Goal:** make `curl -s http://orders.internal:8080/` return `orders-api: 200 OK`. Keep the service exactly as is (still bound to `127.0.0.1`): the fix is in how the *name* resolves.

<details>
<summary>Hint 1: Resolve first, connect second</summary>
<pre><code>getent hosts orders.internal
curl -sv -m 3 http://orders.internal:8080/ 2>&1 | head -n 6
ss -ltnp | grep 8080
grep -n orders.internal /etc/hosts
grep '^hosts' /etc/nsswitch.conf</code></pre>
Which IP does <code>curl</code> say it is connecting to? Is it the address the app is listening on?
</details>

<details>
<summary>Hint 2: Root cause</summary>
<code>getent hosts orders.internal</code> returns <code>127.0.0.2</code>, but the app listens on <code>127.0.0.1</code> only. The answer comes from a stale line in <code>/etc/hosts</code>. <code>nsswitch.conf</code> lists <code>files</code> before <code>dns</code>, so the hosts file wins and real DNS is never even asked. The "connection refused" was truthful: nothing listens on <code>127.0.0.2:8080</code>. Same symptom as case 1, but the bug is in name resolution, not in the service.
</details>

<details>
<summary>Solution</summary>
Correct the override (or remove it so real DNS answers):
<pre><code>sed -i 's/^127.0.0.2 orders.internal/127.0.0.1 orders.internal/' /etc/hosts
getent hosts orders.internal
curl -s http://orders.internal:8080/</code></pre>
</details>
