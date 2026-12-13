# Arabic (Egyptian) narration for Lab 10, one list of sentences per beat (same order as script.BEATS).
import re
AR = [
 # 0 intro
 ["الcontainer هو إيه فعلاً؟ وليه أحياناً الcontainer بياخد عشر ثواني عشان يقف، أو بيشتغل من جوه ومش من برّه، أو بيضيّع الdata بتاعته لما يعمل restart؟",
  "ده سؤال الinterview اللي ورا لاب عشرة.",
  "في الفيديو ده هنحل الأربع incidents اللي في الlab، بالأوامر الحقيقية والoutput الحقيقي."],
 # 1 concept 1
 ["مفيش حاجة اسمها container جوه الLinux kernel. الcontainer هو process عادية، والkernel اتقاله يكدب عليها بتلات طرق:",
  "إيه الprocesses اللي تشوفها، وإيه الfilesystem اللي تشوفه، وإيه الnetwork اللي تشوفه."],
 # 2 concept 2
 ["فكل مشكلة في الcontainers هي مشكلة في واحدة من الحاجات دي. docker run هي unshare، زائد root filesystem، زائد cgroup. وdocker stop هي signal لPID واحد. والvolume هي bind mount.",
  "لو عرفت تعملهم بإيدك، هتعرف تعمل debug لأي runtime.",
  "اللاب ده بيستخدم runtime صغير معمول باليد من unshare وchroot وnetwork namespaces وoverlayfs."],
 # 3 case1 ticket
 ["الincident الأول. إيقاف الorders worker container بياخد الtimeout كله دايماً، والworker عمره ما بيلحق يفرّغ الorders اللي في الmemory، فبعد كل deploy شوية orders بتضيع.",
  "المطوّرين مُصرّين: الworker ده bash script عادي، والkill دايماً بتشتغل عليه.",
  "خليه يقف بشكل graceful في أقل من تلات ثواني."],
 # 4
 ["شغّل الcontainer وبص على الprocess ID بتاعه. N S pid بيطلّع رقمين: الhost PID، وواحد. جوه الnamespace بتاعه، الworker هو PID واحد."],
 # 5
 ["دلوقتي docker stop، اللي هي SIGTERM، وانتظار، وبعدين SIGKILL. استنّى الخمس ثواني كلهم، وبعدين قتله.",
  "والlog مفيهوش أي إشارة إن الworker استلم الsignal أصلاً."],
 # 6
 ["والسبب كده. الkernel مبيدّيش PID واحد أي default signal actions، فالsignal من برّه بتتتجاهل، إلا لو الprocess ركّبت handler.",
  "الentrypoint ده bash loop من غير trap خالص."],
 # 7
 ["ركّب SIGTERM handler: يكتب clean exit في الlog وبعدين يخرج. شغّله تاني، ووقّفه، فيقف graceful في حوالي ثانية، وفي الlog clean exit.",
  "في الimages الحقيقية، شغّل init زي tini كPID واحد، واستخدم exec عشان الshell ما يقعدش قدام التطبيق."],
 # 8 case2 ticket
 ["الincident التاني. image جديدة لorders service بتفشل فوراً عند البداية بالerror: no such file or directory.",
  "الفريق اتأكد: الserver binary موجود في الimage، وقابل للتنفيذ.",
  "واحد بيلوم الvolume mount، وواحد تاني عايز يبني الimage من الأول."],
 # 9
 ["شغّله. chroot مش قادر يشغّل الcommand: no such file or directory."],
 # 10
 ["الملف موجود، وقابل للتنفيذ. بس بص على اللي بيقوله أمر file: dynamically linked، وليه interpreter، الloader اللي في slash lib sixty four. ده الملف اللي مش لاقيه."],
 # 11
 ["بص على الroot filesystem بتاع الcontainer كله. البرنامج، ومفيش أي حاجة تانية. مفيش lib sixty four خالص."],
 # 12
 ["ldd بيورّيك البرنامج الdynamic محتاج إيه: libc، والloader. ولا واحد منهم موجود جوه الimage دي."],
 # 13
 ["انسخ الloader والlibraries جوه الroot filesystem، والserver يشتغل: two hundred OK. والحل الأحسن هو binary statically linked.",
  "ده سبب إن images من نوع from scratch محتاجة static binaries، وسبب إن Alpine مبتقدرش تشغّل glibc binaries."],
 # 14 case3 ticket
 ["الincident التالت. الorders container شغّال، وله network namespace خاص بيه، والIP بتاعه ten dot two hundred dot zero dot two، والhealth check بتاعه بينجح من جوه الcontainer.",
  "وكل حاجة تانية، الhost والcontainers التانية، بتاخد connection refused.",
  "فريق الplatform بيحقق في الnetwork وفي قاعدة firewall محتملة."],
 # 15
 ["من الhost: مفيش رد، وcurl exit code سبعة، يعني connection refused."],
 # 16
 ["من جوه الnamespace، نفس التطبيق ونفس الport: بيرد، exit zero. يبقى التطبيق شغّال، والكابل سليم."],
 # 17
 ["التطبيق سامع على إيه؟ جوه الnamespace، ss بيورّي one twenty seven dot zero dot zero dot one، port ثمانين ثمانين.",
  "الnetwork namespace ليه loopback خاص بيه، فالaddress ده ما يتوصلش له إلا من جوه الcontainer."],
 # 18
 ["والconfig بتأكد: BIND يساوي one twenty seven dot zero dot zero dot one."],
 # 19
 ["اعمل bind على كل الinterfaces، واعمل restart للتطبيق، والhost ياخد ردّه.",
  "في Kubernetes ده بيبان كreadiness probe بتنجح، والService بتاخد connection refused."],
 # 20 case4 ticket
 ["الincident الرابع. كل مرة الorders container بيعمل restart، deploy، أو reboot، أو crash، قائمة الorders المعالجة بتبقى فاضية تاني.",
  "التطبيق شغّال، وبيكتب الملف صح.",
  "الruntime بيبني الfilesystem من image للقراءة بس زائد writable layer جديدة، وبيدعم الvolumes من خلال ملف config."],
 # 21
 ["اكتب order في ملف الdata جوه الcontainer، واقراه تاني. شغّال."],
 # 22
 ["على الhost، الملف ده عايش فين فعلاً؟ في الwritable upper layer بتاعة الcontainer."],
 # 23
 ["اعمل restart للcontainer واقرا تاني. الملف راح. بدء container جديد بيمسح الwritable layer وبيعملها من جديد."],
 # 24
 ["ملف الvolumes config فاضي. مفيش حاجة متعمل لها mount من الhost."],
 # 25
 ["ضيف volume: directory على الhost عاملها mount على slash data. اعمل restart، واكتب order، واعمل restart تاني، واقراه. الorder عدّت.",
  "ده docker run dash v. في Kubernetes، الempty dir بتعدّي restart الcontainer بس مش الpod، لكن الpersistent volume claim بتعدّي الاتنين."],
 # 26 recap
 ["فنلخّص: الcontainer هو process وبس. PID واحد محتاج signal handler. الimage هي الfilesystem بتاع الcontainer كله، بالloader والlibraries.",
  "والnetwork namespace ليه loopback خاص بيه، فاعمل bind على كل الinterfaces.",
  "والwritable layer بتتمسح، فخلّي الdata بتاعتك على volume.",
  "اللاب الجاي: zero-downtime deploys."],
]
def spoken(s): return re.sub(r"\{([^|}]*)\|([^}]*)\}", r"\2", s)
def shown(s):  return re.sub(r"\{([^|}]*)\|([^}]*)\}", r"\1", s)
