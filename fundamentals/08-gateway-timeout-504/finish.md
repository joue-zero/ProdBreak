# Incident Resolved: Lab 08 Complete

Four different reasons a stopwatch fired:

1. **Timeout mismatch:** the proxy waited `2s`, the report legitimately takes `4s`. The app was fine and logged a `200`.
2. **Saturated single worker:** the app served one request at a time, so a fast endpoint queued behind slow ones. Raising the proxy timeout would only have made *everything* slow. The fix was concurrency.
3. **Timeout stack:** the inner gateway gave up at `3s` and the edge faithfully relayed its `504`. The edge's own timeout was never the problem. `$upstream_status` in the edge log showed it was merely the messenger.
4. **Hung dependency:** a stuck migration held a lock, every query piled up behind it, and the app waited forever for the database. The fix was finding *who* held the lock (`ss -tnp`, `ps`), not tuning anything.

### The rules behind these
> **Timeouts must increase as you move outward:** `app work time < inner proxy timeout < edge timeout < client timeout`. Then the innermost layer reports the failure first, and the error you see is the real one.
>
> **Every network call needs a timeout.** A call with no timeout turns one slow dependency into a full outage of everything that waits on it.

### Interview soundbite
> *"A 504 means the connection worked but the reply didn't arrive before a timeout. First I identify which timer fired: failures at exactly N seconds point at a configured timeout. Then I split the path and time each hop, using the proxy's `request_time` and `upstream_response_time` and curling the app directly. Fast direct and slow via proxy means the proxy layer; slow direct means the app or what it depends on: saturated workers, an exhausted pool, a lock, a slow dependency. I fix the real cause rather than just raising timeouts, and I make timeouts decrease inward so the innermost failure is the one that shows up."*

Full interview breakdown and follow-up traps: see this lab's `README.md` in the repository.

🎬 Video walkthrough of this lab: [Watch on YouTube](https://youtu.be/fg8Y65Dnt8E)
