# Lab 01: Ghost Deployment - Traffic Stuck on Old Version

> **Interview prompt:** *"A deployment succeeded, but traffic is still going to the old version. Where do you start?"*

**Run it:** open the scenario on Killercoda (2-node kubeadm cluster). Four cases, each with hints and a solution.

## 60-second answer
"First I separate *the new version isn't running or receiving traffic* from *something upstream is pinning traffic to the old one*. I start at the workload: are the new pods running the new image and `Ready`? Then I check they're registered in the Service's Endpoints. Then I trace outward: Ingress/gateway rules, canary weights, and finally caches (node image cache, CDN, sticky sessions) until I find the hop still anchored to the old version."

## Investigation order (highest probability, smallest blast radius first)
| # | Check | Command | What "bad" looks like |
|---|-------|---------|-----------------------|
| 1 | New pods running and Ready? | `kubectl get pods -o wide`, `kubectl rollout status` | New pod `0/1`, or rollout hanging |
| 2 | New pods in Endpoints? | `kubectl get endpoints <svc>` | Only old pod IPs listed |
| 3 | Gateway / canary / mesh weights | gateway config, Ingress annotations, `VirtualService` | 100% weight on old |
| 4 | Caches | pod Events, `crictl images --digests`, response headers (`Age`, `X-Cache`) | "already present on machine", stale `HIT` |

## What each case teaches
| Case | Root cause | The clue |
|------|-----------|----------|
| 1 | Service selector drift (`version=v1`) | `kubectl get endpoints` lists no v2 IPs |
| 2 | v2 never Ready (missing config) + `maxUnavailable: 0` keeps v1 serving | Readiness probe 404 in `describe pod`; `rollout status` hangs |
| 3 | Edge router upstream lists only stable; `subPath` ConfigMap doesn't hot-reload | Router config; editing the ConfigMap alone changes nothing |
| 4 | Moving tag + `IfNotPresent` reuses a stale node image | Event: `Container image ... already present on machine`; two tags, one digest |

## Follow-up traps
- **"New image tag, new Endpoints, no CDN, still old code. How?"** Image-tag mutation with a cached node image (`IfNotPresent`), or assets baked into a volume/sidecar that wasn't refreshed. Deploy by immutable digest (`@sha256:...`).
- **"How do you prevent this class of failure in CI/CD?"** Deploy by digest; make the pipeline fail on `kubectl rollout status --timeout=...`; expose a `/version` (git SHA); run a post-deploy smoke test against it before marking the pipeline green.
- **"Short curls hit v2 but real clients stay on v1."** Long-lived HTTP/2 or gRPC connections stay pinned to old pods until they drain; check connection draining and `terminationGracePeriodSeconds`.
- **"Does a `Ready` pod guarantee traffic?"** No. It needs matching labels, an Endpoint entry, and every upstream hop routing to it.
