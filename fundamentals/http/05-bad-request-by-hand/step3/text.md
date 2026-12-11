### Incident Ticket #503
A growing number of customers get `400 Bad Request`, and the app logs never show those requests (it's rejected before it gets there). Support noticed that it only affects people who have been logged in for a while or who used the new feature-flag toggles, and that "clearing cookies fixes it". Plain requests like `curl http://localhost:8080/` work fine for everyone else.

**Goal:** make a request carrying a large session cookie succeed. The check sends a `Cookie` of about 3000 bytes and expects `orders-api: 200 OK`.

<details>
<summary>Hint 1: Reproduce with a big cookie, then read the log</summary>
<pre><code>COOKIE=$(python3 -c "print('a'*3000)")
curl -s -o /dev/null -w "small: %{http_code}\n" http://localhost:8080/
curl -s -o /dev/null -w "3KB cookie: %{http_code}\n" -H "Cookie: session=$COOKIE" http://localhost:8080/
tail -n 3 /opt/prodbreak/logs/nginx-error.log
grep -n buffer /opt/prodbreak/nginx.conf</code></pre>
Which limit in the nginx config is smaller than the request header you just sent?
</details>

<details>
<summary>Hint 2: Root cause</summary>
nginx logs <code>client sent too long header line: "Cookie: session=aaaa..."</code>. The config sets <code>large_client_header_buffers 4 1k;</code>: no header line may exceed 1 KB. The cookie grew past that over time (session data, flags, tracking), so those users get a <code>400</code> from nginx before the app ever sees them. That's why app logs are silent.
</details>

<details>
<summary>Solution</summary>
Raise the limit sensibly, validate and reload:
<pre><code>sed -i 's/large_client_header_buffers 4 1k;/large_client_header_buffers 4 16k;/' /opt/prodbreak/nginx.conf
nginx -t -c /opt/prodbreak/nginx.conf
nginx -c /opt/prodbreak/nginx.conf -s reload
COOKIE=$(python3 -c "print('a'*3000)"); curl -s -H "Cookie: session=$COOKIE" http://localhost:8080/</code></pre>
That treats the symptom. The real fix is to stop the cookie growing (keep session state server-side, store only an ID in the cookie). Browsers also cap cookies at about 4 KB each, so unbounded growth always ends badly.
</details>
