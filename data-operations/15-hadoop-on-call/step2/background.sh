#!/bin/bash
# ---- ProdBreak shared helpers (every step script is self-contained) ----
export DEBIAN_FRONTEND=noninteractive
PB=/opt/prodbreak

pb_install() {
  for p in "$@"; do
    dpkg -s "$p" >/dev/null 2>&1 && continue
    if [ -z "${PB_APT_UPDATED:-}" ]; then apt-get update -qq >/dev/null 2>&1; PB_APT_UPDATED=1; fi
    apt-get install -y -qq "$p" >/dev/null 2>&1
  done
  # distro packages auto-start a default instance on :80; the labs run their own instances instead
  systemctl stop nginx haproxy >/dev/null 2>&1 || true
  systemctl disable nginx haproxy >/dev/null 2>&1 || true
}

pb_reset() {
  # leftovers from other data-operations cases
  rm -f /etc/cron.d/nilebank-backup
  iptables -D INPUT -i pb-srv -j PB-IN 2>/dev/null; iptables -F PB-IN 2>/dev/null; iptables -X PB-IN 2>/dev/null
  ip netns del branch 2>/dev/null; ip link del pb-srv 2>/dev/null
  pkill -f /opt/prodbreak >/dev/null 2>&1 || true
  pkill -x nginx >/dev/null 2>&1 || true      # workers can outlive a killed master and keep the port
  pkill -x haproxy >/dev/null 2>&1 || true
  sleep 1
  pkill -9 -f /opt/prodbreak >/dev/null 2>&1 || true
  pkill -9 -x nginx >/dev/null 2>&1 || true
  for m in $(awk '$2 ~ "^/opt/prodbreak/disks/" {print $2}' /proc/mounts); do umount -l "$m"; done
  mkdir -p $PB
  mountpoint -q $PB/data 2>/dev/null && umount -l $PB/data 2>/dev/null
  find $PB -mindepth 1 -delete 2>/dev/null || true
  rmdir /sys/fs/cgroup/pb-app03 /sys/fs/cgroup/memory/pb-app03 2>/dev/null
  mkdir -p $PB/logs $PB/bin
}

pb_wait_port() { # pb_wait_port <port> [seconds]
  for _ in $(seq 1 "${2:-30}"); do
    (exec 3<>/dev/tcp/127.0.0.1/"$1") 2>/dev/null && return 0
    sleep 1
  done
  echo "port $1 never opened" >&2
  return 1
}
# ------------------------------------------------------------------------

# Case 2: The Storage Node That Shut Itself Down
pb_reset
# --- real Apache Hadoop, trimmed to what these cases need ---
HV=3.4.3
HSHA=e25be7e57b4d3c5bfe83895844321a21d6cf7331266d524d8983c27cf484e576c3d79b3b60d590f8cddecf16229d0e232de2491b1b61b362ee7d67072c7290e1
pb_hadoop_install() {
  pb_install openjdk-11-jre-headless curl procps
  if [ ! -x /opt/hadoop/bin/hdfs ]; then
    local t=/var/tmp/hadoop.tgz u
    for u in https://dlcdn.apache.org https://archive.apache.org/dist; do
      curl -fsSL --retry 3 -o $t $u/hadoop/common/hadoop-$HV/hadoop-$HV.tar.gz && echo "$HSHA  $t" | sha512sum -c --quiet && break
      rm -f $t
    done
    [ -f $t ] || { echo "could not download Hadoop" >&2; return 1; }
    rm -rf /opt/hadoop.tmp; mkdir -p /opt/hadoop.tmp
    tar xzf $t -C /opt/hadoop.tmp --strip-components=1 --exclude='*/share/doc' --exclude='*/share/hadoop/client' \
      --exclude='*/share/hadoop/tools' --exclude='*/jdiff' --exclude='*/sources' \
      --exclude='*.war' --exclude='*/lib/native' --exclude='*-tests.jar'
    rm -f $t; rm -rf /opt/hadoop; mv /opt/hadoop.tmp /opt/hadoop
  fi
  # small VMs: swap keeps the Java daemons from being killed
  if [ "$(awk '/MemTotal/ {print int($2/1024)}' /proc/meminfo)" -lt 3500 ] && [ "$(wc -l < /proc/swaps)" -lt 2 ]; then
    fallocate -l 1G /swap.pb && chmod 600 /swap.pb && mkswap /swap.pb >/dev/null && swapon /swap.pb
  fi
  local c
  for c in hdfs yarn; do
    cat > /usr/local/bin/$c <<EOS
#!/bin/bash
export JAVA_HOME=$(dirname "$(dirname "$(ls /usr/lib/jvm/java-11-openjdk-*/bin/java | head -1)")") HADOOP_HOME=/opt/hadoop
export HADOOP_CONF_DIR=\${HADOOP_CONF_DIR:-/opt/prodbreak/conf} HADOOP_LOG_DIR=\${HADOOP_LOG_DIR:-/opt/prodbreak/logs} HADOOP_PID_DIR=\${HADOOP_PID_DIR:-/opt/prodbreak/pids}
export HDFS_NAMENODE_USER=root HDFS_DATANODE_USER=root YARN_RESOURCEMANAGER_USER=root YARN_NODEMANAGER_USER=root
export HADOOP_HEAPSIZE_MAX=\${HADOOP_HEAPSIZE_MAX:-160m}
exec /opt/hadoop/bin/$c "\$@"
EOS
    chmod +x /usr/local/bin/$c
  done
  mkdir -p $PB/conf $PB/pids
  cp /opt/hadoop/etc/hadoop/* $PB/conf/ 2>/dev/null
  echo "log4j.logger.org.apache.hadoop.util.NativeCodeLoader=ERROR" >> $PB/conf/log4j.properties
}
pb_xml() { # pb_xml <file> name=value ...
  local f=$1 kv; shift
  { echo '<configuration>'; for kv in "$@"; do echo "  <property><name>${kv%%=*}</name><value>${kv#*=}</value></property>"; done; echo '</configuration>'; } > "$f"
}
pb_hadoop_install || exit 1

# One NameNode and three DataNodes on this VM. Each DataNode has two "disks".
pb_xml $PB/conf/core-site.xml fs.defaultFS=hdfs://localhost:8020 hadoop.tmp.dir=$PB/tmp hadoop.security.token.service.use_ip=false
NNCONF="dfs.namenode.name.dir=$PB/namenode dfs.replication=3 dfs.blocksize=1048576 dfs.namenode.fs-limits.min-block-size=65536 \
  dfs.heartbeat.interval=1 dfs.namenode.heartbeat.recheck-interval=3000 dfs.namenode.redundancy.interval.seconds=1s dfs.permissions.enabled=false"
pb_xml $PB/conf/hdfs-site.xml $NNCONF
for i in 1 2 3; do
  mkdir -p $PB/disks/dn$i-a $PB/disks/dn$i-b
  cp -r $PB/conf $PB/conf-dn$i
  pb_xml $PB/conf-dn$i/hdfs-site.xml $NNCONF dfs.datanode.hostname=dn$i \
    dfs.datanode.data.dir=$PB/disks/dn$i-a,$PB/disks/dn$i-b dfs.datanode.failed.volumes.tolerated=0 \
    dfs.datanode.address=127.0.0.1:98${i}6 dfs.datanode.http.address=127.0.0.1:98${i}4 dfs.datanode.ipc.address=127.0.0.1:98${i}7
done
mount -t tmpfs -o size=1g tmpfs $PB/disks/dn3-b     # dn3's second disk is its own filesystem

cat > /usr/local/bin/dn-ctl <<'EOF'
#!/bin/bash
# dn-ctl start|stop|status dn1|dn2|dn3
[ -d "/opt/prodbreak/conf-$2" ] || { echo "usage: dn-ctl start|stop|status dn1|dn2|dn3"; exit 2; }
export HADOOP_CONF_DIR=/opt/prodbreak/conf-$2 HADOOP_LOG_DIR=/opt/prodbreak/logs/$2 HADOOP_PID_DIR=/opt/prodbreak/pids/$2 HADOOP_IDENT_STRING=$2
mkdir -p $HADOOP_LOG_DIR $HADOOP_PID_DIR
case "$1" in start|stop) hdfs --daemon $1 datanode ;; esac
[ "$1" = start ] && sleep 6
pgrep -f "proc_datanode.*prodbreak/logs/$2 " >/dev/null && echo "$2: DataNode is running" || echo "$2: DataNode is NOT running (log: $HADOOP_LOG_DIR)"
EOF
chmod +x /usr/local/bin/dn-ctl

hdfs namenode -format -nonInteractive >/dev/null 2>&1
hdfs --daemon start namenode
pb_wait_port 8020 60
for i in 1 2 3; do dn-ctl start dn$i & done; wait
for _ in $(seq 1 30); do timeout 20 hdfs dfsadmin -report 2>/dev/null | grep -q 'Live datanodes (3)' && break; sleep 2; done
mkdir -p $PB/tmp/atm; for i in $(seq 1 40); do head -c 60000 /dev/urandom > $PB/tmp/atm/part-$i.csv; done
hdfs dfs -mkdir -p /lake && hdfs dfs -put $PB/tmp/atm /lake/atm
sleep 3
# The disk goes bad: Linux switches a filesystem to read-only when it keeps getting I/O errors.
dn-ctl stop dn3 >/dev/null
mount -o remount,ro $PB/disks/dn3-b
dn-ctl start dn3 >/dev/null
for _ in $(seq 1 40); do timeout 20 hdfs dfsadmin -report 2>/dev/null | grep -q 'Dead datanodes (1)' && break; sleep 2; done
sleep 4
cd /opt/prodbreak

touch /tmp/pb-ready-step2
