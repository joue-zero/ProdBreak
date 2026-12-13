"""Beat list for the lab 12 video."""
BEATS = []
def B(scene, say, kind, **kw):
    BEATS.append(dict(scene=scene, say=say, kind=kind, **kw))

B("intro",
  "Alerting says the five xx rate is up. Walk me through how you find the cause, using only the logs. "
  "That's the interview question behind lab twelve. In this video we solve all four incidents in the lab, with the real commands and the real output.",
  "title")
B("concept",
  "A five xx spike is a symptom, not a cause. The way in is to slice the same data until one slice concentrates the problem. Which route is failing? When did it start? Which instance? And how much, really?",
  "anatomy")
B("concept",
  "Two rules come with it. If errors are spread evenly across a dimension, that dimension is not the cause. If they pile up in one value, look there next. "
  "And three habits: normalise ids before you group, compare rates and not counts, and line the start time up with a change.",
  "anatomy")
# ---- case 1
c = 0
B("case1",
  "Incident one. Alerting says the five xx rate climbed about ten minutes ago. Dashboards can't tell you which endpoint it is. All you have is thirty minutes of access log. "
  "Find the route with the most five xx errors, and its dominant status.",
  "ticket", case=c)
B("case1", "Start with the status mix. Most requests are fine, but there are over five hundred five oh twos.",
  "term", case=c, cmd=0, callouts=[("533", "the 502s")])
B("case1", "Now group the errors by method, path and status. The top line says POST payments, eighteen errors. It looks convincing, and it's wrong. Notice order four hundred seven in the third line: every order id is a different URL.",
  "term", case=c, cmd=1, callouts=[("18 POST /api/payments 500", "looks like the top, but it isn't"), ("GET /api/orders/407 502", "one id, one group")])
B("case1", "Normalise the ids first: replace every number in the path with colon id. Now the real top group is obvious. GET orders colon id, five oh two, five hundred and thirty three times, about thirty times the runner up.",
  "term", case=c, cmd=2, callouts=[("533 GET /api/orders/:id 502", "the real top group")])
B("case1", "Write that line to the answer file. Before paging the owning team, sanity check the rate, and the minute it began, which is what the next incident is about.",
  "term", case=c, cmd=3, callouts=[("GET /api/orders/:id 502", "the answer")])
# ---- case 2
c = 1
B("case2",
  "Incident two. The five xx rate is high now, and has been for a while. You need the start of the problem, to name the change that caused it. You have three hours of access logs and a change log. "
  "Be careful: there are other events in the log, and one of them caused a brief blip that recovered.",
  "ticket", case=c)
B("case2", "First, the change log. Two deploys, and a nightly cron job. Remember these times.",
  "term", case=c, cmd=0, callouts=[("v2.13 finished", "first deploy"), ("v2.14 finished", "second deploy"), ("cron nightly-reindex", "a distractor")])
B("case2", "Now bucket the five xx rate by minute, and keep minutes above one percent. A few stray one percent minutes are noise, with only about a hundred and eighty requests a minute. "
  "Nine thirty one is a blip. But ten forty one is five percent, and the next minutes are seventeen point eight.",
  "term", case=c, cmd=1, callouts=[("09:31 1.7", "a short blip"), ("10:42 17.8", "the real spike")])
B("case2", "Raise the bar to four percent, and only the real run is left. It starts at ten forty one, and never ends.",
  "term", case=c, cmd=2, callouts=[("10:41 5.0", "where it jumps and stays")])
B("case2", "Which deploy finished right before that minute? Version two point fourteen, finished at ten forty one forty nine. The version two point thirteen blip recovered, and the cron job slows requests but adds no errors.",
  "term", case=c, cmd=3, callouts=[("10:41:49 deploy v2.14 finished", "the cause")])
B("case2", "So the answer is ten forty one, version two point fourteen. Mitigate first: roll back to two point thirteen, the last known good. Then dig into what changed.",
  "term", case=c, cmd=4, callouts=[("10:41 v2.14", "the answer")])
# ---- case 3
c = 2
B("case3",
  "Incident three. The five xx rate is around seven percent, but you can't pin it on anything. Every route is affected a little, and there was no deploy. "
  "The service runs on four instances, and the log has the upstream address in field eight. Find the failing instance and take it out of rotation.",
  "ticket", case=c)
B("case3", "Count requests and five xx per upstream. Three instances are healthy. Ten dot zero dot one dot thirteen fails twenty eight point six percent of its requests. Every route looked a little affected, because the load balancer spreads that one sick node across everything.",
  "term", case=c, cmd=0, callouts=[("10.0.1.13:3000 1016 3554 28.6%", "the sick node")])
B("case3", "Here's the pool config, in nginx upstream syntax. Four servers, all active.",
  "term", case=c, cmd=1, callouts=[("server 10.0.1.13:3000;", "the one to pull")])
B("case3", "Mark the bad node down, and leave the others active. In production, test the config and reload nginx. Pulling it first stops the bleeding. Then investigate the node, and put it back only when its health check passes.",
  "term", case=c, cmd=2, callouts=[("server 10.0.1.13:3000 down;", "out of rotation")])
# ---- case 4
c = 3
B("case4",
  "Incident four. Management asks: over the last two hours, did we breach our ninety nine point nine percent availability SLO? A colleague computed the five xx rate over all log lines, and says it's fine. You suspect that number is flattering. "
  "The SLO counts only user-facing API requests: paths starting with slash api. Health checks and static files don't count, and neither do four xx.",
  "ticket", case=c)
B("case4", "The naive number: every line in the denominator. Zero point zero eight five percent. Below the zero point one percent budget, so it looks fine.",
  "term", case=c, cmd=0, callouts=[("0.085%", "looks fine")])
B("case4", "Now only the API requests: zero point two four two percent. More than double the budget.",
  "term", case=c, cmd=1, callouts=[("0.242%", "what users experienced")])
B("case4", "Why the difference? About two thirds of the lines are health checks and static files. They almost never fail, so they dilute the rate.",
  "term", case=c, cmd=2, callouts=[("healthz 28800", "health checks"), ("api 19006", "the traffic users care about")])
B("case4", "Compute the rate on API traffic, compare it to the zero point one percent budget, and write the verdict. Zero point two four, breach. "
  "And remember: the SLO verdict and the incident timeline are different questions.",
  "term", case=c, cmd=3, callouts=[("0.24 BREACH", "the verdict")])
# ---- recap
B("recap",
  "So, a five xx spike is found by slicing. Normalise ids, then find the route. Compare per minute rates with the change log to find the start. Compare rates per instance to find the sick node. "
  "And measure the SLO on the traffic users care about. That's the end of the fundamentals series. Thanks for watching.",
  "recap")
