# ProdBreak
Stop memorizing textbook definitions. Start debugging live production failures.

Most DevOps and SRE interviews don't ask "What is a Kubernetes Service?"—they hand you a broken system: "A deployment succeeded, yet users still hit the old version," or "Pods are 1/1 Running, yet users get 504 Gateway Timeout."

ProdBreak bridges the gap between interview theory and hands-on production ownership. Every scenario in this repository starts with a real-world senior interview question, breaks down the structured incident-response mental model (triage → isolate → mitigate → root cause), and drops you into a live multi-node Killercoda environment injected with every major failure variant of that symptom—forcing you to diagnose, fix, and verify the cluster by hand just like an on-call production engineer.
