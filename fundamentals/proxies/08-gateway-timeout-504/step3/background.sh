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

# Case 3: The Messenger (A Timeout Stack Across Two Proxies)
pb_install nginx
pb_reset

cat > $PB/app.py <<'EOF'
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/export":
            time.sleep(5)          # a legitimately slow export
            body = b"export-ready\n"
        else:
            body = b"orders-api: 200 OK\n"
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, fmt, *a):
        print("app:", fmt % a, flush=True)

print("app: listening on 127.0.0.1:3000", flush=True)
ThreadingHTTPServer(("127.0.0.1", 3000), H).serve_forever()
EOF

cat > $PB/gateway.conf <<'EOF'
worker_processes 1;
pid /opt/prodbreak/gateway.pid;
error_log /opt/prodbreak/logs/gateway-error.log warn;
events {}
http {
  log_format timing '$remote_addr "$request" status=$status request_time=$request_time upstream_status=$upstream_status upstream_time=$upstream_response_time';
  access_log /opt/prodbreak/logs/gateway-access.log timing;
  server {
    listen 8081;
    location / {
      proxy_pass http://127.0.0.1:3000;
      proxy_read_timeout 3s;
    }
  }
}
EOF

cat > $PB/edge.conf <<'EOF'
worker_processes 1;
pid /opt/prodbreak/edge.pid;
error_log /opt/prodbreak/logs/edge-error.log warn;
events {}
http {
  log_format timing '$remote_addr "$request" status=$status request_time=$request_time upstream_status=$upstream_status upstream_time=$upstream_response_time';
  access_log /opt/prodbreak/logs/edge-access.log timing;
  server {
    listen 8080;
    location / {
      proxy_pass http://127.0.0.1:8081;
      proxy_read_timeout 60s;
    }
  }
}
EOF

setsid nohup python3 $PB/app.py > $PB/logs/app.log 2>&1 &
pb_wait_port 3000
nginx -c $PB/gateway.conf
pb_wait_port 8081
nginx -c $PB/edge.conf
pb_wait_port 8080
cd /opt/prodbreak

touch /tmp/pb-ready-step3
