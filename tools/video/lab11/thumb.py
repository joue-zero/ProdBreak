import sys; sys.argv=[sys.argv[0]]
src=open('/home/claude/video/thumb.py').read().split("T=[")[0]
exec(src)
T=[("$ ","curl -s -o /dev/null -w \"%{http_code}\" /slow &",FG),("$ ","bin/deploy.sh v2",FG),("  ","slow request: 502",RED)]
make("/tmp/thumb/lab11_en.png","11",["The deploy that","dropped users"],"SIGKILL, signals, readiness, proxy reload",term=T)
make("/tmp/thumb/lab11_ar.png","11",["الـ Deploy اللي","وقّع المستخدمين"],"٤ حالات، وكل واحدة بتتحل بأمر",ar=True,term=T)
