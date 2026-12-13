import sys; sys.argv=[sys.argv[0]]
src=open('/home/claude/video/thumb.py').read().split("T=[")[0]
exec(src)
T=[("$ ","sed -E 's#/[0-9]+#/:id#g' | sort | uniq -c",FG),("  ","533 GET /api/orders/:id 502",RED),("$ ","cat answer.txt",FG)]
make("/tmp/thumb/lab12_en.png","12",["Find the","5xx spike"],"Route, time, instance, SLO",term=T)
make("/tmp/thumb/lab12_ar.png","12",["دوّر على","الـ 5xx spike"],"٤ حالات، وكل واحدة بتتحل بأمر",ar=True,term=T)
