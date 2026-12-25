# Lab 15: On Call for a Hadoop Cluster

### The Interview Prompt
> *"A job on the cluster is stuck. What do you check?"*
>
> *"A DataNode is dead. Did we lose data, and what do you do?"*

### Concept primer (3 minutes)
Hadoop, which is under Cloudera's base cluster, has two halves:

![HDFS stores, YARN shares](https://raw.githubusercontent.com/joue-zero/ProdBreak/main/data-operations/15-hadoop-on-call/assets/hadoop.png)

| Half | Boss | Worker on each machine | Its job |
|:--|:--|:--|:--|
| **HDFS** (storage) | NameNode: knows which block is where | DataNode: keeps blocks on disks | Cut files into blocks and keep 3 copies of each |
| **YARN** (computing) | ResourceManager: decides who gets resources | NodeManager: runs containers | Share CPU and memory between jobs, using queues |

Think of YARN as a restaurant host. A job in state **ACCEPTED** is waiting for a table, and **RUNNING** means it is seated.

### Your Mission
Both cases run the real Apache Hadoop services on this one VM. Cloudera adds Cloudera Manager on top, but the commands and log messages are the same kind you see here.

**Please be patient at the start:** the first step downloads Hadoop (about 500 MB) and starts several Java services. Give it a few minutes.

Wait for **Incident loaded** in each step, then click **Check** when you think it's fixed. Try before you open a hint: the hints go from "where to look" to the full solution.
