### Incident Ticket #802
Intermittent `504`s on the **fast** endpoint `http://localhost:8080/` (it normally answers instantly). `/report` is slow by design (3s) and an internal nightly export job hits it constantly, straight at the app on port `3000`. Nothing crashes and no errors are logged. Last time someone "fixed" this by raising the proxy timeout to 30s: the 504s stopped, but now the whole site feels sluggish.

**Goal:** the fast endpoint must answer **quickly** (under 1.5s, repeatedly) *while the batch job keeps running*. The batch job must not be stopped, and `/report` is allowed to stay slow. Raising the proxy timeout is not the fix.

<details>
<summary>Hint 1: Is the app slow, or is the app *busy*?</summary>
<pre><code>for i in 1 2 3 4; do curl -s -o /dev/null -w "direct / -> %{time_total}s\n" http://localhost:3000/; done
ps -o pid,nlwp,cmd -C python3
ss -ltn | grep 3000
cat /opt/prodbreak/app.conf
tail -n 4 /opt/prodbreak/logs/nginx-error.log</code></pre>
Why is a trivial endpoint slow, but only sometimes? How many threads does the app have (<code>nlwp</code>)? What does <code>Recv-Q</code> on the listening socket mean?
</details>

<details>
<summary>Hint 2: Root cause</summary>
<code>app.conf</code> says <code>WORKERS=1</code>: the app handles one request at a time. While it sleeps 3s inside <code>/report</code> for the batch job, every other request, including the instant <code>/</code>, waits in the listen queue. nginx's 2s timer starts when it forwards the request, so whenever the wait exceeds 2s the user gets a 504. The app isn't broken, it's <b>saturated</b>: a one-lane road with a slow truck in front. Raising the timeout just makes people wait in the queue longer.
</details>

<details>
<summary>Solution</summary>
Give the app concurrency and restart it:
<pre><code>sed -i 's/^WORKERS=.*/WORKERS=8/' /opt/prodbreak/app.conf
/opt/prodbreak/restart-app.sh
for i in 1 2 3 4; do curl -s -o /dev/null -w "via proxy / -> %{http_code} in %{time_total}s\n" http://localhost:8080/; done</code></pre>
In real services this is "more gunicorn/uvicorn workers or threads", plus autoscaling and a **separate pool for slow endpoints** so they can never starve fast ones.
</details>
