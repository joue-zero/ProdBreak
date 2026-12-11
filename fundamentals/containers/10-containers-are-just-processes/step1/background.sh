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
  pkill -f /opt/prodbreak >/dev/null 2>&1 || true
  pkill -x nginx >/dev/null 2>&1 || true      # workers can outlive a killed master and keep the port
  pkill -x haproxy >/dev/null 2>&1 || true
  sleep 1
  pkill -9 -f /opt/prodbreak >/dev/null 2>&1 || true
  pkill -9 -x nginx >/dev/null 2>&1 || true
  mkdir -p $PB
  mountpoint -q $PB/data 2>/dev/null && umount -l $PB/data 2>/dev/null
  find $PB -mindepth 1 -delete 2>/dev/null || true
  mkdir -p $PB/logs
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

# Case 1: The Container That Takes 5 Seconds to Stop (PID 1 and SIGTERM)
umount -R /mnt/pb-c4 2>/dev/null; pb_reset

mkdir -p $PB/c1 $PB/run $PB/bin
cat > $PB/c1/entrypoint.sh <<'EOF'
#!/bin/bash
echo "orders-worker: started as pid $$"
while true; do
  echo "orders-worker: processed a batch"
  sleep 1
done
EOF
chmod +x $PB/c1/entrypoint.sh

cat > $PB/bin/run-c1.sh <<'EOF'
#!/bin/bash
# "docker run": start the entrypoint as PID 1 of a new PID namespace
PB=/opt/prodbreak
[ -f $PB/run/c1.pid ] && kill -KILL "$(cat $PB/run/c1.pid)" 2>/dev/null
sleep 0.3
: > $PB/logs/c1.log
setsid nohup unshare --pid --fork --mount-proc $PB/c1/entrypoint.sh >> $PB/logs/c1.log 2>&1 < /dev/null &
for _ in $(seq 1 25); do
  P=$(pgrep -f '^/bin/bash /opt/prodbreak/c1/entrypoint.sh' | head -n1)
  [ -n "$P" ] && break
  sleep 0.2
done
echo "$P" > $PB/run/c1.pid
echo "c1 started: host pid $P (pid 1 inside the container)"
EOF
chmod +x $PB/bin/run-c1.sh

cat > $PB/bin/stop-c1.sh <<'EOF'
#!/bin/bash
# "docker stop": SIGTERM, wait up to 5 seconds, then SIGKILL
PB=/opt/prodbreak
P=$(cat $PB/run/c1.pid)
START=$(date +%s.%N)
kill -TERM "$P" 2>/dev/null
for _ in $(seq 1 25); do
  if ! kill -0 "$P" 2>/dev/null; then
    awk -v s="$START" -v e="$(date +%s.%N)" 'BEGIN{printf "c1 stopped gracefully in %.1fs after SIGTERM\n", e-s}'
    exit 0
  fi
  sleep 0.2
done
echo "c1 ignored SIGTERM for 5s: sending SIGKILL (this is what 'docker stop' does after its timeout)"
kill -KILL "$P" 2>/dev/null
exit 1
EOF
chmod +x $PB/bin/stop-c1.sh

cd /opt/prodbreak
$PB/bin/run-c1.sh >/dev/null

touch /tmp/pb-ready-step1
