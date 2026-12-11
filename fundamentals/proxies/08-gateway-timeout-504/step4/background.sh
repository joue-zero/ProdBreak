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

# Case 4: The Hung Dependency (A Stuck Job Holds the Lock)
pb_install nginx
pb_reset

cat > $PB/db.py <<'EOF'
# A toy "database": one global lock, like a table lock held by a long transaction.
import select, socket, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

LOCK = threading.Lock()

class D(BaseHTTPRequestHandler):
    def reply(self, text):
        body = text.encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        peer = "%s:%d" % self.client_address
        if self.path == "/health":
            return self.reply("ok\n")                      # never touches the lock
        if self.path == "/begin":
            print("db: BEGIN: session %s holds the lock" % peer, flush=True)
            with LOCK:
                # hold the lock until the client disconnects
                while True:
                    r, _, _ = select.select([self.connection], [], [], 0.5)
                    if r and self.connection.recv(1, socket.MSG_PEEK) == b"":
                        break
            print("db: session %s disconnected, lock released" % peer, flush=True)
            return
        if self.path == "/query":
            print("db: query from %s waiting for the lock..." % peer, flush=True)
            with LOCK:
                time.sleep(0.05)
            return self.reply("3 rows\n")
        self.reply("?\n")

    def log_message(self, *a):
        pass

print("db: listening on 127.0.0.1:5432", flush=True)
ThreadingHTTPServer(("127.0.0.1", 5432), D).serve_forever()
EOF

cat > $PB/app.py <<'EOF'
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

class H(BaseHTTPRequestHandler):
    def reply(self, code, text):
        body = text.encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path != "/orders":
            return self.reply(200, "orders-api: 200 OK\n")
        print("app: querying db...", flush=True)
        rows = urllib.request.urlopen("http://127.0.0.1:5432/query").read().decode().strip()  # no timeout!
        print("app: query done", flush=True)
        self.reply(200, "orders: %s\n" % rows)

    def log_message(self, fmt, *a):
        print("app:", fmt % a, flush=True)

print("app: listening on 127.0.0.1:3000", flush=True)
ThreadingHTTPServer(("127.0.0.1", 3000), H).serve_forever()
EOF

cat > $PB/migration.py <<'EOF'
# nightly schema migration: opens a transaction (takes the lock) ... and then stalls
import http.client, time
c = http.client.HTTPConnection("127.0.0.1", 5432)
c.request("GET", "/begin")
time.sleep(3600)
EOF

cat > $PB/nginx.conf <<'EOF'
worker_processes 1;
pid /opt/prodbreak/nginx.pid;
error_log /opt/prodbreak/logs/nginx-error.log warn;
events {}
http {
  access_log /opt/prodbreak/logs/nginx-access.log;
  server {
    listen 8080;
    location / {
      proxy_pass http://127.0.0.1:3000;
      proxy_read_timeout 5s;
    }
  }
}
EOF

setsid nohup python3 $PB/db.py > $PB/logs/db.log 2>&1 &
pb_wait_port 5432
setsid nohup python3 $PB/app.py > $PB/logs/app.log 2>&1 &
pb_wait_port 3000
nginx -c $PB/nginx.conf
pb_wait_port 8080
setsid nohup python3 $PB/migration.py > /dev/null 2>&1 &
sleep 2
# a couple of queries have already piled up behind the lock
for _ in 1 2; do (curl -s -m 60 -o /dev/null http://127.0.0.1:3000/orders &) ; done
sleep 1
cd /opt/prodbreak

touch /tmp/pb-ready-step4
