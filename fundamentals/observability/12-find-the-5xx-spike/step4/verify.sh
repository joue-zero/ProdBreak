#!/bin/bash
ANS=$(cat /opt/prodbreak/answer.txt 2>/dev/null | head -n1 | tr -s ' ')
if [ -z "$ANS" ]; then echo "No answer yet: write 'RATE VERDICT' (for example '0.12 BREACH') to /opt/prodbreak/answer.txt"; exit 1; fi
read -r EXP_RATE EXP_VERDICT <<< "$(awk '$4 ~ /^\/api\//{n++; if($5>=500) e++} END{r=100*e/n; printf "%.2f %s", r, (r > 0.10 ? "BREACH" : "OK")}' /opt/prodbreak/logs/access.log)"
read -r RATE VERDICT <<< "$ANS"
if awk -v a="$RATE" -v b="$EXP_RATE" 'BEGIN{d=a-b; if(d<0)d=-d; exit !(d<=0.011)}' && [ "$VERDICT" = "$EXP_VERDICT" ]; then exit 0; fi
NAIVE=$(awk '{n++; if($5>=500) e++} END{printf "%.2f", 100*e/n}' /opt/prodbreak/logs/access.log)
echo "Your answer: '$ANS'. Hint: the naive all-lines rate is $NAIVE%. Is that the number the SLO is defined on? (Only /api/ requests; only 5xx.)"
exit 1
