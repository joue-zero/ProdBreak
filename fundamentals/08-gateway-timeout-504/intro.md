# Lab 08: Gateway Timeout - Who Ran Out of Patience?

> 🎬 **Prefer to watch first?** Video walkthrough of this lab: [Watch on YouTube](https://youtu.be/fg8Y65Dnt8E) (English, with an Arabic audio track you can pick in the player settings)

### The Interview Prompt
> *"Users are getting `504 Gateway Timeout`, but the app looks healthy. Walk me through your troubleshooting flow."*

### Concept primer (2 minutes, read once)
A 504 is the third member of the family, and the most misunderstood:

![A 504 means a timer fired](https://raw.githubusercontent.com/joue-zero/ProdBreak/main/fundamentals/08-gateway-timeout-504/assets/stopwatch.png)

- **502**: the proxy asked and got a *broken* answer.
- **503**: the proxy had *nowhere* to send it.
- **504**: the connection to the app worked, the request went in, and **the reply never arrived before the proxy's stopwatch ran out**. The proxy gave up. The app may still be working, and may even log a perfectly good `200` a few seconds later.

So a 504 never tells you *what* is slow. It tells you a clock fired. Your job is to answer three questions:

1. **Which stopwatch fired?** (find the layer, and its configured timeout)
2. **Where did the time go?** (split the path into hops and time each one)
3. **Why is that hop slow?** (compute, queueing, a dependency, a lock)

**The signature clue:** if failures happen at *exactly* `N.00` seconds, that is a configured timeout, not a coincidence. Real slowness jitters.

### Your Mission
You are on call for the `orders` service. Four tickets, four different reasons a clock ran out. Everything lives in `/opt/prodbreak/` (configs, app code, `logs/`) and the public door is `http://localhost:8080`.

**Golden rule:** time every hop. `curl -s -o /dev/null -w '%{time_total}\n' <url>` through the proxy, then directly to the app, then to whatever sits behind the app. The hop where the time jumps is your suspect.

Wait for **Incident loaded** in each step, then click **Check** when you think it's fixed.
