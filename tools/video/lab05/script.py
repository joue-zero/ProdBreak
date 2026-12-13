"""Beat list for the lab 05 video."""
BEATS = []
def B(scene, say, kind, **kw):
    BEATS.append(dict(scene=scene, say=say, kind=kind, **kw))

B("intro",
  "A client gets four hundred Bad Request, or a request just hangs, even though the server is healthy and curl from your laptop works. How do you debug it? "
  "That's the interview question behind lab five. In this video we solve all four incidents in the lab, with the real commands and the real output.",
  "title")
B("concept",
  "HTTP isn't magic. It's plain text over a TCP connection, read by a strict server. A request is a request line, then headers, one per line, then a blank line that ends the headers. "
  "The response mirrors it: a status line, headers, a blank line, and the body.",
  "anatomy")
B("concept",
  "Three facts explain almost every weird HTTP failure. Servers are strict parsers: a missing Host header, or a header that's too big, gets a four hundred before your app ever sees the request. "
  "Framing is by length: Content-Length says how many body bytes to wait for. And every port speaks one protocol: plain HTTP to a TLS port is gibberish to the server.",
  "anatomy")
# ---- case 1
c = 0
B("case1",
  "Incident one. A legacy client script started failing with four hundred Bad Request after the orders service moved behind nginx. "
  "But curl from the same machine works perfectly, and nobody wants to rewrite the legacy client.",
  "ticket", case=c)
B("case1", "Here's the script. It writes raw HTTP into a socket: a request line, a User-Agent, Connection close, and the blank line. Notice what's missing.",
  "term", case=c, cmd=0, callouts=[("no Host header", "look closely")])
B("case1", "Run it: four hundred Bad Request, straight from nginx.",
  "term", case=c, cmd=1, callouts=[("400 Bad Request", "rejected")])
B("case1", "Now look at what curl sends. The lines starting with a greater-than sign are the request. Curl sends a Host header. The script doesn't.",
  "term", case=c, cmd=2, callouts=[("Host: 127.0.0.1:8080", "curl sends it")])
B("case1", "And nginx's error log says it in plain words: client sent HTTP one point one request without Host header. HTTP one point one makes Host mandatory.",
  "term", case=c, cmd=3, callouts=[("without \"Host\" header", "the cause")])
B("case1", "Add the header inside the script, and it returns two hundred. The app never even saw the bad request. nginx rejected it first.",
  "term", case=c, cmd=4, callouts=[("200 OK", "fixed")])
# ---- case 2
c = 1
B("case2",
  "Incident two. The orders service moved to HTTPS on port eighty four forty three. A billing job now prints a four hundred Bad Request page every time, "
  "even though curl with dash k to the https address works.",
  "ticket", case=c)
B("case2", "The job's config still has an http address, on the HTTPS port.",
  "term", case=c, cmd=0, callouts=[("http://", "wrong scheme")])
B("case2", "The server tells you in plain words: the plain HTTP request was sent to HTTPS port. Read the response body carefully.",
  "term", case=c, cmd=1, callouts=[("plain HTTP to HTTPS port", "the server says it")])
B("case2", "With https, the TLS handshake starts first, and then HTTP can begin. Same port, different protocol.",
  "term", case=c, cmd=2, callouts=[("TLS handshake", "this must come first")])
B("case2", "Change the scheme to https, and it works. The script already passes dash k because the certificate is self-signed here. In production, trust the issuing CA instead.",
  "term", case=c, cmd=3, callouts=[("200 OK", "fixed")])
# ---- case 3
c = 2
B("case3",
  "Incident three. A growing number of customers get four hundred Bad Request, and the app logs never show those requests. "
  "It only hits people who've been logged in a while, and clearing cookies fixes it.",
  "ticket", case=c)
B("case3", "A plain request works. So the server is fine.",
  "term", case=c, cmd=0, callouts=[("small: 200", "plain request is fine")])
B("case3", "Now send a cookie of about three thousand bytes. Four hundred.",
  "term", case=c, cmd=1, callouts=[("3KB cookie: 400", "reproduced")])
B("case3", "nginx's error log: client sent too long header line. The request was rejected before it reached the app, which is why the app logs are silent.",
  "term", case=c, cmd=2, callouts=[("too long header line", "rejected by nginx")])
B("case3", "The config limits every header line to one kilobyte.",
  "term", case=c, cmd=3, callouts=[("4 1k", "smaller than the cookie")])
B("case3", "Raise the limit to sixteen kilobytes, reload, and the big cookie works. That treats the symptom. The real fix is to stop the cookie growing: keep session state on the server and store only an ID.",
  "term", case=c, cmd=4, callouts=[("200 OK", "fixed")])
# ---- case 4
c = 3
B("case4",
  "Incident four. The legacy system creates orders with POST. Every create call hangs for about five seconds, then returns an empty reply, "
  "and nginx logs a four oh eight. Curl from the same machine returns two oh one instantly.",
  "ticket", case=c)
B("case4", "Look at the script. The body is item equals widget and quantity equals three. And it promises a Content-Length of one hundred.",
  "term", case=c, cmd=0, callouts=[("LEN=100", "but the body is 17 bytes")])
B("case4", "Run it: five seconds of waiting.",
  "term", case=c, cmd=1, callouts=[("5 seconds", "a hang")])
B("case4", "The access log shows a four oh eight. nginx waited for the missing eighty three bytes, gave up, and closed the connection without answering.",
  "term", case=c, cmd=2, callouts=[("408", "request timeout")])
B("case4", "Compute the length from the real body instead of typing it. Now it returns two oh one in a few milliseconds. A Content-Length must always be computed, never typed.",
  "term", case=c, cmd=3, callouts=[("201 Created", "fixed")])
# ---- recap
B("recap",
  "So, four hundreds by hand. Look at the exact bytes the client sends and compare them with what the server expects. "
  "No Host header: add it. Plain HTTP to a TLS port: use https. A header over the limit: raise the buffer, and shrink the cookie. "
  "A Content-Length that lies: the server waits, then times out. Next lab: the bad gateway, five oh two.",
  "recap")
