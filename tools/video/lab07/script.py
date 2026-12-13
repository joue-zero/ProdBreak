"""Beat list for the lab 07 video."""
BEATS = []
def B(scene, say, kind, **kw):
    BEATS.append(dict(scene=scene, say=say, kind=kind, **kw))

B("intro",
  "Users see five oh three Service Unavailable, but the app is healthy and its logs are quiet. Who decided to say no? "
  "That's the interview question behind lab seven. In this video we solve all four incidents in the lab, with the real commands and the real output.",
  "title")
B("concept",
  "A five oh three means the proxy is alive, but it has no backend it is willing to send traffic to. Unlike a five oh two, nothing failed on the way to the app. Someone, or something, made a decision.",
  "anatomy")
B("concept",
  "So the first question is: who decided? Bypass the proxy and call the app directly. If the app is fine, check four deciders: the health check results, servers drained or put in maintenance by a deploy, a maintenance flag that returns five oh three on purpose, and rate limits.",
  "anatomy")
# ---- case 1
c = 0
B("case1",
  "Incident one. Every request to the front door returns five oh three, with the text: no server is available to handle this request. "
  "The app process is running, and curl straight to it works. HAProxy is the front door.",
  "ticket", case=c)
B("case1", "Confirm the symptom: five oh three, from HAProxy.",
  "term", case=c, cmd=0, callouts=[("503", "symptom")])
B("case1", "Now read HAProxy's log. It marked the server down. The reason: Layer seven wrong status, code four oh four. And: zero active servers left.",
  "term", case=c, cmd=1, callouts=[("wrong status, code: 404", "the reason"), ("0 active", "no eligible server")])
B("case1", "Which URL does the health check request? Slash healthz.",
  "term", case=c, cmd=2, callouts=[("/healthz", "what the check asks")])
B("case1", "Try the exact check yourself. Slash healthz returns four oh four. The app serves slash health, which returns two hundred. The app is healthy, but by the proxy's definition, it isn't.",
  "term", case=c, cmd=3, callouts=[("/healthz -> 404", "no such route"), ("/health -> 200", "the real one")])
B("case1", "Point the check at the real endpoint, restart HAProxy, and the front door returns two hundred.",
  "term", case=c, cmd=4, callouts=[("200 OK", "fixed")])
# ---- case 2
c = 1
B("case2",
  "Incident two. Right after tonight's deploy, the front door returns five oh three. The pipeline failed halfway, the tests are green, and the health endpoint answers fine. "
  "HAProxy's config is unchanged. Don't just restart the proxy and hope. Find out why a healthy server isn't getting traffic.",
  "ticket", case=c)
B("case2", "Same symptom: five oh three.",
  "term", case=c, cmd=0, callouts=[("503", "again")])
B("case2", "And the app really is healthy: its health endpoint says ok.",
  "term", case=c, cmd=1, callouts=[("ok", "app is fine")])
B("case2", "Now the deploy log. The script drained the server, then put it into maintenance. Then a migration failed, and the deploy aborted. It never reached the last step that puts the server back.",
  "term", case=c, cmd=2, callouts=[("-> maint", "set by the deploy"), ("deploy aborted", "never put it back")])
B("case2", "Ask HAProxy directly through its runtime socket. The admin state is one, not zero. An operator-set state overrides health checks, which is why the config looks unchanged. This state lives only in memory.",
  "term", case=c, cmd=3, callouts=[("srv_admin_state=1", "in maintenance")])
B("case2", "Set the server back to ready through the same socket, and traffic flows again. No restart needed.",
  "term", case=c, cmd=4, callouts=[("200 OK", "fixed")])
# ---- case 3
c = 2
B("case3",
  "Incident three. The front door returns five oh three with the text: down for maintenance. Nobody scheduled maintenance. "
  "The app is healthy, and the nginx error log is completely clean.",
  "ticket", case=c)
B("case3", "Five oh three Service Temporarily Unavailable. Notice this one comes from nginx.",
  "term", case=c, cmd=0, callouts=[("503", "from nginx")])
B("case3", "The error log is empty. Zero bytes. A clean log means the five oh three isn't an error. It's deliberate.",
  "term", case=c, cmd=1, callouts=[("nginx-error.log", "empty: 0 bytes")])
B("case3", "So search the config for who is allowed to return five oh three. If a file called maintenance dot flag exists, nginx returns it, on every request.",
  "term", case=c, cmd=2, callouts=[("maintenance.flag", "the switch"), ("return 503", "on purpose")])
B("case3", "And the flag is there, next to the deploy script. The script creates it at the start and removes it at the end, but it exited early and never cleaned up.",
  "term", case=c, cmd=3, callouts=[("maintenance.flag", "left behind")])
B("case3", "Remove the flag. The check runs on every request, so no reload is needed, and the site is back.",
  "term", case=c, cmd=4, callouts=[("200 OK", "fixed")])
# ---- case 4
c = 3
B("case4",
  "Incident four. After a marketing email, about half of the requests return five oh three, yet the app's CPU is idle and its logs show no errors. "
  "One request at a time works perfectly. Support says the site is down under load. The check fires twenty simultaneous requests, and keep some protection in place.",
  "ticket", case=c)
B("case4", "Reproduce the burst: twenty requests at once. One succeeds, nineteen get five oh three.",
  "term", case=c, cmd=0, callouts=[("19 503", "rejected")])
B("case4", "nginx says it in plain words: limiting requests, excess, by zone api. This is rate limiting, and the app never even saw these requests.",
  "term", case=c, cmd=1, callouts=[("limiting requests", "rate limit")])
B("case4", "The config allows two requests per second per client, with no burst at all. A burst of twenty has no chance.",
  "term", case=c, cmd=2, callouts=[("rate=2r/s", "allowed"), ("limit_req zone=api;", "no burst here")])
B("case4", "Allow a burst of thirty, and return the honest status for throttling: four twenty nine, Too Many Requests, not five oh three. Now all twenty requests succeed, and the protection is still there.",
  "term", case=c, cmd=3, callouts=[("20 200", "all twenty succeed")])
# ---- recap
B("recap",
  "So, five oh three. The proxy is alive but won't send traffic, so ask who decided. "
  "A health check that asks the wrong question. A server drained and forgotten, with state only in memory. A maintenance flag left behind, with a clean error log. "
  "Or rate limiting with no burst. Next lab: gateway timeout, five oh four.",
  "recap")
