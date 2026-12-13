#!/usr/bin/env python3
"""Replay lab 06's four cases and record real terminal output for the video."""
import json, subprocess
LAB = "/home/claude/prodbreak/fundamentals/06-bad-gateway-502"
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
RELOAD = "nginx -c $PWD/nginx.conf -s reload 2>/dev/null; sleep 1"
LOOP = r'''for i in 1 2 3 4; do curl -s -o /dev/null -w "order $i -> %{http_code}\n" http://localhost:8080/orders/$i; done'''
SLOW = r'''for i in 1 2 3; do curl -s -o /dev/null -w "request $i -> %{http_code}\n" http://localhost:8080/; sleep 3; done'''
cases = []
setup("step1"); c = []
add(c, "curl -si http://localhost:8080/ | head -n 1")
add(c, "tail -n 1 logs/nginx-error.log | cut -c1-210")
add(c, r"""ss -ltnp | grep -E ':(3000|3001|8080) ' | awk '{print $4}'""")
add(c, "curl -s http://localhost:3000/")
add(c, "sed -i 's/127.0.0.1:3001/127.0.0.1:3000/' nginx.conf && " + RELOAD + " && curl -s http://localhost:8080/")
cases.append(c)
setup("step2"); c = []
add(c, "curl -si http://localhost:8080/ | head -n 1")
add(c, "tail -n 1 logs/nginx-error.log | cut -c1-210")
add(c, "tail -n 2 logs/app.log | cut -c1-160")
add(c, "curl -sk https://localhost:3443/")
add(c, "sed -i 's#proxy_pass http://127.0.0.1:3443#proxy_pass https://127.0.0.1:3443#' nginx.conf && " + RELOAD + " && curl -s http://localhost:8080/")
cases.append(c)
setup("step3"); c = []
add(c, LOOP)
add(c, "tail -n 1 logs/nginx-error.log | cut -c1-210")
add(c, "grep -B2 -E '^[A-Za-z]*Error' logs/app.log | tail -n 3 | cut -c1-150")
add(c, "grep -n 'email = ' app.py")
add(c, r"""sed -i 's/order\["customer"\]\["email"\]/(order["customer"] or {}).get("email", "guest")/' app.py && ./restart-app.sh && sleep 1 && """ + LOOP)
cases.append(c)
setup("step4"); c = []
add(c, SLOW)
add(c, "tail -n 2 logs/gateway.log | cut -c1-170")
add(c, "grep KEEPALIVE app.conf")
add(c, "sed -i 's/^KEEPALIVE_TIMEOUT=.*/KEEPALIVE_TIMEOUT=75/' app.conf && ./restart-app.sh && sleep 1 && curl -s -o /dev/null http://localhost:8080/; " + SLOW)
cases.append(c)
subprocess.run(["bash", "-c", f"pkill -f {PBDIR}; pkill -x nginx; true"])
json.dump(cases, open("/home/claude/video/lab06/captures.json", "w"), indent=1)
for i, c in enumerate(cases, 1):
    print(f"=== case {i}")
    for x in c: print("$", x["show"]); print(x["out"][:600]); print()
