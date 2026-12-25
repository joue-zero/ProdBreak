# Data Operations: On Call for a Data Platform

Eight tickets from the daily work of a data operations and support team: Linux servers, a nightly pipeline, access problems and a small Hadoop. The bank in the stories is invented.

| Lab | Tickets | Real services in it |
| :-- | :-- | :-- |
| [13: On Call for a Linux Server](13-linux-on-call/README.md) | Slow server · full disk · service killed at night · page won't open | Linux, `iptables`, cgroups |
| [14: Missing Data and Denied Access](14-pipeline-and-access/README.md) | Empty morning report · access denied | PostgreSQL, Kerberos |
| [15: On Call for a Hadoop Cluster](15-hadoop-on-call/README.md) | Job that never starts · dead DataNode | Apache Hadoop (HDFS, YARN) |

Do them in order. Labs 03 and 04 in [Fundamentals](../fundamentals/README.md) are a good warm-up for 13.

## How to use a lab
1. Read the ticket and write down your first guess.
2. Investigate without hints for ten minutes. Say out loud what each command told you.
3. Open the hints one at a time: where to look, how to read it, root cause, solution.
4. Click **Check**. It also catches the quick fix that comes back tomorrow.

## What was and was not tested
All eight cases were replayed with `tests/run-lab.sh` on an Ubuntu 24.04 sandbox: each one starts broken, fails its own **Check**, and passes after the reference solution. The tempting wrong fixes were tried too, and **Check** rejects them. Not tested: a run on Killercoda itself, where setup times will differ, mostly for lab 15.
