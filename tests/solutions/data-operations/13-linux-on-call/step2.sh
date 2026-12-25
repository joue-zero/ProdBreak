sed -i 's/^LOG_LEVEL=.*/LOG_LEVEL=INFO/' /opt/prodbreak/gateway.conf
sleep 3
PID=$(pgrep -f gateway.py | head -1)
FD=$(ls -l /proc/$PID/fd | awk '/deleted/ {print $9}')
truncate -s 0 /proc/$PID/fd/$FD
