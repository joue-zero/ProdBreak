# Arabic (Egyptian) narration for Lab 09, one list of sentences per beat (same order as script.BEATS).
import re
AR = [
 # 0 intro
 ["المستخدمين بياخدوا five hundred Internal Server Error، بس الproxy والnetwork والprocess كلهم شكلهم سليم. هتلاقي السبب إزاي؟",
  "ده سؤال الinterview اللي ورا لاب تسعة.",
  "في الفيديو ده هنحل الأربع incidents اللي في الlab، بالأوامر الحقيقية والoutput الحقيقي."],
 # 1 concept 1
 ["كل الfive xx التانية في السلسلة دي كانت عن الطريق اللي بيوصّل للتطبيق. الfive hundred مختلفة.",
  "الproxy عمل شغله تمام: بعت الrequest، ورجّع رد سليم. فالlogs بتاعته مش هتفيدك كتير.",
  "التطبيق نفسه هو اللي قال لأ."],
 # 2 concept 2
 ["الstatus code مفيهوش تفاصيل، بالتصميم. التفاصيل في الlog بتاع التطبيق، غالباً على شكل stack trace.",
  "فالتحقيق هو: دوّر على الtraceback، واقرا آخر سطر فيه، وبعدين اسأل: إيه اللي اتغيّر؟",
  "تقريباً كل five hundred هي واحدة من خمس حاجات: configuration، أو dependency، أو permissions، أو الdata أو الschema، أو الcode نفسه."],
 # 3 case1 ticket
 ["الincident الأول. بعد الrelease بتاع النهارده على طول، الpay endpoint بيرجّع five hundred.",
  "الصفحة الرئيسية سليمة، وكل الendpoints التانية كمان.",
  "ملاحظات الrelease بتقول بس: عدّلنا الpayment client، ومفيش config changes مطلوبة."],
 # 4
 ["الأول، القاعدة الدهبية: نفس الfive hundred من الproxy ومن التطبيق مباشرة، يبقى المشكلة في التطبيق نفسه.",
  "وslash pay بس هو اللي بيفشل. الصفحة الرئيسية two hundred."],
 # 5
 ["دلوقتي الlog بتاع التطبيق، من تحت. آخر سطر في الtraceback هو اللي بيسمّي المشكلة: KeyError، PAYMENTS API KEY.",
  "variable الcode طلبه ومالقاهوش."],
 # 6
 ["قارن الاسم في الcode بالأسامي في ملف الenv. الcode بيطلب PAYMENTS، بالجمع. وملف الenv معرّف بس PAYMENT، بالمفرد: الاسم القديم.",
  "عبارة مفيش config changes مطلوبة كانت غلط.",
  "وبيفشل على slash pay بس، لأنه المسار الوحيد اللي بيقرا الvariable، وقت الrequest."],
 # 7
 ["صلّح الاسم في ملف الenv، واعمل restart للتطبيق، لأن الenvironment variables بتتقرا وقت بداية الprocess. والpay يرد payment ok."],
 # 8 case2 ticket
 ["الincident التاني. الorders endpoint بيرجّع five hundred، والصفحة الرئيسية شغّالة. وlogs بتاعة nginx نضيفة.",
  "الDBA بيقول: عملنا upgrade للdatabase إمبارح، وهي سليمة، أنا شايفها شغّالة.",
  "ماتلمسش الdatabase."],
 # 9
 ["five hundred على orders، وtwo hundred على الصفحة الرئيسية."],
 # 10
 ["وكمان الaccess log بتاع nginx شكله نضيف. هو استلم رد سليم من التطبيق، five hundred، ومرّره.",
  "عشان كده logs الproxy مش بتقول حاجة."],
 # 11
 ["الlog بتاع التطبيق بينتهي بURLError: connection refused. التطبيق حاول يوصل لحاجة مش سامعة.",
  "نفس فكرة الrefused بتاعة لاب five oh two، بس خطوة أعمق. والمرة دي التطبيق مسك الerror ورد five hundred."],
 # 12
 ["التطبيق بيحاول يوصل لإيه؟ الconfig بتاعه بيقول DB port خمسة أربعة تلاتة اتنين.",
  "بس الdatabase فعلاً سامعة على خمسة أربعة تلاتة تلاتة. الupgrade نقلتها."],
 # 13
 ["صلّح الconfig، مش الdatabase. اعمل restart للتطبيق، والorders ترجّع تلات rows."],
 # 14 case3 ticket
 ["الincident التالت. الزباين يقدروا يتصفحوا، بس الcheckout بيفشل بfive hundred. كل الGET سليمة.",
  "المطوّر بيقول: عندي شغّال تمام. هو بيشغّل التطبيق كroot.",
  "في الproduction بيشتغل بيوزر مالوش صلاحيات، اسمه pbapp. وتشغيله كroot مش حل."],
 # 15
 ["الGET شغّال، والPOST على checkout بيفشل. الrequest اللي بيكتب بس هو اللي بيبوظ."],
 # 16
 ["الtraceback بينتهي بPermissionError: permission denied، على ملف الreceipts log في الdata directory."],
 # 17
 ["مين اللي شغّال بيه الprocess، ومين صاحب الdirectory اللي بيكتب فيه؟ التطبيق شغّال كpbapp. والdata directory ملك root، mode سبعة خمسة خمسة، فبس root هو اللي يقدر يعمل files هناك.",
  "وكroot، الpermissions مش بتتفحص أصلاً. عشان كده شغّال على جهاز المطوّر."],
 # 18
 ["اديّ الservice user ملكية الdirectory الواحدة اللي محتاجها، least privilege. من غير restart، لأن الpermissions بتتفحص عند كل كتابة. والcheckout يرجّع receipt saved."],
 # 19 case4 ticket
 ["الincident الرابع. بعد الdeploy، صفحة تفاصيل الأوردر بترجّع five hundred، والlist لسه شغّالة.",
  "الrelease الجديدة بتضيف discount لكل أوردر. والفريق مأكد: الmigration موجودة في الrepo.",
  "خلّي الcode الجديد. الحل من ناحية الdata."],
 # 20
 ["الlist شغّالة، وصفحة التفاصيل بتفشل."],
 # 21
 ["الtraceback بينتهي بsqlite OperationalError: no such column، discount."],
 # 22
 ["قارن الcode بالdatabase. الcode الجديد بيعمل select للcolumn اسمه discount. والtable مفيهوش الcolumn ده. وفيه ملف migration ليه، رقم zero zero two. محدش طبّقه.",
  "والlist endpoint مبيعملش select للcolumn ده، فكانت لسه شغّالة."],
 # 23
 ["طبّق الmigration المعلّقة، وصفحة التفاصيل ترجّع الأوردر ومعاه الdiscount.",
  "الحل في الprocess: الmigrations تشتغل قبل ما الcode الجديد ياخد traffic، وتبقى backward compatible."],
 # 24 recap
 ["فنلخّص: five hundred. التطبيق اتوصّل له وفشل من جوّه، فدوّر على الtraceback واقرا آخر سطر فيه. وبعدين اسأل: إيه اللي اتغيّر؟",
  "Config: variable اتغيّر اسمه. Dependency: الdatabase اتنقلت. Permissions: شغّال كroot ويفشل كservice. وSchema: الcode اتنشر قبل الmigration.",
  "اللاب الجاي: containers هي processes وبس."],
]
def spoken(s): return re.sub(r"\{([^|}]*)\|([^}]*)\}", r"\2", s)
def shown(s):  return re.sub(r"\{([^|}]*)\|([^}]*)\}", r"\1", s)
