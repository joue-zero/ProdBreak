### Incident Ticket #304
Orders fails with `500 cannot record order: No space left on device`. The data volume is at `/opt/prodbreak/data`. A colleague already "cleaned up" by deleting the big debug trace file there, but nothing changed: `df` still says 100%, and `du` says the directory is nearly empty. They are convinced `df` is lying.

**Goal:** make `curl -s http://localhost:8080/` return `orders-api: 200 OK (v2)` again, and bring the data volume **below 50% used**. Do not delete or restart the orders service itself.

<details>
<summary>Hint 1: Two tools, two answers. Why?</summary>
<pre><code>df -h /opt/prodbreak/data
du -sh /opt/prodbreak/data
ls -la /opt/prodbreak/data
lsof +L1 2>/dev/null | head
# or without lsof:
ls -l /proc/*/fd 2>/dev/null | grep deleted</code></pre>
<code>df</code> asks the filesystem how many blocks are used. <code>du</code> adds up the files it can find in directories. What kind of file consumes blocks but has no directory entry?
</details>

<details>
<summary>Hint 2: Root cause</summary>
<code>rm</code> only removes the file's <i>name</i>. The blocks are released when the last open handle closes. A process (<code>/opt/prodbreak/bin/tracer.py</code>, a leftover debug tracer) still holds the file open, so <code>ls -l /proc/PID/fd</code> shows <code>... -> /opt/prodbreak/data/trace.log (deleted)</code> and <code>lsof +L1</code> lists it with link count 0. Deleting it again changes nothing: there is no name left to delete.
</details>

<details>
<summary>Solution</summary>
Identify the holder, then either stop it or empty the file through its descriptor:
<pre><code>lsof +L1 | grep prodbreak          # note the PID and the FD number
# Option A: the tracer is a leftover, stop it
kill $(pgrep -f /opt/prodbreak/bin/tracer.py)
# Option B: keep the process, free the space via its descriptor
#   : > /proc/&lt;PID&gt;/fd/&lt;FD&gt;
df -h /opt/prodbreak/data
curl -s http://localhost:8080/</code></pre>
Rule of thumb: for log files, <i>truncate</i> (<code>: &gt; file</code>) instead of <code>rm</code> while the writer is running, or use logrotate with <code>copytruncate</code> / a reload signal so the writer reopens its file.
</details>
