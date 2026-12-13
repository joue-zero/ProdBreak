import sys; sys.argv=[sys.argv[0]]
src=open('/home/claude/video/thumb.py').read().split("T=[")[0]
exec(src)
T=[("$ ","curl -w '%{time_total}' :8080/report",FG),("  ","504 in 2.003s",RED),("$ ","curl :3000/report  # 4.0s",FG)]
make("/tmp/thumb/lab08_en.png","08",["Gateway","timeout, 504"],"Whose stopwatch ran out first?",term=T)
make("/tmp/thumb/lab08_ar.png","08",["مهلة البوابة،","٥٠٤"],"٤ حالات، وكل واحدة بتتحل بأمر",ar=True,term=T)
