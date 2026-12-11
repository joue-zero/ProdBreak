# Incident Resolved: Lab 03 Complete

Four services that were "down", four different layers:

1. **Exit 127 in a loop (CRLF):** the start script had Windows line endings, so the kernel looked for an interpreter literally named `bash\r`. The exit code and `cat -A` found it in seconds. Nothing was wrong with the app.
2. **Address already in use:** an old release was never stopped and still owned port 8080. The new version crash-looped honestly. `ss -ltnp` named the PID that was in the way.
3. **Too many open files:** a `ulimit -n 40` made the process unable to `accept()` more than a few dozen connections. Clients waited in the kernel's queue and timed out, while the process looked perfectly healthy. `/proc/PID/limits` and `/proc/PID/fd` showed both numbers.
4. **Disk full, but `du` says empty:** a deleted log file was still held open by a process, so its blocks were never released. `df` counts blocks, `du` counts files you can *see*. `lsof +L1` or `ls -l /proc/*/fd | grep deleted` exposed the holder.

### The investigation ladder
> 1. **Is it running?** `ps`, `pgrep`, `ss -ltnp`
> 2. **How did it die?** exit code (126/127/128+N) and the log
> 3. **What are its limits?** `/proc/PID/limits`, `ulimit -a`
> 4. **What does it hold?** `/proc/PID/fd`, `lsof`, `df` vs `du`

### Interview soundbite
> *"I start with whether it's running and, if it died, how: the exit code tells me a lot before I read logs. 126 is a permission problem, 127 is a missing interpreter or binary, 128-plus-N is a signal, and 137 means SIGKILL, often the OOM killer. If it's running but broken I look at its limits and what it holds open in `/proc`: file descriptors, ports, deleted-but-open files. A port conflict shows up in `ss -ltnp`, descriptor exhaustion in `/proc/PID/limits`, and when `df` says full but `du` says empty I look for deleted files that a process still has open with `lsof +L1`."*

Full interview breakdown and follow-up traps: see this lab's `README.md` in the repository.

🎬 **Video walkthrough of this lab:** [English](https://youtu.be/-grUAmqwjGE) · [Arabic audio](https://youtu.be/lLPGslzVRWM)
