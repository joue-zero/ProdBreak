#!/usr/bin/env python3
"""Replay lab 08's four cases and record real terminal output for the video."""
import json, subprocess
LAB = "/home/claude/prodbreak/fundamentals/11-zero-downtime-deploys"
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

cases = []
TRAFFIC = r"""( for i in $(seq 1 60); do curl -s -o /dev/null -m 2 -w "%{http_code} " http://localhost:8080/; sleep 0.1; done; echo ) & sleep 0.5; bin/deploy.sh vXX; wait"""
SLOW = r"""curl -s -o /dev/null -m 10 -w "slow request: %{http_code}\n" http://localhost:8080/slow & sleep 0.4; bin/deploy.sh vXX; wait"""
setup("step1"); c = []
add(c, SLOW.replace("XX","2"))
add(c, "sed -n '/stopping old/,$p' bin/deploy.sh")
add(c, "grep -c draining logs/app-9001.log")
add(c, r"""sed -i 's|kill -9 "$OLDPID" 2>/dev/null|kill -TERM "$OLDPID"; while kill -0 "$OLDPID" 2>/dev/null; do sleep 0.2; done|' bin/deploy.sh""")
add(c, SLOW.replace("XX","3") + "; grep -E 'draining|drained' logs/app-9002.log")
cases.append(c)
setup("step2"); c = []
add(c, 'bin/deploy.sh v4; echo "exit=$?"')
add(c, "curl -s localhost:9002/health; ss -ltnp 'sport = :9001 or sport = :9002' | cut -c1-110")
add(c, "ps -ef --forest | grep -E 'run-app|app.py' | grep -v grep | cut -c1-110")
add(c, "grep -n python3 bin/run-app.sh")
add(c, "sed -i 's|^python3 /opt/prodbreak/app.py|exec python3 /opt/prodbreak/app.py|' bin/run-app.sh; kill $(ss -ltnp 'sport = :9002' | grep -o 'pid=[0-9]*' | head -n1 | cut -d= -f2); sleep 1; bin/deploy.sh v4 | tail -n 2")
add(c, "kill $(ss -ltnp 'sport = :9001' | grep -o 'pid=[0-9]*' | head -n1 | cut -d= -f2); sleep 1; pgrep -fc /opt/prodbreak/app.py")
cases.append(c)
setup("step3"); c = []
add(c, TRAFFIC.replace("XX","2"))
add(c, "sed -n '/starting/,/switching/p' bin/deploy.sh")
add(c, "grep -i refused logs/nginx-error.log | tail -n 1 | cut -c1-170")
add(c, r"""sed -i 's|^sleep 0.5 .*|until [ "$(curl -s -m 1 http://127.0.0.1:$NEW/health)" = "ok $VER" ]; do sleep 0.25; done|' bin/deploy.sh""")
add(c, TRAFFIC.replace("XX","3"))
cases.append(c)
setup("step4"); c = []
add(c, SLOW.replace("XX","2"))
add(c, "sed -n '/switching nginx/,/current.port/p' bin/deploy.sh")
add(c, "grep -E 'draining|Broken|drained' logs/app-9001.log")
add(c, r"""sed -i '/-s stop/,/^nginx -c \$PB\/nginx.conf$/c nginx -c $PB/nginx.conf -s reload' bin/deploy.sh""")
add(c, SLOW.replace("XX","3"))
cases.append(c)
subprocess.run(["bash", "-c", f"pkill -f {PBDIR}; pkill -x nginx; true"])
json.dump(cases, open("/home/claude/video/lab11/captures.json", "w"), indent=1)
for i, c in enumerate(cases, 1):
    print(f"=== case {i}")
    for x in c: print("$", x["show"][:160]); print(x["out"][:700]); print()
