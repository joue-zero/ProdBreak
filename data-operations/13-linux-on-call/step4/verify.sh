#!/bin/bash
RESP=$(ip netns exec branch curl -k -s --max-time 4 https://reports.nilebank.example:8443/)
[[ "$RESP" == *"reports: 200 OK"* ]] || { echo "From the branch the page still does not open (got: '$RESP')."; exit 1; }
if [ "$(ip netns exec branch curl -s --max-time 3 http://10.77.0.1:9990/)" = "admin console" ]; then
  echo "The page opens, but the branch can now reach the admin console on 9990 too. Open only what is needed."; exit 1
fi
iptables -S INPUT | grep -q 'PB-IN' || { echo "The firewall chain is not in use any more. Keep the firewall on."; exit 1; }
