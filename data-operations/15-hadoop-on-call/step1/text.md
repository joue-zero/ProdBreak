### Incident Ticket #1501
07:40. *"My job `daily_risk` has been stuck since I submitted it. Is the cluster broken? Should I send it again?"*

**Goal:** get the user's **original** `daily_risk` job to finish successfully.

This is a real YARN: one ResourceManager and one NodeManager. The jobs are small stand-ins for Spark. Useful to know:

- Each `yarn` command takes a second or two and prints some `INFO` lines first. Ignore those.
- `/opt/prodbreak/chat.txt` has a colleague's reply, for when you need it.

<details>
<summary>Hint 1: Where to look</summary>
<pre><code>yarn application -list -appStates ACCEPTED,RUNNING
yarn node -list -all</code></pre>
<b>RUNNING</b> means the job has resources and is working. <b>ACCEPTED</b> means YARN has it, but it is still waiting for its first container. Which one is <code>daily_risk</code>? Is the node healthy?
</details>

<details>
<summary>Hint 2: How to read what you see</summary>
ACCEPTED means its code has not started, so there is no point in reading or tuning the code. YARN tells you what it is waiting for:
<pre><code>yarn application -status &lt;daily_risk application id&gt; | grep -A 1 Diagnostics
yarn queue -status etl</code></pre>
Compare <b>used capacity</b> with <b>max capacity</b> in the diagnostics. The node offers 8192 MB, the etl queue may never use more than 40% of it (3276 MB), and 3072 MB is taken. A new job needs at least 512 MB.
</details>

<details>
<summary>Hint 3: Root cause</summary>
The queue is full, and the first list shows who is in it: omar's <code>spark-shell</code>. An interactive session keeps its resources until it is closed, even when nobody is typing. The rest of the cluster is empty, but this queue is not allowed to borrow it.
<pre><code>cat /opt/prodbreak/chat.txt</code></pre>
</details>

<details>
<summary>Solution</summary>
Omar said yes, so close his application (check the id twice):
<pre><code>yarn application -kill &lt;spark-shell application id&gt;
yarn application -list -appStates ALL
cat /opt/prodbreak/out/daily_risk.txt</code></pre>
<code>daily_risk</code> starts by itself within seconds. Killing and resubmitting it would only have sent it to the back of the same line.<br><br>On Kubernetes the same story reads: the pod is <code>Pending</code>, and <code>kubectl describe pod</code> says why.
</details>
