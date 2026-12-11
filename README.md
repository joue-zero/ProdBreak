# ProdBreak
Stop memorizing textbook definitions. Start debugging live production failures.

Most DevOps and SRE interviews don't ask "What is a Kubernetes Service?"—they hand you a broken system: "A deployment succeeded, yet users still hit the old version," or "Pods are 1/1 Running, yet users get 504 Gateway Timeout."

ProdBreak bridges the gap between interview theory and hands-on production ownership. Every scenario in this repository starts with a real-world senior interview question, breaks down the structured incident-response mental model (triage → isolate → mitigate → root cause), and drops you into a live multi-node Killercoda environment injected with every major failure variant of that symptom—forcing you to diagnose, fix, and verify the cluster by hand just like an on-call production engineer.

## Labs by topic

### Kubernetes (`kubernetes/`)

| Lab | Interview prompt | Failure variants you debug |
| :-- | :-- | :-- |
| [01: Ghost Deployment](kubernetes/01-ghost-deployment/README.md) | *"A deployment succeeded, but traffic still goes to the old version."* | 1. Service selector drift<br>2. Readiness stall (`maxUnavailable: 0` protecting v1)<br>3. Gateway traffic pinned to stable (`subPath` ConfigMap, no hot reload)<br>4. Stale node image cache (moving tag + `IfNotPresent`) |
| [02: Healthy Pods, 504 Timeouts](kubernetes/02-healthy-pods-504/README.md) | *"Pods are `1/1 Running`, but users get 504s."* | 1. Gateway timeout shorter than the endpoint's real latency<br>2. Shallow `/healthz` hiding an egress `NetworkPolicy` blackhole<br>3. CFS CPU throttling under a tight CPU limit |

### Fundamentals (`fundamentals/`)

Ten ground-up labs on a single Ubuntu VM: Linux processes, TCP, HTTP, proxies (502/503/504/500), containers, zero-downtime deploys and log investigation. They make the Kubernetes labs easier. See [`fundamentals/README.md`](fundamentals/README.md) for the full ladder and the recommended order.

| Lab | Interview prompt |
| :-- | :-- |
| [03: The Service That Won't Start or Won't Stay Up](fundamentals/linux/03-service-wont-stay-up/README.md) | *"A service keeps crashing, or won't start. How do you investigate?"* |
| [04: Can't Connect: Refused, Timed Out, or Reset?](fundamentals/networking/04-refused-timeout-reset/README.md) | *"How do you tell refused from timed out from reset?"* |
| [05: HTTP by Hand: Why Is It a 400?](fundamentals/http/05-bad-request-by-hand/README.md) | *"A client gets 400 Bad Request. How do you find out why?"* |
| [06: Bad Gateway (502)](fundamentals/proxies/06-bad-gateway-502/README.md) | *"Users get 502s. What does that mean and how do you debug it?"* |
| [07: Service Unavailable (503)](fundamentals/proxies/07-service-unavailable-503/README.md) | *"Users get 503s. Who is deciding to refuse them?"* |
| [08: Gateway Timeout (504)](fundamentals/proxies/08-gateway-timeout-504/README.md) | *"Users get 504s. Whose stopwatch fired?"* |
| [09: Internal Server Error (500)](fundamentals/proxies/09-internal-server-error-500/README.md) | *"Users get 500s. Where do you look first?"* |
| [10: Containers Are Just Processes](fundamentals/containers/10-containers-are-just-processes/README.md) | *"What is a container, really? Why does it stop slowly, work inside but not outside, or lose data?"* |
| [11: The Deploy That Dropped Users](fundamentals/deploys/11-zero-downtime-deploys/README.md) | *"Deploys succeed but users see errors during the rollout."* |
| [12: Paged for a 5xx Spike](fundamentals/observability/12-find-the-5xx-spike/README.md) | *"The 5xx rate is up. How do you find out why from logs?"* |

Each lab folder has a `README.md` with the interview breakdown (60-second answer, investigation order, follow-up traps) and a Killercoda scenario with hints, solutions and automated checks.

## Repository layout
```
<topic>/                  e.g. kubernetes/, fundamentals/, cicd/  (fundamentals/ nests modules: linux/, networking/, http/, proxies/, containers/, deploys/, observability/)
  structure.json          lab order within the topic
  NN-lab-name/            one interview question = one lab
    index.json            Killercoda scenario definition
    README.md             interview breakdown
    stepN/                background.sh (inject) / verify.sh (check) / text.md
tests/solutions/<topic>/NN-lab-name/stepN.sh   reference fixes used by tests/run-lab.sh
```

## How it works
- `NN-name/index.json`: Killercoda scenario definition (2-node kubeadm cluster for `kubernetes/`, a single Ubuntu VM for `fundamentals/`).
- `stepN/background.sh`: injects the incident when you enter the step.
- `stepN/verify.sh`: the **Check** button. It tests real behaviour (live `curl`s), not YAML text.
- `tests/`: proves every lab is solvable (see below).

## Run on Killercoda
1. Fork this repo.
2. In [Killercoda Creator](https://killercoda.com/creators), add your repo and branch `main`, then copy the **deploy key** and **webhook** into the GitHub repo settings.
3. Open your scenario on Killercoda and start debugging.

## Validate the labs
On a **disposable** cluster (the free [Killercoda Kubernetes playground](https://killercoda.com/playgrounds/scenario/kubernetes) works), replay a lab end to end. Each step must start broken, then pass `verify.sh` after the reference solution:

```bash
git clone https://github.com/<you>/ProdBreak && cd ProdBreak
bash tests/run-lab.sh kubernetes/01-ghost-deployment
bash tests/run-lab.sh kubernetes/02-healthy-pods-504
```

The `fundamentals/` labs need only a **disposable Ubuntu VM with root** (the [Killercoda Ubuntu playground](https://killercoda.com/playgrounds/scenario/ubuntu) works). They install their own packages and change system state (`iptables`, `/etc/hosts`, network namespaces), so never run them on a machine you care about:

```bash
for lab in linux/03-service-wont-stay-up networking/04-refused-timeout-reset http/05-bad-request-by-hand \
           proxies/06-bad-gateway-502 proxies/07-service-unavailable-503 proxies/08-gateway-timeout-504 \
           proxies/09-internal-server-error-500 containers/10-containers-are-just-processes \
           deploys/11-zero-downtime-deploys observability/12-find-the-5xx-spike; do
  bash tests/run-lab.sh fundamentals/$lab
done
```

## Adding a lab
1. Pick (or create) a topic folder. A new topic needs its own `structure.json` and an entry in the root `structure.json`.
2. Create `<topic>/NN-lab-name/` using the next global lab number (ticket IDs follow it: lab 3 uses #301, #302, ...).
3. Add a reference solution per step in `tests/solutions/<topic>/NN-lab-name/`, then run `bash tests/run-lab.sh <topic>/NN-lab-name` on a disposable cluster.
