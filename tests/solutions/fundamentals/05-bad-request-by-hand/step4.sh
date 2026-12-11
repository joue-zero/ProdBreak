#!/bin/bash
sed -i 's/^LEN=100/LEN=${#BODY}/' /opt/prodbreak/post-client.sh
