#!/bin/bash
PID=$(ss -ltnp 'sport = :8080' | grep -o 'pid=[0-9]*' | head -n1 | cut -d= -f2)
kill $PID
