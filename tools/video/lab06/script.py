"""Beat list for the lab 06 video."""
BEATS = []
def B(scene, say, kind, **kw):
    BEATS.append(dict(scene=scene, say=say, kind=kind, **kw))

B("intro",
  "Users see five oh two Bad Gateway. nginx is up. A teammate says restart everything. How do you find out what's really wrong? "
  "That's the interview question behind lab six. In this video we solve all four incidents in the lab, with the real commands and the real output.",
  "title")
B("concept",
  "A proxy like nginx or a load balancer keeps two connections: one from the client to the proxy, and one from the proxy to the app. "
  "A five oh two means the second one failed. The proxy was fine. It reached for the app and got something unusable.",
  "anatomy")
B("concept",
  "There are three buckets. Refused: nothing is listening at that address. Invalid: something answered, but not in a language the proxy understands. "
  "Dropped: the connection was accepted, then closed with no answer. The proxy's error log tells you which bucket you're in, and curl straight to the app proves who is at fault.",
  "anatomy")
# ---- case 1
c = 0
B("case1",
  "Incident one. Curl to the front door returns five oh two Bad Gateway. nginx is running. A teammate in chat insists the app must be down, restart everything. "
  "Don't restart blindly. Prove the cause first.",
  "ticket", case=c)
B("case1", "First, confirm the symptom: five oh two, from nginx.",
  "term", case=c, cmd=0, callouts=[("502 Bad Gateway", "symptom")])
B("case1", "Now ask the proxy what it saw. Connection refused, while connecting to upstream, on port three thousand and one. That's the refused bucket: nothing was listening at that address.",
  "term", case=c, cmd=1, callouts=[("Connection refused", "refused bucket"), (":3001", "nginx tried this port")])
B("case1", "So what is actually listening? The app is on port three thousand, not three thousand and one. nginx is on eighty eighty, as expected.",
  "term", case=c, cmd=2, callouts=[("127.0.0.1:3000", "the app is here")])
B("case1", "And curl straight to the app, bypassing the proxy, returns two hundred. The app was never down. A restart would have fixed nothing.",
  "term", case=c, cmd=3, callouts=[("200 OK", "the app is healthy")])
B("case1", "Point nginx at the right port, reload, and the front door works. One word in a config file, found by reading the log.",
  "term", case=c, cmd=4, callouts=[("200 OK", "fixed")])
# ---- case 2
c = 1
B("case2",
  "Incident two. Security mandated internal TLS, so the app moved to HTTPS on port thirty four forty three. Right after the change, the front door returns five oh two. "
  "The app is up, and curl with dash k straight to it works. Users must keep using plain http.",
  "ticket", case=c)
B("case2", "Same symptom: five oh two.",
  "term", case=c, cmd=0, callouts=[("502 Bad Gateway", "again")])
B("case2", "This time nginx's message is vague: connection reset by peer. Something answered, then hung up. That points at the invalid bucket, so read the app's log too.",
  "term", case=c, cmd=1, callouts=[("reset by peer", "vague on its own")])
B("case2", "The app says it: TLS handshake failed, and the reason is HTTP request. nginx spoke plain HTTP to a TLS port.",
  "term", case=c, cmd=2, callouts=[("HTTP_REQUEST", "the real clue")])
B("case2", "Curl with dash k directly to the app works, so the app is fine.",
  "term", case=c, cmd=3, callouts=[("200 OK", "app is fine")])
B("case2", "Change proxy pass to https, reload, and plain http still works for users. The encryption is only between nginx and the app.",
  "term", case=c, cmd=4, callouts=[("https://", "proxy_pass scheme"), ("200 OK", "fixed")])
# ---- case 3
c = 2
B("case3",
  "Incident three. Some order pages return five oh two. Support says orders one and three load, two and four are broken, it's random, maybe the network. "
  "The app never restarts. Is it really random?",
  "ticket", case=c)
B("case3", "Loop over the orders. It's not random: two and four fail every time. Deterministic means data, not the network.",
  "term", case=c, cmd=0, callouts=[("order 2 -> 502", "always"), ("order 4 -> 502", "always")])
B("case3", "nginx says: upstream prematurely closed connection. The app accepted the request, then closed with no answer. That's the dropped bucket.",
  "term", case=c, cmd=1, callouts=[("prematurely closed", "dropped bucket")])
B("case3", "So the answer is in the app's log. A traceback: type error, none type is not subscriptable. The code indexes into a customer that's none.",
  "term", case=c, cmd=2, callouts=[("NoneType", "customer is null")])
B("case3", "Line twenty six reads the email straight out of the customer. Orders two and four are guest orders, with no customer.",
  "term", case=c, cmd=3, callouts=[("order[\"customer\"][\"email\"]", "crashes on guests")])
B("case3", "Handle the missing customer, restart the app, and all four orders return two hundred. An unknown order should return four oh four, a client error, never a gateway error.",
  "term", case=c, cmd=4, callouts=[("200", "all four fixed")])
# ---- case 4
c = 3
B("case4",
  "Incident four, the sneakiest. Intermittent five oh twos, and the pattern is odd: the first request after a quiet period fails, and an immediate retry works. "
  "Busy periods are fine. The front door here is a gateway, a stand-in for a managed load balancer like an AWS ALB, and you don't control it. It keeps a connection to the app and reuses it.",
  "ticket", case=c)
B("case4", "Reproduce it: three requests, three seconds apart. The second one fails.",
  "term", case=c, cmd=0, callouts=[("request 2 -> 502", "after a pause")])
B("case4", "The gateway's log: remote end closed connection without response. It reused a connection that the app had already closed.",
  "term", case=c, cmd=1, callouts=[("RemoteDisconnected", "stale connection")])
B("case4", "Why? The app closes idle connections after two seconds. The gateway assumes they stay open for sixty.",
  "term", case=c, cmd=2, callouts=[("KEEPALIVE_TIMEOUT=2", "shorter than the gateway's")])
B("case4", "Raise the app's keep-alive to seventy five seconds, longer than the gateway's sixty, and the pauses stop failing. The rule: the idle timeout closer to the app must be longer than the one in front of it.",
  "term", case=c, cmd=3, callouts=[("75", "app > gateway"), ("200", "fixed")])
# ---- recap
B("recap",
  "So, five oh two. The proxy reached for the app and got something unusable. Read the proxy's error log to pick the bucket. "
  "Refused: wrong address, or the app is down. Invalid: a protocol mismatch, so check the app's log. Dropped: the app crashed or closed the socket. "
  "And for failures right after idle periods, suspect an idle timeout mismatch. Next lab: service unavailable, five oh three.",
  "recap")
