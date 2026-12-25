### Incident Ticket #1301
It is 09:12. Everybody who uses the reporting server says the same thing: *"Queries that took a moment now take forever."* It started around 9:00. Nobody told you about any change.

**Goal:** make `python3 /opt/prodbreak/bin/report_query.py` fast again, and make sure tomorrow morning is fine too.

The bank still needs whatever you find running, just not right now. Note: the lab started the job for you when this step loaded, so its real start time is "a minute ago", not 09:00.

<details>
<summary>Hint 1: Where to look</summary>
<pre><code>python3 /opt/prodbreak/bin/report_query.py    # feel the problem first
top                                           # q to quit
iostat -dx 1 3                                # ignore the first report</code></pre>
</details>

<details>
<summary>Hint 2: How to read what you see</summary>
In <code>top</code>, look at the <code>%Cpu(s)</code> line. <code>us</code> is programs computing, <code>id</code> is idle, and <code>wa</code> is "idle, but waiting for the disk". A high <code>wa</code> with a low <code>us</code> means the CPU is bored and the disk is the problem.<br><br>In <code>iostat</code>, <code>r_await</code> is how many milliseconds a read waits, and <code>aqu-sz</code> is how many requests are queued. Now find who sends them:
<pre><code>pidstat -d 1 3          # disk use per process
iotop -oPb -n 1         # the same, sorted, with full commands
ps -eo pid,ppid,user,lstart,cmd | grep backup</code></pre>
<code>ppid</code> is the parent. If you kill a worker, will its parent just start another one?
</details>

<details>
<summary>Hint 3: Root cause</summary>
The user <code>backup</code> runs <code>backup_exports.sh</code>, whose <code>dd</code> workers read the same disk your query needs. The query is the victim. Why is a backup running in the morning?
<pre><code>cat /etc/cron.d/nilebank-backup</code></pre>
The comment says 9 PM, but cron uses a 24-hour clock: <code>0 9 * * *</code> is 9 <b>AM</b>. The fields are minute, hour, day of month, month, weekday.
</details>

<details>
<summary>Solution</summary>
In real life, call the storage team first. Then stop the script itself before its workers, or it starts new ones, and correct the schedule:
<pre><code>pkill -f backup_exports.sh
pkill -f 'of=/dev/null bs=4M'
sed -i 's/^0 9 /0 21 /' /etc/cron.d/nilebank-backup
python3 /opt/prodbreak/bin/report_query.py</code></pre>
Killing the job fixes today. Fixing the schedule fixes tomorrow. A restart of the server would have "worked" too, and the problem would have been back at 09:00.
</details>
