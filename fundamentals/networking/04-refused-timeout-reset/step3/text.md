### Incident Ticket #403
A client calling the orders service at the machine's IP on port `8080` gets `curl: (56) Recv failure: Connection reset by peer` (or `(52) Empty reply from server`). It is not instant like a refusal and not slow like a timeout: the connection *succeeds* and is then killed. Calling from the server itself via `127.0.0.1` works fine. The firewall is empty and the app listens on `0.0.0.0`.

**Goal:** make `curl -s http://$(hostname -I | awk '{print $1}'):8080/` return `orders-api: 200 OK`. Don't open the service to the whole world (`0.0.0.0/0`): allow only what's needed.

<details>
<summary>Hint 1: Who is rejecting, and why?</summary>
<pre><code>HOSTIP=$(hostname -I | awk '{print $1}')
curl -sv -m 3 http://$HOSTIP:8080/ 2>&1 | tail -n 6
tail -n 5 /opt/prodbreak/logs/app.log
cat /opt/prodbreak/app.conf
# optional, watch SYN, SYN-ACK, then the RST:
#   tcpdump -ni any 'tcp port 8080' -c 8</code></pre>
The connection was accepted, so the network is fine. Who closed it, and what does the app log say it saw?
</details>

<details>
<summary>Hint 2: Root cause</summary>
The app log says <code>rejecting connection from &lt;host-ip&gt; (not in ALLOW)</code>. <code>app.conf</code> has <code>ALLOW=127.0.0.1/32</code>, an allowlist of client addresses. The kernel accepted the TCP connection, the application looked at the source address, decided it wasn't welcome, and closed the socket abruptly, which sends a RST. The same pattern occurs with <code>hosts.allow</code>, database <code>pg_hba.conf</code> rules, proxies with IP ACLs, and mTLS rejecting a client.
</details>

<details>
<summary>Solution</summary>
Add the legitimate client range to the allowlist (here, the host's own address) and restart:
<pre><code>HOSTIP=$(hostname -I | awk '{print $1}')
sed -i "s#^ALLOW=.*#ALLOW=127.0.0.1/32,$HOSTIP/32#" /opt/prodbreak/app.conf
/opt/prodbreak/restart-app.sh
curl -s http://$HOSTIP:8080/</code></pre>
</details>
