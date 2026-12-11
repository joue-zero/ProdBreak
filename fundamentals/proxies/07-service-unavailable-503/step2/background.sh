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

# Case 2: The Drained Server Nobody Restored (Maintenance State)
pb_install haproxy socat
pb_reset

cat > $PB/app.py <<'EOF'
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

class H(BaseHTTPRequestHandler):
    def reply(self, code, text):
        body = text.encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            return self.reply(200, "ok\n")
        if self.path == "/":
            return self.reply(200, "orders-api: 200 OK\n")
        self.reply(404, "not found\n")

    def log_message(self, fmt, *a):
        print("app:", fmt % a, flush=True)

print("app: listening on 127.0.0.1:3000", flush=True)
ThreadingHTTPServer(("127.0.0.1", 3000), H).serve_forever()
EOF
cat > $PB/restart-app.sh <<'EOF'
#!/bin/bash
pkill -f "/opt/prodbreak/app.py" 2>/dev/null
sleep 1
setsid nohup python3 /opt/prodbreak/app.py >> /opt/prodbreak/logs/app.log 2>&1 &
sleep 1
echo "app restarted"
EOF
chmod +x $PB/restart-app.sh
cat > $PB/restart-haproxy.sh <<'EOF'
#!/bin/bash
# Validate the config, then restart HAProxy (runtime changes made via the socket are lost).
haproxy -c -f /opt/prodbreak/haproxy.cfg || exit 1
pkill -f "haproxy -f /opt/prodbreak/haproxy.cfg" 2>/dev/null
sleep 1
setsid nohup haproxy -f /opt/prodbreak/haproxy.cfg -db >> /opt/prodbreak/logs/haproxy.log 2>&1 &
sleep 2
echo "haproxy restarted"
EOF
chmod +x $PB/restart-haproxy.sh
cat > $PB/haproxy.cfg <<'EOF'
global
  log stdout format raw local0 info
  stats socket /opt/prodbreak/haproxy.sock mode 666 level admin

defaults
  mode http
  log global
  option httplog
  timeout connect 3s
  timeout client 10s
  timeout server 10s

frontend web
  bind 127.0.0.1:8080
  default_backend orders

backend orders
  option httpchk GET /health
  http-check expect status 200
  server app1 127.0.0.1:3000 check inter 1s fall 2 rise 1
EOF

cat > $PB/deploy.sh <<'EOF'
#!/bin/bash
# deploy.sh: rolling deploy for orders (reads/writes HAProxy through the runtime socket)
set -e
SOCK=/opt/prodbreak/haproxy.sock
echo "set server orders/app1 state drain" | socat stdio $SOCK
sleep 1
echo "set server orders/app1 state maint" | socat stdio $SOCK
./run-migrations.sh                   # <- exits non-zero, set -e aborts the script here
/opt/prodbreak/restart-app.sh
echo "set server orders/app1 state ready" | socat stdio $SOCK   # never reached
EOF
chmod +x $PB/deploy.sh

cat > $PB/deploy.log <<'EOF'
2026-12-11T09:02:11Z deploy start: orders v142
2026-12-11T09:02:11Z haproxy: orders/app1 -> drain
2026-12-11T09:02:12Z haproxy: orders/app1 -> maint
2026-12-11T09:02:13Z run-migrations.sh: ERROR relation "orders_v142" already exists
2026-12-11T09:02:13Z deploy aborted (exit 1)
EOF

setsid nohup python3 $PB/app.py > $PB/logs/app.log 2>&1 &
pb_wait_port 3000
setsid nohup haproxy -f $PB/haproxy.cfg -db > $PB/logs/haproxy.log 2>&1 &
pb_wait_port 8080
sleep 3
echo "set server orders/app1 state maint" | socat stdio $PB/haproxy.sock
for _ in $(seq 1 30); do
  [ "$(curl -s -o /dev/null -w '%{http_code}' localhost:8080/)" = "503" ] && break
  sleep 1
done
cd /opt/prodbreak

touch /tmp/pb-ready-step2
