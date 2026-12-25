# Lab 15: On Call for a Hadoop Cluster

> **Interview prompts:** *"A job on the cluster is stuck. What do you check?"* and *"A DataNode is dead. Did we lose data?"*

**Run it:** open the scenario on Killercoda (single Ubuntu VM). Two cases, each with three hints and a solution. The first step downloads Apache Hadoop (about 500 MB).

## 60-second answer
"For a stuck job I check the state. ACCEPTED means YARN hasn't given it a container, so I look at the nodes, then the queue, then who fills it, and I contact that user before I kill anything. RUNNING but slow is a different problem: code, data or skew. For a dead DataNode I check missing blocks first, because that tells me whether data is at risk. Then I read the DataNode log, confirm a failed disk at the operating system level, bring the node back without it, and watch the under-replicated count go down to zero."

## What each case teaches
| Case | Failure | Root cause | The shortcut to avoid |
|------|---------|-----------|------------------------|
| 1 | Job stays ACCEPTED | Queue at its hard maximum, held by a forgotten session | Killing and resubmitting the victim |
| 2 | Under-replicated blocks, one dead node | One failed disk, `dfs.datanode.failed.volumes.tolerated=0` | Remounting the bad disk, or lowering replication |

## The same thing on Cloudera
| In this lab | With Cloudera |
|:--|:--|
| `dn-ctl start dn3` | Cloudera Manager: HDFS, Instances, DataNode, Start |
| Editing `hdfs-site.xml` | The DataNode's configuration page. Cloudera Manager writes the file, so manual edits are lost |
| `capacity-scheduler.xml` | YARN Queue Manager |
| Queue full on YARN | On the Kubernetes-based Data Services: pods `Pending`, YuniKorn queues |
| No login needed | Usually Kerberos: `kinit` before any `hdfs` or `yarn` command |

## Follow-up traps
- **How long until a DataNode counts as dead?** About 10.5 minutes with default settings. This lab shortens it to about 16 seconds.
- **Why didn't HDFS repair itself?** Copies must be on different nodes. With 3 copies and only 2 live nodes, there is no place for the third. On a bigger cluster it would have.
- **`fsck` says HEALTHY, so all good?** It means every block has at least one good copy. Read the under-replicated count too.
- **Capacity or maximum capacity?** Capacity is what a queue is promised. Maximum capacity is how far it may grow when others are idle. If both are equal, it can't borrow.

## Lab honesty
- HDFS, YARN and their messages are real. YARN's *distributed shell* example stands in for Spark, to avoid another large download.
- The three DataNodes share one VM, and the "failed" disk is a filesystem that the lab switched to read-only.
