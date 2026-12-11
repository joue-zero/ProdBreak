### Incident Ticket #301
A developer edited the orders start script on a Windows laptop and copied it to the server. Since then the service never comes up. The supervisor keeps restarting it every two seconds. Nobody has touched the application code.

**Goal:** make `curl -s http://localhost:8080/` return `orders-api: 200 OK (v2)`.

<details>
<summary>Hint 1: How is it dying?</summary>
<pre><code>tail -n 6 /opt/prodbreak/logs/supervisor.log
tail -n 4 /opt/prodbreak/logs/orders.log
ls -l /opt/prodbreak/bin/start.sh</code></pre>
What is the exit code? Is it 1, 126 or 127? What does the error message say, given that the file clearly exists and has the executable bit?
</details>

<details>
<summary>Hint 2: Root cause</summary>
The supervisor log says <code>exited with code 127</code> and <code>orders.log</code> holds an error like <i>cannot execute: required file not found</i> (older systems say <i>bad interpreter: No such file or directory</i>). The file exists, so what is missing? The interpreter named on the first line. Look at the file with invisible characters shown:
<pre><code>cat -A /opt/prodbreak/bin/start.sh | head -n 3
file /opt/prodbreak/bin/start.sh</code></pre>
Each line ends in <code>^M$</code>: a Windows carriage return. The kernel reads the shebang as <code>#!/bin/bash\r</code> and looks for an interpreter literally named <code>bash</code> followed by a carriage return, which does not exist.
</details>

<details>
<summary>Solution</summary>
Strip the carriage returns. The supervisor restarts the service by itself within a couple of seconds:
<pre><code>sed -i 's/\r$//' /opt/prodbreak/bin/start.sh
sleep 3
curl -s http://localhost:8080/</code></pre>
Prevent a repeat with a <code>.gitattributes</code> rule (<code>*.sh text eol=lf</code>) or <code>dos2unix</code> in the deploy step.
</details>
