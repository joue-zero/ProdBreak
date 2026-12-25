### Incident Ticket #1303
02:32, your phone rings: *"report-api is down."* You start it and it works. The same thing happened last night, and the night before. Its own log shows no error at all.

**Goal:** keep `report-api` alive while the nightly customer load runs, and keep the load's result correct.

You have three tools in `/opt/prodbreak/bin`: `api-ctl status`, `api-ctl start`, and `run-customer-load`, which replays what the scheduler does at 02:00.

**Rule:** server app03 has 200 MB of memory for everything, and there is no budget for more. (The lab uses a cgroup limit to play the part of a small server.)

<details>
<summary>Hint 1: Where to look</summary>
<pre><code>cd /opt/prodbreak
bin/api-ctl status
tail logs/report-api.log      # what did it say before it died?
tail logs/services.log        # how did it stop, and what else happened then?</code></pre>
</details>

<details>
<summary>Hint 2: How to read what you see</summary>
Exit codes above 128 mean "killed by signal", so 137 is 128 + 9: <b>SIGKILL</b>. A program can't log anything when that happens, which is why its log just stops. Nobody was logged in at 02:00, so ask the other possible killer, the kernel:
<pre><code>dmesg -T | grep -i 'killed process'
dmesg -T | grep -A 4 'Tasks state'</code></pre>
The table lists who used memory at that moment. <code>rss</code> is in pages of 4 kB, so multiply by 4 to get kB.
</details>

<details>
<summary>Hint 3: Root cause</summary>
Two processes are in the table. <code>report-api</code> is big (about 130 MB), but it is that big every day. The other one is the customer load. Together they pass 200 MB, and the kernel kills the <b>biggest</b>, not the guilty one.
<pre><code>cat /opt/prodbreak/load_customers.py</code></pre>
<code>rows = f.readlines()</code> pulls the whole file into memory before counting. The file grows every month, and now it no longer fits next to the API.
</details>

<details>
<summary>Solution</summary>
Read one line at a time instead. Edit <code>/opt/prodbreak/load_customers.py</code> so the middle looks like this:
<pre><code>total = 0
count = 0
with open("/opt/prodbreak/customers.csv") as f:
    for row in f:
        total += int(row.rstrip("\n").split(",")[2])
        count += 1</code></pre>
Then replay the night:
<pre><code>cd /opt/prodbreak
bin/api-ctl start
bin/run-customer-load
bin/api-ctl status</code></pre>
The result is the same and the memory use is tiny. In production you would also give the job its own limit (<code>MemoryMax=</code> in systemd), so next time it can only hurt itself.
</details>
