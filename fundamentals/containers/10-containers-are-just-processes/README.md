# Lab 10: Containers Are Just Processes

> **Interview prompt:** *"What is a container, really? And why does a container sometimes take 10 seconds to stop, or 'work inside but not outside', or lose its data when it restarts?"*

**Run it:** open the scenario on Killercoda (single Ubuntu VM, no Docker needed; the labs build the behaviour from `unshare`, `chroot`, `ip netns` and `overlayfs`). Four cases, each with hints and a solution.

## 60-second answer
"A container is an ordinary Linux process with three tricks. Namespaces control what it can see (PIDs, network, mounts, hostname). Cgroups control what it can use (memory, CPU). And an image gives it a root filesystem made of read-only layers plus a thin writable one. So problems map to primitives. Slow `docker stop` is a PID 1 that ignores SIGTERM. 'File not found' for something that exists is a missing dynamic loader or libraries in the image. 'Works inside, refused outside' is an app bound to 127.0.0.1 inside its own network namespace. Data lost on restart is state in the writable layer instead of a volume. And exit 137 with OOMKilled is the cgroup memory limit."

## Primitive-to-symptom map
| Primitive | Symptom | First command |
|-----------|---------|---------------|
| PID namespace | Slow stop, zombie processes, signals ignored | `docker top`, `ps -ef`, look at what PID 1 is |
| Mount namespace + image | "no such file or directory", "exec format error" | `ldd`, `file`, `docker run --entrypoint sh`, inspect the layers |
| Network namespace | Works inside, refused outside | `ss -ltn` inside the container, bind address |
| Layers / volumes | Data lost on restart, disk filling up | `docker diff`, `docker volume ls`, `df` |
| cgroups | Exit 137, `OOMKilled`, CPU throttling | `docker inspect` (`OOMKilled`), `cat memory.max`, `dmesg \| grep -i oom` |

## What each case teaches
| Case | Failure | Root cause | The clue that gives it away |
|------|---------|-----------|------------------------------|
| 1 | Slow stop | PID 1 (a shell loop) has no SIGTERM handler; the kernel ignores the signal for PID 1 | SIGTERM does nothing, SIGKILL works. `NSpid` shows the process is `1` inside |
| 2 | `No such file or directory` | Dynamic binary, but no `ld-linux` loader or libc in the image | `file` says "dynamically linked, interpreter /lib64/ld-linux-x86-64.so.2"; `ldd` lists libraries |
| 3 | Refused from outside | App bound to `127.0.0.1` in the container's network namespace | `ip netns exec c3 ss -ltn` shows `127.0.0.1:8080` |
| 4 | Data gone after restart | Writes land in the discarded writable layer | The file is in the `upper` dir, which is recreated on every start |

## Follow-up traps
- **Why is PID 1 special?** The kernel doesn't apply default signal actions to PID 1 of a namespace (so a bug can't kill the whole container by accident). Signals from inside or outside the namespace are dropped unless the process installed a handler. PID 1 also has to reap orphaned children (`wait()`), or zombies accumulate.
- **Shell form vs exec form:** Dockerfile `CMD ./app` runs `/bin/sh -c ./app`, making the shell PID 1, and the shell doesn't forward SIGTERM. Use `CMD ["./app"]`, `exec ./app` in an entrypoint script, or an init (`docker run --init`, `tini`, Kubernetes `shareProcessNamespace`).
- **`exec format error`:** the binary is for the wrong CPU architecture (an ARM image on x86, or the reverse). Check `docker image inspect` for `Architecture`, and build multi-arch images.
- **Alpine vs Debian:** Alpine uses musl libc, most prebuilt binaries expect glibc. A glibc binary on Alpine fails with the same "not found" as case 2.
- **Containers share the host kernel:** that's why they start in milliseconds and also why a kernel bug or a missing capability affects them. Namespaces are visibility, not security boundaries on their own: add seccomp, capabilities, read-only filesystems, and user namespaces.
- **cgroup memory and Java/Node:** apps that size their heap from the *host's* RAM instead of the cgroup limit get OOM-killed. Use container-aware flags (`-XX:MaxRAMPercentage`, `--max-old-space-size`). Exit 137 + `OOMKilled: true` is the confirmation.
- **Writable layer cost:** writing lots of data to the container filesystem is slower (copy-on-write) and disappears with the container. Databases and uploads belong on volumes.
- **Kubernetes version:** `terminationGracePeriodSeconds` is the `docker stop` timeout, `emptyDir` is a volume that lives as long as the pod, a PVC outlives it, and `localhost` in one container reaches only containers in the *same pod*, which share one network namespace.
