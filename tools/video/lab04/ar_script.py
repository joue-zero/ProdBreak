# Arabic (Egyptian) narration for Lab 04, one list of sentences per beat (same order as script.BEATS).
import re
AR = [
 # 0 intro
 ["في client مش عارف يتصل بservice. وإنت المطلوب منك تفرّق بين connection refused وconnection timed out وconnection reset، وكل واحد بيقولك إيه.",
  "ده سؤال الinterview اللي ورا لاب أربعة.",
  "في الفيديو ده هنحل الأربع incidents اللي في الlab، بالأوامر الحقيقية والoutput الحقيقي."],
 # 1 handshake
 ["كل الأخطاء اللي فاتت بدأت بعد ما الconnection اتعمل. اللاب ده عن اللحظة اللي قبلها: الTCP handshake.",
  "الclient بيبعت SYN. لو في حد سامع، بيرد، وبتتوصّل.",
  "ولما ده يفشل، طريقة الفشل هي الدليل.",
  "refused يعني الhost رد فوراً بreset. timeout يعني صمت. وreset يعني اتوصلت، وبعدين حاجة قطعت الconnection."],
 # 2 symptoms
 ["فالسرعة هي أول دليل. الrefused بيجي فوراً، وبيثبت إن الhost شغّال بس مفيش حاجة سامعة على العنوان ده.",
  "الtimeout بيخليك تستنّى، لأن الpackets بتضيع. والreset بييجي بعد ما اتوصّلت، يعني حاجة قالت لأ.",
  "وفي قاعدة ذهبية: جرّب من المكان اللي فيه الclient، وبعدين من السيرفر نفسه."],
 # 3 case1 ticket
 ["الincident الأول. الorders service اتنقلت للمكنة دي. والclients بياخدوا connection refused في نفس اللحظة.",
  "والمسؤول بيقول: أنا قدامي دلوقتي، هي شغّالة وبترد."],
 # 4
 ["أول حاجة، من السيرفر نفسه. الlocalhost شغّال: ميتين."],
 # 5
 ["دلوقتي من العنوان الحقيقي للمكنة. بيفشل فوراً: failed to connect بعد صفر milliseconds.",
  "يعني الhost رد، ومفيش حاجة سامعة على العنوان ده."],
 # 6
 ["الأمر ss بالأربع حروف l وt وn وp بيعرض مين سامع. بص على العنوان: مية سبعة وعشرين نقطة صفر نقطة صفر نقطة واحد.",
  "التطبيق سامع على الloopback بس. فأي اتصال على العنوان الحقيقي بيترفض."],
 # 7
 ["والconfig بيقول السبب: الBIND بيساوي مية سبعة وعشرين نقطة صفر نقطة صفر نقطة واحد."],
 # 8
 ["اعمل bind على كل الinterfaces وأعد التشغيل، وهيرد.",
  "في الproduction، الأفضل العنوان الخاص المحدد، لأن صفر نقطة صفر نقطة صفر نقطة صفر بتفتح الport على كل الinterfaces."],
 # 9 case2 ticket
 ["الincident التاني. بعد تغيير في الsecurity hardening إمبارح، الclients بتفضل مستنّية، وبعدين بتستسلم بconnection timed out.",
  "والمسؤول متأكد إن التطبيق سليم: شغّال على localhost، والprocess موجودة."],
 # 10
 ["الlocalhost شغّال. التطبيق فعلاً سليم."],
 # 11
 ["من العنوان الحقيقي: مفيش حاجة لمدة خمس ثواني، وبعدين timed out. مفيش أي رد.",
  "الrefused كان هيبقى فوري. الصمت ده معناه إن الpackets بتتسقط في الطريق."],
 # 12
 ["على المكنة، شوف الfirewall. أهو: rule بتعمل DROP على port ثمانية آلاف وثمانين، ضافها الhardening."],
 # 13
 ["امسح الrule دي بالظبط، والرد بيرجع في أقل من milli second.",
  "في الcloud ده هيبقى security group أو network ACL، بس بيتصرف نفس الشكل: silent drop، وtimeout طويل."],
 # 14 case3 ticket
 ["الincident التالت. الclient بياخد connection reset by peer. مش فوري زي الrefused، ومش بطيء زي الtimeout: الconnection بتنجح، وبعدين بتتقتل.",
  "ومن السيرفر نفسه بيشتغل، والfirewall فاضي، والتطبيق سامع على كل العناوين."],
 # 15
 ["الlocalhost شغّال تاني."],
 # 16
 ["من العنوان الحقيقي: connection reset by peer. حاجة قبلتنا، وبعدين قفلت الباب في وشنا."],
 # 17
 ["الreset معناه إن حاجة وصلتلها وقالت لأ، فاقرا الlog بتاع السيرفر. rejecting connection from العنوان ده: not in ALLOW."],
 # 18
 ["الallowlist فيها الloopback بس."],
 # 19
 ["ضيف بس range الclients الشرعية، مش صفر نقطة صفر نقطة صفر نقطة صفر سلاش صفر. أعد التشغيل، وهيرد."],
 # 20 case4 ticket
 ["الincident الرابع. الclient library بتنادي على orders نقطة internal، وبتقول connection refused.",
  "بس الservice سليمة، ومفيش حاجة اتغيّرت في التطبيق. وفريق تاني بيقول: الDNS أكيد بايظ."],
 # 21
 ["refused، وفوراً. من الحالة الأولى هنفحص مين سامع. بس الأول، اعمل resolve للاسم."],
 # 22
 ["الأمر getent بيوريك إن orders نقطة internal بتتحول لمية سبعة وعشرين نقطة صفر نقطة صفر نقطة اتنين، مش نقطة واحد."],
 # 23
 ["ومصدرها سطر في ملف الhosts اتضاف في migration قديمة وعمره ما اتشال."],
 # 24
 ["صحّح السطر، اعمل resolve تاني، وهيرد. الservice عمرها ما اتغيّرت.",
  "اعمل resolve للاسم دايماً قبل ما تدوّر على مشكلة الconnection."],
 # 25 recap
 ["فنلخّص: شجرة القرار.",
  "Refused: الhost شغّال ومفيش حاجة سامعة، فافحص ss والport والbind address.",
  "Timeout: صمت، فافحص الfirewall والsecurity group والrouting، وهل الIP أصلاً صح.",
  "Reset: حاجة قبلت وبعدين قالت لأ، فاقرا logs السيرفر، دور على allowlist أو crash أو TLS rule.",
  "ودايماً اتأكد الاسم بيتحول لإيه قبل ما تلوم الconnection.",
  "اللاب الجاي: bad request، بإيدك."],
]
def spoken(s): return re.sub(r"\{([^|}]*)\|([^}]*)\}", r"\2", s)
def shown(s):  return re.sub(r"\{([^|}]*)\|([^}]*)\}", r"\1", s)
