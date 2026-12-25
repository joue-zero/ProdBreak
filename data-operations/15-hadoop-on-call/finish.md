# Incident Resolved: Lab 15 Complete

1. **The job that never started:** it was `ACCEPTED`, not `RUNNING`, so it was waiting in line. The `etl` queue was full because of a forgotten interactive session, and the queue wasn't allowed to borrow the empty part of the cluster.
2. **The dead DataNode:** `Missing blocks: 0` answered the big question first. The node had stopped itself because one disk failed and it tolerated zero failures. Without that disk it came back, and HDFS made the missing copies on its own.

### What to take with you
- **State first.** ACCEPTED is a resource question, RUNNING is a code or data question.
- **Read YARN's `Diagnostics` line.** It says what the job is waiting for.
- **Dead is not lost.** Compare *under-replicated* with *missing*.
- **`fsck` says HEALTHY even with too few copies,** as long as every block has at least one. Read the numbers above that line too.
- **Don't silence the alert.** Lowering the replication makes the number look good and the data less safe.

### Interview soundbite
> *"For a stuck job I check the state. ACCEPTED means YARN hasn't given it a container, so I look at the nodes, then the queue, then who fills it. I contact that user before I kill anything. For a dead DataNode I first check missing blocks, because that tells me whether data is at risk. Then I read the DataNode log. If it stopped because of a failed volume, I confirm the disk at the operating system level, bring the node back without it, raise a hardware ticket, and watch the under-replicated count go down to zero."*
