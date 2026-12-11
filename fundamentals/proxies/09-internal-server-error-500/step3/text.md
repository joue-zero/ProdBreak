### Incident Ticket #903
Customers can browse, but **checkout** fails: `curl -s -X POST http://localhost:8080/checkout` returns `500 Internal Server Error`. `GET` endpoints are fine. The developer who owns this says *"it works perfectly on my machine"* (they run the app as root during development). In production the app runs as the unprivileged user `pbapp`.

**Goal:** make `curl -s -X POST http://localhost:8080/checkout` return `receipt-saved`. Keep the app running as `pbapp`. Running it as root is not a fix.

<details>
<summary>Hint 1: Which request fails, and what does the traceback end with?</summary>
<pre><code>curl -s -o /dev/null -w "GET /  -> %{http_code}\n" http://localhost:8080/
curl -s -o /dev/null -w "POST /checkout -> %{http_code}\n" -X POST http://localhost:8080/checkout
tail -n 6 /opt/prodbreak/logs/app.log
ps -o user,pid,cmd -C python3 | grep app.py
ls -ld /opt/prodbreak/data; ls -l /opt/prodbreak/data</code></pre>
Who is the process running as? Who owns the directory the app is trying to write into?
</details>

<details>
<summary>Hint 2: Root cause</summary>
The traceback ends in <code>PermissionError: [Errno 13] Permission denied: '/opt/prodbreak/data/receipts.log'</code>. The app runs as <code>pbapp</code>, but <code>/opt/prodbreak/data</code> is owned by <code>root</code> with mode <code>755</code>, so only root may create files there. Reads are fine; only the endpoint that <b>writes</b> fails. As root (the developer's setup) permissions are never checked, which is why it "works on my machine".
</details>

<details>
<summary>Solution</summary>
Give the service user ownership of the directory it needs to write to (least privilege: only that directory):
<pre><code>chown pbapp:pbapp /opt/prodbreak/data
curl -s -X POST http://localhost:8080/checkout</code></pre>
No restart needed. Permissions are checked at the moment of each write.
</details>
