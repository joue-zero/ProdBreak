sed -i 's/^CLOSE_CONNECTIONS=.*/CLOSE_CONNECTIONS=true/' /opt/prodbreak/loans.conf
loans-ctl restart
Y=$(date -d yesterday +%F)
/opt/prodbreak/bin/extract_atm.sh --date $Y --mode overwrite
/opt/prodbreak/bin/load_atm.sh --date $Y --mode overwrite
