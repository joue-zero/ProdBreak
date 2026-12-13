# Lab 06: Bad Gateway - The Proxy That Got a Bad Answer

> 🎬 **Prefer to watch first?** Video walkthrough of this lab: [Watch on YouTube](https://youtu.be/kPuHVVXraEM) (English, with an Arabic audio track you can pick in the player settings)

### The Interview Prompt
> *"Users are getting `502 Bad Gateway`. The proxy is up and the app process is running. Walk me through how you troubleshoot it."*

### Concept primer (2 minutes, read once)
A reverse proxy (nginx, an ALB, an ingress, Cloudflare) splits every request into **two separate connections**:

![A proxy makes two separate connections](https://raw.githubusercontent.com/joue-zero/ProdBreak/main/fundamentals/06-bad-gateway-502/assets/two-connections.png)

- **Connection A** (user → proxy) is fine. You *got* a response, so the proxy itself is alive.
- **Connection B** (proxy → app) is where a `502` is born. The proxy is telling you: *"I asked the app and what came back was unusable."*
- **Upstream** just means "the server the proxy forwards to". **Downstream** is the client side.

Connection B can go wrong in exactly three ways. Every 502 you will ever see is one of them:

| Bucket | What happened | Typical log line (nginx) |
|:--|:--|:--|
| **Refused** | Nothing was listening where the proxy looked | `connect() failed (111: Connection refused)` |
| **Dropped** | The connection opened, then died before a full reply | `upstream prematurely closed connection` / `Connection reset by peer` |
| **Invalid** | The app answered, but not in valid HTTP the proxy understands | `upstream sent invalid header` / `no valid HTTP/1.0 header` |

### Your Mission
You are on call for the `orders` service. Four tickets, four different buckets of the same symptom.

**Golden rule:** a 502 is the proxy's *complaint about the app*, so read the proxy's own error log first, then **bypass the proxy** and talk to the app directly. Compare the two.

Everything lives in `/opt/prodbreak/` (configs, app code, `logs/`). The public door is `http://localhost:8080`. Wait for **Incident loaded** in each step, then click **Check** when you think it is fixed.
