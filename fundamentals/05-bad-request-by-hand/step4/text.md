### Incident Ticket #504
The legacy inventory system also *creates* orders with `POST`, using `/opt/prodbreak/post-client.sh`. Since the move behind nginx, every create call **hangs for about 5 seconds** and then comes back with an empty reply (nginx's access log shows a `408`). `curl -X POST -d ... http://localhost:8080/orders` from the same machine returns `201` instantly, and the orders app itself is fine.

**Goal:** make `bash /opt/prodbreak/post-client.sh` return `201 Created` with `created: item=widget&qty=3` quickly.

<details>
<summary>Hint 1: What did the client promise, and what did it send?</summary>
<pre><code>cat /opt/prodbreak/post-client.sh
time bash /opt/prodbreak/post-client.sh
curl -sv -X POST -d 'item=widget&qty=3' http://localhost:8080/orders 2>&1 | grep -E '^&gt; (Content|POST)' 
tail -n 3 /opt/prodbreak/logs/nginx-access.log</code></pre>
Count the bytes in the body and compare with the number in the <code>Content-Length</code> header.
</details>

<details>
<summary>Hint 2: Root cause</summary>
The script sets <code>LEN=100</code> and sends it as the <code>Content-Length</code>, but the body <code>item=widget&amp;qty=3</code> is only 17 bytes. HTTP framing is by length: nginx dutifully waits for the missing 83 bytes, the client waits for a response, and after <code>client_body_timeout 5s</code> nginx gives up: it closes the connection <b>without sending any response</b> and records <code>408</code> in its access log. A hang that ends in an empty reply and a logged 408 almost always means the body is shorter than promised.
</details>

<details>
<summary>Solution</summary>
Compute the length from the actual body instead of hard-coding it:
<pre><code>grep -n LEN= /opt/prodbreak/post-client.sh
sed -i 's/^LEN=100/LEN=${#BODY}/' /opt/prodbreak/post-client.sh
time bash /opt/prodbreak/post-client.sh</code></pre>
<code>${#BODY}</code> is the byte count of a plain-ASCII body. A <code>Content-Length</code> must always be computed, never typed.
</details>
