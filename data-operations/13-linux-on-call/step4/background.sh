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
  # leftovers from other data-operations cases
  rm -f /etc/cron.d/nilebank-backup
  iptables -D INPUT -i pb-srv -j PB-IN 2>/dev/null; iptables -F PB-IN 2>/dev/null; iptables -X PB-IN 2>/dev/null
  ip netns del branch 2>/dev/null; ip link del pb-srv 2>/dev/null
  pkill -f /opt/prodbreak >/dev/null 2>&1 || true
  pkill -x nginx >/dev/null 2>&1 || true      # workers can outlive a killed master and keep the port
  pkill -x haproxy >/dev/null 2>&1 || true
  sleep 1
  pkill -9 -f /opt/prodbreak >/dev/null 2>&1 || true
  pkill -9 -x nginx >/dev/null 2>&1 || true
  mkdir -p $PB
  mountpoint -q $PB/data 2>/dev/null && umount -l $PB/data 2>/dev/null
  find $PB -mindepth 1 -delete 2>/dev/null || true
  rmdir /sys/fs/cgroup/pb-app03 /sys/fs/cgroup/memory/pb-app03 2>/dev/null
  mkdir -p $PB/logs $PB/bin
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

# Case 4: The Page Won't Open From the Branch
pb_install curl tcpdump iptables iproute2 openssl netcat-openbsd iputils-ping
pb_reset

# A branch office: its own network namespace, connected to this server by a virtual cable.
ip netns add branch
ip link add pb-srv type veth peer name pb-branch
ip link set pb-branch netns branch
ip addr add 10.77.0.1/24 dev pb-srv && ip link set pb-srv up
ip netns exec branch ip addr add 10.77.0.2/24 dev pb-branch
ip netns exec branch ip link set pb-branch up
ip netns exec branch ip link set lo up
mkdir -p /etc/netns/branch
printf '127.0.0.1 localhost\n10.77.0.1 reports.nilebank.example\n' > /etc/netns/branch/hosts
cat > /usr/local/bin/from-branch <<'EOF'
#!/bin/bash
# Run a command from a PC in the branch office, e.g.: from-branch curl -v http://...
exec ip netns exec branch "$@"
EOF
chmod +x /usr/local/bin/from-branch

openssl req -x509 -newkey rsa:2048 -nodes -days 30 -subj /CN=reports.nilebank.example \
  -keyout $PB/key.pem -out $PB/cert.pem >/dev/null 2>&1
cat > $PB/reports.py <<'EOF'
# Two listeners: the reports page (HTTPS, 8443) and an internal admin console (9990).
import ssl, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
def handler(text):
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200); self.send_header("Content-Length", str(len(text))); self.end_headers()
            self.wfile.write(text)
        def log_message(self, *a): pass
    return H
admin = ThreadingHTTPServer(("0.0.0.0", 9990), handler(b"admin console\n"))
threading.Thread(target=admin.serve_forever, daemon=True).start()
web = ThreadingHTTPServer(("0.0.0.0", 8443), handler(b"reports: 200 OK\n"))
ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); ctx.load_cert_chain("/opt/prodbreak/cert.pem", "/opt/prodbreak/key.pem")
web.socket = ctx.wrap_socket(web.socket, server_side=True, do_handshake_on_connect=False)
web.serve_forever()
EOF
cat > $PB/CHANGES.txt <<'EOF'
Last night  22:40  reports team   Page moved from http port 8080 to https port 8443. Tested on the server: OK.
Last week          network team   Server firewall reviewed. Default is DROP, only listed ports are open.
EOF

# Only traffic arriving on the branch cable goes through this chain, so your own terminal is safe.
iptables -N PB-IN
iptables -A PB-IN -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
iptables -A PB-IN -p icmp -j ACCEPT
iptables -A PB-IN -p tcp --dport 2222 -j ACCEPT
iptables -A PB-IN -p tcp --dport 8080 -j ACCEPT
iptables -A PB-IN -j DROP
iptables -I INPUT 1 -i pb-srv -j PB-IN

setsid nohup python3 $PB/reports.py > $PB/logs/reports.log 2>&1 &
pb_wait_port 8443
cd /opt/prodbreak

touch /tmp/pb-ready-step4
