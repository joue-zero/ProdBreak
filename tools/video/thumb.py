#!/usr/bin/env python3
import sys
from PIL import Image, ImageDraw, ImageFont
D="/usr/share/fonts/truetype/dejavu/"
def F(n,s): return ImageFont.truetype(D+n,s)
BG=(13,17,23);PANEL=(22,27,34);LINE=(48,54,61);FG=(230,237,243);DIM=(139,148,158);AMBER=(245,196,81);GREEN=(63,185,80);RED=(255,123,114)
def make(out, lab, title_lines, sub, ar=False, term=None):
    W,H=1280,720; im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    d.rectangle((0,0,18,H),fill=AMBER)
    d.text((70,50),"ProdBreak",font=F("DejaVuSans-Bold.ttf",40),fill=AMBER)
    d.text((70+250,58),f"Fundamentals  ·  Lab {lab}",font=F("DejaVuSans.ttf",32),fill=DIM)
    big=F("DejaVuSans-Bold.ttf",84); y=150
    for ln in title_lines:
        kw=dict(direction="rtl",language="ar") if ar else {}
        w=d.textlength(ln,font=big,**kw)
        d.text(((W-w)/2 if ar else 70,y),ln,font=big,fill=FG,**kw); y+=104
    kw=dict(direction="rtl",language="ar") if ar else {}
    sf=F("DejaVuSans.ttf",36); w=d.textlength(sub,font=sf,**kw)
    d.text(((W-w)/2 if ar else 70,y+10),sub,font=sf,fill=AMBER,**kw)
    if term:
        x0,y0,x1,y1=70,470,W-70,680
        d.rounded_rectangle((x0,y0,x1,y1),16,fill=(10,14,19),outline=LINE,width=2)
        for k,c in enumerate(((255,95,86),(255,189,46),(39,201,63))): d.ellipse((x0+22+k*32,y0+18,x0+40+k*32,y0+36),fill=c)
        m=F("DejaVuSansMono.ttf",30); mb=F("DejaVuSansMono-Bold.ttf",30); yy=y0+58
        for pre,txt,col in term:
            d.text((x0+28,yy),pre,font=mb,fill=GREEN); d.text((x0+28+m.getlength(pre),yy),txt,font=m,fill=col); yy+=44
    im.save(out)
T=[("$ ","systemctl status orders",FG),("  ","OSError: [Errno 98] Address already in use",RED),("$ ","ss -ltnp | grep :8000",FG)]
make("/tmp/thumb/lab03_en.png","03",["Service won't start","or won't stay up"],"4 causes, 4 commands to find each",term=T)
make("/tmp/thumb/lab03_ar.png","03",["الخدمة مش بتشتغل","أو بتقع بعد ما تقوم"],"٤ أسباب و٤ أوامر تكشفهم",ar=True,term=T)
