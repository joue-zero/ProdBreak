#!/usr/bin/env python3
"""Render the lab 03 video: one mp4 per scene (concat demuxer from held PNGs), then join + audio."""
import json, math, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

LABDIR = os.environ.get("LABDIR", "/home/claude/video/lab03")
sys.path.insert(0, LABDIR); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import BEATS
import labcfg as LC
CASES = LC.CASES; HEAD = LC.HEAD

W, H, FPS = 1920, 1080, 30
VLANG = os.environ.get("VLANG", "en")
NOCAP = os.environ.get("NOCAP") == "1"
OUT = "/tmp/vid_nc" if NOCAP else ("/tmp/vid" if VLANG == "en" else "/tmp/vid_ar")
if VLANG == "ar" and not NOCAP:
    from ar_script import AR, shown
CAP = json.load(open(LABDIR + "/captures.json"))

# ------------------------------------------------------------------ look
BG = (13, 17, 23); PANEL = (22, 27, 34); TERM = (10, 14, 19); LINE = (48, 54, 61)
FG = (230, 237, 243); DIM = (139, 148, 158); AMBER = (245, 196, 81); BLUE = (88, 166, 255)
GREEN = (63, 185, 80); RED = (255, 123, 114); OUTC = (201, 209, 217)

def font(path, size):
    return ImageFont.truetype(path, size)
D = "/usr/share/fonts/truetype/dejavu/"
MONO = font(D + "DejaVuSansMono.ttf", 25); MONOB = font(D + "DejaVuSansMono-Bold.ttf", 25)
SANS = font(D + "DejaVuSans.ttf", 34); SANSB = font(D + "DejaVuSans-Bold.ttf", 34)
SANS28 = font(D + "DejaVuSans.ttf", 28); SANSB28 = font(D + "DejaVuSans-Bold.ttf", 28)
SANSB44 = font(D + "DejaVuSans-Bold.ttf", 44); SANSB78 = font(D + "DejaVuSans-Bold.ttf", 78)
SANSB22 = font(D + "DejaVuSans-Bold.ttf", 22); SANS22 = font(D + "DejaVuSans.ttf", 22)
CW = MONO.getlength("M")      # monospace char width


# ------------------------------------------------------------------ helpers
def tl(draw, t, fnt):
    return draw.textlength(t, font=fnt, direction="rtl") if VLANG == "ar" else draw.textlength(t, font=fnt)

def wrap(draw, text, fnt, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if tl(draw, t, fnt) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def rrect(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)

def sentences(say):
    return re.split(r"(?<=[.:?!])\s+", say.strip())

def base(scene, caption_lines):
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    d.text((70, 38), "ProdBreak", font=SANSB28, fill=AMBER)
    d.text((70 + SANSB28.getlength("ProdBreak ") , 38), f"·  Fundamentals  ·  Lab {LC.NUM}", font=SANS28, fill=DIM)
    h = HEAD[scene]
    if h:
        w = SANSB28.getlength(h) + 44
        rrect(d, (W - 70 - w, 28, W - 70, 80), 26, fill=PANEL, outline=LINE, width=2)
        d.text((W - 70 - w + 22, 38), h, font=SANSB28, fill=FG)
    if caption_lines:
        n = len(caption_lines); y = 982 - n * 22
        rrect(d, (70, 915, W - 70, 1050), 18, fill=(18, 23, 30), outline=LINE, width=2)
        for i, ln in enumerate(caption_lines):
            tw = tl(d, ln, SANS)
            if VLANG == "ar": d.text(((W - tw) / 2, y + i * 44), ln, font=SANS, fill=FG, direction="rtl", language="ar")
            else: d.text(((W - tw) / 2, y + i * 44), ln, font=SANS, fill=FG)
    return img, d

# ------------------------------------------------------------------ terminal rows
PROMPT = "root@ubuntu:/opt/prodbreak# "
ROWS_MAX = 19

def cmd_lines(cmd_prefix):
    parts = cmd_prefix.replace(" && ", " \\\n    && ").split("\n")
    out = []
    for n, line in enumerate(parts):
        first_pref = len(PROMPT) if n == 0 else 0
        while len(line) + first_pref > 108 and " | " in line[: 108 - first_pref]:
            idx = line[: 108 - first_pref].rindex(" | ")
            out.append(line[:idx] + " \\")
            line = "    " + line[idx + 1:]
            first_pref = 0
        out.append(line)
    return out

def clip(s, n=112):
    return s if len(s) <= n else s[: n - 1] + "…"

def term_rows(case, k, typed, out_shown, ann_shown, callouts):
    rows = []   # (kind, text, extra)
    blocks = []
    for j in range(k + 1):
        cmd = CAP[case][j]["show"]
        outl = [l.expandtabs(8) for l in CAP[case][j]["out"].split("\n") if not l.startswith("lsof:")]
        cur = (j == k)
        pre = cmd[:typed] if cur else cmd
        brows = []
        for i, l in enumerate(cmd_lines(pre)):
            brows.append(("cmd", l, i == 0))
        shown = outl if not cur else outl[:out_shown]
        for l in shown:
            hl = None
            if cur and ann_shown:
                for sub, label in callouts:
                    if sub in l and hl is None:
                        hl = label
            brows.append(("out", clip(l), hl))
            if hl:
                brows.append(("ann", hl, None))
        blocks.append(brows)
    # drop old blocks from the top until it fits (keep the last block always)
    while sum(len(b) for b in blocks) + 1 > ROWS_MAX and len(blocks) > 1:
        blocks.pop(0)
    rows = [r for b in blocks for r in b]
    return rows[-(ROWS_MAX - 1):] if len(rows) > ROWS_MAX - 1 else rows

def draw_terminal(d, rows, show_prompt):
    x0, y0, x1, y1 = 70, 110, W - 70, 895
    rrect(d, (x0, y0, x1, y1), 14, fill=TERM, outline=LINE, width=2)
    d.rounded_rectangle((x0, y0, x1, y0 + 46), 14, fill=PANEL)
    d.rectangle((x0, y0 + 30, x1, y0 + 46), fill=PANEL)
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse((x0 + 22 + i * 30, y0 + 15, x0 + 38 + i * 30, y0 + 31), fill=c)
    d.text((x0 + 130, y0 + 9), "root@ubuntu: /opt/prodbreak", font=SANS22, fill=DIM)
    y = y0 + 66; lh = 35; tx = x0 + 28
    for kind, text, extra in rows:
        if kind == "cmd":
            x = tx
            if extra:   # first line has the prompt
                d.text((x, y), PROMPT, font=MONOB, fill=GREEN); x += CW * len(PROMPT)
            d.text((x, y), text, font=MONO, fill=FG)
        elif kind == "out":
            if extra:
                tw = MONO.getlength(text)
                d.rectangle((tx - 8, y - 2, tx + tw + 8, y + lh - 5), fill=(70, 52, 8))
                d.text((tx, y), text, font=MONO, fill=AMBER)
            else:
                d.text((tx, y), text, font=MONO, fill=OUTC)
        elif kind == "ann":
            d.text((tx + 6, y), "▲ " + text, font=MONOB, fill=AMBER)
        y += lh
    if show_prompt:
        d.text((tx, y), PROMPT, font=MONOB, fill=GREEN)
        d.rectangle((tx + CW * len(PROMPT), y + 4, tx + CW * len(PROMPT) + 14, y + 28), fill=FG)

# ------------------------------------------------------------------ cards
def card_ticket(d, p, case):
    cs = CASES[case]
    d.text((140, 150), f"INCIDENT #{LC.TICKET_BASE + cs['n']}", font=SANSB28, fill=AMBER)
    for i, ln in enumerate(wrap(d, cs["title"], SANSB78, W - 280)):
        d.text((140, 200 + i * 92), ln, font=SANSB78, fill=FG)
    top = 200 + len(wrap(d, cs["title"], SANSB78, W - 280)) * 92 + 50
    for i, b in enumerate(cs["bullets"]):
        if p >= 0.10 + i * 0.22:
            d.ellipse((150, top + i * 70 + 16, 168, top + i * 70 + 34), fill=AMBER)
            d.text((190, top + i * 70), b, font=SANS, fill=FG)
    if p >= 0.80:
        gy = top + 3 * 70 + 40
        rrect(d, (140, gy, W - 140, gy + 120), 16, fill=PANEL, outline=GREEN, width=2)
        d.text((170, gy + 14), "GOAL", font=SANSB22, fill=GREEN)
        d.text((170, gy + 52), cs["goal"], font=SANSB28, fill=FG)

RECAP_AT = [0.18, 0.30, 0.42, 0.52]
RECAP = [("1  Is it running?", "ps · pgrep · ss -ltnp", "Case 2: the old release owned the port"),
         ("2  How did it die?", "exit code + log", "Case 1: exit 127, CRLF in the shebang"),
         ("3  What are its limits?", "/proc/PID/limits", "Case 3: max open files = 40"),
         ("4  What does it hold open?", "lsof +L1 · df vs du", "Case 4: a deleted file, still open")]

# ------------------------------------------------------------------ timeline
def beat_plan(i, b, audio_dur):
    """Return (total_duration, state_fn) for a beat. state_fn(t) -> hashable state."""
    lead = 0.3
    if NOCAP:
        sents = [""]; bounds = [lead]
    elif VLANG == "ar":
        sents = [shown(x) for x in AR[i]]
        sd = SENT_DUR[i]; bounds, acc = [], 0.0
        for x in sd:
            bounds.append(lead + acc); acc += x
    else:
        sents = sentences(b["say"])
        tot = sum(len(s) for s in sents)
        bounds, acc = [], 0
        for s in sents:
            a0 = lead + audio_dur * acc / tot; acc += len(s)
            bounds.append(a0)
    def sent_idx(t):
        k = 0
        for j, a0 in enumerate(bounds):
            if t >= a0 - 0.05: k = j
        return k
    anim_end = 0.0
    if b["kind"] == "term":
        cmd = CAP[b["case"]][b["cmd"]]["show"]
        outl = [l for l in CAP[b["case"]][b["cmd"]]["out"].split("\n") if not l.startswith("lsof:")]
        type_dur = min(max(len(cmd) / 38.0, 0.6), 2.2)
        t_out = lead + type_dur + 0.25
        per = min(0.07, 1.2 / max(len(outl), 1))
        t_ann = t_out + per * len(outl) + 0.35
        anim_end = t_ann + 0.2
    dur = max(lead + audio_dur + 0.7, anim_end + 0.6)
    dur = math.ceil(dur * FPS) / FPS
    def state(t):
        si = sent_idx(t)
        if b["kind"] == "term":
            typed = int(min(max((t - lead) / type_dur, 0), 1) * len(cmd))
            out_shown = 0 if t < t_out else min(len(outl), int((t - t_out) / per) + 1)
            ann = t >= t_ann
            return ("term", si, typed, out_shown, ann)
        p = min(1.0, max(0.0, (t - lead) / max(audio_dur, 0.1)))
        return (b["kind"], si, round(p * 40))
    return dur, state, sents

def draw_state(b, st, sents):
    kind, si = st[0], st[1]
    cap_lines = [] if NOCAP else wrap(ImageDraw.Draw(Image.new("RGB", (10, 10))), sents[si], SANS, W - 220)
    img, d = base(b["scene"], cap_lines)
    if kind == "term":
        _, _, typed, out_shown, ann = st
        rows = term_rows(b["case"], b["cmd"], typed, out_shown, ann, b.get("callouts", []))
        cmd = CAP[b["case"]][b["cmd"]]["show"]
        outl = [l for l in CAP[b["case"]][b["cmd"]]["out"].split("\n") if not l.startswith("lsof:")]
        done = typed >= len(cmd) and out_shown >= len(outl)
        draw_terminal(d, rows, show_prompt=done)
    else:
        p = st[2] / 40.0
        if kind == "ticket":
            card_ticket(d, p, b["case"])
        else:
            LC.CARDS[kind](d, p, sys.modules[__name__])
    return img

# ------------------------------------------------------------------ main
def run(cmd):
    subprocess.run(cmd, check=True)

SENT_DUR = {}
def main(only_scene=None, keyframes=False):
    if NOCAP:
        me = json.load(open("/tmp/vid/audio/meta.json")); ma = json.load(open("/tmp/vid_ar/audio/meta.json"))
        meta = [{"i": a["i"], "dur": max(a["dur"], b2["dur"])} for a, b2 in zip(me, ma)]
    else:
        meta = json.load(open(f"{OUT}/audio/meta.json")) if os.path.exists(f"{OUT}/audio/meta.json") else None
    if meta and VLANG == "ar" and not NOCAP:
        for m in meta: SENT_DUR[m["i"]] = m["sents"]
    scenes = []
    for b in BEATS:
        if b["scene"] not in scenes: scenes.append(b["scene"])
    beat_dur = {}
    for sc in scenes:
        if only_scene and sc != only_scene: continue
        os.makedirs(f"{OUT}/frames/{sc}", exist_ok=True)
        entries = []; n = 0
        for i, b in enumerate(BEATS):
            if b["scene"] != sc: continue
            adur = meta[i]["dur"] if meta else len(b["say"]) / 15.0
            dur, state, sents = beat_plan(i, b, adur)
            beat_dur[i] = dur
            nfr = int(round(dur * FPS))
            prev, start = None, 0
            groups = []
            for f in range(nfr):
                s = state(f / FPS)
                if s != prev:
                    if prev is not None: groups.append((prev, start, f))
                    prev, start = s, f
            groups.append((prev, start, nfr))
            for s, a, z in groups:
                path = f"{OUT}/frames/{sc}/b{i:02d}_{a:05d}.png"
                if not os.path.exists(path):
                    draw_state(b, s, sents).save(path)
                entries.append((path, (z - a) / FPS))
        with open(f"{OUT}/frames/{sc}.txt", "w") as fh:
            for p, dur in entries:
                fh.write(f"file '{p}'\nduration {dur:.5f}\n")
            fh.write(f"file '{entries[-1][0]}'\n")
        print(sc, "frames:", len(entries), flush=True)
    json.dump(beat_dur, open(f"{OUT}/beat_dur_{only_scene or 'all'}.json", "w"))

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
