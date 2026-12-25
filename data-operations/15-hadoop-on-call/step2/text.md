### Incident Ticket #1502
14:15. The monitoring says: *"HDFS: under-replicated blocks."* Your manager asks the only question that matters to her: *"Did we lose data?"*

**Goal:** get all three DataNodes live again, with every block back at 3 copies.

This is a real HDFS: one NameNode and three DataNodes (dn1, dn2, dn3), all on this VM. Each DataNode has two "disks", which are folders under `/opt/prodbreak/disks/`.

- `dn-ctl status|start|stop dn3` controls one DataNode. (With Cloudera you would click this in Cloudera Manager.)
- Its settings are in `/opt/prodbreak/conf-dn3/hdfs-site.xml`, its logs in `/opt/prodbreak/logs/dn3/`.
- No replacement disk is available today.

<details>
<summary>Hint 1: Where to look</summary>
<pre><code>hdfs dfsadmin -report | grep -E 'Under replicated|Missing blocks:|datanodes|Hostname'</code></pre>
First answer your manager. <b>Missing blocks: 0</b> means at least one copy of everything exists, so nothing is lost. <b>Under replicated</b> means some blocks have fewer than the 3 copies they should have. Which node is dead?
</details>

<details>
<summary>Hint 2: How to read what you see</summary>
dn3 is dead. That only means the NameNode stopped hearing from it. Is the process there, and what were its last words?
<pre><code>dn-ctl status dn3
grep -E 'ERROR|WARN|Exception' /opt/prodbreak/logs/dn3/*.log | tail -n 6</code></pre>
Read the line with <code>Too many failed volumes</code>. It had 2 disks, 1 failed, and it tolerates 0 failures. The line above it names the disk.
</details>

<details>
<summary>Hint 3: Root cause</summary>
The node shut itself down on purpose because one disk is not writable. Prove it without trusting Hadoop:
<pre><code>grep dn3-b /proc/mounts            # rw or ro?
touch /opt/prodbreak/disks/dn3-b/test</code></pre>
The disk is mounted <code>ro</code>, read-only. Linux commonly does that to a filesystem that keeps getting I/O errors. On a real server you would confirm it with <code>dmesg -T</code> and <code>smartctl -H</code>. (The lab made this one read-only by hand, so you won't find a disk error in <code>dmesg</code> here.)
</details>

<details>
<summary>Solution</summary>
Take the broken disk out of dn3's configuration, so its healthy disk can work again:
<pre><code>grep -A 1 datanode.data.dir /opt/prodbreak/conf-dn3/hdfs-site.xml
sed -i 's#,/opt/prodbreak/disks/dn3-b##' /opt/prodbreak/conf-dn3/hdfs-site.xml
dn-ctl start dn3
hdfs dfsadmin -report | grep -E 'Under replicated|datanodes'
hdfs fsck / | grep -E 'Under-replicated|HEALTHY'</code></pre>
HDFS makes the missing copies by itself, so watch the number go to 0. Two shortcuts to avoid: remounting the disk as writable (it is still broken), and lowering the replication to 2 (the alert goes away and so does your safety). Then order a new disk.
</details>
