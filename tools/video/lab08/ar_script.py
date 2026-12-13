# Arabic (Egyptian) narration for Lab 08, one list of sentences per beat (same order as script.BEATS).
import re
AR = [
 # 0 intro
 ["المستخدمين بياخدوا five oh four Gateway Timeout، بس التطبيق شكله سليم. اشرح لي هتعمل troubleshooting إزاي.",
  "ده سؤال الinterview اللي ورا لاب تمانية.",
  "في الفيديو ده هنحل الأربع incidents اللي في الlab، بالأوامر الحقيقية والoutput الحقيقي."],
 # 1 concept 1
 ["الfive oh four هي العضو التالت في العيلة، والأكتر اللي بيتفهم غلط.",
  "الfive oh two معناها إجابة مكسورة. والfive oh three معناها مفيش مكان تبعت له الrequest.",
  "والfive oh four معناها إن stopwatch رنّت: حد صبره خلص."],
 # 2 concept 2
 ["فالأسئلة هي: أنهي timer رنّ، وكان مستني قد إيه، والطرف التاني كان بيعمل إيه في الوقت ده؟",
  "قارن الوقت عن طريق الproxy بالوقت على التطبيق مباشرة.",
  "الtimeout في الغالب عَرَض، والسبب بيبقى خطوة أبعد."],
 # 3 case1 ticket
 ["الincident الأول. المستخدمين اللي بينادوا على الreport endpoint بياخدوا five oh four بعد حوالي ثانيتين.",
  "التطبيق شغّال، ومفيش errors، والlog بتاعه بيقول إن الrequests رجّعت two hundred.",
  "الreport بطيء فعلاً، فمينفعش تخليه أسرع."],
 # 4
 ["قيس الوقت بالطريقتين. من الproxy: five oh four، في ثانيتين. مباشرة من التطبيق: two hundred، في أربع ثواني.",
  "التطبيق فعلاً بياخد أربع ثواني، والproxy بيستسلم عند ثانيتين بالظبط."],
 # 5
 ["الerror log بتاعة nginx: upstream timed out، وهو بيقرا الresponse header.",
  "هو استنّى رد التطبيق، والtimer بتاعه خلص."],
 # 6
 ["والlog بتاع التطبيق نفسه بيقول two hundred بمنتهى الهدوء. هو خلّص الشغل، لclient كان مشي من بدري."],
 # 7
 ["الconfig: proxy read timeout، ثانيتين. أقصر من الlatency الحقيقية للendpoint."],
 # 8
 ["ارفعها لعشر ثواني، فوق الlatency الحقيقية، واعمل reload، والreport يرجع بtwo hundred."],
 # 9 case2 ticket
 ["الincident التاني. five oh four متقطعة على الfast endpoint، اللي المفروض يرد فوراً.",
  "الreport endpoint بطيء بالتصميم، وفيه job بتشتغل بالليل بتضرب عليه باستمرار، مباشرة على التطبيق.",
  "المرة اللي فاتت حد رفع الproxy timeout لتلاتين ثانية: الfive oh four وقفت، بس الموقع كله بقى تقيل.",
  "والfast endpoint لازم يرد بسرعة، والbatch job شغّالة."],
 # 10
 ["عن طريق الproxy، الfast endpoint أغلب الوقت بيرد فوراً، بس أحياناً بياخد ثانية، وrequest واحدة أخدت five oh four بعد ثانيتين."],
 # 11
 ["nginx سجّل نفس الtimeout. لاحظ إن الrequest دي على slash، الendpoint السريع."],
 # 12
 ["دلوقتي مباشرة على التطبيق. endpoint المفروض ياخد milli second أحياناً بياخد تلات ثواني.",
  "التطبيق مش بايظ. هو مشغول بالjob البطيئة، والrequests دي واقفة في الطابور."],
 # 13
 ["ملف الsettings بيقول WORKERS بواحد. التطبيق بيعالج request واحدة في المرة: طريق بحارة واحدة وقدامه عربية تقيلة.",
  "رفع الproxy timeout هيخلّي الناس تستنّى أكتر في الطابور وبس."],
 # 14
 ["اديله concurrency: تمانية workers، واعمل restart، والfast endpoint يرد في حوالي milli second، حتى والbatch job شغّالة."],
 # 15 case3 ticket
 ["الincident التالت. الexport endpoint بيرجّع five oh four بعد حوالي تلات ثواني.",
  "فريق الplatform بيحلف: الtimeout بتاع الedge proxy كريم، ستين ثانية، فمستحيل نكون إحنا.",
  "فيه طبقتين nginx قدام التطبيق: edge وgateway. والexport بياخد فعلاً حوالي خمس ثواني."],
 # 16
 ["قيس كل طبقة. الedge والgateway الاتنين بيرجّعوا five oh four بعد تلات ثواني. والتطبيق، مباشرة، بيرجّع two hundred بعد خمسة."],
 # 17
 ["الaccess log بتاع الedge: upstream status بfive oh four.",
  "الedge خد five oh four من الgateway وبس مرّرها. هو الرسول، مش المتهم."],
 # 18
 ["الtimeouts جنب بعض: edge ستين ثانية، gateway تلاتة.",
  "الtimer بتاع الgateway هو اللي رنّ، لأن التطبيق محتاج خمسة. الستين بتوع الedge ما فرقوش."],
 # 19
 ["ارفع الgateway فوق وقت شغل التطبيق، وخليه تحت الedge: تلاتين ثانية. دلوقتي الexport بينجح.",
  "القاعدة: شغل التطبيق، وبعدين الgateway، وبعدين الedge، بترتيب تصاعدي."],
 # 20 case4 ticket
 ["الincident الرابع. الorders endpoint بيرجّع five oh four بعد خمس ثواني، وكمان لما تكلّم التطبيق مباشرة: بيعلّق وبس.",
  "التطبيق سليم والCPU فاضي. وعملية الdatabase شغّالة، والlog بتاع التطبيق بيقول إنه بدأ query وما خلّصهاش.",
  "صلّحها من غير restart للتطبيق ولا للdatabase."],
 # 21
 ["five oh four بعد خمس ثواني، زي ما اتقال."],
 # 22
 ["الlog بتاع التطبيق: querying db، وبعدين مفيش حاجة. هو مستني الdatabase، ومعندوش timeout خاص بيه."],
 # 23
 ["الlog بتاع الdatabase بيقولك مين المسؤول: session ماسكة الlock. خد الsource port من السطر ده."],
 # 24
 ["اعرف أنهي process ماسكة الطرف التاني من الconnection دي، بss dash tnp. process python، ومعاها process ID."],
 # 25
 ["بص على الprocess دي. دي migration script. فتحت transaction، وخدت lock، وعمرها ما خلّصت."],
 # 26
 ["اقتل الmigration العالقة. الdatabase بتفك الlock لما الsession تتقفل، والqueries المتراصة تشتغل، والorders ترجع.",
  "من غير restart للتطبيق ولا للdatabase."],
 # 27 recap
 ["فنلخّص: five oh four. stopwatch رنّت، فاسأل أنهي واحدة.",
  "timer الproxy أقصر من الشغل الحقيقي: ارفعه فوق الشغل. تطبيق مشبّع بworker واحد: زوّد الconcurrency.",
  "stack من الtimeouts: رتّبهم التطبيق، وبعدين الgateway، وبعدين الedge. وdependency عالقة: دوّر مين ماسك الlock.",
  "اللاب الجاي: internal server error، five hundred."],
]
def spoken(s): return re.sub(r"\{([^|}]*)\|([^}]*)\}", r"\2", s)
def shown(s):  return re.sub(r"\{([^|}]*)\|([^}]*)\}", r"\1", s)
