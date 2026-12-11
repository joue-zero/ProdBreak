#!/bin/bash
sed -i 's/^BIND=.*/BIND=0.0.0.0/' /opt/prodbreak/c3/app.conf
/opt/prodbreak/bin/run-c3.sh >/dev/null
