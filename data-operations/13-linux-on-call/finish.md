# Incident Resolved: Lab 13 Complete

| Case | What people said | What it was | What gave it away |
|:--|:--|:--|:--|
| 1 | "The server is slow" | A 9 PM backup scheduled at 9 AM | High `wa`, low `us`, then `pidstat -d` |
| 2 | "I deleted the log, still full" | Deleted file still open, and DEBUG logging | `df` and `du` disagree, then `lsof +L1` |
| 3 | "The API keeps dying" | Another job ate the memory | Exit code 137, then `dmesg` |
| 4 | "The page keeps loading" | The new port was missing in the firewall | Timeout instead of refused, SYNs without a reply |

### What to take with you
1. **Ask who, since when, and what changed** before typing anything.
2. **Go from the symptom to a name:** "the disk is busy" becomes "this process, started by this schedule".
3. **Fix the cause too.** Killing, restarting or truncating is only the first half.
4. **Test from the user's side.** Case 4 "worked on the server" all along.

### Interview soundbite
> *"I start with scope: who is affected, since when, and what changed. Then I rule out resources one by one. If load is high but the CPU is idle with I/O wait, it's the disk, and I find the process with pidstat or iotop. If a service died without an error, I read the exit code: 137 is SIGKILL, so I check the kernel log for the OOM killer, and I remember that the process it killed isn't always the one that used up the memory. If a page times out rather than being refused, something is dropping packets, and tcpdump tells me on which side. After the fix I test from the user's side and remove the cause."*
