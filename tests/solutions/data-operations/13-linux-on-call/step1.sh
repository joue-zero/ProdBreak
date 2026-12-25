sed -i 's/^0 9 /0 21 /' /etc/cron.d/nilebank-backup
pkill -f backup_exports.sh
pkill -f 'of=/dev/null bs=4M'
exit 0
