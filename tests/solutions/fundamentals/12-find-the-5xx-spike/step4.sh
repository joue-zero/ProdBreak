#!/bin/bash
RATE=$(awk '$4 ~ /^\/api\//{n++; if($5>=500) e++} END{printf "%.2f", 100*e/n}' /opt/prodbreak/logs/access.log)
awk -v r="$RATE" 'BEGIN{print r, (r+0 > 0.10 ? "BREACH" : "OK")}' > /opt/prodbreak/answer.txt
