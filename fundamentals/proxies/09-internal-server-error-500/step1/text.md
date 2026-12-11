### Incident Ticket #901
Right after today's release, `http://localhost:8080/pay` returns `500 Internal Server Error`. The home page `http://localhost:8080/` is fine, and so is every other endpoint. The release notes say only *"refactored payment client, no config changes needed."*

**Goal:** make `curl -s http://localhost:8080/pay` return `payment-ok`.

<details>
<summary>Hint 1: Read the app's own words</summary>
<pre><code>curl -i http://localhost:8080/pay
curl -i http://localhost:3000/pay
tail -n 12 /opt/prodbreak/logs/app.log
grep -n environ /opt/prodbreak/app.py
cat /opt/prodbreak/app.env</code></pre>
Is the 500 the same when you bypass the proxy? What is the <b>last line</b> of the traceback? Compare the name in the code with the names in the env file.
</details>

<details>
<summary>Hint 2: Root cause</summary>
The traceback ends in <code>KeyError: 'PAYMENTS_API_KEY'</code>. The refactored code reads <code>PAYMENTS_API_KEY</code> (plural), but the environment file only defines <code>PAYMENT_API_KEY</code> (singular), the old name. "No config changes needed" was wrong. It only fails on <code>/pay</code> because that's the only code path that reads it, at request time rather than at startup.
</details>

<details>
<summary>Solution</summary>
Fix the variable name in the env file and restart the app (env vars are read at process start):
<pre><code>sed -i 's/^PAYMENT_API_KEY=/PAYMENTS_API_KEY=/' /opt/prodbreak/app.env
/opt/prodbreak/restart-app.sh
curl -s http://localhost:8080/pay</code></pre>
Preventive fix: have the app validate required variables at <b>startup</b> and refuse to boot if one is missing, so a bad config fails the deploy instead of failing users one request at a time.
</details>
