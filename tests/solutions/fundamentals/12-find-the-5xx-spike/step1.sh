#!/bin/bash
awk '$5>=500 {print $3, $4, $5}' /opt/prodbreak/logs/access.log | sed -E 's#/[0-9]+#/:id#g' | sort | uniq -c | sort -rn | head -n 1 | awk '{print $2, $3, $4}' > /opt/prodbreak/answer.txt
