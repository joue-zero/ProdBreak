#!/usr/bin/env python3
"""Replay lab 09's four cases and record real terminal output for the video."""
import json, subprocess
LAB = "/home/claude/prodbreak/fundamentals/09-internal-server-error-500"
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
TB = "grep -v '^[ ~^]*$' logs/app.log | grep -B3 '^[A-Za-z0-9.]*Error' | tail -n 4"
cases = []
# case 1: renamed variable
setup("step1"); c = []
add(c, r'''curl -s -o /dev/null -w "via proxy: %{http_code}\n" http://localhost:8080/pay; curl -s -o /dev/null -w "direct:    %{http_code}\n" http://localhost:3000/pay; curl -s -o /dev/null -w "home page:  %{http_code}\n" http://localhost:8080/''')
add(c, TB)
add(c, "grep -n environ app.py; cat app.env")
add(c, "sed -i 's/^PAYMENT_API_KEY=/PAYMENTS_API_KEY=/' app.env && ./restart-app.sh; curl -s http://localhost:8080/pay")
cases.append(c)
# case 2: moved database
setup("step2"); c = []
add(c, r'''curl -s -o /dev/null -w "via proxy: %{http_code}\n" http://localhost:8080/orders; curl -s -o /dev/null -w "home page:  %{http_code}\n" http://localhost:8080/''')
add(c, "tail -n 2 logs/nginx-access.log | cut -c1-120")
add(c, TB)
add(c, "cat app.conf; ss -ltn | grep -E ':543[23]'")
add(c, "sed -i 's/^DB_PORT=.*/DB_PORT=5433/' app.conf && ./restart-app.sh; curl -s http://localhost:8080/orders")
cases.append(c)
# case 3: permissions
setup("step3"); c = []
add(c, r'''curl -s -o /dev/null -w "GET  /          -> %{http_code}\n" http://localhost:8080/; curl -s -o /dev/null -w "POST /checkout  -> %{http_code}\n" -X POST http://localhost:8080/checkout''')
add(c, TB)
add(c, "ps -o user,pid,cmd -C python3 | grep app.py | cut -c1-70; ls -ld data")
add(c, "chown pbapp:pbapp data; curl -s -X POST http://localhost:8080/checkout")
cases.append(c)
# case 4: schema
setup("step4"); c = []
add(c, r'''curl -s -o /dev/null -w "list    /orders    -> %{http_code}\n" http://localhost:8080/orders; curl -s -o /dev/null -w "detail  /orders/1  -> %{http_code}\n" http://localhost:8080/orders/1''')
add(c, TB)
add(c, 'grep -n discount app.py | head -n 1; sqlite3 orders.db ".schema orders"; ls migrations')
add(c, "sqlite3 orders.db < migrations/002_add_discount.sql; curl -s http://localhost:8080/orders/1")
cases.append(c)
subprocess.run(["bash", "-c", f"pkill -f {PBDIR}; pkill -x nginx; true"])
json.dump(cases, open("/home/claude/video/lab09/captures.json", "w"), indent=1)
for i, c in enumerate(cases, 1):
    print(f"=== case {i}")
    for x in c: print("$", x["show"]); print(x["out"][:600]); print()
