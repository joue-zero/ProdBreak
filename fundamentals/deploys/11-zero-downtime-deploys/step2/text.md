### Incident Ticket #1102
This morning's deploy of `v4` aborted with *"never became healthy, aborting (old version stays live)"*. Nobody changed the app between `v3` and `v4`. Ops notes that "the deploy script's stop step always reports success".

**Goal:** make `/opt/prodbreak/bin/deploy.sh v4` succeed, and make sure that after a deploy **exactly one copy** of the app is running (`pgrep -fc /opt/prodbreak/app.py` prints `1`). Check runs one deploy and counts.

<details>
<summary>Hint 1: Why is v4 unhealthy?</summary>
<pre><code>/opt/prodbreak/bin/deploy.sh v4; echo "exit=$?"
cat /opt/prodbreak/current.port
tail -n 5 /opt/prodbreak/logs/app-9002.log
curl -s localhost:9002/health
ss -ltnp 'sport = :9001 or sport = :9002'
ps -ef --forest | grep -E 'run-app|app.py' | grep -v grep</code></pre>
Which port did v4 try to use, and what is already there? Which version answers on that port? Look at the process tree: what is the parent of each <code>python3</code>?
</details>

<details>
<summary>Hint 2: Root cause</summary>
Deploys alternate between ports 9001 and 9002. v4 wants <code>:9002</code>, but a <i>stale copy of an older release</i> still owns it (its <code>/health</code> answers <code>ok v2</code>, not <code>ok v4</code>, which is why the health check refuses it). It leaked because the app is started by a wrapper, <code>bin/run-app.sh</code>, whose last step is <code>python3 /opt/prodbreak/app.py</code> <i>without</i> <code>exec</code>. The pid file holds the <b>wrapper's</b> PID. On every deploy, <code>kill -TERM</code> kills the wrapper (the shell dies on SIGTERM), the python child never receives the signal, and it is reparented to PID 1 and keeps running and holding its port.
</details>

<details>
<summary>Solution</summary>
Three parts: prevent the leak, clean up the leftovers, redeploy.
<pre><code># 1. make the wrapper hand its PID to the app
sed -i 's|^python3 /opt/prodbreak/app.py|exec python3 /opt/prodbreak/app.py|' /opt/prodbreak/bin/run-app.sh
# 2. kill the leaked old copy on :9002 (by PID, from ss)
kill $(ss -ltnp 'sport = :9002' | grep -o 'pid=[0-9]*' | head -n1 | cut -d= -f2)
# 3. deploy, then sweep: the version that was live BEFORE your fix still has the old wrapper
/opt/prodbreak/bin/deploy.sh v4
pgrep -af /opt/prodbreak/app.py        # a leftover from the previous slot may remain
</code></pre>
If a leftover remains, stop it by PID. From now on every instance is started with <code>exec</code>, so one SIGTERM reaches the real app and each deploy ends with a single copy. (Signalling the whole process group, <code>kill -TERM -- -$OLDPID</code>, is a workable alternative in <code>deploy.sh</code>, because the instance was started with <code>setsid</code>.)
</details>
