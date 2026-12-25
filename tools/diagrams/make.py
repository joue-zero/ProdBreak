#!/usr/bin/env python3
"""Draw every lab diagram:  python3 tools/diagrams/make.py   (needs rsvg-convert)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from lib import *
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
def out(lab, name):
    d = os.path.join(ROOT, "fundamentals", lab, "assets"); os.makedirs(d, exist_ok=True)
    return os.path.join(d, name)

# ---------------------------------------------------------------- 03 ladder
def d03():
    c = Canvas(1200, 600, "Four questions, in order", "Almost every \"the service is down\" story is answered by one of these rungs")
    rows = [("Is it running?", "A process that is not there cannot serve anything", "ps  ·  pgrep  ·  ss -ltnp", BLUE),
            ("If not, how did it die?", "The exit code says how, before you read a log line", "exit code  +  the log", RED),
            ("If yes but broken: what limits?", "Open files, memory, disk: it may have hit a ceiling", "/proc/PID/limits  ·  df  ·  free", AMBER),
            ("What is it holding?", "Files, ports and deleted-but-open data", "ls -l /proc/PID/fd", PURPLE)]
    y = 130
    c.o.append(f'<line x1="92" y1="{y+40}" x2="92" y2="{y+3*110+40}" stroke="{LINE}" stroke-width="4" stroke-dasharray="2 10" stroke-linecap="round"/>')
    for i, (q, s, cmd, col) in enumerate(rows):
        yy = y + i * 110
        c.box(60, yy, 1080, 92, col, CARD, 16, 2)
        c.circle(92, yy + 46, 24, col, i + 1, size=22)
        c.text(142, yy + 40, q, 24, FG, "700"); c.text(142, yy + 68, s, 16, DIM)
        w = len(cmd) * 11.8 + 40
        c.pill(1110 - w, yy + 27, cmd, col, 17, mono=True, pad=18, h=38)
    c.save(out("03-service-wont-stay-up", "ladder"))

# ---------------------------------------------------------------- 04 handshake
def d04():
    c = Canvas(1200, 880, "The TCP handshake, and the three ways it fails", "How it fails is the first clue: speed and silence tell you who to look at")
    xs, xe = 430, 730
    lanes = [("HANDSHAKE", "works", GREEN, [("SYN", 1), ("SYN-ACK", -1), ("ACK", 1)], "something is listening: HTTP can begin"),
             ("REFUSED", "instant", RED, [("SYN", 1), ("RST", -1)], "host is UP, nothing listens on that address:port"),
             ("TIMEOUT", "seconds of waiting", AMBER, [("SYN", 1), ("SYN retry  (1 s)", 1), ("SYN retry  (3 s)", 1)], "packets vanish: firewall DROP, wrong IP, host down"),
             ("RESET", "after connecting", PURPLE, [("connected", 0), ("RST", -1)], "accepted, then killed: crash, allowlist, TLS/ACL rule")]
    y = 128
    for name, tag, col, msgs, why in lanes:
        h = 36 + 44 * (len(msgs) + (1 if name == "TIMEOUT" else 0)) + 40 if False else 120 + 44 * (len(msgs) + (1 if name == "TIMEOUT" else 0) - 1) + 20
        c.box(48, y, 1104, h, col, CARD, 18, 2)
        c.text(80, y + 90, name, 24, col, "800"); c.text(80, y + 118, tag, 16, DIM)
        for xx, lab in ((xs, "client"), (xe, "server")):
            c.box(xx - 55, y + 16, 110, 34, LINE, BG, 10, 2); c.text(xx, y + 39, lab, 16, DIM, "600", "middle")
            c.o.append(f'<line x1="{xx}" y1="{y+50}" x2="{xx}" y2="{y+h-14}" stroke="{LINE}" stroke-width="2" stroke-dasharray="4 6"/>')
        for k, (m, d) in enumerate(msgs):
            ay = y + 82 + k * 44
            if d == 0:
                c.circle((xs + xe) // 2, ay, 7, col); c.text((xs + xe) // 2 + 18, ay + 6, m + "  ✓", 17, col, "700"); continue
            a, b = (xs + 6, xe - 6) if d == 1 else (xe - 6, xs + 6)
            c.arrow(a, ay, b, ay, col, 3, head=12)
            c.text((xs + xe) // 2, ay - 9, m, 16, FG, "600", "middle")
        if name == "TIMEOUT": c.text((xs + xe) // 2, y + 82 + 3 * 44 + 6, "… silence …", 17, col, "700", "middle")
        ws, ln, wl = why.split(), "", []
        for w in ws:
            if len(ln + w) > 27: wl.append(ln.strip()); ln = ""
            ln += w + " "
        wl.append(ln.strip()); c.lines(800, y + h / 2 - 4 * (len(wl) - 1) + 2, wl, 17, FG, "500", lh=26)
        y += h + 18
    c.h = y + 10
    c.o[0] = f'<rect width="{c.w}" height="{c.h}" rx="22" fill="{BG}"/>'; c.o[1] = f'<rect x="1" y="1" width="{c.w-2}" height="{c.h-2}" rx="21" fill="none" stroke="{LINE}" stroke-width="2"/>'
    c.save(out("04-refused-timeout-reset", "handshake"))

# ---------------------------------------------------------------- 05 http by hand
def d05():
    c = Canvas(1200, 700, "HTTP is plain text over a TCP connection", "A strict parser reads exactly these bytes. Anything missing or miscounted ends in a 400, or a hang")
    def panel(x, title, col, rows):
        c.box(x, 130, 540, 330, col, "#0a0e13", 16, 2)
        c.text(x + 24, 168, title, 16, col, "800")
        for i, (txt, tag, tcol) in enumerate(rows):
            yy = 210 + i * 46
            c.text(x + 24, yy, txt, 18, FG if tcol else DIM, "500", mono=True)
            if tag: c.pill(x + 24 + len(txt) * 12.3 + 22, yy - 22, tag, tcol, 13, h=28, pad=11)
    panel(48, "REQUEST  (client → server)", BLUE,
          [("GET /orders HTTP/1.1", "request line", BLUE), ("Host: orders.example.com", "required", RED),
           ("User-Agent: demo/1.0", "", BLUE), ("Connection: close", "", BLUE), ("⏎  (blank line)", "ends headers", AMBER)])
    panel(612, "RESPONSE  (server → client)", GREEN,
          [("HTTP/1.1 200 OK", "status line", GREEN), ("Content-Type: text/plain", "", GREEN),
           ("Content-Length: 19", "bytes to wait for", AMBER), ("⏎  (blank line)", "", AMBER), ("orders-api: 200 OK", "body, 19 bytes", GREEN)])
    facts = [("1", "Servers are strict parsers", "Missing Host, a malformed line or a huge header gets a 400 before your app ever sees it.", RED),
             ("2", "Framing is by length", "Content-Length says how many body bytes to wait for. Send fewer and the server waits, then times out.", AMBER),
             ("3", "One protocol per port", "Plain HTTP to a TLS port (or the reverse) is gibberish to the server, and it says so.", PURPLE)]
    for i, (n, t, s, col) in enumerate(facts):
        x = 48 + i * 372
        c.box(x, 490, 352, 170, col, CARD, 16, 2); c.circle(x + 36, 530, 18, col, n, size=18)
        c.text(x + 66, 537, t, 19, FG, "700")
        words, line, ls = s.split(), "", []
        for w in words:
            if len(line + w) > 34: ls.append(line.strip()); line = ""
            line += w + " "
        ls.append(line.strip()); c.lines(x + 22, 580, ls, 16, DIM, lh=24)
    c.save(out("05-bad-request-by-hand", "http-anatomy"))

# ---------------------------------------------------------------- 06 two connections
def d06():
    c = Canvas(1200, 760, "A proxy makes two separate connections", "A 502 is born on connection B: \"I asked the app and what came back was unusable\"")
    nodes = [(60, "USER", "the client", BLUE), (470, "PROXY", "nginx · ALB · ingress", GREEN), (880, "APP", "the upstream", RED)]
    for x, t, s, col in nodes:
        c.box(x, 140, 260, 120, col, CARD, 18, 3); c.text(x + 130, 192, t, 28, col, "800", "middle"); c.text(x + 130, 226, s, 16, DIM, anchor="middle")
    c.arrow(322, 200, 468, 200, GREEN, 5); c.arrow(732, 200, 878, 200, RED, 5)
    c.pill(345, 138, "A", GREEN, 20, w if (w := 0) else None) if False else None
    c.circle(395, 160, 22, GREEN, "A"); c.text(395, 228, "works", 15, GREEN, "700", "middle")
    c.circle(805, 160, 22, RED, "B"); c.text(805, 228, "breaks", 15, RED, "700", "middle")
    c.text(600, 316, "Connection B can go wrong in exactly three ways", 22, FG, "700", "middle")
    cards = [("REFUSED", "Nothing was listening where the proxy looked", "connect() failed (111: Connection refused)", RED),
             ("DROPPED", "The connection opened, then died before a full reply", "upstream prematurely closed connection\nConnection reset by peer", AMBER),
             ("INVALID", "The app answered, but not in valid HTTP", "upstream sent invalid header\nno valid HTTP/1.0 header", PURPLE)]
    for i, (t, s, log, col) in enumerate(cards):
        x = 48 + i * 372
        c.box(x, 346, 352, 340, col, CARD, 18, 2)
        c.text(x + 24, 392, t, 26, col, "800")
        words, line, ls = s.split(), "", []
        for w in words:
            if len(line + w) > 34: ls.append(line.strip()); line = ""
            line += w + " "
        ls.append(line.strip()); c.lines(x + 24, 428, ls, 17, FG, lh=26)
        c.box(x + 18, 520, 316, 84, LINE, "#0a0e13", 10, 1)
        for k, l in enumerate(log.split("\n")): c.text(x + 30, 553 + k * 26, l.replace("connect() failed (111: Connection refused)", "connect() failed (111:").replace("upstream prematurely closed connection", "upstream prematurely closed…").replace("upstream sent invalid header", "upstream sent invalid header"), 14, DIM, mono=True)
        if t == "REFUSED": c.text(x + 30, 579, "Connection refused)", 14, DIM, mono=True)
        c.text(x + 24, 648, ["→ check the port and the bind", "→ read the app's own log", "→ check the protocol (HTTP vs TLS)"][i], 16, col, "600")
    c.save(out("06-bad-gateway-502", "two-connections"))

# ---------------------------------------------------------------- 07 503 decision
def d07():
    c = Canvas(1200, 740, "A 503 is a decision, not a surprise", "The proxy is alive and has concluded: \"I have no backend I'm willing to send this to right now\"")
    c.box(60, 190, 220, 110, BLUE, CARD, 18, 3); c.text(170, 236, "USER", 26, BLUE, "800", "middle"); c.text(170, 270, "request", 16, DIM, anchor="middle")
    c.box(420, 150, 340, 190, AMBER, CARD, 20, 3); c.text(590, 196, "PROXY / LB", 26, AMBER, "800", "middle")
    c.text(590, 238, "\"who can take", 18, FG, "500", "middle"); c.text(590, 264, "this request?\"", 18, FG, "500", "middle")
    c.pill(500, 290, "decision point", AMBER, 14, pad=14, h=30)
    c.arrow(282, 245, 418, 245, BLUE, 5)
    for y, n in ((160, "app1"), (260, "app2")):
        c.box(920, y, 220, 80, RED, CARD, 14, 2); c.text(1030, y + 36, n, 22, FG, "700", "middle"); c.text(1030, y + 62, "unhealthy / draining", 14, RED, "600", "middle")
        c.arrow(762, 245 if n == "app2" else 245, 918, y + 40, DIM, 3, dash="8 8")
    c.box(420, 372, 340, 52, RED, "#2a1416", 14, 2); c.text(590, 406, "503  nobody can  (or nobody may)", 17, RED, "800", "middle")
    c.arrow(590, 342, 590, 370, RED, 4)
    c.text(48, 484, "Who made the decision, and why?", 22, FG, "700")
    deciders = [("Health checks", "every backend failed", "ALB: no healthy targets\nK8s: 0 ready endpoints", GREEN),
                ("Operator / script", "drained or in maint", "deploy tooling that\nstopped halfway", BLUE),
                ("Maintenance flag", "returned on purpose", "feature flag\ndeploy script", PURPLE),
                ("Load shedding", "rate limit, full queue", "limit_req · maxconn\nautoscaling lag", AMBER),
                ("The app itself", "dependency down", "503 + Retry-After\ngraceful degradation", RED)]
    for i, (t, s, ex, col) in enumerate(deciders):
        x = 48 + i * 224
        c.box(x, 506, 208, 200, col, CARD, 16, 2); c.text(x + 16, 544, t, 18, col, "800"); c.text(x + 16, 574, s, 14, FG, "500")
        c.lines(x + 16, 622, ex.split("\n"), 13, DIM, lh=22)
    c.save(out("07-service-unavailable-503", "decision"))

# ---------------------------------------------------------------- 08 504 stopwatch
def d08():
    c = Canvas(1200, 680, "A 504 means a clock fired", "The request went in. The reply did not arrive before the proxy's stopwatch ran out. The app may still be working")
    nodes = [(48, "USER", BLUE), (338, "PROXY", GREEN), (628, "APP", AMBER), (918, "DB / OTHERS", PURPLE)]
    for x, t, col in nodes:
        c.box(x, 140, 230, 90, col, CARD, 16, 3); c.text(x + 115, 196, t, 24, col, "800", "middle")
    for i, lab in enumerate("ABC"):
        x1 = 48 + i * 290 + 232; c.arrow(x1, 185, x1 + 54, 185, DIM, 4); c.text(x1 + 27, 168, lab, 16, DIM, "700", "middle")
    c.text(453, 262, "⏱ stopwatch starts here", 16, GREEN, "700", "middle")
    c.text(48, 332, "Race between the clocks", 22, FG, "700")
    ax, aw = 200, 900
    sc = aw / 8
    for t in range(0, 9):
        c.o.append(f'<line x1="{ax+t*sc}" y1="372" x2="{ax+t*sc}" y2="520" stroke="{LINE}" stroke-width="1" stroke-dasharray="3 6"/>')
        c.text(ax + t * sc, 548, f"{t}s", 14, DIM, anchor="middle")
    c.text(48, 410, "proxy timeout", 16, GREEN, "700"); c.box(ax, 388, 3 * sc, 36, GREEN, "#10281a", 8, 2); c.text(ax + 12, 412, "proxy_read_timeout 3s", 14, GREEN, "700")
    c.text(ax + 3 * sc + 14, 412, "✗  504 Gateway Timeout sent to the user", 16, RED, "800")
    c.text(48, 480, "app work", 16, AMBER, "700"); c.box(ax, 458, 5 * sc, 36, AMBER, "#2d2410", 8, 2); c.text(ax + 12, 482, "export takes ~5 s", 14, AMBER, "700")
    c.text(ax + 5 * sc + 14, 482, "…and logs a perfectly good 200", 16, DIM, "600")
    c.box(48, 580, 1104, 70, AMBER, CARD, 14, 2)
    c.text(72, 612, "Signature clue:", 17, AMBER, "800"); c.text(215, 612, "failures at exactly N.00 seconds are a configured timeout. Real slowness jitters.", 17, FG, "500")
    c.text(72, 636, "Ask: which stopwatch fired?  ·  where did the time go?  ·  why is that hop slow?", 15, DIM)
    c.save(out("08-gateway-timeout-504", "stopwatch"))

def d08b():
    c = Canvas(1200, 360, "Two nginx layers: who produced the 504?", "Only the layer whose own timer fired owns the error. The edge just relays it")
    boxes = [(48, "EDGE", "nginx :8080", "timeout 60s", "relays the 504", BLUE),
             (468, "GATEWAY", "nginx :8081", "timeout 3s", "its timer fired: 504", RED),
             (888, "APP", ":3000", "work ≈ 5s", "works, just slow", AMBER)]
    for x, t, s, k, v, col in boxes:
        c.box(x, 120, 264, 190, col, CARD, 18, 3); c.text(x + 132, 162, t, 26, col, "800", "middle"); c.text(x + 132, 192, s, 16, DIM, anchor="middle")
        c.pill(x + 52, 214, k, col, 16, mono=True, pad=14, h=34); c.text(x + 132, 282, v, 16, FG, "600", "middle")
    c.arrow(314, 215, 466, 215, DIM, 4); c.arrow(734, 215, 886, 215, DIM, 4)
    c.text(390, 198, "504", 15, RED, "800", "middle"); c.text(810, 198, "5 s", 15, AMBER, "800", "middle")
    c.save(out("08-gateway-timeout-504", "two-layers"))

# ---------------------------------------------------------------- 09 500
def d09():
    c = Canvas(1200, 750, "A 500 is the app talking, not the path", "The proxy did its job: it forwarded the request and relayed a valid reply. The detail is in the app's log")
    nodes = [(48, "USER", "", BLUE), (338, "PROXY", "forwarded + relayed: fine", GREEN), (628, "APP", "ran its code, hit a problem", RED), (918, "DB / FILES / APIs", "", PURPLE)]
    for x, t, s, col in nodes:
        c.box(x, 130, 230, 110, col, CARD, 16, 3); c.text(x + 115, 180 if s else 197, t, 22 if len(t) > 10 else 26, col, "800", "middle")
        if s: c.text(x + 115, 214, s, 13, DIM, anchor="middle")
    for i in range(3): c.arrow(48 + i * 290 + 232, 185, 48 + i * 290 + 286, 185, DIM, 4)
    c.box(628, 262, 230, 40, RED, "#2a1416", 12, 2); c.text(743, 289, "HTTP 500 + stack trace", 15, RED, "800", "middle")
    c.arrow(743, 244, 743, 262, RED, 3)
    c.text(48, 360, "Almost every 500 is one of five things changing under the code", 22, FG, "700")
    rows = [("Config / env / secrets", "KeyError: 'SOME_VAR'", AMBER), ("A dependency", "Connection refused · timeouts · auth", BLUE),
            ("Permissions / environment", "PermissionError · No space left on device", PURPLE), ("The data or the schema", "no such column · NoneType has no attribute", GREEN),
            ("The code itself", "any exception in your own file", RED)]
    for i, (t, s, col) in enumerate(rows):
        yy = 392 + i * 62
        c.box(48, yy, 1104, 50, col, CARD, 12, 2); c.circle(80, yy + 25, 15, col, i + 1, size=16)
        c.text(112, yy + 32, t, 19, FG, "700"); c.pill(1128 - (len(s) * 10 + 36), yy + 9, s, col, 15, mono=True, pad=14, h=32)
    c.text(48, 724, "Golden rule: curl -i through the proxy and straight to the app. Same 500 both ways = the app itself.", 16, DIM)
    c.save(out("09-internal-server-error-500", "app-says-no"))

# ---------------------------------------------------------------- 10 container
def d10():
    c = Canvas(1200, 560, "A container is one ordinary Linux process", "There is no \"container\" object in the kernel: the process is told to lie to in three ways")
    c.box(48, 130, 1104, 390, DIM, "#0a0e13", 24, 2, dash="10 8"); c.text(80, 172, "one normal Linux process", 18, DIM, "700")
    layers = [("NAMESPACES", "what it can SEE", "pid · net · mnt · uts · ipc · user", BLUE, "unshare"),
              ("CGROUPS", "how much it may USE", "memory · cpu · pids · io", AMBER, "limits  →  OOMKilled / 137"),
              ("IMAGE", "what filesystem it gets", "read-only layers · + a thin writable layer", GREEN, "chroot / overlayfs")]
    for i, (t, s, items, col, tool) in enumerate(layers):
        x = 80 + i * 352
        c.box(x, 205, 330, 290, col, CARD, 18, 3); c.text(x + 24, 252, t, 25, col, "800"); c.text(x + 24, 282, s, 17, FG, "600")
        c.o.append(f'<line x1="{x+24}" y1="304" x2="{x+306}" y2="304" stroke="{LINE}" stroke-width="2"/>')
        its = items.split(" · ") if " · " in items else [items]
        if len(its) < 4:
            for k, it in enumerate(its): c.pill(x + 24, 322 + k * 46, it.replace("+ ", ""), col, 15, mono=True, pad=12, h=32)
        if len(its) >= 4:
            cols = 3 if len(its) == 6 else 2
            for k, it in enumerate(its): c.pill(x + 24 + (k % cols) * (94 if cols == 3 else 140), 322 + (k // cols) * 46, it, col, 15, mono=True, pad=12, h=32)
        c.pill(x + 24, 442, tool, col, 14, mono=True, pad=12, h=34)
    c.save(out("10-containers-are-just-processes", "container-anatomy"))

# ---------------------------------------------------------------- 11 deploy
def d11():
    c = Canvas(1200, 780, "Zero-downtime deploys are three promises", "Break any one and errors appear only while a deploy runs")
    c.box(48, 130, 200, 90, BLUE, CARD, 16, 3); c.text(148, 186, "USERS", 24, BLUE, "800", "middle")
    c.box(340, 130, 200, 90, GREEN, CARD, 16, 3); c.text(440, 186, "nginx", 24, GREEN, "800", "middle")
    c.arrow(250, 175, 338, 175, DIM, 4)
    c.box(700, 120, 450, 70, AMBER, CARD, 14, 2); c.text(724, 150, "OLD version", 20, AMBER, "800"); c.text(724, 176, "serving · requests IN FLIGHT", 15, DIM)
    c.box(700, 210, 450, 70, PURPLE, CARD, 14, 2, dash="8 6"); c.text(724, 240, "NEW version", 20, PURPLE, "800"); c.text(724, 266, "starting up…", 15, DIM)
    c.arrow(542, 165, 698, 155, AMBER, 4); c.arrow(542, 195, 698, 245, PURPLE, 4, dash="8 8")
    c.text(48, 340, "The safe order", 22, FG, "700")
    steps = [("1", "START", "the new version beside the old one", None, BLUE),
             ("2", "WAIT", "until it is READY", "Promise 1: never send traffic to something not listening yet", GREEN),
             ("3", "SWITCH", "traffic with a graceful reload", "Promise 2: the proxy must not drop connections while switching", AMBER),
             ("4", "DRAIN", "then stop the old version", "Promise 3: let in-flight requests finish before it dies", RED)]
    for i, (n, v, s, p, col) in enumerate(steps):
        x = 48 + i * 280
        c.box(x, 372, 262, 216, col, CARD, 18, 3); c.circle(x + 38, 412, 20, col, n, size=20)
        c.text(x + 72, 420, v, 24, col, "800"); 
        words, line, ls = s.split(), "", []
        for w in words:
            if len(line + w) > 24: ls.append(line.strip()); line = ""
            line += w + " "
        ls.append(line.strip()); c.lines(x + 24, 466, ls, 17, FG, "600", lh=24)
        if i < 3: c.arrow(x + 264, 467, x + 278, 467, DIM, 3, head=9)
        if p:
            ws, ln, pl = p.split(), "", []
            for w in ws:
                if len(ln + w) > 30: pl.append(ln.strip()); ln = ""
                ln += w + " "
            pl.append(ln.strip()); c.lines(x + 24, 516, pl, 13, col, lh=19)
    c.box(48, 620, 1104, 130, CARD, CARD, 16, 1)
    c.text(72, 658, "The signal ladder", 19, FG, "800")
    c.pill(72, 676, "SIGTERM (15)", GREEN, 16, mono=True, h=36); c.text(290, 701, "\"please finish and exit\": the app decides", 17, FG, "500")
    c.pill(72, 696, "SIGKILL (9)", RED, 16, mono=True, h=36) if False else None
    c.pill(700, 676, "SIGKILL (9)", RED, 16, mono=True, h=36); c.text(875, 701, "the kernel ends it right now", 17, FG, "500")
    c.text(72, 736, "Orchestrators use the same ladder: SIGTERM, wait the grace period, then SIGKILL.", 15, DIM)
    c.save(out("11-zero-downtime-deploys", "safe-deploy"))

# ---------------------------------------------------------------- 12 slicing
def d12():
    c = Canvas(1200, 560, "Slice the same data until one slice concentrates the problem", "Errors spread evenly across a dimension? That dimension is not the cause. Piled up in one value? Look there next")
    c.box(48, 210, 250, 180, RED, CARD, 20, 3); c.text(173, 276, "5xx spike", 28, RED, "800", "middle"); c.text(173, 312, "a symptom,", 17, DIM, anchor="middle"); c.text(173, 338, "not a cause", 17, DIM, anchor="middle")
    qs = [("WHICH route / endpoint?", "one broken feature, or everything?", BLUE),
          ("WHEN did it start?", "line it up with a deploy, config push, cron, surge", GREEN),
          ("WHICH instance / region?", "one bad node hides inside a healthy average", AMBER),
          ("HOW MUCH, really?", "the rate depends on what you divide by", PURPLE)]
    for i, (q, s, col) in enumerate(qs):
        yy = 130 + i * 102
        c.box(420, yy, 732, 86, col, CARD, 16, 2); c.text(448, yy + 38, q, 22, col, "800"); c.text(448, yy + 66, s, 16, DIM)
        c.arrow(300, 300, 418, yy + 43, col, 3, head=10)
    c.text(48, 560 - 22, "Normalise ids first  ·  compare rates, not counts  ·  correlate with changes", 16, DIM)
    c.save(out("12-find-the-5xx-spike", "slicing"))

# ---------------------------------------------------------------- 13-15 data operations
def out_do(lab, name):
    d = os.path.join(ROOT, "data-operations", lab, "assets"); os.makedirs(d, exist_ok=True)
    return os.path.join(d, name)

def d13():
    c = Canvas(1200, 520, "From a complaint to a cause", "The same five moves for every ticket")
    rows = [("SCOPE", "Who? Since when?", "What changed?", BLUE), ("SPLIT", "CPU, memory,", "disk or network?", AMBER), ("NAME IT", "Which process?", "Who started it?", PURPLE), ("FIX", "The symptom,", "then the cause", GREEN), ("PROVE", "Test again from", "the user's side", RED)]
    for i, (t, a, b, col) in enumerate(rows):
        x = 48 + i * 226
        c.box(x, 160, 196, 210, col, CARD, 18, 3); c.circle(x + 98, 206, 24, col, i + 1)
        c.text(x + 98, 268, t, 22, col, "800", "middle"); c.text(x + 98, 306, a, 16, FG, anchor="middle"); c.text(x + 98, 332, b, 16, FG, anchor="middle")
        if i < 4: c.arrow(x + 198, 265, x + 224, 265, DIM, 3, head=9)
    c.text(48, 440, "The part that hurts is often the victim, not the culprit.", 20, FG, "700")
    c.text(48, 474, "If you only fix the symptom, the same ticket comes back tomorrow.", 17, DIM)
    c.save(out_do("13-linux-on-call", "moves"))

def d14():
    c = Canvas(1200, 480, "Find the last good stage", "Compare the row count at each stop. The fault is between the last good one and the next")
    st = [("Source", "5,000 rows", GREEN), ("Lake", "5,000 rows", GREEN), ("Warehouse", "3,100 rows", RED), ("Report", "wrong", RED)]
    for i, (t, n, col) in enumerate(st):
        x = 48 + i * 292
        c.box(x, 170, 226, 130, col, CARD, 18, 3); c.text(x + 113, 226, t, 24, FG, "800", "middle"); c.text(x + 113, 264, n, 19, col, "700", "middle")
        if i < 3: c.arrow(x + 230, 235, x + 288, 235, AMBER if i == 1 else DIM, 5 if i == 1 else 3, head=11)
    c.text(595, 344, "in this example, look here:", 18, AMBER, "700", "middle"); c.text(595, 372, "the job between the two", 18, AMBER, "700", "middle")
    c.text(48, 440, "Everything further right only repeats the mistake. Its errors are consequences.", 17, DIM)
    c.save(out_do("14-pipeline-and-access", "stages"))

def d15():
    c = Canvas(1200, 600, "HDFS stores, YARN shares", "Both halves run on the same machines")
    c.box(48, 130, 536, 420, BLUE, CARD, 20, 3); c.text(76, 178, "HDFS: storage", 24, BLUE, "800"); c.text(76, 210, "every block has 3 copies", 17, DIM)
    c.box(196, 232, 240, 58, BLUE, BG, 14, 2); c.text(316, 269, "NameNode", 20, FG, "700", "middle")
    for i, bl in enumerate((("A", "B"), ("A", "B"), ("A", "B"))):
        x = 76 + i * 164; dead = False
        c.arrow(316, 292, x + 74, 350, RED if dead else DIM, 3, head=9, dash="6 6" if dead else None)
        c.box(x, 352, 150, 130, RED if dead else GREEN, BG, 14, 3); c.text(x + 75, 384, "dn%d" % (i + 1), 19, FG, "700", "middle")
        for j, b in enumerate(bl): c.box(x + 20 + j * 58, 404, 50, 50, RED if dead else GREEN, CARD, 8, 2, "5 5" if dead else None); c.text(x + 45 + j * 58, 437, b, 19, RED if dead else GREEN, "700", "middle")
    c.text(76, 524, "Lose one machine, and A and B still have 2 copies", 16, DIM)
    c.box(616, 130, 536, 420, AMBER, CARD, 20, 3); c.text(644, 178, "YARN: CPU and memory", 24, AMBER, "800"); c.text(644, 210, "each queue has a limit", 17, DIM)
    c.text(644, 262, "the cluster, split into two queues", 17, FG, "700"); c.box(644, 276, 192, 60, AMBER, AMBER, 10, 2); c.text(740, 313, "queue 1", 19, BG, "800", "middle")
    c.box(836, 276, 288, 60, LINE, BG, 10, 2, "6 6"); c.text(980, 313, "queue 2", 17, DIM, anchor="middle")
    c.box(644, 390, 200, 60, AMBER, BG, 12, 3); c.text(744, 427, "your job", 19, AMBER, "700", "middle"); c.arrow(744, 388, 744, 342, AMBER, 4, dash="7 7")
    c.text(866, 414, "state ACCEPTED:", 17, FG, "700"); c.text(866, 440, "waiting for a table", 17, DIM)
    c.text(644, 524, "A job runs inside its queue's share", 16, DIM)
    c.save(out_do("15-hadoop-on-call", "hadoop"))

# ---------------------------------------------------------------- README banner
def banner():
    c = Canvas(1200, 400)
    c.text(60, 120, "ProdBreak", 64, FG, "800")
    c.text(60, 168, "Debug live production failures, not textbook definitions.", 20, DIM)
    c.text(60, 204, "Real interview questions. A broken system. You find it and fix it.", 18, DIM)
    codes = [("502", RED), ("503", AMBER), ("504", PURPLE), ("500", BLUE), ("RST", GREEN)]
    for i, (t, col) in enumerate(codes):
        c.pill(640 + i * 100, 60, t, col, 22, mono=True, pad=18, h=48)
    c.text(60, 236, "Runs free in your browser on Killercoda: a Linux VM or a Kubernetes cluster.", 18, FG, "600")
    steps = [("TRIAGE", BLUE), ("ISOLATE", AMBER), ("MITIGATE", GREEN), ("ROOT CAUSE", PURPLE)]
    x = 60
    for i, (t, col) in enumerate(steps):
        w = 230
        c.box(x, 270, w, 76, col, CARD, 16, 3); c.text(x + w / 2, 318, t, 22, col, "800", "middle")
        if i < 3: c.arrow(x + w + 4, 308, x + w + 56, 308, DIM, 3, head=10)
        x += w + 60
    d = os.path.join(ROOT, "docs"); os.makedirs(d, exist_ok=True)
    c.save(os.path.join(d, "banner"))

for f in (d03, d04, d05, d06, d07, d08, d08b, d09, d10, d11, d12, d13, d14, d15, banner):
    f(); print("drew", f.__name__)
