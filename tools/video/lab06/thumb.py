import sys; sys.argv=[sys.argv[0]]
src=open('/home/claude/video/thumb.py').read().split("T=[")[0]
exec(src)
T=[("$ ","curl -si :8080 | head -n 1",FG),("  ","HTTP/1.1 502 Bad Gateway",RED),("$ ","tail -n 1 nginx-error.log",FG)]
make("/tmp/thumb/lab06_en.png","06",["Bad gateway,","502"],"Refused, invalid or dropped? Find out in one log",term=T)
make("/tmp/thumb/lab06_ar.png","06",["بوابة بايظة،","٥٠٢"],"٤ حالات، وكل واحدة بتتحل بأمر",ar=True,term=T)
