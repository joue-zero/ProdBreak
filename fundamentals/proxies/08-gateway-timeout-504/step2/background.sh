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

# Case 2: The One-Lane Road (Saturated Single Worker)
pb_install nginx
pb_reset

cat > $PB/app.conf <<'EOF'
# orders app settings
WORKERS=1
EOF

cat > $PB/app.py <<'EOF'
import time
from http.server import BaseHTTPRequestHandler, HTTPServer, ThreadingHTTPServer

def read_conf(path="/opt/prodbreak/app.conf"):
    conf = {}
    for line in open(path):
        line = line.strip()
        if line and not line.startswith("#"):
            k, v = line.split("=", 1)
            conf[k.strip()] = v.strip()
    return conf

WORKERS = int(read_conf().get("WORKERS", "1"))

class H(BaseHTTPRequestHandler):
    def reply(self, text):
        body = text.encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/report":
            time.sleep(3)          # slow by design
            return self.reply("report-generated: 200 OK\n")
        self.reply("orders-api: 200 OK\n")

    def log_message(self, fmt, *a):
        print("app:", fmt % a, flush=True)

# WORKERS=1 -> one request at a time; more -> one thread per request
Server = ThreadingHTTPServer if WORKERS > 1 else HTTPServer
print("app: WORKERS=%d listening on 127.0.0.1:3000" % WORKERS, flush=True)
Server(("127.0.0.1", 3000), H).serve_forever()
EOF

cat > $PB/nightly-export.sh <<'EOF'
#!/bin/bash
# internal batch job: hits the app directly, back to back, all day
while true; do
  curl -s -o /dev/null http://127.0.0.1:3000/report
done
EOF
chmod +x $PB/nightly-export.sh
cat > $PB/restart-app.sh <<'EOF'
#!/bin/bash
# Restart the app (re-reads /opt/prodbreak/app.py and app.conf).
pkill -f "/opt/prodbreak/app.py" 2>/dev/null
sleep 1
setsid nohup python3 /opt/prodbreak/app.py >> /opt/prodbreak/logs/app.log 2>&1 &
sleep 1
echo "app restarted"
EOF
chmod +x $PB/restart-app.sh

cat > $PB/nginx.conf <<'EOF'
worker_processes 1;
pid /opt/prodbreak/nginx.pid;
error_log /opt/prodbreak/logs/nginx-error.log warn;
events {}
http {
  log_format timing '$remote_addr "$request" status=$status request_time=$request_time upstream_status=$upstream_status upstream_time=$upstream_response_time';
  access_log /opt/prodbreak/logs/nginx-access.log timing;
  server {
    listen 8080;
    location / {
      proxy_pass http://127.0.0.1:3000;
      proxy_read_timeout 2s;
    }
  }
}
EOF

setsid nohup python3 $PB/app.py > $PB/logs/app.log 2>&1 &
pb_wait_port 3000
nginx -c $PB/nginx.conf
pb_wait_port 8080
setsid nohup bash $PB/nightly-export.sh > /dev/null 2>&1 &
sleep 2
cd /opt/prodbreak

touch /tmp/pb-ready-step2
