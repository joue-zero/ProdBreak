### Incident Ticket #1004
Every time the `orders` container is restarted (a deploy, a node reboot, a crash) the list of processed orders in `/data/orders.txt` is empty again. The application is working: it writes the file correctly. The `c4.sh` runtime builds the container's filesystem from a read-only image plus a fresh writable layer, and supports volumes through `/opt/prodbreak/c4/volumes.conf`.

**Goal:** an order written to `/data/orders.txt` inside the container must still be there after `c4.sh restart`. Check places an order, restarts the container, and reads the file back.

<details>
<summary>Hint 1: Reproduce, and find where the file really lives</summary>
<pre><code>cd /opt/prodbreak
bin/c4.sh exec 'echo order-1001 >> /data/orders.txt'
bin/c4.sh exec 'cat /data/orders.txt'
ls -R c4/upper | head
bin/c4.sh restart
bin/c4.sh exec 'cat /data/orders.txt'; echo "after restart exit=$?"
cat c4/volumes.conf; mount | grep pb-c4</code></pre>
On the host, which directory physically holds the order file before the restart? What happens to that directory when the container restarts?
</details>

<details>
<summary>Hint 2: Root cause</summary>
The container's filesystem is an <b>overlay</b>: the image is the read-only lower layer, and everything the container writes lands in a fresh <i>upper</i> (writable) layer. Before the restart the order file is physically at <code>c4/upper/data/orders.txt</code>. <code>c4.sh start</code> deletes and recreates the upper layer for every new container, so a restart discards it. <code>volumes.conf</code> is empty, so nothing is mounted over <code>/data</code> to hold state outside the container's lifetime.
</details>

<details>
<summary>Solution</summary>
Mount a host directory at <code>/data</code> as a volume, then restart so the mount takes effect:
<pre><code>echo '/opt/prodbreak/c4/volume:/data' >> /opt/prodbreak/c4/volumes.conf
/opt/prodbreak/bin/c4.sh restart
/opt/prodbreak/bin/c4.sh exec 'echo order-1001 >> /data/orders.txt'
/opt/prodbreak/bin/c4.sh restart
/opt/prodbreak/bin/c4.sh exec 'cat /data/orders.txt'
ls /opt/prodbreak/c4/volume</code></pre>
This is <code>docker run -v /host/dir:/data</code>. In Kubernetes: <code>emptyDir</code> survives container restarts but not the pod, while a PersistentVolumeClaim survives both.
</details>
