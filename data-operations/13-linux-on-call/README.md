# Lab 13: On Call for a Linux Server

> **Interview prompt:** *"A user says the server is slow, or the service is down. You have a terminal. Walk me through it."*

**Run it:** open the scenario on Killercoda (single Ubuntu VM). Four cases, each with three hints and a solution.

## 60-second answer
"I start with scope: who is affected, since when, and what changed. Then I rule out resources one by one. If load is high but the CPU is idle with I/O wait, it's the disk, and I find the process with `pidstat -d` or `iotop`. If `df` and `du` disagree, a deleted file is still open, and `lsof +L1` names the holder. If a service died without an error, exit code 137 sends me to the kernel log and the OOM killer. If a page times out rather than being refused, packets are being dropped, and `tcpdump` tells me on which side. Then I fix the cause as well as the symptom, and test from the user's side."

## What each case teaches
| Case | Failure | Root cause | The quick fix that comes back |
|------|---------|-----------|-------------------------------|
| 1 | Queries slow, `wa` high | Backup scheduled with `0 9` instead of `0 21` | Killing the backup and leaving the schedule |
| 2 | Volume 100% full, `du` finds nothing | Deleted log still open, DEBUG logging | Truncating the file and leaving DEBUG on |
| 3 | Service gone, exit 137, no error | Another job reads a whole file into memory; the OOM killer picks the biggest process | Starting the service again |
| 4 | Timeout from the branch, fine on the server | Port moved to 8443, firewall still allows 8080 | Flushing the firewall, which exposes the admin port |

## Follow-up traps
- **Is high load always CPU?** No. On Linux, load counts running tasks and tasks stuck in uninterruptible waits, usually disk I/O.
- **`%util` is 100, so is the disk overloaded?** Not necessarily. SSDs and arrays serve many requests at once. Trust `r_await`, `w_await` and `aqu-sz`.
- **`java.lang.OutOfMemoryError` or the OOM killer?** The first is in the app's log: the Java heap is full and the process may survive. The second is in the kernel log: the machine or cgroup is full and the process gets SIGKILL.
- **Why did tcpdump see packets that the firewall dropped?** For incoming traffic it captures before netfilter's INPUT chain.
- **DROP or REJECT?** DROP is silent, so clients wait until they time out. REJECT answers, so they fail at once.

## Lab honesty
- Case 1 starts the job when the step loads, not at 09:00. The disk load is real, so exact numbers depend on the VM.
- Case 3 uses a cgroup (v1 or v2) limited to 200 MB as the "small server". The OOM kill and the kernel log lines are real.
- Case 4's branch is a network namespace. Only its traffic passes the lab's firewall chain, so you can't lock yourself out.
