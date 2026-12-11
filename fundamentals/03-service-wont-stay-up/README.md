# Lab 03: The Service That Won't Start or Won't Stay Up

> **Interview prompt:** *"A service on a Linux box keeps crashing, or won't start at all. Walk me through how you investigate."*

**Run it:** open the scenario on Killercoda (single Ubuntu VM, no cluster needed). Four cases, each with hints and a solution.

## 60-second answer
"I work down a ladder. First, is it running: `ps`, `pgrep`, and `ss -ltnp` for the port. If it died, how: the exit code is a free diagnosis, 126 can't execute, 127 not found (often a CRLF shebang), 128 plus N killed by signal N, so 137 is SIGKILL, commonly the OOM killer. Then the log. If it runs but misbehaves, I look at its limits in `/proc/PID/limits` and what it holds open in `/proc/PID/fd`: file descriptors, ports, deleted-but-open files. A port conflict is `ss -ltnp`, descriptor exhaustion shows as `Too many open files` in the log, and when `df` says full but `du` says empty, `lsof +L1` finds the deleted file a process is still holding."

## Investigation order
| # | Step | Command | Decisive signal |
|---|------|---------|-----------------|
| 1 | Is it running? | `ps aux \| grep orders`, `pgrep -af orders` | No process, or a process with a recent start time (restart loop) |
| 2 | How did it die? | `tail logs/supervisor.log` (or `systemctl status`, `journalctl -u`) | The exit code |
| 3 | What did it say? | `tail logs/orders.log` | Traceback, `Address already in use`, `Too many open files` |
| 4 | Who owns the port? | `ss -ltnp 'sport = :8080'` | A PID that is not your service |
| 5 | Limits | `grep 'open files' /proc/PID/limits`; `ls /proc/PID/fd \| wc -l` | Usage at the limit |
| 6 | Disk | `df -h` vs `du -sh` | Mismatch = deleted-but-open files |
| 7 | Deleted-but-open | `lsof +L1` | A file with link count 0 and a PID holding it |

## What each case teaches
| Case | Failure | Root cause | The clue that gives it away |
|------|---------|-----------|------------------------------|
| 1 | Crash loop, exit 127 | Start script has CRLF line endings; interpreter is `bash\r` | `cat -A start.sh` shows `^M$`; `file` says "with CRLF line terminators" |
| 2 | Crash loop, exit 1 | Old release still bound to port 8080 | `OSError: [Errno 98] Address already in use`; `ss -ltnp` names another PID |
| 3 | Healthy process, clients time out | `ulimit -n 40` caps open sockets | `accept failed: Too many open files`; `/proc/PID/limits` and the `fd` count |
| 4 | Writes fail, `df` 100% | Deleted log still held open by a process | `du` shows almost nothing; `lsof +L1` shows `(deleted)` |

## Follow-up traps
- **systemd restarts in a loop:** `Restart=always` hides crashes. Use `systemctl status`, `journalctl -u svc -n 50`, and `systemctl show -p ExecMainStatus svc` for the exit status. Add `StartLimitBurst` so a broken service stops instead of flapping forever.
- **Where do limits come from?** For a shell, `ulimit` and `/etc/security/limits.conf`. For a systemd service, `LimitNOFILE=` in the unit file; `limits.conf` does not apply. For a container, the runtime default. Always verify on the *running* PID in `/proc/PID/limits`.
- **137 vs 143:** 143 is SIGTERM, a polite stop. 137 is SIGKILL: the OOM killer (`dmesg | grep -i oom`), or an orchestrator that lost patience after the grace period expired.
- **Why does `df` disagree with `du`?** `du` walks directories; `df` asks the filesystem for used blocks. A deleted file with an open handle has no directory entry but still owns blocks. Fix: restart the holder, or truncate through `/proc/PID/fd/N`. Never `rm` your way out of this.
- **Inodes:** a disk can also be "full" with plenty of space left. `df -i` shows inode exhaustion (millions of tiny files).
- **Zombies and defunct processes:** a zombie is a dead child whose parent hasn't called `wait()`. It holds only a PID-table slot, not memory. Fix the parent. This is why containers need a proper PID 1.
- **Kubernetes version:** `CrashLoopBackOff` is this lab with a backoff timer. `kubectl describe pod` shows the last exit code (`Exit Code: 137, Reason: OOMKilled`), `kubectl logs --previous` shows the log from the crashed run.
