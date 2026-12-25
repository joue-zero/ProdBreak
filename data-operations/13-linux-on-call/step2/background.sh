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

# Case 2: Disk Full, and Restarting Is Not Allowed
pb_install lsof curl
pb_reset

mkdir -p $PB/data
mount -t tmpfs -o size=64m tmpfs $PB/data
mkdir -p $PB/data/log $PB/data/results
cat > $PB/gateway.conf <<'EOF'
# query gateway settings (re-read every 2 seconds, no restart needed)
# LOG_LEVEL: ERROR, WARN, INFO or DEBUG
LOG_LEVEL=DEBUG
EOF

cat > $PB/gateway.py <<'EOF'
# Query gateway: every request saves its result on the data volume.
import os, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
DATA = "/opt/prodbreak/data"
log = open(DATA + "/log/gateway.log", "ab", buffering=0)
def level():
    try:
        for line in open("/opt/prodbreak/gateway.conf"):
            if line.strip().startswith("LOG_LEVEL="):
                return line.strip().split("=", 1)[1].upper()
    except OSError:
        pass
    return "INFO"
def write(msg):
    try: log.write(msg)
    except OSError: pass
def noise():
    chunk = b"DEBUG row dump: customer=0000 amount=0000 state=OK trace=aaaaaaaaaaaaaaaa\n" * 14000   # about 1 MB
    first = True
    while True:
        if level() == "DEBUG":
            for _ in range(80 if first else 2): write(chunk)
            if first: open("/tmp/pb-gateway-full", "w").close()
            first = False
        time.sleep(2)
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            with open(DATA + "/results/last.txt", "w") as f:
                f.write("result " * 2000)
            code, body = 200, b"query gateway: 200 OK\n"
        except OSError as e:
            code, body = 500, ("query gateway: 500 %s\n" % e).encode()
        write(b"INFO request answered with %d\n" % code)
        self.send_response(code); self.send_header("Content-Length", str(len(body))); self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a): pass
threading.Thread(target=noise, daemon=True).start()
ThreadingHTTPServer(("0.0.0.0", 8080), H).serve_forever()
EOF

rm -f /tmp/pb-gateway-full
setsid nohup python3 $PB/gateway.py >/dev/null 2>&1 &
echo $! > /tmp/pb-gateway.pid
pb_wait_port 8080
for _ in $(seq 1 30); do [ -f /tmp/pb-gateway-full ] && break; sleep 1; done
rm -f $PB/data/log/gateway.log      # somebody "cleaned up" the huge log
sleep 3
cd /opt/prodbreak

touch /tmp/pb-ready-step2
