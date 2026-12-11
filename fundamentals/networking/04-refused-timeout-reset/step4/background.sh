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

# Case 4: The Name That Points Elsewhere (Stale DNS Override)
pb_reset
# leftovers from other cases: firewall rules and name overrides
iptables -S INPUT 2>/dev/null | grep -- '--dport 8080' | sed 's/^-A/-D/' | while read -r rule; do iptables $rule; done
sed -i '/orders.internal/d' /etc/hosts
HOSTIP=$(hostname -I | awk '{print $1}')
cat > $PB/app.conf <<'EOF'
# orders app settings
BIND=127.0.0.1
PORT=8080
ALLOW=0.0.0.0/0
EOF

cat > $PB/app.py <<'EOF'
import ipaddress, socket, struct
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

def read_conf(path="/opt/prodbreak/app.conf"):
    conf = {}
    for line in open(path):
        line = line.strip()
        if line and not line.startswith("#"):
            k, v = line.split("=", 1)
            conf[k.strip()] = v.strip()
    return conf

CONF = read_conf()
ALLOW = [ipaddress.ip_network(x.strip()) for x in CONF.get("ALLOW", "0.0.0.0/0").split(",")]

class S(ThreadingHTTPServer):
    def verify_request(self, request, client_address):
        ip = ipaddress.ip_address(client_address[0])
        if any(ip in net for net in ALLOW):
            return True
        print("app: rejecting connection from %s (not in ALLOW)" % client_address[0], flush=True)
        # SO_LINGER with timeout 0 makes close() send a TCP RST instead of a normal FIN
        request.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
        request.close()   # close right here: the server's own shutdown() would send a polite FIN first
        return False

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        body = b"orders-api: 200 OK\n"
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, fmt, *a):
        print("app:", fmt % a, flush=True)

print("app: listening on %s:%s, allow=%s" % (CONF["BIND"], CONF["PORT"], CONF["ALLOW"]), flush=True)
S((CONF["BIND"], int(CONF["PORT"])), H).serve_forever()
EOF

cat > $PB/restart-app.sh <<'EOF'
#!/bin/bash
# Restart the orders app (re-reads /opt/prodbreak/app.conf).
pkill -f "/opt/prodbreak/app.py" 2>/dev/null
sleep 1
setsid nohup python3 /opt/prodbreak/app.py >> /opt/prodbreak/logs/app.log 2>&1 &
sleep 1
echo "app restarted"
EOF
chmod +x $PB/restart-app.sh

setsid nohup python3 $PB/app.py > $PB/logs/app.log 2>&1 &
pb_wait_port 8080
echo "127.0.0.2 orders.internal   # added during the old migration, never removed" >> /etc/hosts
cd /opt/prodbreak

touch /tmp/pb-ready-step4
