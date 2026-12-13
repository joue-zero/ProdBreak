# Incident Resolved: Lab 12 Complete

Four investigations, four slices:

1. **By route (with normalisation):** `GET /api/orders/:id` was returning 502 for a quarter of its requests. By raw path it was invisible: thousands of distinct URLs with a handful of errors each, which let a small constant decoy (`/api/payments`) look worse. *Normalise ids before you group.*
2. **By time:** the sustained jump began at a precise minute, right after one deploy. An earlier deploy had a short blip that recovered, and a later cron job slowed things down without errors. *Look for the change that errors never recovered from.*
3. **By instance:** the 5xx were spread evenly across every route, so route analysis was useless. Grouping by upstream showed one node failing about half its requests, hidden inside a healthy-looking average. *If one dimension is flat, slice another.*
4. **By denominator:** health checks and static files made the "overall" error rate look fine. The user-facing API told a different story. *A rate is only as honest as its denominator.*

### The method
> **Status mix → by route (normalised) → by time → by instance → the right rate.** Whichever slice concentrates the errors tells you where to look next. Then correlate with changes, and **mitigate first** (roll back, pull the bad node), root-cause after.

### Interview soundbite
> *"I treat the page as a symptom and slice it. Status mix first: 502 versus 500 versus 504 points at different layers. Then by route with ids normalised, by minute to find when it started and what changed at that minute (a deploy, a config push, a cron), and by instance to catch one bad node hiding in a healthy average. If a slice is flat, it's not the cause, so I move to the next. I compare rates rather than counts, and I'm careful about the denominator, since health checks and static files dilute the error rate. Once I know where, I mitigate first, with a rollback or by pulling the bad node, and root-cause afterwards."*

Full interview breakdown and follow-up traps: see this lab's `README.md` in the repository.

🎬 Video walkthrough of this lab: [Watch on YouTube](https://youtu.be/b-vdGPhvIII)
