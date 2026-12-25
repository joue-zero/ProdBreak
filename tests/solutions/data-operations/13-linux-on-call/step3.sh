sed -i 's/^    rows = f.readlines()$/    pass/; s/^for row in rows:/for row in open("\/opt\/prodbreak\/customers.csv"):/' /opt/prodbreak/load_customers.py
/opt/prodbreak/bin/api-ctl start
