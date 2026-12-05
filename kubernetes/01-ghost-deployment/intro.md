# Lab 01: Ghost Deployment - Traffic Stuck on Old Version

### The Interview Prompt
> *"A deployment succeeded, but traffic is still going to the old version. Explain exactly where you start debugging."*

### Your Mission
You are on call for the `checkout` namespace. Four consecutive releases look green in CI/CD, yet users keep getting the old version. Each case injects a **different root cause** of the same symptom.

**Golden rule:** trace from the **workload outward to the user**.
1. Are the new pods running the new code, and are they `Ready`?
2. Are the new pod IPs in the Service's `Endpoints`?
3. Is a gateway or canary rule still sending traffic to the old version?
4. Is a cache (image cache on the node, in this lab) serving a stale artifact?

Each case has hints and a full solution, but try without them first. Interviewers can't give you hints either.

The incident for each case loads when you enter the step. Wait for the terminal to say **Incident loaded**, then click **Check** when you think it's fixed.
