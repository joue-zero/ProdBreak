#!/bin/bash
iptables -S INPUT | grep -- '--dport 8080' | sed 's/^-A/-D/' | while read -r r; do iptables $r; done
