#!/bin/bash
sed -i 's/^PAYMENT_API_KEY=/PAYMENTS_API_KEY=/' /opt/prodbreak/app.env
/opt/prodbreak/restart-app.sh
