#!/usr/bin/env python3
"""Replay lab 05's four cases and record real terminal output for the video."""
import json, subprocess
LAB = "/home/claude/prodbreak/fundamentals/05-bad-request-by-hand"
PBDIR = "/opt/" + "prodbreak"
def sh(cmd, timeout=90):
    open("/tmp/vc_cmd.sh", "w").write(cmd + "\n")
    p = subprocess.run(["bash", "/tmp/vc_cmd.sh"], cwd=PBDIR, capture_output=True, text=True, timeout=timeout)
    return (p.stdout + p.stderr).rstrip("\n")
def setup(step):
    r = subprocess.run(["bash", f"{LAB}/{step}/background.sh"], capture_output=True, text=True, timeout=300)
    print("setup", step, r.returncode, (r.stderr or "")[-200:])
def add(c, show, run=None):
    c.append({"show": show, "out": sh(run or show)})
cases = []
# ---- case 1: missing Host
setup("step1"); c = []
add(c, "cat legacy-client.sh")
add(c, "bash legacy-client.sh | head -n 8")
add(c, "curl -sv http://127.0.0.1:8080/orders 2>&1 | grep -E '^[>]' | head -n 6")
add(c, "tail -n 2 logs/nginx-error.log")
add(c, "sed -i 's#GET /orders HTTP/1.1\\\\r\\\\n#GET /orders HTTP/1.1\\\\r\\\\nHost: orders.local\\\\r\\\\n#' legacy-client.sh && bash legacy-client.sh | tail -n 3")
cases.append(c)
# ---- case 2: http to https port
setup("step2"); c = []
add(c, "cat client.env")
add(c, "bash client.sh | head -n 8")
add(c, "curl -skv https://localhost:8443/ 2>&1 | grep -E 'HTTP/|TLS' | head -n 4")
add(c, "sed -i 's#^ORDERS_URL=http://#ORDERS_URL=https://#' client.env && bash client.sh")
cases.append(c)
# ---- case 3: big cookie
setup("step3"); c = []
CK = "COOKIE=$(python3 -c \"print('a'*3000)\"); "
add(c, "curl -s -o /dev/null -w 'small: %{http_code}\\n' http://localhost:8080/",
    "curl -s -o /dev/null -w 'small: %{http_code}\\n' http://localhost:8080/")
add(c, "curl -s -o /dev/null -w '3KB cookie: %{http_code}\\n' -H \"Cookie: session=$COOKIE\" http://localhost:8080/",
    CK + "curl -s -o /dev/null -w '3KB cookie: %{http_code}\\n' -H \"Cookie: session=$COOKIE\" http://localhost:8080/")
add(c, "tail -n 1 logs/nginx-error.log | cut -c1-130")
add(c, "grep large_client nginx.conf")
add(c, "sed -i 's/large_client_header_buffers 4 1k;/large_client_header_buffers 4 16k;/' nginx.conf && nginx -c $PWD/nginx.conf -s reload && sleep 1 && curl -s -H \"Cookie: session=$(python3 -c \\\"print('a'*3000)\\\")\" http://localhost:8080/",
    "sed -i 's/large_client_header_buffers 4 1k;/large_client_header_buffers 4 16k;/' nginx.conf && nginx -c /opt/" + "prodbreak/nginx.conf -s reload && sleep 1 && " + CK + "curl -s -H \"Cookie: session=$COOKIE\" http://localhost:8080/")
cases.append(c)
# ---- case 4: wrong content-length
setup("step4"); c = []
add(c, "grep -E '^(LEN|BODY)=' post-client.sh")
add(c, "time bash post-client.sh", "( time bash post-client.sh ) 2>&1 | grep -v '^$' | grep -v -E '^(user|sys)'")
add(c, "tail -n 1 logs/nginx-access.log | cut -c1-120")
add(c, "sed -i 's/^LEN=100/LEN=${#BODY}/' post-client.sh && time bash post-client.sh",
    "sed -i 's/^LEN=100/LEN=${#BODY}/' post-client.sh && ( time bash post-client.sh ) 2>&1 | grep -v '^$' | grep -v -E '^(user|sys)'")
cases.append(c)
subprocess.run(["bash", "-c", f"pkill -f {PBDIR}; pkill -x nginx; true"])
json.dump(cases, open("/home/claude/video/lab05/captures.json", "w"), indent=1)
for i, c in enumerate(cases, 1):
    print(f"=== case {i}")
    for x in c: print("$", x["show"]); print(x["out"][:600]); print()
