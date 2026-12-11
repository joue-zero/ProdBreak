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

# Case 3: Works as Root, Fails as the Service (Permissions)
pb_install nginx
pb_reset
id pbapp >/dev/null 2>&1 || useradd -r -M -s /usr/sbin/nologin pbapp

mkdir -p $PB/data
chown root:root $PB/data
chmod 755 $PB/data

cat > $PB/app.py <<'EOF'
import time, traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

class H(BaseHTTPRequestHandler):
    def handle_request(self):
        try:
            if self.command == "POST" and self.path == "/checkout":
                with open("/opt/prodbreak/data/receipts.log", "a") as f:
                    f.write("receipt %s\n" % time.strftime("%H:%M:%S"))
                return 200, "receipt-saved\n"
            return 200, "orders-api: 200 OK\n"
        except Exception:
            traceback.print_exc()
            return 500, "Internal Server Error\n"

    def respond(self):
        code, text = self.handle_request()
        body = text.encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self.respond()

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        self.rfile.read(n)
        self.respond()

    def log_message(self, fmt, *a):
        print("app:", fmt % a, flush=True)

print("app: listening on 127.0.0.1:3000", flush=True)
ThreadingHTTPServer(("127.0.0.1", 3000), H).serve_forever()
EOF
cat > $PB/restart-app.sh <<'EOF'
#!/bin/bash
# Restart the app as the service user 'pbapp' (re-reads app.py, app.conf and app.env).
pkill -f "/opt/prodbreak/app.py" 2>/dev/null
sleep 1
set -a; [ -f /opt/prodbreak/app.env ] && . /opt/prodbreak/app.env; set +a
setsid nohup runuser -u pbapp -- python3 /opt/prodbreak/app.py >> /opt/prodbreak/logs/app.log 2>&1 &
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
  access_log /opt/prodbreak/logs/nginx-access.log;
  server {
    listen 8080;
    location / { proxy_pass http://127.0.0.1:3000; }
  }
}
EOF

chown -R pbapp:pbapp $PB/logs
$PB/restart-app.sh >/dev/null
pb_wait_port 3000
nginx -c $PB/nginx.conf
pb_wait_port 8080
cd /opt/prodbreak

touch /tmp/pb-ready-step3
