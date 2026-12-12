"""Tiny SVG helper used to draw the lab diagrams (rendered to PNG with rsvg-convert)."""
from xml.sax.saxutils import escape
BG, CARD, LINE = "#0d1117", "#161b22", "#30363d"
FG, DIM = "#e6edf3", "#8b949e"
FS = 1.12   # global font multiplier: the lab panel is narrow, so type is drawn big
AMBER, GREEN, RED, BLUE, PURPLE = "#f5c451", "#3fb950", "#ff7b72", "#58a6ff", "#bc8cff"
SANS = "Inter, 'DejaVu Sans', Helvetica, Arial, sans-serif"
MONO = "'DejaVu Sans Mono', Menlo, Consolas, monospace"

class Canvas:
    def __init__(self, w, h, title=None, sub=None):
        self.w, self.h, self.o = w, h, []
        self.o.append(f'<rect width="{w}" height="{h}" rx="22" fill="{BG}"/>')
        self.o.append(f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="21" fill="none" stroke="{LINE}" stroke-width="2"/>')
        self.o.append(f'<rect x="0" y="0" width="12" height="{h}" rx="6" fill="{AMBER}" opacity="0.0"/>')
        if title:
            self.text(48, 62, title, 30, FG, "700")
            if sub: self.text(48, 94, sub, 18, DIM)
    def text(self, x, y, s, size=18, fill=FG, weight="400", anchor="start", mono=False, opacity=1):
        fam = MONO if mono else SANS
        size = round(size * FS, 1)
        self.o.append(f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" opacity="{opacity}">{escape(s)}</text>')
    def lines(self, x, y, items, size=18, fill=FG, weight="400", anchor="start", lh=None, mono=False):
        lh = lh or size * 1.4
        for i, s in enumerate(items): self.text(x, y + i * lh, s, size, fill, weight, anchor, mono)
    def box(self, x, y, w, h, color=LINE, fill=CARD, r=14, sw=2, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{color}" stroke-width="{sw}"{d}/>')
    def pill(self, x, y, s, color=AMBER, size=16, mono=False, fill=None, pad=16, h=None, weight="600", tc=None):
        cw = size * FS * (0.62 if mono else 0.58)
        w = len(s) * cw + pad * 2; h = h or round(size * FS) + 16
        self.box(x, y, w, h, color, fill or BG, r=h / 2, sw=2)
        self.text(x + w / 2, y + h / 2 + size * FS * 0.35, s, size, tc or color, weight, "middle", mono)
        return w
    def circle(self, cx, cy, r, color, label=None, fill=None, size=20):
        self.o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill or color}" />')
        if label: self.text(cx, cy + size * 0.35, str(label), size, BG, "800", "middle")
    def arrow(self, x1, y1, x2, y2, color=DIM, sw=4, dash=None, head=12, both=False):
        import math
        ang = math.atan2(y2 - y1, x2 - x1)
        bx, by = x2 - head * math.cos(ang), y2 - head * math.sin(ang)
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.o.append(f'<line x1="{x1}" y1="{y1}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{color}" stroke-width="{sw}" stroke-linecap="round"{d}/>')
        def tri(px, py, a):
            p1 = (px, py); p2 = (px - head * math.cos(a - 0.45), py - head * math.sin(a - 0.45)); p3 = (px - head * math.cos(a + 0.45), py - head * math.sin(a + 0.45))
            self.o.append(f'<polygon points="{p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f} {p3[0]:.1f},{p3[1]:.1f}" fill="{color}"/>')
        tri(x2, y2, ang)
        if both: tri(x1, y1, ang + math.pi)
    def save(self, path):
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}">' + "".join(self.o) + "</svg>"
        open(path + ".svg", "w", encoding="utf-8").write(svg)
        import subprocess
        subprocess.run(["rsvg-convert", "-z", "1.5", "-o", path + ".png", path + ".svg"], check=True)
