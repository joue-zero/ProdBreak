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

# Case 2: The Old Copy That Wouldn't Die (Wrapper Swallows SIGTERM)
pb_reset

mkdir -p $PB/bin $PB/run
cat > $PB/app.py <<'EOF'
import os, signal, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ["PORT"])
VER = os.environ["VERSION"]
WARMUP = "/opt/prodbreak/warmup-seconds"      # created by ops when a release needs a long warm-up
STARTUP_DELAY = float(open(WARMUP).read()) if os.path.exists(WARMUP) else 0.0

class Server(ThreadingHTTPServer):
    daemon_threads = False        # server_close() waits for in-flight requests

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            body = ("ok %s\n" % VER).encode()
        else:
            if self.path == "/slow":
                time.sleep(3)         # a request that takes a while (report, payment, ...)
            body = ("orders-api: %s\n" % VER).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, fmt, *a):
        pass

time.sleep(STARTUP_DELAY)             # simulates warm-up (loading config, caches, connections)
srv = Server(("127.0.0.1", PORT), H)

def on_term(signum, frame):
    print("app %s: SIGTERM received, draining in-flight requests" % VER, flush=True)
    threading.Thread(target=srv.shutdown).start()
signal.signal(signal.SIGTERM, on_term)

print("app %s: listening on :%d" % (VER, PORT), flush=True)
srv.serve_forever()
srv.server_close()
print("app %s: drained, exiting" % VER, flush=True)
EOF

cat > $PB/bin/run-app.sh <<'EOF'
#!/bin/bash
# entrypoint for one app instance: PORT and VERSION come from the environment
echo "run-app: launching $VERSION on :$PORT"
python3 /opt/prodbreak/app.py
echo "run-app: app exited"
EOF
chmod +x $PB/bin/run-app.sh

cat > $PB/bin/start-app.sh <<'EOF'
#!/bin/bash
# usage: start-app.sh <port> <version>
PORT=$1 VERSION=$2 setsid nohup /opt/prodbreak/bin/run-app.sh >> /opt/prodbreak/logs/app-$1.log 2>&1 &
echo $! > /opt/prodbreak/run/app-$1.pid
EOF
chmod +x $PB/bin/start-app.sh

cat > $PB/nginx.conf <<'EOF'
worker_processes 2;
pid /opt/prodbreak/nginx.pid;
error_log /opt/prodbreak/logs/nginx-error.log info;
events {}
http {
  access_log /opt/prodbreak/logs/nginx-access.log;
  include /opt/prodbreak/upstream.conf;
  server {
    listen 8080;
    location / { proxy_pass http://app; }
  }
}
EOF

cat > $PB/bin/deploy.sh <<'EOF'
#!/bin/bash
# Blue/green deploy behind nginx: usage deploy.sh <version>
# Two slots, :9001 and :9002. Start the new version in the idle slot, switch nginx, stop the old one.
PB=/opt/prodbreak
VER=${1:?usage: deploy.sh <version>}
OLD=$(cat $PB/current.port)
if [ "$OLD" = 9001 ]; then NEW=9002; else NEW=9001; fi

echo "deploy: starting $VER on :$NEW (old is on :$OLD)"
$PB/bin/start-app.sh $NEW $VER

for i in $(seq 1 60); do
  [ "$(curl -s -m 1 http://127.0.0.1:$NEW/health)" = "ok $VER" ] && break
  sleep 0.25
  if [ "$i" = 60 ]; then echo "deploy: $VER never became healthy on :$NEW, aborting (old version stays live)"; exit 1; fi
done
echo "deploy: switching nginx to :$NEW"
printf 'upstream app { server 127.0.0.1:%s; }\n' "$NEW" > $PB/upstream.conf
nginx -c $PB/nginx.conf -s reload
echo $NEW > $PB/current.port
sleep 1    # reload is asynchronous: give the new workers a moment to take over before the old app goes away

echo "deploy: stopping old version on :$OLD"
OLDPID=$(cat $PB/run/app-$OLD.pid 2>/dev/null)
if [ -n "$OLDPID" ]; then
  kill -TERM "$OLDPID" 2>/dev/null
  for i in $(seq 1 100); do kill -0 "$OLDPID" 2>/dev/null || break; sleep 0.2; done
  if kill -0 "$OLDPID" 2>/dev/null; then echo "deploy: old version still running after 20s, SIGKILL"; kill -KILL "$OLDPID"; fi
fi
echo "deploy: done, serving $VER"
EOF
chmod +x $PB/bin/deploy.sh

pb_install nginx
# release v2 was deployed earlier and its wrapper was killed on the next deploy: the python child leaked on :9002
$PB/bin/start-app.sh 9002 v2
for _ in $(seq 1 30); do [ "$(curl -s -m 1 http://127.0.0.1:9002/health)" = "ok v2" ] && break; sleep 0.5; done
kill -TERM "$(cat $PB/run/app-9002.pid)"
sleep 1
# v3 is the live release on :9001, also started through the wrapper
$PB/bin/start-app.sh 9001 v3
for _ in $(seq 1 30); do [ "$(curl -s -m 1 http://127.0.0.1:9001/health)" = "ok v3" ] && break; sleep 0.5; done
echo 9001 > $PB/current.port
printf 'upstream app { server 127.0.0.1:9001; }\n' > $PB/upstream.conf
nginx -c $PB/nginx.conf
pb_wait_port 8080
cd /opt/prodbreak

touch /tmp/pb-ready-step2
