#!/bin/bash
# Step backgrounds run asynchronously; hold the terminal until the incident is injected.
echo "Injecting incident, please wait..."
for _ in $(seq 1 300); do
  [ -f /tmp/pb-ready-step4 ] && { clear; echo "Incident loaded. You are on call. Good luck."; exit 0; }
  sleep 1
done
echo "Setup is taking too long. Restart the scenario and report an issue if it persists."
