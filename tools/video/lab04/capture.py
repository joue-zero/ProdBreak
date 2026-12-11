#!/usr/bin/env python3
"""Replay lab 04's four cases and record real terminal output for the video."""
import json, subprocess
LAB = "/home/claude/prodbreak/fundamentals/04-refused-timeout-reset"
PBDIR = "/opt/" + "prodbreak"
HOSTIP = subprocess.run("hostname -I | awk '{print $1}'", shell=True, capture_output=True, text=True).stdout.strip()

def sh(cmd, timeout=90):
    open("/tmp/vc_cmd.sh", "w").write(cmd + "\n")
    p = subprocess.run(["bash", "/tmp/vc_cmd.sh"], cwd=PBDIR, capture_output=True, text=True, timeout=timeout)
    return (p.stdout + p.stderr).rstrip("\n")
def setup(step):
    r = subprocess.run(["bash", f"{LAB}/{step}/background.sh"], capture_output=True, text=True, timeout=180)
    print("setup", step, r.returncode, (r.stderr or "")[-200:])
cases = []
def add(c, show, run=None):
    c.append({"show": show, "out": sh((run or show) + (" 2>&1" if show.startswith("curl") else ""))})

CURL = f"curl -sS -m 5 -w '  [%{{http_code}} in %{{time_total}}s]\\n' http://{HOSTIP}:8080/"
# ---- case 1: refused
setup("step1"); c = []
add(c, "curl -s -m 3 -w 'localhost: %{http_code}\\n' -o /dev/null http://127.0.0.1:8080/")
add(c, CURL)
add(c, "ss -ltnp | grep 8080")
add(c, "cat app.conf")
add(c, "sed -i 's/^BIND=.*/BIND=0.0.0.0/' app.conf && ./restart-app.sh && sleep 2 && " + f"curl -s http://{HOSTIP}:8080/")
cases.append(c)
# ---- case 2: timeout
setup("step2"); c = []
add(c, "curl -s -m 3 -w 'localhost: %{http_code}\\n' -o /dev/null http://127.0.0.1:8080/")
add(c, CURL)
add(c, "iptables -S INPUT | grep -- '--dport 8080'")
add(c, "iptables -S INPUT | grep -- '--dport 8080' | sed 's/^-A/-D/' | while read -r r; do iptables $r; done; " + f"curl -s -w '  [%{{time_total}}s]\\n' http://{HOSTIP}:8080/")
cases.append(c)
# ---- case 3: reset
setup("step3"); c = []
add(c, "curl -s -m 3 -w 'localhost: %{http_code}\\n' -o /dev/null http://127.0.0.1:8080/")
add(c, CURL)
add(c, "tail -n 3 logs/app.log")
add(c, "grep ALLOW app.conf")
add(c, f"sed -i \"s#^ALLOW=.*#ALLOW=127.0.0.1/32,{HOSTIP}/32#\" app.conf && ./restart-app.sh && sleep 2 && curl -s http://{HOSTIP}:8080/")
cases.append(c)
# ---- case 4: stale DNS
setup("step4"); c = []
add(c, "curl -sS -m 5 http://orders.internal:8080/")
add(c, "getent hosts orders.internal")
add(c, "grep orders.internal /etc/hosts")
add(c, "sed -i 's/^127.0.0.2 orders.internal/127.0.0.1 orders.internal/' /etc/hosts && getent hosts orders.internal && curl -s http://orders.internal:8080/")
cases.append(c)
subprocess.run(["bash", "-c", f"pkill -f {PBDIR}; iptables -S INPUT | grep -- '--dport 8080' | sed 's/^-A/-D/' | while read -r r; do iptables $r; done; sed -i '/orders.internal/d' /etc/hosts; true"])
json.dump(cases, open("/home/claude/video/lab04/captures.json", "w"), indent=1)
for i, c in enumerate(cases, 1):
    print(f"=== case {i}")
    for x in c: print("$", x["show"]); print(x["out"][:500]); print()
