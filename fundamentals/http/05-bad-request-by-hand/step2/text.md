### Incident Ticket #502
The orders service is now served over HTTPS on port `8443`. The billing job reads its target from `/opt/prodbreak/client.env` and runs `/opt/prodbreak/client.sh`. Since the move it prints a `400 Bad Request` page every time. The service is up (`curl -k https://localhost:8443/` works) and its certificate is self-signed on purpose for this environment.

**Goal:** make `bash /opt/prodbreak/client.sh` print `orders-api: 200 OK`.

<details>
<summary>Hint 1: Read the response body carefully</summary>
<pre><code>cat /opt/prodbreak/client.env /opt/prodbreak/client.sh
bash /opt/prodbreak/client.sh
curl -sv http://localhost:8443/ 2>&1 | tail -n 12
curl -skv https://localhost:8443/ 2>&1 | grep -E 'HTTP/|SSL|TLS' | head -n 5</code></pre>
The server tells you in plain words what is wrong. What does the page say?
</details>

<details>
<summary>Hint 2: Root cause</summary>
The page says <b>"The plain HTTP request was sent to HTTPS port"</b>. <code>client.env</code> still has <code>ORDERS_URL=http://localhost:8443</code>. The listener on 8443 expects a TLS handshake first; it received a plain-text <code>GET</code> instead, recognised it, and answered with a readable 400. Same port, wrong protocol.
</details>

<details>
<summary>Solution</summary>
Use the <code>https</code> scheme in the client's config:
<pre><code>sed -i 's#^ORDERS_URL=http://#ORDERS_URL=https://#' /opt/prodbreak/client.env
bash /opt/prodbreak/client.sh</code></pre>
The script already passes <code>-k</code> because the cert is self-signed here. In production you would trust the issuing CA instead of disabling verification.
</details>
