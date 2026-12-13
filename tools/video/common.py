"""Shared card builders for lab videos (draw into the 1920x1080 frame). R is the render module."""
from PIL import Image

def title_card(d, p, R, num, lines, question, chips):
    d.rectangle((0, 0, 14, R.H), fill=R.AMBER)
    d.text((140, 190), f"LAB {num}", font=R.SANSB44, fill=R.AMBER)
    y = 260
    for ln in lines:
        d.text((140, y), ln, font=R.SANSB78, fill=R.FG); y += 100
    top = max(y + 40, 500)
    R.rrect(d, (140, top, R.W - 140, top + 210), 20, fill=R.PANEL, outline=R.LINE, width=2)
    d.text((180, top + 20), "INTERVIEW QUESTION", font=R.SANSB22, fill=R.DIM)
    for i, ln in enumerate(R.wrap(d, "“" + question + "”", R.SANS, R.W - 140 * 2 - 80)[:3]):
        d.text((180, top + 70 + i * 50), ln, font=R.SANS, fill=R.FG)
    x = 140
    for i, c in enumerate(chips):
        if p >= 0.35 + i * 0.12:
            w = R.SANSB28.getlength(c) + 44
            R.rrect(d, (x, top + 260, x + w, top + 316), 28, fill=R.PANEL, outline=R.AMBER, width=2)
            d.text((x + 22, top + 270), c, font=R.SANSB28, fill=R.FG); x += w + 24

_cache = {}
def image_card(d, p, R, path, img=None):
    """Fit a diagram PNG below the header; fade it in over the first 15 percent."""
    if path not in _cache: raw = Image.open(path).convert("RGBA"); bg = Image.new("RGBA", raw.size, R.BG + (255,)); bg.alpha_composite(raw); _cache[path] = bg.convert("RGB")
    im = _cache[path]
    box_w, box_h = R.W - 140, R.H - 190
    s = min(box_w / im.width, box_h / im.height)
    im2 = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    x, y = (R.W - im2.width) // 2, 110 + (box_h - im2.height) // 2
    if p < 0.15:
        im2 = Image.blend(Image.new("RGB", im2.size, R.BG), im2, max(p / 0.15, 0.0))
    d._image.paste(im2, (x, y))

def recap_card(d, p, R, title, rows, nxt):
    d.text((140, 130), title, font=R.SANSB44, fill=R.FG)
    n = len(rows); step = 125 if n <= 4 else 105
    for i, (a, b, c) in enumerate(rows):
        if p >= 0.14 + i * (0.4 / n):
            y = 230 + i * step
            R.rrect(d, (140, y, R.W - 140, y + step - 20), 16, fill=R.PANEL, outline=R.LINE, width=2)
            d.text((170, y + 12), a, font=R.SANSB28, fill=R.AMBER)
            d.text((170, y + 52), b, font=R.MONO, fill=R.BLUE)
            d.text((1010, y + 30), c, font=R.SANS28, fill=R.FG)
    if p >= 0.78:
        R.rrect(d, (140, 880, R.W - 140, 975), 16, fill=R.PANEL, outline=R.AMBER, width=2)
        d.text((170, 900), nxt, font=R.SANSB44, fill=R.FG)
