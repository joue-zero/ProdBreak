su - sara -c "echo sara-lab-pass | kinit sara"
bank-dba -c "GRANT cards_analysts TO sara" -c "REVOKE loans_analysts FROM sara"
