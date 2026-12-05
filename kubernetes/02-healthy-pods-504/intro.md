# Lab 02: Healthy Pods, 504 Timeouts - The Lying `1/1 Running`

### The Interview Prompt
> *"A Kubernetes application is healthy according to `kubectl get pods`, but users report 504 errors. Walk me through your troubleshooting flow."*

### Your Mission
You are on call for the `payments` namespace. Every pod shows `1/1 Running` with `0` restarts, yet requests through the gateway fail with `504 Gateway Time-out`.

**Golden rule:** split the request path into hops and find the one that stalls.
1. **Gateway logs:** did the gateway reach the backend, and how long did it wait before giving up? (Exactly `2.0s` is a config value, not a coincidence.)
2. **Bypass the gateway:** call the **Pod IP directly** from inside the cluster. Fast means the problem is in the proxy or network; slow means it's in the app or its dependencies.
3. **Look inside the pod:** egress policy, DNS, downstream dependencies, and CPU throttling (`nr_throttled`).

The incident for each case loads when you enter the step. Wait for **Incident loaded**, then click **Check** when you think it's fixed.
