# Incident Resolved: Lab 06 Complete

You hit all three buckets of 502, plus the sneakiest variant:

1. **Refused:** nginx pointed at port `3001`, the app listened on `3000`. The log said `Connection refused` and nothing was there to answer.
2. **Invalid:** nginx spoke plain HTTP to a TLS port. The *app's* log held the clue (`HTTP_REQUEST`), not nginx's.
3. **Dropped:** a code path crashed on specific data (guest orders). The proxy saw the connection die with no reply, which looks "intermittent" until you notice it only hits certain requests.
4. **Stale pooled connection:** the app's idle keep-alive timeout (2s) was shorter than the proxy's (assumes 60s), so the proxy reused a socket the app had already closed. This is the classic ALB 502.

### The rule behind #4
> **The idle timeout closer to the app must be longer than the idle timeout of whatever sits in front of it.** (ALB idle = 60s, so app keep-alive = 65s or more.)

### Interview soundbite
> *"A 502 means the proxy reached for the upstream and got something unusable: refused, dropped, or invalid. I read the proxy's error log to see which, then curl the app directly to bypass the proxy. Refused means wrong address or the app is down. Invalid means a protocol mismatch, like HTTP to a TLS port. Dropped means the app crashed or closed the socket, so I check the app's logs for a traceback, an OOM kill, or a keep-alive timeout shorter than the proxy's. For intermittent 502s right after idle periods I suspect exactly that timeout mismatch."*

Full interview breakdown and follow-up traps: see this lab's `README.md` in the repository.

🎬 Video walkthrough of this lab: [Watch on YouTube](https://youtu.be/kPuHVVXraEM)
