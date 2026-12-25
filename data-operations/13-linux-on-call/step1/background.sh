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

# Case 1: The Server Is Slow, but the CPU Is Bored
pb_install sysstat iotop
pb_reset

mkdir -p $PB/data
# real data, not a sparse file: reads must reach the disk
dd if=/dev/urandom of=$PB/data/exports.img bs=1M count=384 status=none
sync

cat > $PB/bin/report_query.py <<'EOF'
#!/usr/bin/env python3
# Stands in for a reporting query: 600 small random reads straight from the disk (no page cache).
import mmap, os, random, time
PATH, BLOCK, READS = "/opt/prodbreak/data/exports.img", 65536, 600
fd = os.open(PATH, os.O_RDONLY | os.O_DIRECT)
blocks = os.fstat(fd).st_size // BLOCK
buf = mmap.mmap(-1, BLOCK)
start = time.time()
for _ in range(READS):
    os.preadv(fd, [buf], random.randrange(blocks) * BLOCK)
print("report query: OK, %d reads in %.2f seconds" % (READS, time.time() - start))
EOF

cat > $PB/bin/backup_exports.sh <<'EOF'
#!/bin/bash
# Export backup: 12 readers, repeated until the run is stopped.
for i in $(seq 1 12); do
  ( while true; do dd if=/opt/prodbreak/data/exports.img of=/dev/null bs=4M iflag=direct status=none; done ) &
done
wait
EOF
chmod +x $PB/bin/*

cat > /etc/cron.d/nilebank-backup <<'EOF'
# Nightly export backup, 9 PM. Owner: storage team
0 9 * * * backup /opt/prodbreak/bin/backup_exports.sh
EOF
chmod 644 /etc/cron.d/nilebank-backup

# The lab starts the job for you, exactly as cron would have at 09:00.
chmod -R a+rX $PB
setsid nohup runuser -u backup -- $PB/bin/backup_exports.sh >/dev/null 2>&1 &
sleep 3
cd /opt/prodbreak

touch /tmp/pb-ready-step1
