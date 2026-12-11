### Incident Ticket #1002
A new image of the orders service fails immediately on start with `No such file or directory`. The team checked: `/app/server` is in the image and is executable. Someone suggests the volume mount is wrong; someone else wants to rebuild the image from scratch.

**Goal:** make `/opt/prodbreak/bin/run-c2.sh` print `orders-api: 200 OK`. The container's root filesystem is `/opt/prodbreak/c2/rootfs`. Don't change the entrypoint.

<details>
<summary>Hint 1: What does the error really refer to?</summary>
<pre><code>/opt/prodbreak/bin/run-c2.sh
ls -l /opt/prodbreak/c2/rootfs/app/server
find /opt/prodbreak/c2/rootfs | head -n 20
file /opt/prodbreak/c2/rootfs/app/server
ldd /opt/prodbreak/c2/rootfs/app/server</code></pre>
The file exists, so what is "not found"? Look at the <i>interpreter</i> in the <code>file</code> output and at the listing of the root filesystem.
</details>

<details>
<summary>Hint 2: Root cause</summary>
<code>file</code> says the binary is <i>dynamically linked</i> with interpreter <code>/lib64/ld-linux-x86-64.so.2</code>. To run any dynamic executable, the kernel first loads that interpreter, then the interpreter loads the shared libraries (<code>libc.so.6</code> ...). Inside the container's root there is <b>no <code>/lib64</code> at all</b>: the image has the program and nothing else. The kernel's error for "the interpreter doesn't exist" is the same <code>ENOENT</code> as for a missing file, which is why the message names the program that is actually present.
</details>

<details>
<summary>Solution</summary>
Put the loader and libraries into the image (the quick fix), or ship a statically linked binary (the better one). Copy what <code>ldd</code> lists, plus the loader:
<pre><code>R=/opt/prodbreak/c2/rootfs
ldd /usr/bin/printf        # note: the libraries the dynamic binary needs
for lib in $(ldd /usr/bin/printf | grep -o '/[^ ]*'); do
  mkdir -p $R$(dirname $lib); cp -L $lib $R$lib
done
/opt/prodbreak/bin/run-c2.sh</code></pre>
This is exactly why "FROM scratch" images need static binaries and why Alpine (musl) can't run glibc binaries: the loader and libc are part of the image's contract.
</details>
