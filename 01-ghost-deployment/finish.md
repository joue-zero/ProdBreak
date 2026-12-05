# Incident Resolved: Lab 01 Complete

You diagnosed four different reasons a "successful" deployment kept serving the old version:

1. **Service selector drift:** the Service selected `version=v1`, so `v2` pods never entered `Endpoints`.
2. **Readiness stall:** `v2` pods never became `Ready` (missing config), and `maxUnavailable: 0` correctly kept `v1` serving. Kubernetes protected availability, and CI exited `0` without waiting.
3. **Gateway traffic pinning:** healthy `v2` endpoints, but the edge router's upstream config still sent 100% to `v1`. A `subPath` ConfigMap mount never hot-reloads.
4. **Stale node image cache:** a moving tag plus `IfNotPresent` meant the kubelet reused an old local image. The pod restarted, but the code didn't change.

### Interview soundbite
> *"I trace outward from the workload. I verify the new pods run the new image digest and pass readiness, check Endpoints for selector drift, then check gateway or canary weights, and finally rule out image and edge caches. To prevent it: deploy immutable digests, make CI wait on `rollout status`, and smoke-test a version endpoint before marking green."*

Full interview breakdown and follow-up traps: see this lab's `README.md` in the repository.
