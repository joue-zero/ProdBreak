# Lab 13: On Call for a Linux Server

### The Interview Prompt
> *"A user says the server is slow, or the service is down. You have a terminal. Walk me through it."*

### Concept primer (3 minutes)
Whatever the ticket says, the work has the same shape:

![From a complaint to a cause](https://raw.githubusercontent.com/joue-zero/ProdBreak/main/data-operations/13-linux-on-call/assets/moves.png)

**A server can run out of four things.** One command each tells you which:

| Resource | Look with | It is the problem when |
|:--|:--|:--|
| CPU | `top` | `us` + `sy` is high and `id` is near 0 |
| Memory | `free -h`, `dmesg -T` | `available` is near 0, or the kernel killed something |
| Disk | `iostat -dx 1`, `df -h` | `wa` in `top` and `r_await` are high, or a volume is at 100% |
| Network | `curl -v`, `ss -ltnp`, `tcpdump` | requests time out or are refused |

**The victim is not always the culprit.** In three of these four cases, the thing that hurts is not the thing that is wrong.

### Your Mission
You are on shift in the data team of Nile Bank (invented). Files and logs are in `/opt/prodbreak/`. Every case has a quick fix that looks good and comes back tomorrow. **Check** looks for that.

Wait for **Incident loaded** in each step, then click **Check** when you think it's fixed. Try before you open a hint: the hints go from "where to look" to the full solution.
