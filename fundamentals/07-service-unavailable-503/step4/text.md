### Incident Ticket #704
After a marketing email went out, about half of all requests to `http://localhost:8080/` return `503`, yet the app's CPU is idle and its logs show *no errors* (it barely sees the traffic). One request at a time works perfectly. Support says *"the site is down under load."*

**Goal:** the check fires **20 simultaneous requests** from one client and expects no `503`s (at least 18 must return `200`). Keep *some* protection in place: don't delete rate limiting entirely.

<details>
<summary>Hint 1: Reproduce the burst and read nginx's words</summary>
<pre><code>seq 20 | xargs -P 20 -I{} curl -s -o /dev/null -w '%{http_code}\n' http://localhost:8080/ | sort | uniq -c
tail -n 5 /opt/prodbreak/logs/nginx-error.log
grep -n limit_req /opt/prodbreak/nginx.conf</code></pre>
What does the error log say about the zone? How many requests per second is one client allowed, and how many may arrive at once?
</details>

<details>
<summary>Hint 2: Root cause</summary>
<code>limit_req_zone ... rate=2r/s</code> plus <code>limit_req zone=api;</code> with <b>no burst</b> means a client may send 2 requests per second and anything that arrives faster is rejected immediately, with nginx's default status: <code>503</code>. A burst of 20 at once (normal for a browser opening a page, or many users behind one NAT address) trips it. The log line is <code>limiting requests, excess: N by zone "api"</code>. The app never saw those requests, which is why it looks idle.
</details>

<details>
<summary>Solution</summary>
Allow a burst, and return the honest status code for throttling:
<pre><code>sed -i 's/limit_req zone=api;/limit_req zone=api burst=30 nodelay;\n      limit_req_status 429;/' /opt/prodbreak/nginx.conf
nginx -t -c /opt/prodbreak/nginx.conf
nginx -c /opt/prodbreak/nginx.conf -s reload
seq 20 | xargs -P 20 -I{} curl -s -o /dev/null -w '%{http_code}\n' http://localhost:8080/ | sort | uniq -c</code></pre>
<code>429 Too Many Requests</code> (ideally with <code>Retry-After</code>) lets clients and dashboards tell "throttled" from "outage". A <code>503</code> pages the on-call for a problem that isn't one.
</details>
