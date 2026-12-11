# Lab 04: Can't Connect - Refused, Timed Out, or Reset?

> 🎬 **Prefer to watch first?** Video walkthrough of this lab: [Watch on YouTube](https://youtu.be/HG_c4fb57Wg) (English, with an Arabic audio track you can pick in the player settings)

### The Interview Prompt
> *"A client can't connect to a service. How do you tell 'connection refused' from 'connection timed out' from 'connection reset', and what does each one tell you?"*

### Concept primer (3 minutes, read once)
Every 5xx lab so far started *after* a connection was made. This lab is about the moment before: **the TCP handshake**. How it fails is the most useful clue in all of networking, because each failure has a different cause:

```
 Client                           Server host
   │ ── SYN ─────────────────────▶ │   "can I connect to port 8080?"
   │ ◀──────────────── SYN-ACK ─── │   "yes"            ← something is listening
   │ ── ACK ─────────────────────▶ │   connected. HTTP can begin.

 REFUSED
   │ ── SYN ─────────────────────▶ │
   │ ◀──────────────────── RST ─── │   "no one is listening there"   ← host is UP, answered instantly

 TIMEOUT
   │ ── SYN ─────────────────────▶ │
   │ ── SYN (retry, 1s) ─────────▶ │
   │ ── SYN (retry, 3s) ─────────▶ │   ...silence...                 ← dropped, wrong IP, or host down

 RESET (after connecting)
   │ ◀══ connected ═══════════════▶ │
   │ ◀──────────────────── RST ─── │   "go away"                     ← something actively killed it
```

| Symptom | Fast or slow? | What it proves | Who to look at |
|:--|:--|:--|:--|
| **Connection refused** | Instant | The host is up and reachable. *Nothing is listening at that address:port.* | The service: down? wrong port? bound to the wrong address? |
| **Connection timed out** | Slow (seconds) | Packets vanish. Nobody answers at all. | The network path: firewall DROP, security group, wrong IP, host down |
| **Connection reset** | After connecting | Something accepted and then forcibly closed. | The server or a middlebox: crash, allowlist, TLS/ACL rule, idle timeout |

**Speed is the first clue.** Refused answers in milliseconds. Timeout makes you wait. This is also why a 502's "connection refused" and "reset by peer" log lines mean different things (see lab 06).

### Your Mission
You are on call for the `orders` service on this host (`/opt/prodbreak/` holds the config, code and logs). Clients reach it at the machine's **non-loopback IP** on port `8080`, just like a real remote client would. The environment variable `$HOSTIP` isn't set for you, so use `hostname -I | awk '{print $1}'`.

**Golden rule:** test from where the client is, then test from the server itself. *Works locally, fails remotely* narrows it to bind address, firewall, or allowlist in one step.

Wait for **Incident loaded** in each step, then click **Check** when you think it's fixed.
