"""Beat list for the lab 10 video."""
BEATS = []
def B(scene, say, kind, **kw):
    BEATS.append(dict(scene=scene, say=say, kind=kind, **kw))

B("intro",
  "What is a container, really? And why does a container sometimes take ten seconds to stop, work inside but not outside, or lose its data when it restarts? "
  "That's the interview question behind lab ten. In this video we solve all four incidents in the lab, with the real commands and the real output.",
  "title")
B("concept",
  "There is no container object in the Linux kernel. A container is an ordinary process that the kernel has been told to lie to, in three ways: "
  "what processes it sees, what filesystem it sees, and what network it sees.",
  "anatomy")
B("concept",
  "So every container failure is a failure of one of these primitives. Docker run is unshare, plus a root filesystem, plus a cgroup. Docker stop is a signal to PID one. A volume is a bind mount. "
  "If you can reproduce them by hand, you can debug any runtime. This lab uses a tiny hand-made runtime built from unshare, chroot, network namespaces and overlayfs.",
  "anatomy")
# ---- case 1
c = 0
B("case1",
  "Incident one. Stopping the orders worker container always takes the full timeout, and the worker never gets to flush its in-memory orders, so after every deploy a handful of orders are lost. "
  "Developers insist: the worker is a normal bash script, kill always works on it. Make it stop gracefully within three seconds.",
  "ticket", case=c)
B("case1", "Start the container and look at its process ID. N S pid shows two numbers: the host PID, and one. Inside its namespace, the worker is PID one.",
  "term", case=c, cmd=0, callouts=[("NSpid:", "host pid, then 1 inside")])
B("case1", "Now docker stop, which is a SIGTERM, a wait, then a SIGKILL. It waited the full five seconds, then killed it. The log shows no sign that the worker ever received the signal.",
  "term", case=c, cmd=1, callouts=[("ignored SIGTERM", "waited the full 5 seconds")])
B("case1", "Here's why. The kernel gives PID one no default signal actions, so a signal from outside is ignored unless the process installed a handler. "
  "This entrypoint is a bash loop with no trap anywhere.",
  "term", case=c, cmd=2, callouts=[("while true", "no trap, so SIGTERM is dropped")])
B("case1", "Install a SIGTERM handler: log a clean exit, then exit. Start it again, stop it, and it stops gracefully, in about a second, with a clean exit in the log. "
  "In real images, run an init like tini as PID one, and use exec so a shell doesn't sit in front of your app.",
  "term", case=c, cmd=3, callouts=[("stopped gracefully", "no SIGKILL needed"), ("clean exit", "the worker flushed and left")])
# ---- case 2
c = 1
B("case2",
  "Incident two. A new image of the orders service fails immediately on start with: no such file or directory. The team checked: the server binary is in the image, and it is executable. "
  "Someone blames the volume mount, someone else wants to rebuild the image from scratch.",
  "ticket", case=c)
B("case2", "Run it. Chroot fails to run the command: no such file or directory.",
  "term", case=c, cmd=0, callouts=[("No such file or directory", "but the file is there")])
B("case2", "The file exists, and it's executable. But look at what the file command says: dynamically linked, with an interpreter, the loader in slash lib sixty four. That's the file that's not found.",
  "term", case=c, cmd=1, callouts=[("-rwxr-xr-x", "it is executable"), ("interpreter /lib64/ld-linux-x86-64.so.2", "the missing piece")])
B("case2", "Look at the whole root filesystem of the container. The program, and nothing else. No lib sixty four at all.",
  "term", case=c, cmd=2, callouts=[("c2/rootfs/app/server", "the only file in the image")])
B("case2", "ldd shows what a dynamic program needs: libc, and the loader. None of it exists inside this image.",
  "term", case=c, cmd=3, callouts=[("libc.so.6", "missing in the image too")])
B("case2", "Copy the loader and libraries into the root filesystem, and the server runs: two hundred OK. The better fix is a statically linked binary. "
  "This is why from scratch images need static binaries, and why Alpine can't run glibc binaries.",
  "term", case=c, cmd=4, callouts=[("200 OK", "fixed")])
# ---- case 3
c = 2
B("case3",
  "Incident three. The orders container is up, it has its own network namespace and the IP ten dot two hundred dot zero dot two, and its own health check passes from inside the container. "
  "Everything else, the host and other containers, gets connection refused. The platform team is investigating the network and a possible firewall rule.",
  "ticket", case=c)
B("case3", "From the host: nothing, and curl exit code seven, which means connection refused.",
  "term", case=c, cmd=0, callouts=[("outside exit=7", "refused from outside")])
B("case3", "From inside the namespace, same app, same port: it answers, exit zero. So the app works, and the network cable is fine.",
  "term", case=c, cmd=1, callouts=[("inside exit=0", "works from inside")])
B("case3", "What is the app listening on? Inside the namespace, ss shows one twenty seven dot zero dot zero dot one, port eighty eighty. A network namespace has its own loopback, so that address is reachable only from within the container.",
  "term", case=c, cmd=2, callouts=[("127.0.0.1:8080", "the container's own loopback")])
B("case3", "And the config confirms it: BIND equals one twenty seven dot zero dot zero dot one.",
  "term", case=c, cmd=3, callouts=[("BIND=127.0.0.1", "the cause")])
B("case3", "Bind to all interfaces, restart the app, and the host gets its answer. In Kubernetes this looks like a readiness probe that passes while the Service gets connection refused.",
  "term", case=c, cmd=4, callouts=[("200 OK", "fixed")])
# ---- case 4
c = 3
B("case4",
  "Incident four. Every time the orders container restarts, a deploy, a reboot, a crash, the list of processed orders is empty again. The application works, it writes the file correctly. "
  "The runtime builds the filesystem from a read-only image plus a fresh writable layer, and supports volumes through a config file.",
  "ticket", case=c)
B("case4", "Write an order into the data file inside the container, and read it back. It works.",
  "term", case=c, cmd=0, callouts=[("order-1001", "written and read")])
B("case4", "On the host, where does that file physically live? In the writable upper layer of the container.",
  "term", case=c, cmd=1, callouts=[("c4/upper/data", "the writable layer")])
B("case4", "Restart the container and read it again. The file is gone. Starting a container deletes and recreates the writable layer.",
  "term", case=c, cmd=2, callouts=[("No such file", "discarded with the layer")])
B("case4", "The volumes config is empty. Nothing is mounted from the host.",
  "term", case=c, cmd=3, callouts=[("(empty for now)", "no volumes")])
B("case4", "Add a volume: a host directory mounted at slash data. Restart, write an order, restart again, and read it back. The order survived. "
  "That's docker run dash v. In Kubernetes, an empty dir survives container restarts but not the pod, while a persistent volume claim survives both.",
  "term", case=c, cmd=4, callouts=[("order-1001", "survives restarts")])
# ---- recap
B("recap",
  "So, a container is just a process. PID one needs a signal handler. The image is the container's whole filesystem, loader and libraries included. A network namespace has its own loopback, so bind to all interfaces. "
  "And the writable layer is thrown away, so keep your data on a volume. Next lab: zero-downtime deploys.",
  "recap")
