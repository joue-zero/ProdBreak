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

# Case 4: Code Ahead of the Schema (Data / Migration Mismatch)
pb_install nginx sqlite3
pb_reset
id pbapp >/dev/null 2>&1 || useradd -r -M -s /usr/sbin/nologin pbapp

mkdir -p $PB/migrations
cat > $PB/migrations/001_create_orders.sql <<'EOF'
CREATE TABLE orders (id INTEGER PRIMARY KEY, customer TEXT, total INTEGER);
INSERT INTO orders (id, customer, total) VALUES (1, 'dana', 40), (2, 'omar', 99), (3, 'lina', 15);
EOF
cat > $PB/migrations/002_add_discount.sql <<'EOF'
ALTER TABLE orders ADD COLUMN discount INTEGER NOT NULL DEFAULT 5;
EOF
sqlite3 $PB/orders.db < $PB/migrations/001_create_orders.sql
chown pbapp:pbapp $PB/orders.db
chmod 664 $PB/orders.db

cat > $PB/app.py <<'EOF'
import re, sqlite3, traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

DB = "/opt/prodbreak/orders.db"

class H(BaseHTTPRequestHandler):
    def route(self):
        db = sqlite3.connect(DB)
        try:
            if self.path == "/orders":
                n = db.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
                return 200, "orders: %d rows\n" % n
            m = re.fullmatch(r"/orders/(\d+)", self.path)
            if m:
                row = db.execute("SELECT id, customer, total, discount FROM orders WHERE id = ?",
                                 (int(m.group(1)),)).fetchone()
                if row is None:
                    return 404, "no such order\n"
                return 200, "order %d customer=%s total=%d discount=%d\n" % row
            return 200, "orders-api: 200 OK\n"
        finally:
            db.close()

    def do_GET(self):
        try:
            code, text = self.route()
        except Exception:
            traceback.print_exc()
            code, text = 500, "Internal Server Error\n"
        body = text.encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *a):
        print("app:", fmt % a, flush=True)

print("app: listening on 127.0.0.1:3000", flush=True)
ThreadingHTTPServer(("127.0.0.1", 3000), H).serve_forever()
EOF
chown -R pbapp:pbapp $PB/migrations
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

touch /tmp/pb-ready-step4
