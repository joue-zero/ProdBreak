### Incident Ticket #303
Under normal traffic orders is fine. During the morning rush, clients start timing out even though the process is up, CPU is low and memory is fine. The supervisor shows no restarts at all. Each order takes about 2 seconds (it calls a slow backend), and during the rush around 100 clients are connected at once.

**Goal:** the service must handle **100 concurrent clients** and answer every one of them within 5 seconds. (Check runs exactly that load.)

<details>
<summary>Hint 1: Reproduce, then ask the process what it's doing</summary>
<pre><code>cd /tmp
seq 100 | xargs -P100 -I{} curl -s -o /dev/null -m 5 -w "%{http_code}\n" http://localhost:8080/ | sort | uniq -c
tail -n 4 /opt/prodbreak/logs/orders.log
PID=$(pgrep -f /opt/prodbreak/app.py | head -n1)
grep 'open files' /proc/$PID/limits
ls /proc/$PID/fd | wc -l</code></pre>
How many requests succeed? What does the log say about <code>accept</code>? Compare the number of descriptors in use with the limit.
</details>

<details>
<summary>Hint 2: Root cause</summary>
The log is full of <code>accept failed: [Errno 24] Too many open files</code>. Every client connection is a file descriptor. <code>/proc/PID/limits</code> shows <code>Max open files 40</code>, so after a few dozen concurrent connections the process cannot accept any more. The kernel still completes the TCP handshake and parks them in the listen queue, so clients connect, then wait until their timeout. The limit comes from the launcher: <code>cat /opt/prodbreak/bin/start.sh</code> has <code>ulimit -n 40</code>.
</details>

<details>
<summary>Solution</summary>
Raise the limit where the process is launched, then restart it (the supervisor brings it back):
<pre><code>sed -i 's/^ulimit -n .*/ulimit -n 4096/' /opt/prodbreak/bin/start.sh
pkill -f /opt/prodbreak/app.py
sleep 3
PID=$(pgrep -f /opt/prodbreak/app.py | head -n1); grep 'open files' /proc/$PID/limits</code></pre>
Limits are inherited at process start, so editing the file isn't enough: the running process keeps its old limit until it is restarted. Verify on the new PID. In production this is <code>LimitNOFILE=</code> in the systemd unit, or the container runtime's ulimit settings.
</details>
