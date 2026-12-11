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

# Case 2: Address Already in Use (The Release That Never Left)
pb_reset

mkdir -p $PB/bin
cat > $PB/bin/supervise.sh <<'EOF'
#!/bin/bash
# Minimal supervisor: (re)start the orders service whenever it exits, and record why.
while true; do
  echo "$(date +%T) supervisor: starting orders" >> /opt/prodbreak/logs/supervisor.log
  /opt/prodbreak/bin/start.sh >> /opt/prodbreak/logs/orders.log 2>&1
  rc=$?
  echo "$(date +%T) supervisor: orders exited with code $rc, restarting in 2s" >> /opt/prodbreak/logs/supervisor.log
  sleep 2
done
EOF
chmod +x $PB/bin/supervise.sh

cat > $PB/app.py <<'EOF'
import os, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

DELAY = float(os.environ.get("DELAY", "0"))
DATA = os.environ.get("DATA_DIR")

class Server(ThreadingHTTPServer):
    request_queue_size = 128
    def get_request(self):
        try:
            return super().get_request()
        except OSError as e:
            print("orders: accept failed: %s" % e, flush=True)
            time.sleep(0.2)
            raise

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        time.sleep(DELAY)
        status, body = 200, b"orders-api: 200 OK (v2)\n"
        if DATA:
            try:
                with open(os.path.join(DATA, "orders.log"), "a") as f:
                    f.write("order %s\n" % time.time())
            except OSError as e:
                print("orders: cannot record order: %s" % e, flush=True)
                status, body = 500, ("orders-api: 500 cannot record order: %s\n" % e).encode()
        self.send_response(status)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, fmt, *a):
        pass

print("orders: v2 listening on :8080", flush=True)
Server(("0.0.0.0", 8080), H).serve_forever()
EOF

mkdir -p $PB/old
cat > $PB/old/orders-v1.py <<'EOF'
from http.server import BaseHTTPRequestHandler, HTTPServer
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        body = b"orders-api: v1 (old release, should have been stopped)\n"
        self.send_response(200); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def log_message(self, *a): pass
HTTPServer(("0.0.0.0", 8080), H).serve_forever()
EOF
setsid nohup python3 $PB/old/orders-v1.py >/dev/null 2>&1 &
pb_wait_port 8080
printf '#!/bin/bash\nexec python3 /opt/prodbreak/app.py\n' > $PB/bin/start.sh
chmod +x $PB/bin/start.sh
setsid nohup $PB/bin/supervise.sh >/dev/null 2>&1 &
sleep 5
cd /opt/prodbreak

touch /tmp/pb-ready-step2
