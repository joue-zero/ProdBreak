#!/bin/bash
R=/opt/prodbreak/c2/rootfs
for lib in $(ldd /usr/bin/printf | grep -o '/[^ ]*'); do
  mkdir -p $R$(dirname $lib); cp -L $lib $R$lib
done
