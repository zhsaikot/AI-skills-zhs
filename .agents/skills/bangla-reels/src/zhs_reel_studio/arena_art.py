"""Original 3x vector-style sprite artwork. Pillow is needed only for Arena."""
from math import sin, cos, radians


def paint(c, folder, target):
    from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
    from .fonts import DEFAULT_FONT_FILE
    s = 3
    im = Image.new("RGBA",(720*s,360*s))
    d = ImageDraw.Draw(im)

    def box(*args):
        return tuple(round(i*s) for i in args)

    def ring(x,y,r,fill,edge=None,width=1):
        d.ellipse(box(x-r,y-r,x+r,y+r),fill,edge,width*s)

    def poly(coords,fill):
        d.polygon(box(*coords),fill)

    def line(coords,fill,width):
        d.line(box(*coords),fill,width*s)

    def label(x,y,text,size,color,limit):
        font = ImageFont.truetype(str(DEFAULT_FONT_FILE),size*s)
        length = d.textlength(text,font=font)
        if length > limit*s:
            font = ImageFont.truetype(str(DEFAULT_FONT_FILE),int(size*s*limit*s/length))
        d.text(box(x,y),text,font=font,fill=color,anchor="mm",stroke_width=1,stroke_fill=color)

    ink, lime, purple, sky = "#100D23","#DBFF54","#7941FF","#82F9FF"
    stat = c["kind"]=="stat"
    x,y = 175,178
    # Low violet bloom, speed trails and a split ink silhouette.
    ring(181,183,115,(123,52,255,200))
    im = im.filter(ImageFilter.GaussianBlur(31*s))
    d = ImageDraw.Draw(im)
    for i,color in enumerate([purple,sky,ink]):
        poly([132,132+i*27,663-i*12,75+i*39,632-i*28,197+i*39,86,279],color)
    poly([178,109,605,103,673,118,614,252,201,274],ink)
    for i in range(3):
        a=606+i*22
        poly([a,134,a+12,134,a-12,179,a-24,179], [purple,sky,lime][i])
    for i in range(11):
        line([333+i*24,248-i,340+i*24,248-i],purple,2)
    if stat:
        # A compact standalone instrument leaves the centre of the gameplay clear.
        im = Image.new("RGBA",(720*s,360*s))
        d = ImageDraw.Draw(im)
        x = 360
        ring(x,y,149,(95,47,215,164))
        ring(x,y,139,ink,"#514284",3)
        ring(x,y,118,"#21173F")
        for i in range(43):
            t=radians(140+i*260/42)
            length = 19 if i%3==0 else 11
            line([x+cos(t)*(129-length),y+sin(t)*(129-length),x+cos(t)*129,y+sin(t)*129],
                 sky if i<14 else lime if i<32 else "#FC67C3",5)
        label(x,y-6,c["title"],106,"white",197)
        label(x,y+63,c["label"],38,lime,128)
        title={"FPS":"Frame rate","Hz":"Refresh rate","ms":"Time","GB":"Capacity","%":"Percent"}[c["label"]]
        badge="PERFORMANCE"
    elif c["kind"]=="pad":
        # Original gamepad with separate triggers, moulding, thumbsticks and four face buttons.
        pad=Image.new("RGBA",(340*s,300*s))
        p=ImageDraw.Draw(pad)
        for a in [47,210]:
            p.rounded_rectangle(box(a,40,a+82,100),16*s,ink,sky,3*s)
        for off,col in [(17,ink),(10,purple),(0,"#EFF3FF")]:
            for a in [78,262]:
                p.ellipse(box(a-60,147+off,a+60,267+off),col)
            p.polygon(box(18,206+off,38,109+off,302,109+off,322,206+off,213,189+off,127,189+off),col)
            p.rounded_rectangle(box(37,57+off,303,188+off),62*s,col)
        p.rounded_rectangle(box(127,68,213,111),12*s,"#C0B6F6")
        p.rounded_rectangle(box(142,74,198,80),3*s,purple)
        for a,b in [(122,166),(218,166)]:
            for r,oy,col in [(33,5,"#A198D4"),(31,0,ink),(23,-3,"#544C80"),(19,-4,"#231B40")]:
                p.ellipse(box(a-r,b-r+oy,a+r,b+r+oy),col)
        for (a,b),color in zip([(257,93),(278,114),(236,114),(257,135)], [purple,lime,sky,"#FF66BB"]):
            p.ellipse(box(a-11,b-11,a+11,b+11),ink)
            p.ellipse(box(a-7,b-8,a+7,b+6),color)
        p.rounded_rectangle(box(52,102,114,122),6*s,ink)
        p.rounded_rectangle(box(73,81,93,143),6*s,ink)
        pad=pad.resize((300*s,265*s),Image.Resampling.LANCZOS)
        pad=pad.rotate(14,resample=Image.Resampling.BICUBIC,expand=True)
        im.alpha_composite(pad,(x*s-pad.width//2,y*s-pad.height//2))
        title,badge="GAMEPLAY","PLAYER  /  01"
    else:
        for r,col in [(134,ink),(127,purple),(119,ink),(111,"#10131A")]:
            ring(x,y,r,col)
        for a in (12,192):
            d.arc(box(x-133,y-133,x+133,y+133),a,a+85,lime,6*s)
        if c["available"]:
            with Image.open(folder/c["file"]) as src:
                logo=ImageOps.contain(src.convert("RGBA"),(155*s,155*s),Image.Resampling.LANCZOS)
                from PIL import ImageStat
                if ImageStat.Stat(logo.convert("L"), logo.getchannel("A")).mean[0] < 88:
                    ring(x,y,111,"#F2F5FB")
                im.alpha_composite(logo,(x*s-logo.width//2,y*s-logo.height//2))
        else:
            label(x,y,"?",115,lime,120)
        title,badge=c["title"],c["label"]
    if stat:
        im.resize((720,360),Image.Resampling.LANCZOS).save(target)
        return
    label(453,150,badge,24,lime,230)
    label(470,206,title,59,"white",275)
    for a,b,r in [(69,68,27),(300,275,18),(46,250,10)]:
        poly([a,b-r,a+5,b-5,a+r,b,a+5,b+5,a,b+r,a-5,b+5,a-r,b,a-5,b-5],lime)
    im.resize((720,360),Image.Resampling.LANCZOS).save(target)
