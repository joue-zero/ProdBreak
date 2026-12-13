import sys; sys.argv=[sys.argv[0]]
src=open('/home/claude/video/thumb.py').read().split("T=[")[0]
exec(src)
T=[("$ ","grep NSpid /proc/$(cat run/c1.pid)/status",FG),("  ","NSpid:  7883  1",RED),("$ ","bin/stop-c1.sh",FG)]
make("/tmp/thumb/lab10_en.png","10",["Containers are","just processes"],"PID 1, filesystem, network, storage",term=T)
make("/tmp/thumb/lab10_ar.png","10",["الـ Containers","هي processes وبس"],"٤ حالات، وكل واحدة بتتحل بأمر",ar=True,term=T)
