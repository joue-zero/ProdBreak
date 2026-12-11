# Lab 10: Containers Are Just Processes

### The Interview Prompt
> *"What is a container, really? And why does a container sometimes take 10 seconds to stop, or 'work inside but not outside', or lose its data when it restarts?"*

### Concept primer (5 minutes, read once)
There is no "container" object in the Linux kernel. A container is an **ordinary process** that the kernel has been told to *lie to* in three ways:

```
   ┌────────────────────────── one normal Linux process ──────────────────────────┐
   │                                                                               │
   │  NAMESPACES   what it can SEE        pid · net · mnt · uts · ipc · user      │
   │  CGROUPS      how much it may USE    memory · cpu · pids · io                │
   │  IMAGE        what filesystem it gets   a root dir, built from read-only layers│
   └───────────────────────────────────────────────────────────────────────────────┘
```

| What you see in `docker` / Kubernetes | What is really happening |
|:--|:--|
| `docker run image` | `unshare` (new namespaces) + a root filesystem + a cgroup, then `exec` your entrypoint |
| "my app is PID 1" | The entrypoint is the **first process of a new PID namespace**, and PID 1 is special (see Case 1) |
| `docker stop` | `SIGTERM` to PID 1, wait the grace period (default 10s), then `SIGKILL` |
| An image | A **root filesystem** as stacked read-only layers, plus a thin writable layer on top |
| `-p 8080:8080` | A **network namespace** with its own interfaces; the host forwards a port into it |
| `docker run -v` / a K8s volume | A **bind mount** of a host directory into the container's filesystem |
| `OOMKilled`, exit code `137` | The cgroup's memory limit was hit and the kernel sent `SIGKILL` |

**Why this matters:** every container failure is a failure of one of these primitives. If you can reproduce them by hand, you can debug any runtime, whether Docker, containerd or Kubernetes.

### Your Mission
This host has a tiny hand-made "container runtime" under `/opt/prodbreak/` (`bin/` has the scripts) built only from `unshare`, `chroot`, `ip netns` and `overlayfs`. Four incidents, one per primitive. The commands are the real Linux ones, so everything you learn here applies to Docker and Kubernetes unchanged.

*(Memory limits and OOM kills, the cgroup primitive, behave differently between cgroup v1 and v2 hosts, so this lab covers them in the README instead of simulating them.)*

Wait for **Incident loaded** in each step, then click **Check** when you think it's fixed.
