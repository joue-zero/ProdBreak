sed -i 's#,/opt/prodbreak/disks/dn3-b##' /opt/prodbreak/conf-dn3/hdfs-site.xml
dn-ctl start dn3
sleep 10
