### Incident Ticket #501
The legacy inventory system calls the orders service through a tiny client script, `/opt/prodbreak/legacy-client.sh`. It started failing with `HTTP/1.1 400 Bad Request` after the orders service moved behind nginx. Meanwhile `curl http://127.0.0.1:8080/orders` from the same machine works perfectly. Nobody wants to rewrite the legacy client: it must be *fixed*.

**Goal:** make `bash /opt/prodbreak/legacy-client.sh` print a `200 OK` response containing `orders-api: 200 OK`.

<details>
<summary>Hint 1: Compare the working request with the broken one</summary>
<pre><code>cat /opt/prodbreak/legacy-client.sh
bash /opt/prodbreak/legacy-client.sh
curl -sv http://127.0.0.1:8080/orders 2>&1 | grep -E '^[>&lt;]' | head -n 12
tail -n 3 /opt/prodbreak/logs/nginx-error.log</code></pre>
Lines starting with <code>&gt;</code> are what <code>curl</code> sent. Which header does curl send that the script does not?
</details>

<details>
<summary>Hint 2: Root cause</summary>
The script sends <code>GET /orders HTTP/1.1</code> with a <code>User-Agent</code> and <code>Connection: close</code> but <b>no <code>Host</code> header</b>. HTTP/1.1 makes <code>Host</code> mandatory (it's how one IP serves many sites), and nginx rejects the request with <code>400</code> before the app sees it. The old client was written against HTTP/1.0 habits, where it was optional.
</details>

<details>
<summary>Solution</summary>
Add the header to the request inside the script (each line ends with <code>\r\n</code>; the final blank <code>\r\n</code> ends the headers):
<pre><code>sed -i 's#GET /orders HTTP/1.1\\r\\n#GET /orders HTTP/1.1\\r\\nHost: orders.local\\r\\n#' /opt/prodbreak/legacy-client.sh
bash /opt/prodbreak/legacy-client.sh</code></pre>
Try removing the final <code>\r\n</code> afterwards and watch the request hang: the server keeps waiting for the blank line that ends the headers.
</details>
