#!/bin/bash
PB=/opt/prodbreak
REP=$(hdfs dfsadmin -report 2>/dev/null)
echo "$REP" | grep -q 'Live datanodes (3)' || { echo "Not all three DataNodes are live: $(echo "$REP" | grep -E '^(Live|Dead) datanodes' | tr '\n' ' ')"; exit 1; }
if grep -q "disks/dn3-b" $PB/conf-dn3/hdfs-site.xml && ! awk '$2=="/opt/prodbreak/disks/dn3-b"' /proc/mounts | grep -qE '\bro\b'; then
  echo "dn3 is using the broken disk again. Making it writable by force does not repair it: take it out of dn3's configuration."; exit 1
fi
[ "$(hdfs dfs -stat %r /lake/atm/part-1.csv 2>/dev/null)" = "3" ] || { echo "The files no longer ask for 3 copies. That hides the alert and makes the data less safe."; exit 1; }
FS=$(hdfs fsck / 2>/dev/null)
echo "$FS" | grep -q 'is HEALTHY' || { echo "fsck does not report HEALTHY."; exit 1; }
U=$(echo "$FS" | awk '/Under-replicated blocks:/ {print $3; exit}')
[ "$U" = "0" ] || { echo "dn3 is back. HDFS is still making new copies: $U blocks to go. Wait a little and check again."; exit 1; }
