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

# Case 4: The Promise That Wasn't Kept (Wrong Content-Length)
pb_install nginx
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
        self.reply(200, "orders-api: 200 OK\n")

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        data = self.rfile.read(n)
        self.reply(201, "created: %s\n" % data.decode(errors="replace"))

    def log_message(self, fmt, *a):
        print("app:", fmt % a, flush=True)

print("app: listening on 127.0.0.1:3000", flush=True)
ThreadingHTTPServer(("127.0.0.1", 3000), H).serve_forever()
EOF
cat > $PB/nginx.conf <<'EOF'
worker_processes 1;
pid /opt/prodbreak/nginx.pid;
error_log /opt/prodbreak/logs/nginx-error.log info;
events {}
http {
  access_log /opt/prodbreak/logs/nginx-access.log;
  client_body_timeout 5s;
  server {
    listen 8080;
    location / { proxy_pass http://127.0.0.1:3000; }
  }
}
EOF

cat > $PB/post-client.sh <<'EOF'
#!/bin/bash
# Legacy inventory client: creates an order with a raw POST.
BODY='item=widget&qty=3'
LEN=100
exec 3<>/dev/tcp/127.0.0.1/8080
printf 'POST /orders HTTP/1.1\r\nHost: orders.local\r\nContent-Type: application/x-www-form-urlencoded\r\nContent-Length: %s\r\nConnection: close\r\n\r\n%s' "$LEN" "$BODY" >&3
timeout 8 cat <&3
EOF
chmod +x $PB/post-client.sh

setsid nohup python3 $PB/app.py > $PB/logs/app.log 2>&1 &
pb_wait_port 3000
nginx -c $PB/nginx.conf
pb_wait_port 8080
cd /opt/prodbreak

touch /tmp/pb-ready-step4
