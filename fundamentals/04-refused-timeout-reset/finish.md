# Incident Resolved: Lab 04 Complete

Four failures that all read "can't connect", and four different layers:

1. **Refused (bind address):** the app listened on `127.0.0.1` only. From the server `localhost` worked; from anywhere else the OS answered "nobody's listening on that address". `ss -ltnp` showed it instantly.
2. **Timeout (firewall DROP):** a rule silently dropped packets. No reply at all, which is why it *felt* like a network outage. The app was perfectly healthy.
3. **Reset (active rejection):** the app accepted the connection and slammed it shut for any client outside its allowlist. A reset means *something reached you and said no*.
4. **Wrong destination (stale DNS):** the name resolved to the wrong address, so the error looked like case 1 but the fix lived in name resolution. **Always resolve the name before you debug the connection.**

### The decision tree
> **Refused** → host up, nothing listening: check `ss -ltnp`, the port, the bind address.
> **Timeout** → silence: check the firewall/security group, routing, whether the IP is right at all.
> **Reset** → something said no after accepting: check the server logs, allowlists, TLS/ACL rules, crashes.

### Interview soundbite
> *"I use the failure mode as the first clue. Refused is instant and means the host answered but nothing is listening there, so I check the service, the port, and the bind address with `ss -ltnp`. A timeout is silence, so packets are being dropped or the address is wrong: firewall, security group, routing. A reset means a connection was accepted and then killed, so I read the server's logs for an allowlist, a crash, or a TLS or ACL rule. I test from the client's vantage point and from the server itself, and I always check what the name resolves to before blaming the connection."*

Full interview breakdown and follow-up traps: see this lab's `README.md` in the repository.

🎬 **Video walkthrough of this lab:** [Watch on YouTube](https://youtu.be/HG_c4fb57Wg) (English, with an Arabic audio track)
