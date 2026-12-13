# Lab 09: Internal Server Error - When the App Itself Says No

> 🎬 **Prefer to watch first?** Video walkthrough of this lab: [Watch on YouTube](https://youtu.be/GlY4z5iQ7C8) (English, with an Arabic audio track you can pick in the player settings)

### The Interview Prompt
> *"Users are getting `500 Internal Server Error`, but the proxy, the network, and the process all look fine. How do you find the cause?"*

### Concept primer (2 minutes, read once)
Every other 5xx in this series was about the **path** to the app. A 500 is different:

![A 500 comes from the app itself](https://raw.githubusercontent.com/joue-zero/ProdBreak/main/fundamentals/09-internal-server-error-500/assets/app-says-no.png)

- The proxy did its job perfectly: it forwarded the request and relayed a *valid* reply. So the proxy's logs won't help much.
- `500` is the app's catch-all for *"something I didn't expect went wrong while handling this request"*. The status code carries no detail by design (the user shouldn't see internals). **The detail is in the app's log**, usually as a stack trace.

So the whole investigation is: **find the traceback, then ask what changed.** Almost every 500 is one of five things changing under the code:

| What changed | Typical trace |
|:--|:--|
| Configuration / environment variables / secrets | `KeyError: 'SOME_VAR'`, "missing key" |
| A dependency (database, cache, API) | `Connection refused`, timeouts, auth failures |
| Permissions / the environment the process runs in | `PermissionError`, `No space left on device` |
| The data or the schema | `no such column`, `NoneType has no attribute...` |
| The code itself (a bug) | any exception in your own file |

### Your Mission
You are on call for the `orders` service. Four tickets, four of those categories. Everything lives in `/opt/prodbreak/` (configs, app code, `logs/`) and the public door is `http://localhost:8080`.

**Golden rule:** `curl -i` through the proxy and straight to the app. Same 500 both ways = the app itself. Then read the app's log from the bottom: the last line of a traceback names the problem.

Wait for **Incident loaded** in each step, then click **Check** when you think it's fixed.
