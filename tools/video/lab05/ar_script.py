# Arabic (Egyptian) narration for Lab 05, one list of sentences per beat (same order as script.BEATS).
import re
AR = [
 # 0 intro
 ["الclient بياخد four hundred Bad Request، أو الrequest بتعلّق، مع إن السيرفر سليم والcurl من اللابتوب شغّال. تعمل debug لده إزاي؟",
  "ده سؤال الinterview اللي ورا لاب خمسة.",
  "في الفيديو ده هنحل الأربع incidents اللي في الlab، بالأوامر الحقيقية والoutput الحقيقي."],
 # 1 anatomy 1
 ["الHTTP مش سحر. هو نص عادي فوق TCP connection، والسيرفر بيقراه بصرامة.",
  "الrequest فيها request line، وبعدين headers، سطر لكل header، وبعدين سطر فاضي بينهي الheaders.",
  "والresponse نفس الشكل: status line وheaders وسطر فاضي وبعدين الbody."],
 # 2 anatomy 2
 ["تلات حقائق بيفسّروا تقريباً أي فشل غريب في الHTTP.",
  "أولاً، السيرفرات parsers صارمة: لو Host header ناقص، أو header كبير زيادة، بتاخد four hundred قبل ما التطبيق يشوف الrequest أصلاً.",
  "تانياً، الframing بالطول: الContent-Length بيقول كام byte من الbody لازم يستنّاهم.",
  "وتالتاً، كل port بيتكلم protocol واحد: HTTP عادي على TLS port كلام مش مفهوم للسيرفر."],
 # 3 case1 ticket
 ["الincident الأول. script قديم عند الclient بدأ يفشل بfour hundred Bad Request بعد ما الorders service اتحطت ورا nginx.",
  "بس curl من نفس المكنة شغّال تمام، ومحدش عايز يعيد كتابة الclient القديم."],
 # 4
 ["دي الscript. بتكتب HTTP خام جوّه socket: request line، وUser-Agent، وConnection close، والسطر الفاضي.",
  "لاحظ إيه الناقص."],
 # 5
 ["شغّلها: four hundred Bad Request، جاية مباشرة من nginx."],
 # 6
 ["دلوقتي بص curl بيبعت إيه. السطور اللي بتبدأ بعلامة أكبر من هي الrequest.",
  "curl بيبعت Host header. والscript لأ."],
 # 7
 ["وerror log بتاع nginx بيقولها بالنص: client sent HTTP one point one request without Host header.",
  "الHTTP one point one بيخلّي الHost إجباري."],
 # 8
 ["ضيف الheader جوّه الscript، وبيرد two hundred.",
  "التطبيق عمره ما شاف الrequest الوحشة. nginx رفضها الأول."],
 # 9 case2 ticket
 ["الincident التاني. الorders service اتنقلت لHTTPS على port ثمانية آلاف أربعمية وتلاتة وأربعين.",
  "وjob الbilling بقت تطبع صفحة four hundred Bad Request كل مرة، مع إن curl بdash k على عنوان الhttps شغّال."],
 # 10
 ["ملف الconfig بتاع الjob لسه فيه عنوان http، على الHTTPS port."],
 # 11
 ["السيرفر بيقولك بالنص: الplain HTTP request اتبعتت على HTTPS port.",
  "اقرا جسم الresponse بحرص."],
 # 12
 ["مع https، الTLS handshake بيبدأ الأول، وبعدين الHTTP يقدر يبدأ.",
  "نفس الport، بس protocol مختلف."],
 # 13
 ["غيّر الscheme لhttps، وبيشتغل.",
  "الscript أصلاً بتمرّر dash k لأن الcertificate self-signed هنا. في الproduction، وثّق في الCA اللي أصدرته بدل ما تقفل التحقق."],
 # 14 case3 ticket
 ["الincident التالت. عدد بيزيد من العملاء بياخدوا four hundred Bad Request، وlogs التطبيق مبتوريش الrequests دي خالص.",
  "بتصيب اللي فاضل فترة مسجّل دخول بس، ومسح الcookies بيحلّها."],
 # 15
 ["الrequest العادية شغّالة. يعني السيرفر سليم."],
 # 16
 ["دلوقتي ابعت cookie حجمها حوالي تلات آلاف byte. four hundred."],
 # 17
 ["error log بتاع nginx: client sent too long header line.",
  "الrequest اترفضت قبل ما توصل للتطبيق، عشان كده logs التطبيق ساكتة."],
 # 18
 ["الconfig بيحدّد كل سطر header بكيلوبايت واحد."],
 # 19
 ["ارفع الحد لستاشر كيلوبايت، وأعد تحميل الconfig، والcookie الكبيرة بتشتغل.",
  "ده بيعالج العَرَض. الحل الحقيقي إنك توقّف الcookie عن الكبر: خزّن الsession على السيرفر، وحط ID بس في الcookie."],
 # 20 case4 ticket
 ["الincident الرابع. النظام القديم بيعمل orders بPOST. كل create call بتعلّق حوالي خمس ثواني، وبعدين ترجع رد فاضي، وnginx بيسجّل four oh eight.",
  "وcurl من نفس المكنة بيرجّع two oh one فوراً."],
 # 21
 ["بص على الscript. الbody هي item يساوي widget وquantity يساوي تلاتة.",
  "وهي بتوعد بContent-Length بمية."],
 # 22
 ["شغّلها: خمس ثواني استنّى."],
 # 23
 ["الaccess log بيوري four oh eight. nginx استنّى التلات وتمانين byte الناقصين، وزهق، وقفل الconnection من غير ما يرد."],
 # 24
 ["احسب الطول من الbody الحقيقية بدل ما تكتبه بإيدك. دلوقتي بيرجّع two oh one في كام milli second.",
  "الContent-Length لازم يتحسب دايماً، عمره ما يتكتب بإيدك."],
 # 25 recap
 ["فنلخّص: four hundreds بإيدك.",
  "بص على الbytes بالظبط اللي الclient بيبعتها، وقارنها باللي السيرفر مستنّيه.",
  "مفيش Host header: ضيفه. HTTP عادي على TLS port: استخدم https. header فوق الحد: ارفع الbuffer، وصغّر الcookie.",
  "وContent-Length بيكدب: السيرفر بيستنّى وبعدين بيعمل timeout.",
  "اللاب الجاي: الbad gateway، five oh two."],
]
def spoken(s): return re.sub(r"\{([^|}]*)\|([^}]*)\}", r"\2", s)
def shown(s):  return re.sub(r"\{([^|}]*)\|([^}]*)\}", r"\1", s)
