### Incident Ticket #402
After a "security hardening" change last night, clients calling the orders service at the machine's IP on port `8080` just **hang**, and then give up with `Connection timed out` after a long wait. The service owner is certain the app is fine: `curl http://127.0.0.1:8080/` works from the server itself and the process is up.

**Goal:** make `curl -s http://$(hostname -I | awk '{print $1}'):8080/` return `orders-api: 200 OK` quickly.

<details>
<summary>Hint 1: Compare local vs remote, then watch the wire</summary>
<pre><code>HOSTIP=$(hostname -I | awk '{print $1}')
curl -s -m 3 -o /dev/null -w "localhost: %{http_code} in %{time_total}s\n" http://127.0.0.1:8080/
curl -s -m 3 -o /dev/null -w "host IP:   %{http_code} in %{time_total}s\n" http://$HOSTIP:8080/
ss -ltnp | grep 8080
iptables -S INPUT
# in one terminal:  tcpdump -ni any 'tcp port 8080' -c 8
# then, in another: curl -m 4 http://$HOSTIP:8080/</code></pre>
Is the app listening on the right address this time? In the capture, does the client's <code>SYN</code> ever get a <code>SYN-ACK</code> or a <code>RST</code> back?
</details>

<details>
<summary>Hint 2: Root cause</summary>
The app is fine and listens on <code>0.0.0.0:8080</code>. The wire shows the client's <code>SYN</code> repeating (1s, 3s, 7s...) with <b>no reply of any kind</b>: neither SYN-ACK nor RST. That is silence, the signature of a firewall <code>DROP</code>. <code>iptables -S INPUT</code> shows <code>-A INPUT -d &lt;host-ip&gt; -p tcp --dport 8080 -j DROP</code>, added by the "hardening" change. (A <code>REJECT</code> would have answered instantly, which would look like case 1.)
</details>

<details>
<summary>Solution</summary>
Find the rule and delete it (replace the rule spec with exactly what <code>iptables -S INPUT</code> printed):
<pre><code>iptables -S INPUT | grep -- '--dport 8080'
iptables -S INPUT | grep -- '--dport 8080' | sed 's/^-A/-D/' | while read -r r; do iptables $r; done
curl -s http://$(hostname -I | awk '{print $1}'):8080/</code></pre>
In the cloud this is a security group or network ACL rather than iptables, but it behaves the same: silent drop, long timeout.
</details>
