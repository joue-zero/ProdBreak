# Lab 07: Service Unavailable - The Proxy With Nowhere to Send You

> 🎬 **Prefer to watch first?** Video walkthrough of this lab: [Watch on YouTube](https://youtu.be/xAeXEwpphCY) (English, with an Arabic audio track you can pick in the player settings)

### The Interview Prompt
> *"Users are getting `503 Service Unavailable`. Walk me through what that means and how you investigate."*

### Concept primer (2 minutes, read once)
A 502 is the proxy being *surprised* by the app. A **503 is a decision**: the proxy (or the app) is alive and has concluded *"I have no backend I'm willing to send this to right now."*

![A 503 is a decision made by the proxy](https://raw.githubusercontent.com/joue-zero/ProdBreak/main/fundamentals/07-service-unavailable-503/assets/decision.png)

So the question is never *"is the proxy broken?"*. It is **who made the decision, and why?** The usual deciders:

| Decider | Why it says 503 | Where it shows up in the real world |
|:--|:--|:--|
| Health checks | Every backend failed its check | HAProxy "No server is available", ALB "no healthy targets", a Kubernetes Service with zero ready endpoints |
| An operator or script | Backend drained or in maintenance | Deploy tooling that stopped halfway |
| Maintenance mode | A flag or rule deliberately returns 503 | Deploy scripts, feature flags |
| Load shedding | Rate limit, full queue, connection cap | `limit_req`, `maxconn`, autoscaling lag |
| The app itself | Dependency down, returns 503 + `Retry-After` | Graceful degradation |

Because it is a *decision*, the log line is often **not an error at all**: a state change (`Server is DOWN`), or no log line whatsoever.

### Your Mission
You are on call for the `orders` service. Four tickets, four different deciders. Everything lives in `/opt/prodbreak/` (configs, app code, `logs/`) and the public door is `http://localhost:8080`.

**Golden rule:** bypass the proxy and call the app directly. If the app is happy, the 503 was a decision made *in front of* it. Then find the decider.

Wait for **Incident loaded** in each step, then click **Check** when you think it's fixed.
