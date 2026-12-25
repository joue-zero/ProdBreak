<p align="center">
  <img src="docs/banner.png" alt="ProdBreak: debug live production failures" width="900">
</p>

<p align="center">
  <a href="https://killercoda.com/joue-zero/course/fundamentals"><b>Start the Fundamentals course</b></a> ·
  <a href="https://killercoda.com/joue-zero/course/kubernetes"><b>Kubernetes labs</b></a> ·
  <a href="https://killercoda.com/joue-zero/course">All courses on Killercoda</a>
</p>

# ProdBreak

**Stop memorizing textbook definitions. Start debugging live production failures.**

Most DevOps and SRE interviews don't ask "What is a Kubernetes Service?". They hand you a broken system: *"A deployment succeeded, yet users still hit the old version,"* or *"Pods are 1/1 Running, yet users get 504 Gateway Timeout."*

Every lab here starts with a real senior interview question, walks through the incident-response mental model (triage → isolate → mitigate → root cause), and drops you into a live environment on [Killercoda](https://killercoda.com) with real failure variants injected. You diagnose, fix and verify by hand, then click **Check** and a script tests the real behaviour.

Nothing to install: each lab opens in your browser.

## Where to start

New to this? Take the **Fundamentals** course in order (03 → 12). It is one Ubuntu VM per lab, and it makes the Kubernetes labs much easier. Already comfortable with proxies and 5xx errors? Go straight to Kubernetes. Interviewing for a data platform or support role? Do **Data Operations** (13 → 15) after labs 03 and 04.

## Labs

### Fundamentals: Linux, TCP, HTTP, proxies, containers, deploys

One Ubuntu VM per lab. Full ladder and the reasoning behind the order: [`fundamentals/README.md`](fundamentals/README.md).

| Lab | Interview prompt | Open |
| :-- | :-- | :-- |
| 03: The Service That Won't Start or Won't Stay Up | *"A service keeps crashing, or won't start. How do you investigate?"* | [Killercoda](https://killercoda.com/joue-zero/course/fundamentals/03-service-wont-stay-up) · [Notes](fundamentals/03-service-wont-stay-up/README.md) |
| 04: Can't Connect: Refused, Timed Out, or Reset? | *"How do you tell refused from timed out from reset?"* | [Killercoda](https://killercoda.com/joue-zero/course/fundamentals/04-refused-timeout-reset) · [Notes](fundamentals/04-refused-timeout-reset/README.md) |
| 05: HTTP by Hand: Why Is It a 400? | *"A client gets 400 Bad Request. How do you find out why?"* | [Killercoda](https://killercoda.com/joue-zero/course/fundamentals/05-bad-request-by-hand) · [Notes](fundamentals/05-bad-request-by-hand/README.md) |
| 06: Bad Gateway (502) | *"Users get 502s. What does that mean and how do you debug it?"* | [Killercoda](https://killercoda.com/joue-zero/course/fundamentals/06-bad-gateway-502) · [Notes](fundamentals/06-bad-gateway-502/README.md) |
| 07: Service Unavailable (503) | *"Users get 503s. Who is deciding to refuse them?"* | [Killercoda](https://killercoda.com/joue-zero/course/fundamentals/07-service-unavailable-503) · [Notes](fundamentals/07-service-unavailable-503/README.md) |
| 08: Gateway Timeout (504) | *"Users get 504s. Whose stopwatch fired?"* | [Killercoda](https://killercoda.com/joue-zero/course/fundamentals/08-gateway-timeout-504) · [Notes](fundamentals/08-gateway-timeout-504/README.md) |
| 09: Internal Server Error (500) | *"Users get 500s. Where do you look first?"* | [Killercoda](https://killercoda.com/joue-zero/course/fundamentals/09-internal-server-error-500) · [Notes](fundamentals/09-internal-server-error-500/README.md) |
| 10: Containers Are Just Processes | *"What is a container, really? Why does it stop slowly, work inside but not outside, or lose data?"* | [Killercoda](https://killercoda.com/joue-zero/course/fundamentals/10-containers-are-just-processes) · [Notes](fundamentals/10-containers-are-just-processes/README.md) |
| 11: The Deploy That Dropped Users | *"Deploys succeed but users see errors during the rollout."* | [Killercoda](https://killercoda.com/joue-zero/course/fundamentals/11-zero-downtime-deploys) · [Notes](fundamentals/11-zero-downtime-deploys/README.md) |
| 12: Paged for a 5xx Spike | *"The 5xx rate is up. How do you find out why from logs?"* | [Killercoda](https://killercoda.com/joue-zero/course/fundamentals/12-find-the-5xx-spike) · [Notes](fundamentals/12-find-the-5xx-spike/README.md) |

### Kubernetes: a 2-node kubeadm cluster per lab

| Lab | Interview prompt | Failure variants you debug | Open |
| :-- | :-- | :-- | :-- |
| 01: Ghost Deployment | *"A deployment succeeded, but traffic still goes to the old version."* | 1. Service selector drift<br>2. Readiness stall (`maxUnavailable: 0` protecting v1)<br>3. Gateway traffic pinned to stable (`subPath` ConfigMap, no hot reload)<br>4. Stale node image cache (moving tag + `IfNotPresent`) | [Killercoda](https://killercoda.com/joue-zero/course/kubernetes/01-ghost-deployment) · [Notes](kubernetes/01-ghost-deployment/README.md) |
| 02: Healthy Pods, 504 Timeouts | *"Pods are `1/1 Running`, but users get 504s."* | 1. Gateway timeout shorter than the endpoint's real latency<br>2. Shallow `/healthz` hiding an egress `NetworkPolicy` blackhole<br>3. CFS CPU throttling under a tight CPU limit | [Killercoda](https://killercoda.com/joue-zero/course/kubernetes/02-healthy-pods-504) · [Notes](kubernetes/02-healthy-pods-504/README.md) |

### Data operations: on call for a data platform

One Ubuntu VM per lab, with real services: PostgreSQL, Kerberos, HDFS and YARN. Overview: [`data-operations/README.md`](data-operations/README.md).

| Lab | Interview prompt | Failure variants you debug | Open |
| :-- | :-- | :-- | :-- |
| 13: On Call for a Linux Server | *"A user says the server is slow, or the service is down."* | 1. I/O wait from a misscheduled backup<br>2. Deleted log still open, no restart allowed<br>3. OOM killer picks the wrong victim<br>4. New port missing in the firewall | [Killercoda](https://killercoda.com/joue-zero/course/data-operations/13-linux-on-call) · [Notes](data-operations/13-linux-on-call/README.md) |
| 14: Missing Data and Denied Access | *"The morning report is empty. A user can't read a table."* | 1. Connection leak starves the nightly extract<br>2. Expired Kerberos ticket, then a missing group | [Killercoda](https://killercoda.com/joue-zero/course/data-operations/14-pipeline-and-access) · [Notes](data-operations/14-pipeline-and-access/README.md) |
| 15: On Call for a Hadoop Cluster | *"A job is stuck. A DataNode is dead. Did we lose data?"* | 1. YARN queue held by a forgotten session<br>2. DataNode stopped by one failed disk | [Killercoda](https://killercoda.com/joue-zero/course/data-operations/15-hadoop-on-call) · [Notes](data-operations/15-hadoop-on-call/README.md) |

Each lab folder has a `README.md` with the interview breakdown (60-second answer, investigation order, follow-up traps) and a Killercoda scenario with hints, solutions and automated checks.

## Repository layout
```
<topic>/                  e.g. kubernetes/, fundamentals/, data-operations/  (fundamentals/ is one flat course, ordered by lab number)
  structure.json          lab order within the topic
  NN-lab-name/            one interview question = one lab
    index.json            Killercoda scenario definition
    README.md             interview breakdown
    stepN/                background.sh (inject) / verify.sh (check) / text.md
tests/solutions/<topic>/NN-lab-name/stepN.sh   reference fixes used by tests/run-lab.sh
```

## How it works
- `NN-name/index.json`: Killercoda scenario definition (2-node kubeadm cluster for `kubernetes/`, a single Ubuntu VM for `fundamentals/` and `data-operations/`).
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
for lab in 03-service-wont-stay-up 04-refused-timeout-reset 05-bad-request-by-hand \
           06-bad-gateway-502 07-service-unavailable-503 08-gateway-timeout-504 \
           09-internal-server-error-500 10-containers-are-just-processes \
           11-zero-downtime-deploys 12-find-the-5xx-spike; do
  bash tests/run-lab.sh fundamentals/$lab
done
```

The `data-operations/` labs need the same kind of disposable VM. They also replace `/etc/krb5.conf`, recreate a user called `sara`, and install Hadoop in `/opt/hadoop`:

```bash
for lab in 13-linux-on-call 14-pipeline-and-access 15-hadoop-on-call; do
  bash tests/run-lab.sh data-operations/$lab
done
```

## Adding a lab
1. Pick (or create) a topic folder. A new topic needs its own `structure.json` and an entry in the root `structure.json`.
2. Create `<topic>/NN-lab-name/` using the next global lab number (ticket IDs follow it: lab 3 uses #301, #302, ...).
3. Add a reference solution per step in `tests/solutions/<topic>/NN-lab-name/`, then run `bash tests/run-lab.sh <topic>/NN-lab-name` on a disposable cluster.
