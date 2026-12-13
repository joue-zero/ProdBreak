import sys; sys.argv=[sys.argv[0]]
src=open('/home/claude/video/thumb.py').read().split("T=[")[0]
exec(src)
T=[("$ ","bash legacy-client.sh",FG),("  ","HTTP/1.1 400 Bad Request",RED),("$ ","curl -sv :8080/orders | grep Host",FG)]
make("/tmp/thumb/lab05_en.png","05",["Bad request,","by hand"],"4 ways HTTP breaks, found with raw bytes",term=T)
make("/tmp/thumb/lab05_ar.png","05",["طلب غلط،","بإيدك"],"٤ حالات، وكل واحدة بتتحل بأمر",ar=True,term=T)
