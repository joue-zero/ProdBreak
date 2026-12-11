#!/bin/bash
ANS=$(cat /opt/prodbreak/answer.txt 2>/dev/null | head -n1 | tr -s ' ')
if [ -z "$ANS" ]; then echo "No answer yet: write 'HH:MM vX.Y' to /opt/prodbreak/answer.txt"; exit 1; fi
if [ "$ANS" = "10:41 v2.14" ]; then exit 0; fi
echo "Your answer: '$ANS'. Look for the minute where the rate jumps and never comes back down, and the deploy that finished just before it."
exit 1
