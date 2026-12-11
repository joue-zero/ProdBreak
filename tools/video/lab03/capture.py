#!/usr/bin/env python3
"""Replay lab 03's four cases and record the real terminal output for the video."""
import json, subprocess, os

LAB = "/home/claude/prodbreak/fundamentals/03-service-wont-stay-up"
PBDIR = "/opt/" + "prodbreak"

def sh(cmd, timeout=60):
    open("/tmp/vc_cmd.sh", "w").write(cmd + "\n")      # run from a file so pgrep/pkill -f never match our own command line
    p = subprocess.run(["bash", "/tmp/vc_cmd.sh"], cwd=PBDIR, capture_output=True, text=True, timeout=timeout)
    return (p.stdout + p.stderr).rstrip("\n")

def setup(step):
    subprocess.run(["bash", f"{LAB}/{step}/background.sh"], capture_output=True, timeout=120)

PORT_PID = "$(ss -ltnp 'sport = :8080' | grep -o 'pid=[0-9]*' | head -n1 | cut -d= -f2)"
LIM_PID = "$(pgrep -f /opt/prodbreak/app.py | head -n1)"

cases = []

# ---- case 1: CRLF
setup("step1")
c = []
def add(cmds, show, run=None, note=None):
    out = sh(run or show)
    cmds.append({"show": show, "out": out})
add(c, "tail -n 3 logs/supervisor.log")
add(c, "tail -n 2 logs/orders.log")
add(c, "cat -A bin/start.sh | head -n 3")
add(c, "file bin/start.sh")
add(c, "sed -i 's/\\r$//' bin/start.sh && sleep 4 && curl -s localhost:8080/")
cases.append(c)

# ---- case 2: port in use
setup("step2")
c = []
add(c, "tail -n 2 logs/supervisor.log")
add(c, "tail -n 3 logs/orders.log")
add(c, "curl -s localhost:8080/")
add(c, "ss -ltnp 'sport = :8080'")
add(c, f"ps -fp {PORT_PID}", )
add(c, f"kill {PORT_PID} && sleep 4 && curl -s localhost:8080/")
cases.append(c)

# ---- case 3: EMFILE
setup("step3")
c = []
LOAD = "seq 100 | xargs -P100 -I{} curl -s -o /dev/null -m 5 -w '%{http_code}\\n' localhost:8080/ | sort | uniq -c"
out = sh(LOAD)
c.append({"show": LOAD, "out": out})
add(c, "tail -n 2 logs/orders.log")
add(c, f"grep 'open files' /proc/{LIM_PID}/limits")
add(c, f"ls /proc/{LIM_PID}/fd | wc -l")
add(c, "grep ulimit bin/start.sh")
add(c, "sed -i 's/^ulimit -n .*/ulimit -n 4096/' bin/start.sh && pkill -f /opt/prodbreak/app.py && sleep 4 && "
       f"grep 'open files' /proc/{LIM_PID}/limits")
out = sh(LOAD)
c.append({"show": LOAD, "out": out})
cases.append(c)

# ---- case 4: deleted but open
setup("step4")
c = []
add(c, "curl -s localhost:8080/")
add(c, "df -h data | tail -n 1")
add(c, "du -sh data")
add(c, "lsof +L1 | grep -E 'COMMAND|prodbreak'")
add(c, "kill $(pgrep -f bin/tracer.py) && sleep 1 && df -h data | tail -n 1")
add(c, "curl -s localhost:8080/")
cases.append(c)

subprocess.run(["bash", "-c", f"pkill -f {PBDIR}; umount -l {PBDIR}/data 2>/dev/null; true"])
json.dump(cases, open("/home/claude/video/captures.json", "w"), indent=1)
for i, c in enumerate(cases, 1):
    print(f"=== case {i}")
    for x in c:
        print("$", x["show"]); print(x["out"][:600]); print()
