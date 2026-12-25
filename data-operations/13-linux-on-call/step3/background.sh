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

# Case 3: Killed at Night, With No Error in Its Log
pb_install curl
pb_reset

# app03 is a small machine: everything on it shares 200 MB. A cgroup stands in for the whole server.
cat > $PB/bin/on-app03 <<'EOF'
#!/bin/bash
# Run a command "on app03": inside a cgroup limited to 200 MB, without swap. Works with cgroup v1 and v2.
if [ -f /sys/fs/cgroup/cgroup.controllers ]; then
  G=/sys/fs/cgroup/pb-app03
  echo +memory > /sys/fs/cgroup/cgroup.subtree_control 2>/dev/null
  mkdir -p $G; echo 200M > $G/memory.max; echo 0 > $G/memory.swap.max 2>/dev/null
else
  G=/sys/fs/cgroup/memory/pb-app03
  mkdir -p $G; echo 200M > $G/memory.limit_in_bytes 2>/dev/null; echo 200M > $G/memory.memsw.limit_in_bytes 2>/dev/null
fi
echo $$ > $G/cgroup.procs
exec "$@"
EOF

cat > $PB/report_api.py <<'EOF'
# report-api: keeps recent reports cached in memory (about 120 MB), which is normal for it.
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
cache = [bytes([65 + i % 26]) * (1024 * 1024) for i in range(120)]
def log(m): print(time.strftime("%T"), "INFO ", m, flush=True)
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        body = b"report-api: 200 OK\n"
        self.send_response(200); self.send_header("Content-Length", str(len(body))); self.end_headers()
        self.wfile.write(body)
        log("report served")
    def log_message(self, *a): pass
log("report-api listening on :8080")
ThreadingHTTPServer(("0.0.0.0", 8080), H).serve_forever()
EOF

cat > $PB/bin/run-api.sh <<'EOF'
#!/bin/bash
/opt/prodbreak/bin/on-app03 python3 /opt/prodbreak/report_api.py >> /opt/prodbreak/logs/report-api.log 2>&1
rc=$?
echo "$(date +%T) report-api stopped, exit code $rc" >> /opt/prodbreak/logs/services.log
EOF
cat > $PB/bin/api-ctl <<'EOF'
#!/bin/bash
# api-ctl start | status
case "$1" in
  start)
    pgrep -f report_api.py >/dev/null && { echo "report-api is already running"; exit 0; }
    echo "$(date +%T) report-api started" >> /opt/prodbreak/logs/services.log
    setsid nohup /opt/prodbreak/bin/run-api.sh >/dev/null 2>&1 &
    for _ in $(seq 1 20); do curl -s -o /dev/null http://localhost:8080/ && break; sleep 0.5; done ;;
esac
P=$(pgrep -f 'python3 /opt/prodbreak/report_api.py' | head -1)
[ -n "$P" ] && echo "report-api: running (pid $P)" || { echo "report-api: STOPPED"; tail -n 1 /opt/prodbreak/logs/services.log; }
EOF

cat > $PB/load_customers.py <<'EOF'
# Nightly customer load (02:00). Counts customers and adds up their balances.
import time
def log(m): print(time.strftime("%T"), "customer-load:", m, flush=True)
log("started")
with open("/opt/prodbreak/customers.csv") as f:
    rows = f.readlines()
total = 0
count = 0
for row in rows:
    total += int(row.rstrip("\n").split(",")[2])
    count += 1
log("finished, %d customers, total balance %d" % (count, total))
EOF
cat > $PB/bin/run-customer-load <<'EOF'
#!/bin/bash
# What the scheduler runs at 02:00. Run it yourself to replay the night.
echo "$(date +%T) customer-load started by the scheduler" >> /opt/prodbreak/logs/services.log
/opt/prodbreak/bin/on-app03 python3 /opt/prodbreak/load_customers.py 2>&1 | tee -a /opt/prodbreak/logs/customer-load.log
EOF
chmod +x $PB/bin/*
awk 'BEGIN{for(i=1;i<=1000000;i++) printf "%d,customer-%d,%d\n", i, i, i%5000}' > $PB/customers.csv

$PB/bin/api-ctl start
curl -s http://localhost:8080/ >/dev/null
sleep 1
$PB/bin/run-customer-load >/dev/null 2>&1
sleep 2
cd /opt/prodbreak

touch /tmp/pb-ready-step3
