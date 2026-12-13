# Arabic (Egyptian) narration for Lab 11, one list of sentences per beat (same order as script.BEATS).
import re
AR = [
 # 0 intro
 ["الdeploys بتنجح، بس المستخدمين بيشوفوا errors وقت الrollout. إيه اللي غلط، وتصلّحه إزاي؟",
  "ده سؤال الinterview اللي ورا لاب إحداشر.",
  "في الفيديو ده هنحل الأربع incidents اللي في الlab، بالأوامر الحقيقية والoutput الحقيقي."],
 # 1 concept 1
 ["الzero-downtime deploys هي تلات وعود. متقتلش request لسه شغّالة. متبعتش traffic لversion مش جاهزة. ومتقطعش الconnections لما بتغيّر الproxy.",
  "لو كسرت واحد منهم، هتطلع errors مبتظهرش إلا وقت الdeploy."],
 # 2 concept 2
 ["الترتيب مهم: شغّل الversion الجديدة، استنّى لحد ما تبقى healthy، غيّر الproxy بreload هادي، وبعدين وقّف القديمة بSIGTERM وسيبها تخلّص.",
  "SIGTERM معناها: خلّص وامشي. وSIGKILL معناها: الkernel بيشيل الprocess فوراً.",
  "اللاب فيه deploy script صغير blue green ورا nginx، وكل incident بيكسر خطوة منه."],
 # 3 case1 ticket
 ["الincident الأول. في كل deploy، شوية عملاء كانت الorders بتاعتهم بتتعالج في اللحظة دي بياخدوا five oh two. الorders اللي بعد الdeploy سليمة.",
  "الengineering بيقولوا: التطبيق بيتعامل مع SIGTERM، أنا اللي كتبته.",
  "الdeploy ميقطعش request لسه بتتخدّم."],
 # 4
 ["اعمل reproduce. ابدأ request بتاخد تلات ثواني، واعمل deploy لversion جديدة وهي شغّالة، والslow request بتاخد five oh two."],
 # 5
 ["طيب الscript بيوقّف الversion القديمة إزاي؟ kill dash nine. الSIGKILL مبتتمسكش، فالhandler بتاع SIGTERM عمره ما بيشتغل."],
 # 6
 ["الlog بتاع التطبيق القديم بيأكد. كلمة draining ظهرت صفر مرات. الhandler موجود، ومحدش ندهه."],
 # 7
 ["صلّحها. ابعت SIGTERM، وبعدين استنّى في loop لحد ما الprocess القديمة تختفي.",
  "في الproduction، ضيف grace period، وبعدها بس اعمل escalate لSIGKILL."],
 # 8
 ["شغّل نفس الtest تاني. الslow request بتكمل بtwo hundred، والlog بتاع التطبيق القديم بيبيّن إنه استلم SIGTERM، وفضّى اللي عنده، وخرج."],
 # 9 case2 ticket
 ["الincident التاني. الdeploy بتاع الversion أربعة فشل الصبح: never became healthy. محدش غيّر التطبيق بين version تلاتة وأربعة. والops بيقولوا إن خطوة الstop دايماً بتقول إنها نجحت.",
  "خلّي الdeploy يشتغل، وتأكد إن نسخة واحدة بس من التطبيق شغّالة بعده."],
 # 10
 ["شغّل الdeploy. بيفشل، والversion القديمة فاضلة live. ده سلوك آمن، فالسؤال: ليه version أربعة مش healthy؟"],
 # 11
 ["بص على الport اللي version أربعة عايزاه. فيه حاجة بترد عليه، وبتقول ok v two. وss بيبيّن اتنين python بيسمعوا، واحدة على كل port. نسخة قديمة لسه ماسكة الport."],
 # 12
 ["الprocess tree بيوريك السبب. واحدة من الpython ابن لwrapper اسمه run app، والتانية اتعمل لها reparent لPID واحد. يعني اتسرّبت."],
 # 13
 ["والسبب هنا. آخر سطر في الwrapper بيشغّل python من غير exec. الpid file فيه PID الwrapper، فالSIGTERM بتقتل الshell، والتطبيق الحقيقي عمره ما بيستلمها."],
 # 14
 ["الحل على تلات أجزاء. ضيف exec، عشان الwrapper يبقى هو التطبيق. اقتل النسخة المتسرّبة على port تسعة آلاف واتنين. واعمل deploy تاني. اشتغل."],
 # 15
 ["مسحة أخيرة: وقّف اللي فاضل من الslot اللي فاتت، لأنها لسه بالwrapper القديم. دلوقتي pgrep بيعدّ نسخة واحدة بالظبط.",
  "افتكر: الsignal بتروح لPID واحد، والwrapper اللي مفيهوش exec بيبلعها."],
 # 16 case3 ticket
 ["الincident التالت. لمدة كام ثانية بعد كل deploy، مجموعة مستخدمين بتاخد five oh two، وبعدين كل حاجة تبقى تمام. الversion الجديدة بتحتاج حوالي تلات ثواني تسخّن، والdeploy script فيه pause اتضافت عشان تدّيها وقت.",
  "الversion بتاعة الشهر اللي فات كانت بتشتغل في مية ملّي ثانية، فكان شغّال.",
  "ممنوع ولا response غير two hundred وقت ما الtraffic ماشي."],
 # 17
 ["ابعت عشر requests في الثانية وانت بتعمل deploy. two hundreds، وبعدين سلسلة five oh two بعد الswitch على طول، وبعدين two hundreds تاني."],
 # 18
 ["الscript بيعمل إيه بين الstart والswitch؟ sleep نص ثانية. تخمين ثابت، مش check."],
 # 19
 ["والnginx بيأكد. Connection refused: بعت الtraffic لport مفيش حاجة بتسمع عليه لسه."],
 # 20
 ["استبدل الsleep بreadiness gate: اعمل poll لhealth endpoint بتاع الversion الجديدة لحد ما تقول ok ومعاها رقم الversion الصح."],
 # 21
 ["نفس الtraffic، ونفس الdeploy، وكل response بtwo hundred. الswitch بيحصل بس لما الversion الجديدة تبقى جاهزة. الreadiness مش زي إن الprocess موجودة."],
 # 22 case4 ticket
 ["الincident الرابع. جهة التطبيق دلوقتي نضيفة: الversions الجديدة بتستنّى الreadiness، والقديمة بتفضّي اللي عندها. بس الrequests الطويلة لسه بتتكسر وقت الdeploy. الlogs بتاعة التطبيق مفيهاش حاجة غلط.",
  "التطبيق بيخلّص الشغل، وبعدين ملقاش حد يديله الإجابة."],
 # 23
 ["شغّل الslow request وسط deploy. المرة دي الstatus هو zero zero zero: الcurl مخدش إجابة خالص، الconnection اتقطعت."],
 # 24
 ["بص الscript بيغيّر الnginx إزاي. بيوقّف الnginx، ويستنّى نص ثانية، ويشغّله تاني. الstop السريع بيقفل كل connection شغّالة."],
 # 25
 ["الlog بتاع التطبيق القديم فيه النص التاني من الحكاية. هو فضّى اللي عنده صح، بس كتابة الإجابة فشلت بbroken pipe، لأن الclient اللي على الناحية التانية كان مشي."],
 # 26
 ["استبدل الstop والstart بnginx dash s reload. الreload بيشغّل workers جديدة بالconfig الجديد، وبيسيب الworkers القديمة تخلّص requests بتاعتها قبل ما تخرج."],
 # 27
 ["شغّله تاني. الslow request رجعت بtwo hundred. افتكر: الrestart بيقطع الconnections، والreload لأ."],
 # 28 recap
 ["فنلخّص: الzero-downtime deploy بيحافظ على تلات وعود. وقّف الversion القديمة بSIGTERM واستنّى، مش بkill dash nine.",
  "اتأكد إن الsignal بتوصل للتطبيق الحقيقي، بexec في الwrapper.",
  "حوّل الtraffic بس لما الversion الجديدة تبقى healthy. وعمل reload للproxy، مش restart.",
  "اللاب الجاي: find the five xx spike."],
]
def spoken(s): return re.sub(r"\{([^|}]*)\|([^}]*)\}", r"\2", s)
def shown(s):  return re.sub(r"\{([^|}]*)\|([^}]*)\}", r"\1", s)
