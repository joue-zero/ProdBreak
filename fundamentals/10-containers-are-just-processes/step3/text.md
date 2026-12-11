### Incident Ticket #1003
The `orders` container is up (it has its own network namespace `c3` and the IP `10.200.0.2`), and its own health check passes from *inside* the container. Everything else (the host, other containers) gets `Connection refused`. The platform team is investigating the "network" and a possible firewall rule.

**Goal:** make `curl -s http://10.200.0.2:8080/` from the host return `orders-api: 200 OK (from inside the container)`. The app reads its settings from `/opt/prodbreak/c3/app.conf`; restart it with `/opt/prodbreak/bin/run-c3.sh`.

<details>
<summary>Hint 1: Compare the view from inside and outside</summary>
<pre><code>curl -s -m 3 http://10.200.0.2:8080/ ; echo "outside exit=$?"
ip netns exec c3 curl -s -m 3 http://127.0.0.1:8080/ ; echo "inside exit=$?"
ip netns exec c3 ss -ltn
cat /opt/prodbreak/c3/app.conf</code></pre>
The app answers from inside but not from outside. What address is it listening on, and how does that relate to the container's own network namespace?
</details>

<details>
<summary>Hint 2: Root cause</summary>
<code>ss -ltn</code> inside the namespace shows <code>127.0.0.1:8080</code>. A network namespace has its <i>own</i> loopback interface: <code>127.0.0.1</code> in the container is only reachable by processes in that same namespace. The container's real interface (<code>10.200.0.2</code> on the veth) is not listened on, so the kernel answers the host's connection with a RST: "refused". This is lab 04's bind-address bug, living inside a container. Port mapping (<code>-p</code>) doesn't help: it forwards to the container's IP, not to its loopback.
</details>

<details>
<summary>Solution</summary>
Bind to all interfaces (or to the container IP) and restart the app:
<pre><code>sed -i 's/^BIND=.*/BIND=0.0.0.0/' /opt/prodbreak/c3/app.conf
/opt/prodbreak/bin/run-c3.sh
curl -s http://10.200.0.2:8080/</code></pre>
In Kubernetes the same bug looks like: <i>the readiness probe passes (it runs inside the pod) but the Service gets connection refused</i>, or an app that listens on <code>localhost</code> when another container needs it from outside the pod.
</details>
