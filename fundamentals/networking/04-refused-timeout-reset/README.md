# Lab 04: Can't Connect - Refused, Timed Out, or Reset?

> **Interview prompt:** *"A client can't connect to a service. How do you tell 'connection refused' from 'connection timed out' from 'connection reset', and what does each one tell you?"*

**Run it:** open the scenario on Killercoda (single Ubuntu VM, no cluster needed). Four cases, each with hints and a solution.

## 60-second answer
"The failure mode is the clue. *Refused* is instant: the host is up and answered, but nothing is listening on that address and port, so I check the service, the port and the bind address with `ss -ltnp`. *Timed out* is silence: packets are dropped or go nowhere, so I look at firewalls, security groups, routing, or whether the IP is even right. *Reset* happens after the connection is accepted: something actively killed it, so I read the server's logs for allowlists, crashes, or TLS and ACL rules. I test from the client's side and from the server itself, and I check what the name resolves to first."

## Investigation order
| # | Step | Command | Decisive signal |
|---|------|---------|-----------------|
| 1 | Resolve the name | `getent hosts <name>` | Is the IP the one you expect? |
| 2 | Reproduce with timing | `curl -v -m 5 http://<ip>:<port>/` | Instant error vs 5s hang vs error after connect |
| 3 | Is it listening, and where? | `ss -ltnp` | `127.0.0.1:8080` = local only; `0.0.0.0:8080` = all interfaces |
| 4 | Works locally? | `curl localhost:<port>` | Local OK + remote fails = bind address, firewall or allowlist |
| 5 | Firewall | `iptables -S INPUT` / security groups | A `DROP` rule on the port |
| 6 | Watch the wire | `tcpdump -ni any 'tcp port 8080'` | SYN with no reply = drop; SYN then RST = refused; SYN-ACK then RST = reset |
| 7 | Server logs | the app's own log | "rejecting connection from ..." |

## What each case teaches
| Case | Failure | Root cause | The clue that gives it away |
|------|---------|-----------|------------------------------|
| 1 | Refused | App bound to `127.0.0.1`, clients use the real IP | Instant error; `ss` shows `127.0.0.1:8080`; localhost works |
| 2 | Timeout | Firewall `DROP` rule on the port | 3s hang; `ss` shows the app listening on `0.0.0.0`; tcpdump shows SYNs with no reply |
| 3 | Reset | App allowlist rejects the client's source IP | `Connection reset by peer`; the app log says "rejecting connection"; tcpdump shows SYN-ACK then RST |
| 4 | Refused (wrong target) | `/etc/hosts` has a stale override for the name | `getent hosts` returns an unexpected IP; hosts file is consulted before DNS |

## Follow-up traps
- **DROP vs REJECT:** a `DROP` rule makes clients wait (timeout). A `REJECT` rule answers immediately (refused-like). That is why firewall mistakes look like outages. Cloud security groups behave like DROP.
- **Timeout on the very first request only?** Check DNS (`time getent hosts name`), IPv6 vs IPv4 happy-eyeballs fallbacks, and conntrack.
- **Why does `localhost` work but the IP doesn't?** Binding to `127.0.0.1` accepts loopback traffic only. In containers, this is the classic "works inside, refused from outside" bug. Bind to `0.0.0.0`.
- **Name resolution order:** `/etc/nsswitch.conf` lists `files` before `dns`, so `/etc/hosts` wins. A stale entry silently overrides DNS for that one machine.
- **Reset vs FIN:** FIN is a polite close, RST is abrupt. Resets mid-response are the "dropped" bucket of a 502.
- **Kubernetes version:** `connection refused` to a Service usually means no ready endpoints or a wrong `targetPort`. A timeout points to a NetworkPolicy, a security group between nodes, or kube-proxy/CNI. (See Kubernetes labs 01 and 02.)
