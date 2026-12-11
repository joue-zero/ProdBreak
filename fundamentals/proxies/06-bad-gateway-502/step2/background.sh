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

# Case 2: The Wrong Language (HTTP to a TLS Port)
pb_install nginx openssl
pb_reset

openssl req -x509 -newkey rsa:2048 -nodes -days 30 -subj "/CN=localhost" \
  -keyout $PB/key.pem -out $PB/cert.pem >/dev/null 2>&1

cat > $PB/app.py <<'EOF'
import ssl
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        body = b"orders-api (tls): 200 OK\n"
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, fmt, *a):
        print("app:", fmt % a, flush=True)

class TLSServer(ThreadingHTTPServer):
    def get_request(self):
        while True:
            try:
                return super().get_request()
            except ssl.SSLError as e:
                print("app: TLS handshake failed: %s" % (e.reason or e), flush=True)

ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ctx.load_cert_chain("/opt/prodbreak/cert.pem", "/opt/prodbreak/key.pem")
srv = TLSServer(("127.0.0.1", 3443), H)
srv.socket = ctx.wrap_socket(srv.socket, server_side=True)
print("app: HTTPS listening on 127.0.0.1:3443", flush=True)
srv.serve_forever()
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
    location / { proxy_pass http://127.0.0.1:3443; }
  }
}
EOF

setsid nohup python3 $PB/app.py > $PB/logs/app.log 2>&1 &
pb_wait_port 3443
nginx -c $PB/nginx.conf
pb_wait_port 8080
cd /opt/prodbreak

touch /tmp/pb-ready-step2
