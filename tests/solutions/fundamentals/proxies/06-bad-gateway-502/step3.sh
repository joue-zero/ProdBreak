#!/bin/bash
python3 - <<'EOF'
p = "/opt/prodbreak/app.py"
s = open(p).read()
s = s.replace('email = order["customer"]["email"]',
              'email = (order["customer"] or {}).get("email", "guest")')
open(p, "w").write(s)
EOF
/opt/prodbreak/restart-app.sh
sleep 1
