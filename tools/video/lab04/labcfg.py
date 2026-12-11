"""Lab 04 visuals."""
NUM = "04"; TICKET_BASE = 400
NEXT = "Next:  Lab 05 — a bad request, by hand"
_names = "W H BG PANEL LINE FG DIM AMBER BLUE GREEN RED OUTC MONO SANS SANS28 SANSB28 SANSB44 SANSB78 SANSB22 rrect wrap".split()
def _bind(R):
    g = globals()
    for n in _names: g[n] = getattr(R, n)

CASES = [
    dict(n=1, title="Connection refused, instantly", goal="curl the machine's IP on port 8080 returns  orders-api: 200 OK",
         bullets=["Orders service moved to this host", "Clients get refused the instant they call", "Owner: it's running and answering"]),
    dict(n=2, title="Connection timed out", goal="the same curl returns  orders-api: 200 OK, quickly",
         bullets=["A security hardening change last night", "Clients hang, then give up", "Works on localhost, process is up"]),
    dict(n=3, title="Connection reset by peer", goal="the same curl returns  orders-api: 200 OK, without opening it to the world",
         bullets=["Not instant, not slow: connects, then killed", "Works on localhost", "Firewall is empty, app listens on all addresses"]),
    dict(n=4, title="Refused, but the service is healthy", goal="curl orders.internal:8080 returns  orders-api: 200 OK",
         bullets=["The client calls orders.internal", "Service healthy, nothing changed in the app", "Another team: DNS must be broken"]),
]
HEAD = {"intro": "", "concept": "Before the commands", "case1": "Case 1 · refused", "case2": "Case 2 · timeout",
        "case3": "Case 3 · reset", "case4": "Case 4 · stale DNS", "recap": "Recap"}

def card_title(d, p, R):
    _bind(R)
    d.rectangle((0, 0, 14, H), fill=AMBER)
    d.text((140, 200), "LAB 04", font=SANSB44, fill=AMBER)
    d.text((140, 270), "Can't connect:", font=SANSB78, fill=FG)
    d.text((140, 370), "refused, timed out, or reset?", font=SANSB78, fill=FG)
    rrect(d, (140, 500, W - 140, 710), 20, fill=PANEL, outline=LINE, width=2)
    d.text((180, 520), "INTERVIEW QUESTION", font=SANSB22, fill=DIM)
    q = "“A client can't connect to a service. How do you tell refused from timed out from reset, and what does each one tell you?”"
    for i, ln in enumerate(wrap(d, q, SANS, W - 140 * 2 - 80)):
        d.text((180, 570 + i * 50), ln, font=SANS, fill=FG)
    chips = ["1  Bind address", "2  Firewall DROP", "3  Allowlist reset", "4  Stale DNS"]
    x = 140
    for i, c in enumerate(chips):
        if p >= 0.35 + i * 0.12:
            w = SANSB28.getlength(c) + 44
            rrect(d, (x, 760, x + w, 816), 28, fill=PANEL, outline=AMBER, width=2)
            d.text((x + 22, 770), c, font=SANSB28, fill=FG)
            x += w + 24

def _arrow(d, x0, x1, y, color, label, right=True):
    d.line((x0, y, x1, y), fill=color, width=4)
    if right: d.polygon([(x1, y), (x1 - 16, y - 9), (x1 - 16, y + 9)], fill=color)
    else: d.polygon([(x0, y), (x0 + 16, y - 9), (x0 + 16, y + 9)], fill=color)
    w = SANS28.getlength(label)
    d.text(((x0 + x1) / 2 - w / 2, y - 40), label, font=SANS28, fill=FG)

def card_handshake(d, p, R):
    _bind(R)
    d.text((140, 120), "The TCP handshake, and how it fails", font=SANSB44, fill=FG)
    rows = [("REFUSED", GREEN, [("SYN", True), ("RST", False)], "instant: the host is up, nothing listens there"),
            ("TIMEOUT", AMBER, [("SYN", True), ("SYN, retry", True), ("…  silence  …", None)], "no answer: dropped, wrong IP, or host down"),
            ("RESET", RED, [("connected  ✓", None), ("RST", False)], "accepted, then forcibly closed")]
    for i, (lab, col, steps, meaning) in enumerate(rows):
        if p < 0.08 + i * 0.28: continue
        y = 200 + i * 270
        rrect(d, (140, y, W - 140, y + 250), 16, fill=PANEL, outline=LINE, width=2)
        d.text((170, y + 20), lab, font=SANSB44, fill=col)
        d.text((170, y + 190), meaning, font=SANS28, fill=OUTC)
        for bx, name in ((650, "client"), (1330, "server")):
            rrect(d, (bx, y + 20, bx + 170, y + 70), 10, fill=BG, outline=LINE, width=2)
            d.text((bx + 85 - SANS28.getlength(name) / 2, y + 28), name, font=SANS28, fill=DIM)
        for k, (txt, right) in enumerate(steps):
            ay = y + 110 + k * 56
            if right is None:
                w = SANS28.getlength(txt); d.text((990 - w / 2, ay - 30), txt, font=SANS28, fill=col)
            else:
                _arrow(d, 840, 1330, ay + 14, col, txt, right)

def card_symptoms(d, p, R):
    _bind(R)
    d.text((140, 130), "Speed is the first clue", font=SANSB44, fill=FG)
    cols = [165, 470, 830, 1330]
    for x, h in zip(cols, ["SYMPTOM", "WHEN", "IT PROVES", "LOOK AT"]):
        d.text((x, 240), h, font=SANSB22, fill=DIM)
    d.line((140, 278, W - 140, 278), fill=LINE, width=2)
    rows = [("Refused", GREEN, "instant", "host is up, nothing listens", "the service, port, bind address"),
            ("Timed out", AMBER, "seconds of silence", "packets vanish", "firewall, SG, routing, IP"),
            ("Reset", RED, "after connecting", "something said no", "server log, allowlist, TLS")]
    for i, (a, col, b, c, e) in enumerate(rows):
        if p < 0.10 + i * 0.22: continue
        y = 306 + i * 130
        rrect(d, (130, y - 10, W - 130, y + 90), 12, fill=PANEL, outline=LINE, width=2)
        d.text((cols[0], y + 12), a, font=SANSB44, fill=col)
        d.text((cols[1], y + 22), b, font=SANS28, fill=FG)
        d.text((cols[2], y + 22), c, font=SANS28, fill=OUTC)
        d.text((cols[3], y + 22), e, font=SANS28, fill=BLUE)
    if p >= 0.80:
        rrect(d, (140, 740, W - 140, 850), 16, fill=PANEL, outline=AMBER, width=2)
        d.text((170, 760), "Golden rule", font=SANSB22, fill=AMBER)
        d.text((170, 796), "Test from where the client is, then from the server itself.", font=SANSB28, fill=FG)

RECAP_AT = [0.18, 0.30, 0.42, 0.52]
RECAP = [("Refused", "ss -ltnp · port · bind", "Case 1: bound to 127.0.0.1"),
         ("Timeout", "firewall · SG · routing", "Case 2: an iptables DROP rule"),
         ("Reset", "server log · allowlist", "Case 3: client not in ALLOW"),
         ("Resolve first", "getent hosts NAME", "Case 4: a stale /etc/hosts entry")]
def card_recap(d, p, R):
    _bind(R)
    d.text((140, 150), "Lab 04 in one page", font=SANSB44, fill=FG)
    for i, (a, b, c) in enumerate(RECAP):
        if p >= RECAP_AT[i]:
            y = 250 + i * 125
            rrect(d, (140, y, W - 140, y + 104), 16, fill=PANEL, outline=LINE, width=2)
            d.text((170, y + 14), a, font=SANSB28, fill=AMBER)
            d.text((170, y + 56), b, font=MONO, fill=BLUE)
            d.text((1010, y + 34), c, font=SANS28, fill=FG)
    if p >= 0.78:
        rrect(d, (140, 790, W - 140, 880), 16, fill=PANEL, outline=AMBER, width=2)
        d.text((170, 810), NEXT, font=SANSB44, fill=FG)

CARDS = {"title": card_title, "handshake": card_handshake, "symptoms": card_symptoms, "recap": card_recap}
