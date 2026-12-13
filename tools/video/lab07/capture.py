#!/usr/bin/env python3
"""Replay lab 07's four cases and record real terminal output for the video."""
import json, subprocess
LAB = "/home/claude/prodbreak/fundamentals/07-service-unavailable-503"
PBDIR = "/opt/" + "prodbreak"
def sh(cmd, timeout=120):
    open("/tmp/vc_cmd.sh", "w").write(cmd + "\n")
    p = subprocess.run(["bash", "/tmp/vc_cmd.sh"], cwd=PBDIR, capture_output=True, text=True, timeout=timeout)
    return (p.stdout + p.stderr).rstrip("\n")
def setup(step):
    r = subprocess.run(["bash", f"{LAB}/{step}/background.sh"], capture_output=True, text=True, timeout=300)
    print("setup", step, r.returncode, (r.stderr or "")[-200:])
def add(c, show, run=None):
    c.append({"show": show, "out": sh(run or show)})
cases = []
# case 1: health check hits /healthz
setup("step1"); c = []
add(c, "curl -si http://localhost:8080/ | head -n 1")
add(c, "grep -i 'is DOWN' logs/haproxy.log | tail -n 1 | cut -c1-200")
add(c, "grep httpchk haproxy.cfg")
add(c, "curl -s -o /dev/null -w '/healthz -> %{http_code}\\n' localhost:3000/healthz; curl -s -o /dev/null -w '/health -> %{http_code}\\n' localhost:3000/health")
add(c, "sed -i 's#httpchk GET /healthz#httpchk GET /health#' haproxy.cfg && ./restart-haproxy.sh && sleep 3 && curl -s http://localhost:8080/")
cases.append(c)
# case 2: server left in maint
setup("step2"); c = []
add(c, "curl -si http://localhost:8080/ | head -n 1")
add(c, "curl -s localhost:3000/health")
add(c, "tail -n 4 deploy.log | cut -c1-120")
add(c, "echo 'show servers state' | socat stdio /opt/" + "prodbreak/haproxy.sock | awk 'NR>2 && NF>6 {print $4, \"srv_admin_state=\" $7}'")
add(c, "echo 'set server orders/app1 state ready' | socat stdio /opt/" + "prodbreak/haproxy.sock; sleep 2; curl -s http://localhost:8080/")
cases.append(c)
# case 3: maintenance flag
setup("step3"); c = []
add(c, "curl -si http://localhost:8080/ | head -n 1")
add(c, "wc -c logs/nginx-error.log")
add(c, "nginx -T -c $PWD/nginx.conf 2>/dev/null | grep -n -B1 -A1 503")
add(c, "ls maintenance.flag deploy.sh")
add(c, "rm maintenance.flag && curl -s http://localhost:8080/")
cases.append(c)
# case 4: rate limit
setup("step4"); c = []
BURST = "seq 20 | xargs -P 20 -I{} curl -s -o /dev/null -w '%{http_code}\\n' http://localhost:8080/ | sort | uniq -c"
add(c, BURST)
add(c, "tail -n 1 logs/nginx-error.log | cut -c1-200")
add(c, "grep -n limit_req nginx.conf")
add(c, "sed -i 's/limit_req zone=api;/limit_req zone=api burst=30 nodelay;\\n      limit_req_status 429;/' nginx.conf && nginx -c $PWD/nginx.conf -s reload 2>/dev/null; sleep 1; " + BURST)
cases.append(c)
subprocess.run(["bash", "-c", f"pkill -f {PBDIR}; pkill -x nginx; pkill -x haproxy; true"])
json.dump(cases, open("/home/claude/video/lab07/captures.json", "w"), indent=1)
for i, c in enumerate(cases, 1):
    print(f"=== case {i}")
    for x in c: print("$", x["show"]); print(x["out"][:500]); print()
