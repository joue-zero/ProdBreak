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

# Case 2: When Did It Start, and What Changed?
pb_reset

cat > $PB/gen-logs.py <<'EOF'
# Generates a deterministic nginx-style access log for the incident. (Part of the scenario setup.)
import datetime, json, random, sys
cfg = json.loads(sys.argv[1])
random.seed(cfg["seed"])
start = datetime.datetime(2026, 12, 11, cfg["h"], cfg["m"], 0)
UP = ["10.0.1.11:3000", "10.0.1.12:3000", "10.0.1.13:3000", "10.0.1.14:3000"]
ROUTES = [("GET", "/api/orders/{id}", 30), ("POST", "/api/orders", 12), ("GET", "/api/products", 25),
          ("GET", "/api/users/{id}", 15), ("POST", "/api/payments", 6), ("GET", "/static/app.js", 12)]
pool = [r for r in ROUTES for _ in range(r[2])]
case = cfg["case"]
out = []

def fmt(t, method, path, status, rt, up):
    ip = "10.0.%d.%d" % (random.randint(2, 9), random.randint(2, 250))
    size = random.randint(180, 4000)
    return "%s %s %s %s %d %d %.3f %s" % (ip, t.strftime("%Y-%m-%dT%H:%M:%SZ"), method, path, status, size, rt, up)

for sec in range(cfg["minutes"] * 60):
    t = start + datetime.timedelta(seconds=sec)
    minute = sec // 60
    for _ in range(cfg["rps"]):
        method, path, _w = random.choice(pool)
        up = random.choice(UP)
        rt = random.lognormvariate(-3.2, 0.5)
        status = 201 if method == "POST" else 200
        p = path.replace("{id}", str(random.randint(1, 5000)))
        if random.random() < 0.001:
            status = 500                                   # background noise
        if case == 1:
            if path == "/api/products" and random.random() < 0.08: status = 404
            if path == "/api/payments" and random.random() < 0.03: status = 500          # small constant decoy
            if path == "/api/orders/{id}" and minute >= 10 and random.random() < 0.25: status, rt = 502, 0.002
        if case == 2:
            tt = t.strftime("%H:%M:%S")
            if "09:31:07" <= tt <= "09:31:44" and random.random() < 0.04: status = 502   # brief blip during a healthy deploy
            if tt >= "10:41:50" and random.random() < 0.18: status = random.choice([502, 502, 502, 500])
            if "11:10:00" <= tt <= "11:25:00": rt = rt * 2.5                              # slow cron job, no errors
        if case == 3:
            if up == "10.0.1.13:3000" and minute >= 15 and random.random() < 0.45: status, rt = 502, 0.001
        if case == 4:
            if path.startswith("/api/") and random.random() < 0.0008: status = 503
            if path == "/api/orders/{id}" and 40 <= minute < 70 and random.random() < 0.01: status = 502
            if path == "/api/products" and random.random() < 0.05: status = 404
            if path == "/api/payments" and random.random() < 0.01: status = 429
        out.append(fmt(t, method, p, status, rt, up))
    if case == 4:                                         # load balancer health checks: 4 checkers, once per second
        for _ in range(4):
            out.append(fmt(t, "GET", "/healthz", 200, 0.001, random.choice(UP)))
    if case == 4 and sec % 2 == 0:                        # static asset traffic
        for _ in range(2):
            out.append(fmt(t, "GET", "/static/app.js", 200, 0.002, random.choice(UP)))
open("/opt/prodbreak/logs/access.log", "w").write("\n".join(out) + "\n")
EOF
python3 $PB/gen-logs.py '{"case":2,"seed":1202,"h":9,"m":0,"minutes":180,"rps":3}'

cat > $PB/logs/changes.log <<'EOF'
09:31:07 deploy v2.13 started
09:31:44 deploy v2.13 finished
10:41:05 deploy v2.14 started
10:41:49 deploy v2.14 finished
11:10:00 cron nightly-reindex started
11:25:00 cron nightly-reindex finished
EOF
cd /opt/prodbreak

touch /tmp/pb-ready-step2
