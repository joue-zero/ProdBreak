"""Beat list for the lab 11 video."""
BEATS = []
def B(scene, say, kind, **kw):
    BEATS.append(dict(scene=scene, say=say, kind=kind, **kw))

B("intro",
  "Our deploys succeed, but users see errors while the rollout runs. What's going wrong, and how do you fix it? "
  "That's the interview question behind lab eleven. In this video we solve all four incidents in the lab, with the real commands and the real output.",
  "title")
B("concept",
  "Zero-downtime deploys are three promises. Never kill a request that is already in flight. Never send traffic to a version that isn't ready. And never drop connections when you switch the proxy. "
  "Break any one of them, and you get errors that appear only while a deploy runs.",
  "anatomy")
B("concept",
  "The order matters: start the new version, wait until it is healthy, switch the proxy with a graceful reload, then stop the old version with SIGTERM and let it drain. "
  "SIGTERM means please finish and exit. SIGKILL means the kernel removes the process right now. This lab has a small blue green deploy script behind nginx, and each incident breaks one step of it.",
  "anatomy")
# ---- case 1
c = 0
B("case1",
  "Incident one. Every deploy, a few customers whose orders were being processed at that moment get a five oh two. Orders placed after the deploy are fine. Engineering says: the app handles SIGTERM, I wrote that myself. "
  "A deploy must not interrupt a request that is already being served.",
  "ticket", case=c)
B("case1", "Reproduce it. Start a three second request, deploy a new version while it runs, and the slow request gets a five oh two.",
  "term", case=c, cmd=0, callouts=[("slow request: 502", "cut off by the deploy")])
B("case1", "Now how does the script stop the old version? Kill dash nine. SIGKILL can't be caught, so the app's SIGTERM handler never gets to run.",
  "term", case=c, cmd=1, callouts=[('kill -9 "$OLDPID"', "SIGKILL, no goodbye")])
B("case1", "The old app's log confirms it. The word draining appears zero times. The handler exists, and nobody ever called it.",
  "term", case=c, cmd=2, callouts=[("0", "no draining line")])
B("case1", "Fix it. Send SIGTERM, then wait in a loop until the old process is gone. In production, add a grace period and only then escalate to SIGKILL.",
  "term", case=c, cmd=3, callouts=[])
B("case1", "Run the same test again. The slow request completes with two hundred, and the old app's log now shows it received SIGTERM, drained, and exited.",
  "term", case=c, cmd=4, callouts=[("slow request: 200", "finished"), ("drained, exiting", "graceful stop")])
# ---- case 2
c = 1
B("case2",
  "Incident two. This morning's deploy of version four aborted: never became healthy. Nobody changed the app between version three and four. Ops notes that the stop step always reports success. "
  "Make the deploy work, and make sure exactly one copy of the app runs after it.",
  "ticket", case=c)
B("case2", "Run the deploy. It aborts, and the old version stays live. That's the safe behavior, so the question is why version four is unhealthy.",
  "term", case=c, cmd=0, callouts=[("never became healthy", "deploy aborted")])
B("case2", "Look at the port version four wanted. Something already answers there, and it says ok v two. ss shows two python processes listening, one on each port. A stale old copy still owns the port.",
  "term", case=c, cmd=1, callouts=[("ok v2", "an old release answers"), (":9002", "the port v4 wants")])
B("case2", "The process tree shows why. One python is a child of the run app wrapper, and the other one has been reparented to PID one. It leaked.",
  "term", case=c, cmd=2, callouts=[("run-app.sh", "the wrapper"), ("python3 /opt/prodbreak/app.py", "orphaned copies")])
B("case2", "Here's the cause. The wrapper's last line starts python without exec. The pid file holds the wrapper's PID, so SIGTERM kills the shell, and the real app never receives it.",
  "term", case=c, cmd=3, callouts=[("python3 /opt/prodbreak/app.py", "no exec in front")])
B("case2", "Fix it in three parts. Add exec, so the wrapper becomes the app. Kill the leaked copy on port nine thousand two. Deploy again. It works.",
  "term", case=c, cmd=4, callouts=[("done, serving v4", "deployed")])
B("case2", "One last sweep: stop the leftover from the previous slot, which still has the old wrapper. Now pgrep counts exactly one copy. Remember: a signal goes to one PID, and a wrapper that doesn't exec swallows it.",
  "term", case=c, cmd=5, callouts=[("1", "exactly one app running")])
# ---- case 3
c = 2
B("case3",
  "Incident three. For a couple of seconds after every deploy, a stream of users gets five oh two, then everything is fine. The new version needs about three seconds to warm up, and the deploy script has a pause that was added to give it time. "
  "Last month's version started in two hundred milliseconds, so it worked. Not a single non-two-hundred response is allowed while traffic flows.",
  "ticket", case=c)
B("case3", "Send ten requests a second while deploying. Two hundreds, then a run of five oh twos right after the switch, and then two hundreds again.",
  "term", case=c, cmd=0, callouts=[("502", "users hit a cold version")])
B("case3", "What does the script do between start and switch? Sleep for half a second. A fixed guess, not a check.",
  "term", case=c, cmd=1, callouts=[("sleep 0.5", "a guess, not a health check")])
B("case3", "nginx agrees. Connection refused: it sent traffic to a port where nothing was listening yet.",
  "term", case=c, cmd=2, callouts=[("Connection refused", "traffic sent too early")])
B("case3", "Replace the sleep with a readiness gate: poll the health endpoint of the new version until it says ok with the right version number.",
  "term", case=c, cmd=3, callouts=[])
B("case3", "Same traffic, same deploy, and every single response is two hundred. The switch only happens when the new version is ready. Readiness is not the same as the process existing.",
  "term", case=c, cmd=4, callouts=[("200 200 200", "zero failures")])
# ---- case 4
c = 3
B("case4",
  "Incident four. The app side is clean now: new versions are gated on readiness and the old one drains. But long requests still break during a deploy. The app logs show nothing wrong. "
  "The app finishes the work, and then has nobody to hand the answer to.",
  "ticket", case=c)
B("case4", "Run the slow request through a deploy. This time the status is zero zero zero: curl got no answer at all, the connection was cut.",
  "term", case=c, cmd=0, callouts=[("slow request: 000", "connection dropped")])
B("case4", "Look at how the script switches nginx. It stops nginx, waits half a second, and starts it again. A fast stop closes every live connection.",
  "term", case=c, cmd=1, callouts=[("-s stop", "kills live connections")])
B("case4", "The old app's log has the other half of the story. It drained correctly, but writing the answer failed with a broken pipe, because the client on the other end was already gone.",
  "term", case=c, cmd=2, callouts=[("BrokenPipeError", "nobody to answer")])
B("case4", "Replace the stop and start with nginx dash s reload. A reload starts new workers with the new config, and lets the old workers finish their requests before they exit.",
  "term", case=c, cmd=3, callouts=[])
B("case4", "Run it again. The slow request comes back with two hundred. Remember: restart drops connections, reload doesn't.",
  "term", case=c, cmd=4, callouts=[("slow request: 200", "fixed")])
# ---- recap
B("recap",
  "So, a zero-downtime deploy keeps three promises. Stop the old version with SIGTERM and wait, never with kill dash nine. Make sure the signal reaches the real app, with exec in the wrapper. "
  "Switch traffic only when the new version is healthy. And reload the proxy, never restart it. Next lab: find the five xx spike.",
  "recap")
