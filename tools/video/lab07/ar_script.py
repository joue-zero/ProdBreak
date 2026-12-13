# Arabic (Egyptian) narration for Lab 07, one list of sentences per beat (same order as script.BEATS).
import re
AR = [
 # 0 intro
 ["المستخدمين بيشوفوا five oh three Service Unavailable، بس التطبيق سليم والlogs هادية. مين اللي قرر يقول لأ؟",
  "ده سؤال الinterview اللي ورا لاب سبعة.",
  "في الفيديو ده هنحل الأربع incidents اللي في الlab، بالأوامر الحقيقية والoutput الحقيقي."],
 # 1 concept 1
 ["الfive oh three معناها إن الproxy شغّال، بس مفيش backend هو مستعد يبعتله traffic.",
  "عكس الfive oh two، مفيش حاجة فشلت في الطريق للتطبيق. حد، أو حاجة، أخدت قرار."],
 # 2 concept 2
 ["فأول سؤال: مين اللي قرر؟ عدّي الproxy وكلّم التطبيق مباشرة.",
  "لو التطبيق سليم، شوف أربع حاجات تقرر: نتيجة الhealth check، وسيرفرات اتعملها drain أو maintenance في deploy، وmaintenance flag بيرجّع five oh three عن قصد، وrate limits."],
 # 3 case1 ticket
 ["الincident الأول. كل request للباب الأمامي بترجّع five oh three، والنص بيقول: no server is available to handle this request.",
  "التطبيق شغّال، وcurl عليه مباشرة بيشتغل. والHAProxy هو الباب الأمامي."],
 # 4
 ["أكّد العَرَض: five oh three، جاية من HAProxy."],
 # 5
 ["دلوقتي اقرا الlog بتاع HAProxy. هو علّم السيرفر down. والسبب: Layer seven wrong status، code four oh four.",
  "وكمان: صفر active servers فاضلين."],
 # 6
 ["الhealth check بيطلب أنهي URL؟ slash healthz."],
 # 7
 ["جرّب الcheck بنفسك. slash healthz بيرجّع four oh four. والتطبيق بيخدم slash health، وبيرجّع two hundred.",
  "التطبيق سليم، بس بتعريف الproxy، هو مش سليم."],
 # 8
 ["وجّه الcheck على الendpoint الصح، واعمل restart للHAProxy، والباب الأمامي يرجّع two hundred."],
 # 9 case2 ticket
 ["الincident التاني. على طول بعد deploy الليلة، الباب الأمامي بيرجّع five oh three.",
  "الpipeline فشلت في النص، والtests خضرا، والhealth endpoint بيرد تمام. وconfig الHAProxy ما اتغيرش.",
  "متعملش restart للproxy وتتمنى. اعرف ليه سيرفر سليم مش بيستلم traffic."],
 # 10
 ["نفس العَرَض: five oh three."],
 # 11
 ["والتطبيق فعلاً سليم: الhealth endpoint بتاعه بيقول ok."],
 # 12
 ["دلوقتي الdeploy log. الscript عمل drain للسيرفر، وبعدين حطّه في maintenance.",
  "وبعدين migration فشلت، والdeploy اتوقف. وعمره ما وصل للخطوة الأخيرة اللي بترجّع السيرفر."],
 # 13
 ["اسأل HAProxy مباشرة من الruntime socket. الadmin state واحد، مش صفر.",
  "حالة حطّها operator بتكسب على الhealth checks، عشان كده الconfig شكله ما اتغيرش. والحالة دي موجودة في الmemory بس."],
 # 14
 ["رجّع السيرفر ready من نفس الsocket، والtraffic يرجع. من غير restart."],
 # 15 case3 ticket
 ["الincident التالت. الباب الأمامي بيرجّع five oh three والنص: down for maintenance. ومحدش جدول maintenance.",
  "التطبيق سليم، والnginx error log فاضية تماماً."],
 # 16
 ["five oh three Service Temporarily Unavailable. لاحظ إن دي جاية من nginx."],
 # 17
 ["الerror log فاضية. صفر bytes. الlog النضيفة معناها إن الfive oh three مش error. دي عن قصد."],
 # 18
 ["فدوّر في الconfig مين مسموح له يرجّع five oh three. لو فيه ملف اسمه maintenance dot flag موجود، nginx بيرجّعها، في كل request."],
 # 19
 ["والflag موجودة فعلاً، جنب الdeploy script.",
  "الscript بتعملها في الأول وبتمسحها في الآخر، بس وقفت بدري وعمرها ما نضّفت."],
 # 20
 ["امسح الflag. الcheck بيتعمل في كل request، فمفيش reload، والموقع يرجع."],
 # 21 case4 ticket
 ["الincident الرابع. بعد email تسويقي، حوالي نص الrequests بترجّع five oh three، مع إن الCPU بتاع التطبيق فاضي والlogs مفيهاش errors.",
  "request واحدة في المرة بتشتغل تمام. والsupport بيقول: الموقع واقع تحت الload.",
  "الcheck بيبعت عشرين request مرة واحدة، وسيب شوية protection موجودة."],
 # 22
 ["اعمل reproduce للburst: عشرين request مرة واحدة. واحدة بتنجح، وتسعتاشر بياخدوا five oh three."],
 # 23
 ["nginx بيقولها بصراحة: limiting requests، excess، by zone api. ده rate limiting، والتطبيق ما شافش الrequests دي أصلاً."],
 # 24
 ["الconfig بيسمح بrequestين في الثانية لكل client، من غير burst خالص. burst عشرين مالوش أي فرصة."],
 # 25
 ["اسمح بburst تلاتين، وارجّع الstatus الصادق للthrottling: four twenty nine، Too Many Requests، مش five oh three.",
  "دلوقتي العشرين request بينجحوا، والprotection لسه موجودة."],
 # 26 recap
 ["فنلخّص: five oh three. الproxy شغّال بس مش هيبعت traffic، فاسأل مين قرر.",
  "health check بيسأل السؤال الغلط. سيرفر اتعمله drain واتنسى، وحالته في الmemory بس. maintenance flag اتنسيت، مع error log نضيفة.",
  "أو rate limiting من غير burst.",
  "اللاب الجاي: gateway timeout، five oh four."],
]
def spoken(s): return re.sub(r"\{([^|}]*)\|([^}]*)\}", r"\2", s)
def shown(s):  return re.sub(r"\{([^|}]*)\|([^}]*)\}", r"\1", s)
