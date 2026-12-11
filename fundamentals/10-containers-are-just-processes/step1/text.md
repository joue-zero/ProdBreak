### Incident Ticket #1001
Stopping the `orders-worker` container always takes the full timeout, and the worker never gets to flush its in-memory orders: after every deploy a handful of orders are lost. `stop-c1.sh` ("docker stop") sends `SIGTERM` and waits up to 5 seconds, then falls back to `SIGKILL`. Developers insist *"the worker is a normal bash script, `kill` always works on it."*

**Goal:** `stop-c1.sh` must stop the container **gracefully within 3 seconds**, and the worker must log `orders-worker: clean exit` on the way out. Edit the entrypoint at `/opt/prodbreak/c1/entrypoint.sh`. Check restarts the container (`run-c1.sh`) and then stops it.

<details>
<summary>Hint 1: Try it by hand, and look at which PID the worker has</summary>
<pre><code>/opt/prodbreak/bin/run-c1.sh
P=$(cat /opt/prodbreak/run/c1.pid)
grep NSpid /proc/$P/status        # host pid, then the pid inside the namespace
kill -TERM $P; sleep 2; kill -0 $P && echo "still alive after SIGTERM"
tail -n 3 /opt/prodbreak/logs/c1.log
cat /opt/prodbreak/c1/entrypoint.sh</code></pre>
What is the process's PID <i>inside</i> its namespace? Does the entrypoint handle SIGTERM?
</details>

<details>
<summary>Hint 2: Root cause</summary>
<code>NSpid</code> shows two numbers: the host PID and <code>1</code>. The worker is <b>PID 1 of its namespace</b>. The kernel gives PID 1 no default signal actions, so a signal from outside is <i>ignored</i> unless the process installed a handler (SIGKILL and SIGSTOP are the exceptions). The entrypoint is a bash loop with no <code>trap</code>, so SIGTERM is silently dropped until the stop script gives up and uses SIGKILL, which can't be handled, so no clean-up ever runs.
</details>

<details>
<summary>Solution</summary>
Install a SIGTERM handler. In bash the handler runs between commands, so keep the loop's waits short:
<pre><code>cat > /opt/prodbreak/c1/entrypoint.sh <<'EOF'
#!/bin/bash
echo "orders-worker: started as pid $$"
trap 'echo "orders-worker: SIGTERM received, flushing orders"; sleep 0.3; echo "orders-worker: clean exit"; exit 0' TERM
while true; do
  echo "orders-worker: processed a batch"
  sleep 1
done
EOF
/opt/prodbreak/bin/run-c1.sh
/opt/prodbreak/bin/stop-c1.sh
tail -n 3 /opt/prodbreak/logs/c1.log</code></pre>
In real images, either handle the signal in the app, or run an init as PID 1 (<code>docker run --init</code>, <code>tini</code>) that forwards signals and reaps zombies. And make sure the shell doesn't sit in front of your app (<code>exec ./app</code>).
</details>
