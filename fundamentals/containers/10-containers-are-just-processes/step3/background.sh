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

# Case 3: Works Inside, Refused From Outside (Network Namespace)
umount -R /mnt/pb-c4 2>/dev/null; ip netns del c3 2>/dev/null; ip link del vh3 2>/dev/null; pb_reset

mkdir -p $PB/c3 $PB/bin $PB/run
cat > $PB/c3/app.conf <<'EOF'
BIND=127.0.0.1
PORT=8080
EOF
cat > $PB/c3/app.py <<'EOF'
from http.server import BaseHTTPRequestHandler, HTTPServer
conf = dict(l.strip().split("=", 1) for l in open("/opt/prodbreak/c3/app.conf") if "=" in l)
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        body = b"orders-api: 200 OK (from inside the container)\n"
        self.send_response(200); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def log_message(self, *a): pass
print("app: listening on %s:%s" % (conf["BIND"], conf["PORT"]), flush=True)
HTTPServer((conf["BIND"], int(conf["PORT"])), H).serve_forever()
EOF
cat > $PB/bin/run-c3.sh <<'EOF'
#!/bin/bash
# "docker run -p": a network namespace c3 with its own IP (10.200.0.2), reachable from the host over a veth pair
pkill -f '/opt/prodbreak/c3/app.py' 2>/dev/null
sleep 0.3
if ! ip netns list | grep -q '^c3'; then
  ip netns add c3
  ip link add vh3 type veth peer name vc3
  ip link set vc3 netns c3
  ip addr add 10.200.0.1/24 dev vh3 && ip link set vh3 up
  ip netns exec c3 ip addr add 10.200.0.2/24 dev vc3
  ip netns exec c3 ip link set vc3 up
  ip netns exec c3 ip link set lo up
fi
setsid nohup ip netns exec c3 python3 /opt/prodbreak/c3/app.py >> /opt/prodbreak/logs/c3.log 2>&1 < /dev/null &
sleep 1
echo "c3 started: container IP 10.200.0.2, app config in /opt/prodbreak/c3/app.conf"
EOF
chmod +x $PB/bin/run-c3.sh

$PB/bin/run-c3.sh >/dev/null
cd /opt/prodbreak

touch /tmp/pb-ready-step3
