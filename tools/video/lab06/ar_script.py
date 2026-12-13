# Arabic (Egyptian) narration for Lab 06, one list of sentences per beat (same order as script.BEATS).
import re
AR = [
 # 0 intro
 ["المستخدمين بيشوفوا five oh two Bad Gateway. الnginx شغّال. وزميلك بيقول: اعمل restart لكل حاجة. تعرف إزاي المشكلة الحقيقية فين؟",
  "ده سؤال الinterview اللي ورا لاب ستة.",
  "في الفيديو ده هنحل الأربع incidents اللي في الlab، بالأوامر الحقيقية والoutput الحقيقي."],
 # 1 concept 1
 ["الproxy زي nginx أو الload balancer بيمسك connection من الclient للproxy، وconnection تانية من الproxy للتطبيق.",
  "الfive oh two معناها إن التانية فشلت. الproxy نفسه سليم، هو مدّ إيده للتطبيق ورجع له حاجة مش صالحة."],
 # 2 concept 2
 ["في تلات buckets. Refused: مفيش حد سامع على العنوان ده. Invalid: حد رد، بس بلغة الproxy مش فاهمها. Dropped: الconnection اتقبلت وبعدين اتقفلت من غير رد.",
  "والerror log بتاع الproxy بيقولك إنت في أنهي bucket، وcurl على التطبيق مباشرة بيثبت مين الغلطان."],
 # 3 case1 ticket
 ["الincident الأول. curl على الباب الأمامي بيرجّع five oh two Bad Gateway. الnginx شغّال.",
  "وزميلك في الchat مصمم إن التطبيق واقع، اعمل restart لكل حاجة.",
  "متعملش restart بالعمى. اثبت السبب الأول."],
 # 4
 ["أول حاجة، أكّد العَرَض: five oh two، جاية من nginx."],
 # 5
 ["دلوقتي اسأل الproxy هو شاف إيه. Connection refused، وهو بيحاول يوصل للupstream، على port تلات تلاف وواحد.",
  "ده الrefused bucket: مفيش حد سامع على العنوان ده."],
 # 6
 ["طب إيه اللي سامع فعلاً؟ التطبيق على port تلات تلاف، مش تلات تلاف وواحد. وnginx على تمانية صفر تمانية صفر زي المتوقع."],
 # 7
 ["وcurl على التطبيق مباشرة، من غير الproxy، بيرجّع two hundred.",
  "التطبيق عمره ما كان واقع. الrestart مكانش هيصلّح حاجة."],
 # 8
 ["وجّه nginx على الport الصح، واعمل reload، والباب الأمامي يشتغل.",
  "كلمة واحدة في config file، اتلاقت من قراية الlog."],
 # 9 case2 ticket
 ["الincident التاني. الsecurity طلبوا internal TLS، فالتطبيق اتنقل على HTTPS على port تلات تلاف أربعمية وتلاتة وتلاتين.",
  "بعد التغيير على طول، الباب الأمامي بيرجّع five oh two. التطبيق شغّال، وcurl بdash k عليه مباشرة بيشتغل.",
  "والمستخدمين لازم يفضلوا يستخدموا http عادي."],
 # 10
 ["نفس العَرَض: five oh two."],
 # 11
 ["المرة دي رسالة nginx مش واضحة: connection reset by peer. حد رد وبعدين قفل.",
  "ده بيشاور على الinvalid bucket، فاقرا الlog بتاع التطبيق كمان."],
 # 12
 ["التطبيق بيقولها بصراحة: TLS handshake failed، والسبب HTTP request.",
  "يعني nginx كلّم TLS port بHTTP عادي."],
 # 13
 ["curl بdash k على التطبيق مباشرة بيشتغل، يبقى التطبيق سليم."],
 # 14
 ["غيّر الproxy pass لhttps، واعمل reload، والhttp العادي لسه شغّال للمستخدمين.",
  "التشفير بس بين nginx والتطبيق."],
 # 15 case3 ticket
 ["الincident التالت. بعض صفحات الorders بترجّع five oh two.",
  "الsupport بيقول: order واحد وتلاتة شغّالين، واتنين وأربعة بايظين، عشوائي، يمكن الشبكة.",
  "والتطبيق عمره ما عمل restart. هو فعلاً عشوائي؟"],
 # 16
 ["اعمل loop على الorders. مش عشوائي: اتنين وأربعة بيفشلوا كل مرة.",
  "يعني الموضوع ثابت، فهو داتا، مش شبكة."],
 # 17
 ["nginx بيقول: upstream prematurely closed connection. التطبيق قبل الrequest وبعدين قفل من غير رد.",
  "ده الdropped bucket."],
 # 18
 ["يبقى الإجابة في الlog بتاع التطبيق. فيه traceback: type error، none type is not subscriptable.",
  "الكود بيعمل index جوّه customer، والcustomer ده none."],
 # 19
 ["السطر ستة وعشرين بيقرا الemail مباشرة من الcustomer.",
  "الorders اتنين وأربعة دول guest orders، من غير customer."],
 # 20
 ["اتعامل مع الcustomer الناقص، واعمل restart للتطبيق، والأربع orders كلها بترجّع two hundred.",
  "الorder اللي مش موجودة المفروض ترجّع four oh four، ده client error، عمره ما يكون gateway error."],
 # 21 case4 ticket
 ["الincident الرابع، والأخبث. five oh two متقطعة، والنمط غريب: أول request بعد فترة هدوء بتفشل، وأي retry بعدها بتنجح.",
  "وقت الزحمة مفيش مشاكل.",
  "الباب الأمامي هنا gateway، بديل لload balancer مُدار زي AWS ALB، وإنت مش متحكم فيه.",
  "هو بيمسك connection للتطبيق ويستخدمها تاني."],
 # 22
 ["اعمل reproduce: تلات requests، بينهم تلات ثواني. التانية بتفشل."],
 # 23
 ["الlog بتاع الgateway: remote end closed connection without response.",
  "هو استخدم connection تاني التطبيق كان قافلها بالفعل."],
 # 24
 ["ليه؟ التطبيق بيقفل الconnections الساكنة بعد ثانيتين. والgateway فاكر إنها بتفضل مفتوحة ستين ثانية."],
 # 25
 ["ارفع الkeep-alive بتاع التطبيق لخمسة وسبعين ثانية، أطول من ستين بتوع الgateway، والفترات الساكنة تبطّل تفشل.",
  "القاعدة: الidle timeout الأقرب للتطبيق لازم يبقى أطول من اللي قدامه."],
 # 26 recap
 ["فنلخّص: five oh two. الproxy مدّ إيده للتطبيق ورجع له حاجة مش صالحة.",
  "اقرا الerror log بتاع الproxy عشان تعرف الbucket.",
  "Refused: عنوان غلط أو التطبيق واقع. Invalid: protocol مش متطابق، فشوف الlog بتاع التطبيق. Dropped: التطبيق وقع أو قفل الsocket.",
  "وللفشل بعد فترات الهدوء، شك في idle timeout مش متطابق.",
  "اللاب الجاي: service unavailable، five oh three."],
]
def spoken(s): return re.sub(r"\{([^|}]*)\|([^}]*)\}", r"\2", s)
def shown(s):  return re.sub(r"\{([^|}]*)\|([^}]*)\}", r"\1", s)
