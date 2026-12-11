# Lab 03: The Service That Won't Start or Won't Stay Up

> 🎬 **Prefer to watch first?** Video walkthrough of this lab: [English](https://youtu.be/-grUAmqwjGE) · [بالعربي (Arabic audio)](https://youtu.be/lLPGslzVRWM)

### The Interview Prompt
> *"A service on a Linux box keeps crashing, or won't start at all. Walk me through how you investigate."*

### Concept primer (4 minutes, read once)
Before proxies, 502s or Kubernetes, there is a process on a machine. Almost every "the service is down" story is one of four things: **it can't be launched, it can't get a resource it needs, it ran out of a resource, or something else is holding the resource.** The skill is asking, in order, the questions that separate them.

```
        ┌─────────────────────────────────────────────────────────┐
        │ 1. Is it running?          ps / pgrep / ss -ltnp        │
        │ 2. If not: how did it die? exit code + the log          │
        │ 3. If yes but broken:      what limits / resources?     │
        │ 4. What does it hold?      files, ports, memory         │
        └─────────────────────────────────────────────────────────┘
```

**Exit codes are a free diagnosis.** The number a process exits with says *how* it died before you read a single log line:

| Code | Meaning | Usual cause |
|:--|:--|:--|
| `0` | Success | It finished (a *service* that exits 0 is already suspicious) |
| `1`, `2` | The program's own error | Read its log: bad config, uncaught exception |
| `126` | Found but **cannot execute** | Missing `x` permission, wrong filesystem mount options |
| `127` | **Not found** | Bad `PATH`, or the script's *interpreter* line points nowhere (CRLF line endings!) |
| `128 + N` | Killed by **signal N** | `137` = SIGKILL (9, often the OOM killer), `143` = SIGTERM (15, a normal stop) |

**`/proc` is the process's own report card.** For any PID you can read, without any extra tools:

| Look at | Tells you |
|:--|:--|
| `/proc/PID/limits` | Its resource limits (`Max open files`, etc.) |
| `/proc/PID/fd/` | Every file, socket and pipe it holds open right now |
| `/proc/PID/status` | State, memory, thread count |
| `ls -l /proc/PID/fd` | Open files, including ones marked `(deleted)` |

### Your Mission
The `orders` service on this host (code and logs under `/opt/prodbreak/`) runs under a tiny supervisor that restarts it whenever it exits and records the exit code in `/opt/prodbreak/logs/supervisor.log`. The service's own output goes to `/opt/prodbreak/logs/orders.log`. Four incidents, four different answers to the questions above.

**Golden rule:** don't guess. Read how it died, then read what it was holding.

Wait for **Incident loaded** in each step, then click **Check** when you think it's fixed.
