# Incident Resolved: Lab 10 Complete

Four container failures, four primitives:

1. **PID 1 ignores SIGTERM (PID namespace):** the kernel gives PID 1 of a namespace no default signal actions, so a program without a handler never dies on `SIGTERM`. `docker stop` waited out its timeout and then used `SIGKILL`, skipping all cleanup. The fix is a real handler (or an init such as `tini` / `--init`).
2. **"No such file or directory" for a file that exists (image / rootfs):** the binary was dynamically linked, but the image contained no dynamic loader or libraries. The *interpreter* was missing, not the program. Static binaries, or copying the libraries (`ldd`), fix it. (Same family: Alpine/musl vs glibc.)
3. **Works inside, refused outside (network namespace):** `127.0.0.1` inside a container is the container's own loopback. Bound there, the app is unreachable from the host or any other container. Bind to `0.0.0.0`.
4. **Data gone after a restart (layers and volumes):** writes went to the container's temporary writable layer, which is discarded with the container. State belongs on a **volume** (a bind mount).

### Debugging by primitive
> **Won't stop / signals?** PID namespace → who is PID 1, does it handle SIGTERM?
> **Won't start, "not found"?** The image → `ldd`, `file`, the interpreter path.
> **Unreachable?** The network namespace → bind address, container IP, the port mapping.
> **Data vanishes?** Layers → is it on a volume?
> **Killed with 137?** cgroups → `OOMKilled`, memory limit.

### Interview soundbite
> *"A container is a normal Linux process with three things: namespaces limit what it sees, cgroups limit what it can use, and an image gives it a root filesystem built from read-only layers. So container problems map to primitives. A container that takes ten seconds to stop is a PID 1 that doesn't handle SIGTERM, so Docker waits and then SIGKILLs it. 'File not found' for a file that exists is usually a missing dynamic loader or libraries in the image. 'Works inside, refused outside' is a bind address of 127.0.0.1 inside its own network namespace. Lost data on restart means state was in the writable layer instead of a volume. And exit code 137 with OOMKilled means the cgroup memory limit hit."*

Full interview breakdown and follow-up traps: see this lab's `README.md` in the repository.

🎬 Video walkthrough of this lab: [Watch on YouTube](https://youtu.be/WDOa-tYkWAM)
