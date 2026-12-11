#!/bin/bash
echo "set server orders/app1 state ready" | socat stdio /opt/prodbreak/haproxy.sock
sleep 2
