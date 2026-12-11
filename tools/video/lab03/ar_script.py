# Arabic (Egyptian) narration for Lab 03, one list of sentences per beat (same order as script.BEATS).
# Syntax: {shown|spoken} -> caption shows the first, the voice reads the second.
AR = [
 # 0 intro
 ["في سيرفيس على Linux بتقع كل شوية، أو مش بتقوم أصلاً. وإنت المطلوب منك تشرح هتحقّق إزاي.",
  "ده سؤال الinterview اللي ورا لاب تلاتة.",
  "في الفيديو ده هنحل الأربع incidents اللي في الlab، بالأوامر الحقيقية والoutput الحقيقي."],
 # 1 codes
 ["أول حاجة، فكرة واحدة: الexit code ده تشخيص ببلاش.",
  "صفر يعني نجاح.",
  "واحد أو اتنين يعني الprogram نفسه طلّع error، فاقرا الlog بتاعه.",
  "مية وستة وعشرين يعني الملف لقيناه بس مينفعش يتنفّذ.",
  "مية وسبعة وعشرين يعني not found.",
  "ومية وتمانية وعشرين زائد N يعني اتقتل بsignal رقم N.",
  "يعني مية وسبعة وتلاتين هو {SIGKILL|سيج كيل}، وغالباً ده الout of memory killer."],
 # 2 ladder
 ["بعد كده اسأل أربع أسئلة بالترتيب.",
  "هل هو شغّال؟ مات إزاي؟ إيه الlimits بتاعته؟ وإيه اللي ماسكه مفتوح؟",
  "وكل incident في اللاب ده على درجة مختلفة من السلّم ده."],
 # 3 case1 ticket
 ["الincident الأول. حد عدّل start script على لاب توب Windows، ونسخه على السيرفر.",
  "الsupervisor بيعيد تشغيل الخدمة كل ثانيتين، وهي عمرها ما بتقوم.",
  "وكود التطبيق نفسه ماتغيّرش."],
 # 4
 ["أول سؤال: هي بتموت إزاي؟",
  "الsupervisor log بيقول exit code مية وسبعة وعشرين، مرة ورا مرة. يعني command not found."],
 # 5
 ["واللog بتاع الخدمة نفسها بيقول: cannot execute، required file not found.",
  "بس الملف موجود قدامنا! يبقى إيه الناقص؟",
  "الinterpreter المكتوب في أول سطر."],
 # 6
 ["اعرض الحروف المخفية بالأمر {cat -A|cat dash capital A}.",
  "كل سطر بيخلص بـ{$M^|caret M dollar}.",
  "ودي carriage return بتاعة Windows.",
  "الkernel بيقرا أول سطر على إنه {/bin/bash|slash bin slash bash}، زائد carriage return، وبيدوّر على interpreter بالاسم ده بالظبط.",
  "ومفيش."],
 # 7
 ["والأمر file بيأكّد نفس الكلام: with CRLF line terminators."],
 # 8
 ["شيل الcarriage returns بالأمر sed، واستنى الrestart الجاي للsupervisor، والخدمة هتردّ.",
  "وعشان ده ما يتكررش، ضيف قاعدة gitattributes بتجبر الshell scripts تبقى بنهاية سطر LF."],
 # 9 case2 ticket
 ["الincident التاني. الrelease v2 اتنشر من ساعة.",
  "الsupervisor بيقول إنها بتقع، ومع كده curl لسه بيرجّع ردّ، وده مش v2."],
 # 10
 ["الexit code المرة دي واحد.",
  "يعني الprogram نفسه طلّع error، فنقرا الlog بتاعه."],
 # 11
 ["الtraceback بيخلص بـ: Address already in use.",
  "يعني النسخة الجديدة سليمة، بس مش قادرة تعمل bind للport بتاعها."],
 # 12
 ["وبص مين اللي بيردّ على بورت {8080|تمانية آلاف وتمانين}: الrelease القديمة v1."],
 # 13
 ["مين ماسك البورت؟ الأمر {ss|S S} مع الflags: l وt وn وp.",
  "وبنلاقي python process هو اللي ماسكه."],
 # 14
 ["والأمر ps بيقول إنها سكريبت orders v1 القديم، اتشغّل من الdeploy اللي فات، وماحدش وقّفه."],
 # 15
 ["وقّفه بالprocess ID بتاعه بأمر kill عادي، اللي بيبعت {SIGTERM|سيج ترم}.",
  "ماتستخدمش {pkill python|P kill python} أبداً.",
  "الsupervisor هيشغّل v2 في المحاولة الجاية، وcurl دلوقتي بيقول v2."],
 # 16 case3 ticket
 ["الincident التالت. مع الtraffic العادي كله تمام.",
  "وقت الزحمة الصبح الclients بيعملوا timeout، بس الprocess شغّالة، والCPU واطي، ومفيش restarts.",
  "حوالي مية client بيتصلوا في نفس الوقت."],
 # 17
 ["نعيد المشكلة بمية request بالتوازي.",
  "اتنين وسبعين بس بينجحوا.",
  "وتمانية وعشرين بيرجعوا بstatus {000|تلات أصفار}، يعني مفيش response خالص."],
 # 18
 ["واللog بيقول: accept failed، too many open files.",
  "وكل client connection هو file descriptor."],
 # 19
 ["اسأل الprocess عن الlimits بتاعتها، في {/proc/PID/limits|proc، PID، limits}.",
  "Max open files: أربعين."],
 # 20
 ["وهي أصلاً ماسكة اتنين وتلاتين descriptor، ومية client بيحاولوا يتصلوا."],
 # 21
 ["الحد ده جاي من launcher script: {ulimit -n 40|ulimit dash n أربعين}."],
 # 22
 ["ارفعه، وبعدين اعمل restart للprocess، لأن الlimits بتتوارث وقت ما الprocess بتبدأ.",
  "تعديل الملف لوحده مش كفاية.",
  "الprocess الجديدة بتظهر {4096|أربعة آلاف وستة وتسعين}."],
 # 23
 ["نفس الload تاني: مية من مية."],
 # 24 case4 ticket
 ["الincident الرابع. الorders بتفشل برسالة: no space left on device.",
  "زميلك مسح ملف الtrace الكبير فعلاً، بس {df|D F} لسه بيقول full، و{du|D U} بيقول فاضي.",
  "وهو فاكر إن {df|D F} بيكدّب."],
 # 25
 ["ده الفشل: تسجيل الorder بيرجّع {500|فايف هندرد}: no space left on device."],
 # 26
 ["{df|D F} بيقول مية في المية مستخدم."],
 # 27
 ["و{du|D U} بيقول صفر.",
  "والاتنين بيقولوا الحقيقة.",
  "{du|D U} بيجمع الملفات اللي يقدر يلاقيها في الdirectories.",
  "أما {df|D F} فبيسأل الfilesystem كام block مستخدم."],
 # 28
 ["الملف المحذوف بيفضل ماسك الblocks بتاعته لحد ما آخر process تقفله.",
  "والأمر {lsof|L S O F} مع {+L1|plus L one} بيعرض الملفات المفتوحة اللي عدد الlinks بتاعها صفر.",
  "وده هو: {trace.log|trace dot log}، محذوف، تمانية ميجا، ومفتوح بواسطة python process."],
 # 29
 ["وقّف الtracer اللي فاضل، والمساحة بترجع فوراً."],
 # 30
 ["الorders اشتغلت تاني.",
  "ولو لازم تسيب الprocess شغّالة، اعمل truncate للملف من خلال {/proc/PID/fd|proc، PID، fd} بدل ما تمسحه.",
  "وفي الlogs، اعمل truncate بدل rm طول ما فيه writer شغّال."],
 # 31 recap
 ["نلخّص السلّم. هل هو شغّال؟ مات إزاي: الexit code والlog. إيه الlimits؟ وإيه اللي ماسكه مفتوح؟",
  "وفي الinterview: ببدأ بإنه شغّال ولا لأ، ومات إزاي.",
  "مية وستة وعشرين مشكلة صلاحيات، ومية وسبعة وعشرين interpreter أو binary ناقص، ومية وتمانية وعشرين زائد N يعني signal.",
  "ولو شغّال بس بيتصرف غلط، بشوف الlimits والopen files في proc.",
  "الlab الجاي: refused أو timed out أو reset."],
]
import re
def spoken(s): return re.sub(r"\{([^|}]*)\|([^}]*)\}", r"\2", s)
def shown(s):  return re.sub(r"\{([^|}]*)\|([^}]*)\}", r"\1", s)
