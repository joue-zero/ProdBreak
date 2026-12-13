import sys; sys.argv=[sys.argv[0]]
src=open('/home/claude/video/thumb.py').read().split("T=[")[0]
exec(src)
T=[("$ ","curl -si :8080 | head -n 1",FG),("  ","HTTP/1.1 503 Service Unavailable",RED),("$ ","grep 'is DOWN' haproxy.log",FG)]
make("/tmp/thumb/lab07_en.png","07",["Service","unavailable, 503"],"Who decided to say no? Find the decider",term=T)
make("/tmp/thumb/lab07_ar.png","07",["الخدمة واقفة،","٥٠٣"],"٤ حالات، وكل واحدة بتتحل بأمر",ar=True,term=T)
