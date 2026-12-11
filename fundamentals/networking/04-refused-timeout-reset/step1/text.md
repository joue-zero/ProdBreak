### Incident Ticket #401
The orders service was moved to this host. Clients get `curl: (7) Failed to connect ... Connection refused` the instant they call it at the machine's IP on port `8080`. The service owner says *"I'm looking at it right now, it's running and answering."*

**Goal:** make `curl -s http://$(hostname -I | awk '{print $1}'):8080/` return `orders-api: 200 OK`.

<details>
<summary>Hint 1: Is it up, and *where* is it listening?</summary>
<pre><code>HOSTIP=$(hostname -I | awk '{print $1}'); echo $HOSTIP
curl -s -m 3 -w "  localhost: %{http_code}\n" -o /dev/null http://127.0.0.1:8080/
curl -s -m 3 -w "  host IP:   %{http_code}\n" -o /dev/null http://$HOSTIP:8080/
ss -ltnp | grep 8080
cat /opt/prodbreak/app.conf</code></pre>
The refusal was instant. What does that speed tell you? Compare the address in <code>ss</code> with the address the client uses.
</details>

<details>
<summary>Hint 2: Root cause</summary>
<code>ss -ltnp</code> shows the app on <code>127.0.0.1:8080</code>. A socket bound to the loopback address only accepts connections addressed to <code>127.0.0.1</code>. A connection to the host's real IP is answered by the kernel with a RST: "nothing is listening <i>there</i>". The service owner is right that it's running, and clients are right that it's refusing them. <code>app.conf</code> has <code>BIND=127.0.0.1</code>.
</details>

<details>
<summary>Solution</summary>
Bind to all interfaces and restart:
<pre><code>sed -i 's/^BIND=.*/BIND=0.0.0.0/' /opt/prodbreak/app.conf
/opt/prodbreak/restart-app.sh
curl -s http://$(hostname -I | awk '{print $1}'):8080/</code></pre>
(Security note: <code>0.0.0.0</code> exposes the port on every interface. Prefer binding to the specific private interface IP when the host is multi-homed.)
</details>
