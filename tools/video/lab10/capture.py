#!/usr/bin/env python3
"""Replay lab 08's four cases and record real terminal output for the video."""
import json, subprocess
LAB = "/home/claude/prodbreak/fundamentals/10-containers-are-just-processes"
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
setup("step1"); c = []
add(c, "bin/run-c1.sh; grep NSpid /proc/$(cat run/c1.pid)/status")
add(c, "bin/stop-c1.sh; grep -v unshare: logs/c1.log | tail -n 2")
add(c, "cat c1/entrypoint.sh")
add(c, '''sed -i '2a trap "echo orders-worker: clean exit; exit 0" TERM' c1/entrypoint.sh; bin/run-c1.sh; bin/stop-c1.sh; tail -n 3 logs/c1.log''')
cases.append(c)
setup("step2"); c = []
add(c, "bin/run-c2.sh")
add(c, "ls -l c2/rootfs/app/server; file c2/rootfs/app/server | cut -c1-150")
add(c, "find c2/rootfs | head -n 20")
add(c, "ldd c2/rootfs/app/server")
add(c, "R=c2/rootfs; for lib in $(ldd /usr/bin/printf | grep -o '/[^ ]*'); do mkdir -p $R$(dirname $lib); cp -L $lib $R$lib; done; bin/run-c2.sh")
cases.append(c)
setup("step3"); c = []
add(c, 'curl -s -m 3 http://10.200.0.2:8080/ ; echo "outside exit=$?"')
add(c, 'ip netns exec c3 curl -s -m 3 http://127.0.0.1:8080/ ; echo "inside exit=$?"')
add(c, "ip netns exec c3 ss -ltn")
add(c, "cat c3/app.conf")
add(c, "sed -i 's/^BIND=.*/BIND=0.0.0.0/' c3/app.conf; bin/run-c3.sh >/dev/null; curl -s http://10.200.0.2:8080/")
cases.append(c)
setup("step4"); c = []
add(c, "bin/c4.sh exec 'echo order-1001 >> /data/orders.txt'; bin/c4.sh exec 'cat /data/orders.txt'")
add(c, "ls -R c4/upper | head -n 6")
add(c, 'bin/c4.sh restart >/dev/null; bin/c4.sh exec "cat /data/orders.txt" 2>&1; echo "after restart exit=$?"')
add(c, "cat c4/volumes.conf")
add(c, "echo '/opt/prodbreak/c4/volume:/data' >> c4/volumes.conf; bin/c4.sh restart >/dev/null; bin/c4.sh exec 'echo order-1001 >> /data/orders.txt'; bin/c4.sh restart >/dev/null; bin/c4.sh exec 'cat /data/orders.txt'")
cases.append(c)
subprocess.run(["bash", "-c", f"pkill -f {PBDIR}; pkill -x nginx; true"])
json.dump(cases, open("/home/claude/video/lab10/captures.json", "w"), indent=1)
for i, c in enumerate(cases, 1):
    print(f"=== case {i}")
    for x in c: print("$", x["show"]); print(x["out"][:700]); print()
