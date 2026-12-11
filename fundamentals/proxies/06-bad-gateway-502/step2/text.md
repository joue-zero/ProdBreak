### Incident Ticket #602
Security mandated *internal TLS*, so the orders app was moved to HTTPS on port `3443`. Right after the change, `http://localhost:8080/` returns `502 Bad Gateway`. The app process is up, and `curl -k https://localhost:3443/` works fine when you call it directly.

**Goal:** make `curl -s http://localhost:8080/` return `orders-api (tls): 200 OK`. Users must keep using plain `http://localhost:8080`; the encryption is only between nginx and the app.

<details>
<summary>Hint 1: Read both logs this time</summary>
<pre><code>curl -i http://localhost:8080/
tail -n 5 /opt/prodbreak/logs/nginx-error.log
tail -n 5 /opt/prodbreak/logs/app.log
curl -ik https://localhost:3443/</code></pre>
nginx's message alone is vague. What does the <b>app</b> say it received?
</details>

<details>
<summary>Hint 2: Root cause</summary>
The app log shows <code>TLS handshake failed: HTTP_REQUEST</code>: the app expected a TLS handshake and received a plain-text <code>GET / HTTP/1.0</code>. nginx's <code>proxy_pass http://...</code> speaks plain HTTP, so the app slams the door and nginx reports a broken upstream reply. Same port, wrong language.
</details>

<details>
<summary>Solution</summary>
Tell nginx to speak TLS to the upstream:
<pre><code>sed -i 's#proxy_pass http://127.0.0.1:3443#proxy_pass https://127.0.0.1:3443#' /opt/prodbreak/nginx.conf
nginx -t -c /opt/prodbreak/nginx.conf
nginx -c /opt/prodbreak/nginx.conf -s reload
curl -s http://localhost:8080/</code></pre>
In production you would also set <code>proxy_ssl_verify on</code> with a trusted CA so the proxy validates the app's certificate; it is off by default.
</details>
