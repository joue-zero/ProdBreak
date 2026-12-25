yarn application -kill "$(yarn application -list 2>/dev/null | awk '/spark-shell/ {print $1}')"
sleep 25
