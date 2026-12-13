import sys; sys.argv=[sys.argv[0]]
src=open('/home/claude/video/thumb.py').read().split("T=[")[0]
exec(src)
T=[("$ ","grep Error logs/app.log | tail -n 1",FG),("  ","KeyError: 'PAYMENTS_API_KEY'",RED),("$ ","cat app.env",FG)]
make("/tmp/thumb/lab09_en.png","09",["Internal server","error, 500"],"The app said no. Read its last line",term=T)
make("/tmp/thumb/lab09_ar.png","09",["خطأ داخلي","في السيرفر، ٥٠٠"],"٤ حالات، وكل واحدة بتتحل بأمر",ar=True,term=T)
