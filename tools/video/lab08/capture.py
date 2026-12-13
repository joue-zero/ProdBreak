#!/usr/bin/env python3
"""Replay lab 08's four cases and record real terminal output for the video."""
import json, subprocess
LAB = "/home/claude/prodbreak/fundamentals/08-gateway-timeout-504"
PBDIR = "/opt/" + "prodbreak"
def sh(cmd, timeout=180):
    open("/tmp/vc_cmd.sh", "w").write(cmd + "\n")
    p = subprocess.run(["bash", "/tmp/vc_cmd.sh"], cwd=PBDIR, capture_output=True, text=True, timeout=timeout)
    return (p.stdout + p.stderr).rstrip("\n")
def setup(step):
    r = subprocess.run(["bash", f"{LAB}/{step}/background.sh"], capture_output=True, text=True, timeout=300)
    print("setup", step, r.returncode, (r.stderr or "")[-200:])
def add(c, show, run=None):
    c.append({"show": show, "out": sh(run or show)})
RELOAD = "nginx -c $PWD/nginx.conf -s reload 2>/dev/null; sleep 1"
cases = []
setup("step1"); c = []
add(c, r'''curl -s -o /dev/null -w "via proxy: %{http_code} in %{time_total}s\n" http://localhost:8080/report; curl -s -o /dev/null -w "direct:    %{http_code} in %{time_total}s\n" http://localhost:3000/report''')
add(c, "tail -n 1 logs/nginx-error.log | cut -c1-190")
add(c, "grep GET logs/app.log | tail -n 1")
add(c, "grep proxy_read_timeout nginx.conf")
add(c, "sed -i 's/proxy_read_timeout 2s;/proxy_read_timeout 10s;/' nginx.conf && " + RELOAD + r'''; curl -s -o /dev/null -w "via proxy: %{http_code} in %{time_total}s\n" http://localhost:8080/report''')
cases.append(c)
setup("step2"); c = []
add(c, r'''for i in 1 2 3 4; do curl -s -o /dev/null -w "via proxy / -> %{http_code} in %{time_total}s\n" http://localhost:8080/; done''')
add(c, "tail -n 1 logs/nginx-error.log | cut -c1-190")
add(c, r'''for i in 1 2 3; do curl -s -o /dev/null -w "direct / -> %{time_total}s\n" http://localhost:3000/; done''')
add(c, "cat app.conf")
add(c, "sed -i 's/^WORKERS=.*/WORKERS=8/' app.conf && ./restart-app.sh && sleep 1; " + r'''for i in 1 2 3 4; do curl -s -o /dev/null -w "via proxy / -> %{http_code} in %{time_total}s\n" http://localhost:8080/; done''')
cases.append(c)
setup("step3"); c = []
add(c, r'''for p in 8080 8081 3000; do curl -s -o /dev/null -w "port $p: %{http_code} in %{time_total}s\n" http://localhost:$p/export; done''')
add(c, "tail -n 1 logs/edge-access.log | cut -c1-200")
add(c, "grep -n timeout edge.conf gateway.conf")
add(c, "sed -i 's/proxy_read_timeout 3s;/proxy_read_timeout 30s;/' gateway.conf && nginx -c $PWD/gateway.conf -s reload 2>/dev/null; sleep 1; " + r'''curl -s -o /dev/null -w "edge: %{http_code} in %{time_total}s\n" http://localhost:8080/export''')
cases.append(c)
setup("step4"); c = []
add(c, r'''curl -s -m 6 -o /dev/null -w "orders: %{http_code} after %{time_total}s\n" http://localhost:8080/orders''')
add(c, "tail -n 2 logs/app.log")
add(c, "grep -m1 'holds the lock' logs/db.log")
import re
port = re.search(r":(\d+) holds", c[-1]["out"]).group(1)
add(c, f"ss -tnp | grep -E '127.0.0.1:{port} +127.0.0.1:5432'")
pid = re.search(r"pid=(\d+)", c[-1]["out"]).group(1)
add(c, f"ps -fp {pid}")
add(c, "pkill -f migration.py; sleep 3; " + r'''curl -s http://localhost:8080/orders''')
cases.append(c)
subprocess.run(["bash", "-c", f"pkill -f {PBDIR}; pkill -x nginx; true"])
json.dump(cases, open("/home/claude/video/lab08/captures.json", "w"), indent=1)
for i, c in enumerate(cases, 1):
    print(f"=== case {i}")
    for x in c: print("$", x["show"]); print(x["out"][:500]); print()
