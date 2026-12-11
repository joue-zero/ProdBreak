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

# Case 4: The Stale Connection (Keep-Alive Timeout Mismatch)
pb_reset

cat > $PB/app.conf <<'EOF'
# orders app settings
KEEPALIVE_TIMEOUT=2
EOF

cat > $PB/app.py <<'EOF'
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

def read_conf(path="/opt/prodbreak/app.conf"):
    conf = {}
    for line in open(path):
        line = line.strip()
        if line and not line.startswith("#"):
            k, v = line.split("=", 1)
            conf[k.strip()] = v.strip()
    return conf

IDLE = float(read_conf().get("KEEPALIVE_TIMEOUT", "2"))

class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"   # persistent (keep-alive) connections
    timeout = IDLE                  # close a connection that has been idle this long

    def do_GET(self):
        body = b"orders-api: 200 OK\n"
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *a):
        print("app:", fmt % a, flush=True)

print("app: keep-alive idle timeout = %ss" % IDLE, flush=True)
ThreadingHTTPServer(("127.0.0.1", 3000), H).serve_forever()
EOF

cat > $PB/gateway.py <<'EOF'
# edge-gw: a tiny stand-in for a managed load balancer (think AWS ALB).
# It keeps ONE persistent connection to the app and reuses it for every request.
import http.client, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

UPSTREAM = ("127.0.0.1", 3000)
lock = threading.Lock()
pooled = None

def forward(path):
    global pooled
    with lock:
        if pooled is None:
            pooled = http.client.HTTPConnection(*UPSTREAM, timeout=10)
        try:
            pooled.request("GET", path)          # reuses the pooled connection
            r = pooled.getresponse()
            return r.status, r.read()
        except Exception:
            pooled.close()
            pooled = None
            raise

class G(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            status, body = forward(self.path)
        except Exception as e:
            status, body = 502, b"502 Bad Gateway\n"
            print("gw: GET %s -> 502 (%s: %s)" % (self.path, type(e).__name__, e), flush=True)
        else:
            print("gw: GET %s -> %d" % (self.path, status), flush=True)
        self.send_response(status)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a):
        pass

ThreadingHTTPServer(("127.0.0.1", 8080), G).serve_forever()
EOF
cat > $PB/restart-app.sh <<'EOF'
#!/bin/bash
# Restart the orders app (reads /opt/prodbreak/app.py and, if present, app.conf again).
pkill -f "/opt/prodbreak/app.py" 2>/dev/null
sleep 1
setsid nohup python3 /opt/prodbreak/app.py >> /opt/prodbreak/logs/app.log 2>&1 &
sleep 1
echo "app restarted"
EOF
chmod +x $PB/restart-app.sh

setsid nohup python3 $PB/app.py > $PB/logs/app.log 2>&1 &
pb_wait_port 3000
setsid nohup python3 $PB/gateway.py > $PB/logs/gateway.log 2>&1 &
pb_wait_port 8080
cd /opt/prodbreak

touch /tmp/pb-ready-step4
