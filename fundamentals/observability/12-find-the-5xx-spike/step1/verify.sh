#!/bin/bash
ANS=$(cat /opt/prodbreak/answer.txt 2>/dev/null | head -n1 | tr -s ' ')
if [ -z "$ANS" ]; then echo "No answer yet: write one line to /opt/prodbreak/answer.txt"; exit 1; fi
EXPECTED=$(awk '$5>=500 {print $3, $4, $5}' /opt/prodbreak/logs/access.log | sed -E 's#/[0-9]+#/:id#g' | sort | uniq -c | sort -rn | head -n 1 | awk '{print $2, $3, $4}')
if [ "$ANS" = "$EXPECTED" ]; then exit 0; fi
echo "Your answer: '$ANS'. Not the route with the most 5xx. Did you normalise the ids before grouping, and is the status the dominant one?"
exit 1
