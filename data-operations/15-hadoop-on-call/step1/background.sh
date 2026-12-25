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

# Case 1: The Job That Never Starts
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

pb_xml $PB/conf/core-site.xml fs.defaultFS=file:/// hadoop.tmp.dir=$PB/tmp
# One NodeManager that offers 8 GB. That is a promise to the scheduler, not real memory: the jobs here are tiny.
pb_xml $PB/conf/yarn-site.xml \
  yarn.resourcemanager.hostname=localhost yarn.nodemanager.hostname=localhost \
  yarn.resourcemanager.scheduler.class=org.apache.hadoop.yarn.server.resourcemanager.scheduler.capacity.CapacityScheduler \
  yarn.nodemanager.resource.memory-mb=8192 yarn.nodemanager.resource.cpu-vcores=16 \
  yarn.scheduler.minimum-allocation-mb=256 yarn.scheduler.maximum-allocation-mb=8192 \
  yarn.nodemanager.vmem-check-enabled=false yarn.nodemanager.pmem-check-enabled=false \
  yarn.nodemanager.disk-health-checker.max-disk-utilization-per-disk-percentage=99 \
  yarn.nodemanager.local-dirs=$PB/yarn/local yarn.nodemanager.log-dirs=$PB/yarn/containers \
  yarn.resourcemanager.webapp.address=0.0.0.0:8088 yarn.webapp.ui2.enable=false \
  yarn.nodemanager.env-whitelist=JAVA_HOME,HADOOP_HOME,HADOOP_CONF_DIR,HADOOP_COMMON_HOME,HADOOP_HDFS_HOME,HADOOP_YARN_HOME,PATH \
  "yarn.application.classpath=$PB/conf,/opt/hadoop/share/hadoop/common/*,/opt/hadoop/share/hadoop/common/lib/*,/opt/hadoop/share/hadoop/hdfs/*,/opt/hadoop/share/hadoop/hdfs/lib/*,/opt/hadoop/share/hadoop/yarn/*,/opt/hadoop/share/hadoop/yarn/lib/*"
pb_xml $PB/conf/capacity-scheduler.xml \
  yarn.scheduler.capacity.root.queues=etl,adhoc \
  yarn.scheduler.capacity.maximum-am-resource-percent=0.8 \
  yarn.scheduler.capacity.root.etl.capacity=40 yarn.scheduler.capacity.root.etl.maximum-capacity=40 \
  yarn.scheduler.capacity.root.etl.user-limit-factor=10 \
  yarn.scheduler.capacity.root.adhoc.capacity=60 yarn.scheduler.capacity.root.adhoc.maximum-capacity=60

yarn --daemon start resourcemanager; yarn --daemon start nodemanager
for _ in $(seq 1 60); do timeout 20 yarn node -list 2>/dev/null | grep -q RUNNING && break; sleep 2; done

mkdir -p $PB/out
cat > $PB/bin/daily_risk.sh <<'EOF'
#!/bin/bash
# The daily risk calculation (a short stand-in)
sleep 5; echo "daily_risk finished at $(date '+%F %T')" > /opt/prodbreak/out/daily_risk.txt
EOF
chmod +x $PB/bin/daily_risk.sh
cat > $PB/bin/submit <<'EOF'
#!/bin/bash
# submit <user> <app name> <queue> <container MB> <command>: hand a job to YARN and return.
# YARN's own "distributed shell" stands in for Spark, so there is no 400 MB Spark download.
JAR=$(ls /opt/hadoop/share/hadoop/yarn/hadoop-yarn-applications-distributedshell-*.jar | head -1)
LOG=$(mktemp)
HADOOP_USER_NAME=$1 setsid nohup yarn org.apache.hadoop.yarn.applications.distributedshell.Client -jar $JAR -appname "$2" -queue "$3" \
  -master_memory 512 -num_containers 1 -container_memory "$4" -shell_command "$5" -timeout 86400000 > $LOG 2>&1 &
for _ in $(seq 1 60); do ID=$(grep -oE 'Submitted application application_[0-9]+_[0-9]+' $LOG | awk '{print $3}'); [ -n "$ID" ] && break; sleep 1; done
sleep 1; pkill -9 -f "distributedshell.Client.*-appname $2 " 2>/dev/null      # like closing the laptop: the job stays in YARN
echo "$ID"
EOF
chmod +x $PB/bin/submit

$PB/bin/submit omar spark-shell etl 2560 "sleep 86400" > /tmp/pb-omar.id
for _ in $(seq 1 30); do timeout 20 yarn application -status "$(cat /tmp/pb-omar.id)" 2>/dev/null | grep -q 'State : RUNNING' && break; sleep 2; done
sleep 5
$PB/bin/submit risk daily_risk etl 256 $PB/bin/daily_risk.sh > /tmp/pb-risk.id
cat > $PB/chat.txt <<'EOF'
you:   Hi Omar, your spark-shell application is still open in the etl queue. Do you need it?
omar:  Oh no, I forgot to close it yesterday. Nothing important in there, please stop it.
EOF
sleep 3
cd /opt/prodbreak

touch /tmp/pb-ready-step1
