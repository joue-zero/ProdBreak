### Incident Ticket #1304
08:30. A branch office reports: *"The reports page doesn't open, it just keeps loading."* The reports team swears it works: they tested it on the server last night.

**Goal:** from the branch, make `from-branch curl -k https://reports.nilebank.example:8443/` return `reports: 200 OK`.

`from-branch <command>` runs a command on a PC in the branch office. Everything else runs on the server.

**Rule:** the firewall stays on, and you open only what the page needs.

<details>
<summary>Hint 1: Where to look</summary>
<pre><code>from-branch curl -kv -m 5 https://reports.nilebank.example:8443/   # how exactly does it fail?
from-branch getent hosts reports.nilebank.example                  # right address?
from-branch ping -c 2 10.77.0.1                                    # is the server reachable?
curl -k https://localhost:8443/                                    # and on the server itself?</code></pre>
</details>

<details>
<summary>Hint 2: How to read what you see</summary>
A <b>timeout</b> means nobody answered. <b>Refused</b> would mean the server answered "nothing listens here". Compare two ports:
<pre><code>from-branch nc -zv -w 3 10.77.0.1 8080
from-branch nc -zv -w 3 10.77.0.1 8443</code></pre>
8080 is refused and 8443 is silent, so the two ports are treated differently. Is the silence on this server or earlier in the network? Watch the wire while the branch tries:
<pre><code>(timeout 6 tcpdump -ni any 'tcp port 8443' &amp;) ; sleep 1
from-branch curl -k -m 4 https://reports.nilebank.example:8443/</code></pre>
<code>[S]</code> is SYN, the first hello. If it arrives here again and again without an answer, the network did its job and this server is ignoring it.
</details>

<details>
<summary>Hint 3: Root cause</summary>
tcpdump sees packets before the server's own firewall filters them. So look at the firewall:
<pre><code>iptables -L PB-IN -n -v --line-numbers
cat /opt/prodbreak/CHANGES.txt</code></pre>
The list allows 8080 and ends with DROP. The page moved to 8443 last night and nobody updated the firewall. The team's test passed because it ran on the server, where this firewall chain does not apply.
</details>

<details>
<summary>Solution</summary>
Add one rule <b>above</b> the DROP (rules are read from top to bottom), only for the branch network:
<pre><code>iptables -I PB-IN 5 -s 10.77.0.0/24 -p tcp --dport 8443 -j ACCEPT
from-branch curl -k https://reports.nilebank.example:8443/</code></pre>
Flushing the chain would also make the page open, and it would expose the admin console on port 9990 to every branch. In a real bank this goes through a firewall change request, and the rule must be saved so it survives a reboot.
</details>
