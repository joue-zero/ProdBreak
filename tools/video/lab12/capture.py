#!/usr/bin/env python3
"""Replay lab 12's four cases and record real terminal output for the video."""
import json, subprocess
LAB = "/home/claude/prodbreak/fundamentals/12-find-the-5xx-spike"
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
NORM = r"""awk '$5>=500 {print $3, $4, $5}' logs/access.log | sed -E 's#/[0-9]+#/:id#g' | sort | uniq -c | sort -rn"""
MIN = r"""awk '{t=substr($2,12,5); n[t]++; if($5>=500) e[t]++} END{for(t in n) printf "%s %.1f\n", t, 100*(e[t]+0)/n[t]}' logs/access.log | sort"""
setup("step1"); c = []
add(c, "awk '{print $5}' logs/access.log | sort | uniq -c | sort -rn")
add(c, r"""awk '$5>=500 {print $3, $4, $5}' logs/access.log | sort | uniq -c | sort -rn | head -n 4""")
add(c, NORM + " | head -n 3")
add(c, NORM + r""" | head -n 1 | awk '{print $2, $3, $4}' > answer.txt; cat answer.txt""")
cases.append(c)
setup("step2"); c = []
add(c, "cat logs/changes.log")
add(c, MIN + r""" | awk '$2 >= 1' | head -n 6""")
add(c, MIN + r""" | awk '$2 >= 4' | head -n 3""")
add(c, "grep -n 'finished' logs/changes.log")
add(c, 'echo "10:41 v2.14" > answer.txt; cat answer.txt')
cases.append(c)
setup("step3"); c = []
add(c, r"""awk '{n[$8]++; if($5>=500) e[$8]++} END{for(u in n) printf "%s %d %d %.1f%%\n", u, e[u]+0, n[u], 100*(e[u]+0)/n[u]}' logs/access.log | sort""")
add(c, "cat pool.conf")
add(c, r"""sed -i 's#^\(\s*server 10.0.1.13:3000\);#\1 down;#' pool.conf; cat pool.conf""")
cases.append(c)
setup("step4"); c = []
add(c, r"""awk '{n++; if($5>=500) e++} END{printf "all lines: %d/%d = %.3f%%\n", e, n, 100*e/n}' logs/access.log""")
add(c, r"""awk '$4 ~ /^\/api\//{n++; if($5>=500) e++} END{printf "api only: %d/%d = %.3f%%\n", e, n, 100*e/n}' logs/access.log""")
add(c, r"""awk '{split($4,a,"/"); c[a[2]]++} END{for(k in c) print k, c[k]}' logs/access.log | sort""")
add(c, r"""RATE=$(awk '$4 ~ /^\/api\//{n++; if($5>=500) e++} END{printf "%.2f", 100*e/n}' logs/access.log); awk -v r="$RATE" 'BEGIN{print r, (r+0 > 0.10 ? "BREACH" : "OK")}' > answer.txt; cat answer.txt""")
cases.append(c)
subprocess.run(["bash", "-c", f"pkill -f {PBDIR}; pkill -x nginx; true"])
json.dump(cases, open("/home/claude/video/lab12/captures.json", "w"), indent=1)
for i, c in enumerate(cases, 1):
    print(f"=== case {i}")
    for x in c: print("$", x["show"][:170]); print(x["out"][:600]); print()
