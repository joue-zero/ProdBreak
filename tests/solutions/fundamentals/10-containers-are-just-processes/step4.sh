#!/bin/bash
echo '/opt/prodbreak/c4/volume:/data' >> /opt/prodbreak/c4/volumes.conf
/opt/prodbreak/bin/c4.sh restart >/dev/null 2>&1
