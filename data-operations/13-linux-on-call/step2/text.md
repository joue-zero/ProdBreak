### Incident Ticket #1302
Analysts get errors from the query gateway: *"500 No space left on device"*. A colleague already found a huge log file and deleted it. *"I freed the space,"* he says, *"but it is still broken."*

**Goal:** make `curl -s http://localhost:8080/` return `query gateway: 200 OK`, and keep it that way.

**Rule:** 40 analysts have open sessions, so you may **not restart or kill** the gateway. If you do, restart the scenario.

<details>
<summary>Hint 1: Where to look</summary>
<pre><code>curl -s http://localhost:8080/
df -h /opt/prodbreak/data        # what the filesystem says
du -sh /opt/prodbreak/data       # what you can find by walking the folders
df -i /opt/prodbreak/data        # not out of file slots?</code></pre>
</details>

<details>
<summary>Hint 2: How to read what you see</summary>
<code>df</code> says the volume is full and <code>du</code> finds almost nothing. That gap means the space belongs to a file that no longer has a name. Linux frees a deleted file only when the last program using it closes it. Find that program:
<pre><code>lsof +L1</code></pre>
<code>+L1</code> lists open files with fewer than one name. Note the <b>PID</b> and the number in the <b>FD</b> column (for example <code>3w</code> means handle 3, open for writing).
</details>

<details>
<summary>Hint 3: Root cause</summary>
The gateway still holds the deleted <code>gateway.log</code> open. You can reach the file through the process's own handle: <code>/proc/PID/fd/NUMBER</code>.<br><br>But free it and watch <code>df</code> for a minute: it fills up again. Why does a gateway write that much?
<pre><code>cat /opt/prodbreak/gateway.conf</code></pre>
<code>LOG_LEVEL=DEBUG</code> was left on after some investigation.
</details>

<details>
<summary>Solution</summary>
Stop the flood first, then empty the file through the handle:
<pre><code>sed -i 's/^LOG_LEVEL=.*/LOG_LEVEL=INFO/' /opt/prodbreak/gateway.conf
PID=$(pgrep -f gateway.py)
ls -l /proc/$PID/fd | grep deleted          # find the handle number
truncate -s 0 /proc/$PID/fd/3               # use the number you saw
df -h /opt/prodbreak/data
curl -s http://localhost:8080/</code></pre>
Next time, empty an active log with <code>truncate -s 0 file</code> instead of <code>rm</code>. Lab 03 case 4 has the simpler version, where restarting is allowed. On a Cloudera cluster you would change a log level in Cloudera Manager, because it generates the config files.
</details>
