"""Lab 03 visuals. Functions take the render module R and draw on d."""
NUM = "03"; TICKET_BASE = 300
NEXT = "Next:  Lab 04 — refused, timed out, or reset?"
_names = "W H BG PANEL LINE FG DIM AMBER BLUE GREEN RED OUTC MONO SANS SANS28 SANSB28 SANSB44 SANSB78 SANSB22 rrect wrap".split()
def _bind(R):
    g = globals()
    for n in _names: g[n] = getattr(R, n)
CASES = [
    dict(n=1, title="Restarting forever with exit code 127", goal="curl localhost:8080 returns  orders-api: 200 OK (v2)",
         bullets=["Start script edited on a Windows laptop", "Supervisor restarts it every 2 seconds", "The app code did not change"]),
    dict(n=2, title="Address already in use", goal="curl localhost:8080 returns  orders-api: 200 OK (v2)",
         bullets=["Release v2 was deployed an hour ago", "Supervisor shows a crash loop", "curl still answers, but not with v2"]),
    dict(n=3, title="Healthy process, hanging clients", goal="100 concurrent clients, all answered within 5 seconds",
         bullets=["Fine under normal traffic", "Morning rush: clients time out", "Process is up, CPU low, no restarts"]),
    dict(n=4, title="Disk 100% full, but du says empty", goal="orders work again, volume below 50% used",
         bullets=["Orders fail: no space left on device", "The big trace file was already deleted", "df says full, du says empty"]),
]
HEAD = {"intro": "", "concept": "Before the commands", "case1": "Case 1 · exit code 127", "case2": "Case 2 · address in use",
        "case3": "Case 3 · too many open files", "case4": "Case 4 · disk full, du empty", "recap": "Recap"}

def card_title(d, p, R):
    _bind(R)
    d.rectangle((0, 0, 14, H), fill=AMBER)
    d.text((140, 200), "LAB 03", font=SANSB44, fill=AMBER)
    d.text((140, 270), "The service that won't start", font=SANSB78, fill=FG)
    d.text((140, 370), "or won't stay up", font=SANSB78, fill=FG)
    rrect(d, (140, 500, W - 140, 710), 20, fill=PANEL, outline=LINE, width=2)
    d.text((180, 520), "INTERVIEW QUESTION", font=SANSB22, fill=DIM)
    q = "“A service on a Linux box keeps crashing, or won't start at all. Walk me through how you investigate.”"
    for i, ln in enumerate(wrap(d, q, SANS, W - 140 * 2 - 80)):
        d.text((180, 570 + i * 50), ln, font=SANS, fill=FG)
    chips = ["1  CRLF start script", "2  Port already in use", "3  Too many open files", "4  Disk full, du empty"]
    x = 140
    for i, c in enumerate(chips):
        if p >= 0.35 + i * 0.12:
            w = SANSB28.getlength(c) + 44
            rrect(d, (x, 760, x + w, 816), 28, fill=PANEL, outline=AMBER, width=2)
            d.text((x + 22, 770), c, font=SANSB28, fill=FG)
            x += w + 24

CODE_ROWS = [("0", "Success", "A service that exits 0 is already suspicious"),
             ("1, 2", "The program's own error", "Read its log"),
             ("126", "Found, but cannot execute", "Missing x permission, mount options"),
             ("127", "Not found", "Bad PATH, or a missing interpreter (CRLF!)"),
             ("128 + N", "Killed by signal N", "137 = SIGKILL (OOM killer), 143 = SIGTERM")]
CODE_AT = [0.10, 0.26, 0.40, 0.52, 0.70]

def card_codes(d, p, R):
    _bind(R)
    d.text((140, 150), "Exit codes are a free diagnosis", font=SANSB44, fill=FG)
    cols = [140, 420, 1010]
    d.text((cols[0], 250), "CODE", font=SANSB22, fill=DIM); d.text((cols[1], 250), "MEANING", font=SANSB22, fill=DIM)
    d.text((cols[2], 250), "USUAL CAUSE", font=SANSB22, fill=DIM)
    d.line((140, 288, W - 140, 288), fill=LINE, width=2)
    for i, (a, b, c) in enumerate(CODE_ROWS):
        if p >= CODE_AT[i]:
            y = 312 + i * 106
            hot = a in ("127", "128 + N")
            rrect(d, (130, y - 12, W - 130, y + 76), 12, fill=PANEL, outline=AMBER if a == "127" else LINE, width=2)
            d.text((cols[0], y + 8), a, font=SANSB44, fill=AMBER)
            d.text((cols[1], y + 14), b, font=SANSB28, fill=FG)
            d.text((cols[2], y + 14), c, font=SANS28, fill=OUTC)

LADDER = [("1", "Is it running?", "ps · pgrep · ss -ltnp"),
          ("2", "How did it die?", "exit code + the log"),
          ("3", "What are its limits?", "/proc/PID/limits · ulimit -a"),
          ("4", "What does it hold open?", "/proc/PID/fd · lsof · df vs du")]
LADDER_AT = [0.12, 0.35, 0.60, 0.80]

def card_ladder(d, p, R):
    _bind(R)
    d.text((140, 150), "The investigation ladder", font=SANSB44, fill=FG)
    for i, (n, t, c) in enumerate(LADDER):
        if p >= LADDER_AT[i]:
            y = 270 + i * 150
            rrect(d, (140, y, W - 140, y + 120), 16, fill=PANEL, outline=LINE, width=2)
            d.ellipse((170, y + 25, 240, y + 95), fill=AMBER)
            d.text((193, y + 33), n, font=SANSB44, fill=BG)
            d.text((280, y + 18), t, font=SANSB44, fill=FG)
            d.text((282, y + 76), c, font=MONO, fill=BLUE)

RECAP_AT = [0.18, 0.30, 0.42, 0.52]
RECAP = [("1  Is it running?", "ps · pgrep · ss -ltnp", "Case 2: the old release owned the port"),
         ("2  How did it die?", "exit code + log", "Case 1: exit 127, CRLF in the shebang"),
         ("3  What are its limits?", "/proc/PID/limits", "Case 3: max open files = 40"),
         ("4  What does it hold open?", "lsof +L1 · df vs du", "Case 4: a deleted file, still open")]

def card_recap(d, p, R):
    _bind(R)
    d.text((140, 150), "Lab 03 in one page", font=SANSB44, fill=FG)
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

# ------------------------------------------------------------------ timeline

CARDS = {"title": card_title, "codes": card_codes, "ladder": card_ladder, "recap": card_recap}
