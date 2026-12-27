"""Effects 11-20."""

from effects_a import HN, faded, newsprint
from fxlib import E

H = "abs((sin(%s)*43758.5453)%%1)"


def big_word(g):
    t = g.text_control("T1", "Big Word", "LOVE")
    f = g.text_control("T2", "Flash Letters", "FILM")
    s = g.text_control("T3", "Name Line", "LINDA MILLS   MICHAEL EVANS   NICK WADE   CHARLES WILL   APRIL DAVIS")
    g.color_control("C1", "Poster Red", (0.74, 0.055, 0.11))
    g.color_control("C2", "Word Colour", (0.985, 0.975, 0.97))
    e = g.env("red", 10, 17, 101, 111)
    ew = g.env("word", 11, 17, 102, 110)
    # one giant letter at a time, four frames each, at the head and the tail
    idx = "=string.sub(Ctrl.T2.Value,1+floor(iif(Ctrl.G<100,max(0,Ctrl.F-1)/4,max(0,Ctrl.G-105)/4))%max(1,string.len(Ctrl.T2.Value)),1+floor(iif(Ctrl.G<100,max(0,Ctrl.F-1)/4,max(0,Ctrl.G-105)/4))%max(1,string.len(Ctrl.T2.Value)))"
    letter = g.text(idx, "0.55", "0.5", "0.5", "Impact", "Regular", "C1", label="Flash Font", h=1.02)
    flash = "iif((Ctrl.F>=1 and Ctrl.F<17) or (Ctrl.G>=103 and Ctrl.G<118),1,0)"
    red = g.fill("C1")
    red = g.custom([red, g.noise(8, 1.0, 0.0, 20)], "r1*i1", "g1*i1", "b1*i1", "a1",
                   ints=[".96+getr2b(x,y)*.08"], prefix="Stock")
    out = g.over(g.src, g.wipe(red, e, "up", 0.001))
    # until the card covers the frame the person stays in front of it
    out = g.over(out, g.cut(g.src), "1-%s" % e)
    out = g.over(out, letter, flash)
    word = g.text(t, "0.915", "0.5", "0.525", "Impact", "Regular", "C2", spacing=1.0, label="Word Font",
                  move=("0", "-(1-%s)*0.25" % ew), h=0.72)
    out = g.over(out, word, ew)
    inside = g.custom([g.cut(g.src), word], "r1*i1", "g1*i1", "b1*i1", "a1*i1", ints=["geta2b(x,y)"], prefix="Inside")
    out = g.over(out, inside, "%s*%s" % (ew, e))
    line = g.text(s, "0.7", "0.5", "0.14", "DIN Condensed", "Bold", "C2")
    return faded(g, out, line, ew, 6)


def chalk_script(g):
    t = g.text_control("T1", "Script Title", "Drama")
    s = g.text_control("T2", "Subtitle", "BIOGRAPHICAL MOTION PICTURE FEATURE")
    g.color_control("C1", "Chalk Colour", (0.95, 0.94, 0.86))
    e = g.env("grade", 8, 24, 98, 112)
    et = g.env("title", 11, 27, 90, 105)
    bg = g.grade(g.src, e, sat=0.9, con=1.06, bri=0.0)
    title = g.text(t, "0.81", "0.5", "0.45", "SignPainter", "HouseScript Semibold", "C1", label="Script Font")
    title = g.mul_noise(title, g.noise(10, 3.0, 0.0, 60), thresh=0.03, soft=0.22, amt="0.22")
    out = faded(g, bg, title, et, 34)
    out = g.over(out, g.cut(bg))
    sub = g.text(s, "0.3", "0.5", "0.125", "DIN Condensed", "Bold", "C1")
    out = faded(g, out, sub, et, 10)
    return g.vignette(out, "%s*0.15" % e)


def painted_flag(g):
    r1 = g.text_control("T1", "Credit Left", "DIRECTOR\nJESSICA BROOKE", 2)
    r2 = g.text_control("T2", "Credit Right", "EXECUTIVE PRODUCER\nMICHAEL EVANS", 2)
    t = g.text_control("T3", "Title", "CRIME DRAMA")
    s = g.text_control("T4", "Line Below", "IN CINEMAS\nTHIS SPRING", 2)
    g.color_control("C1", "Top Band", (0.50, 0.025, 0.02))
    g.color_control("C2", "Middle Band", (0.80, 0.77, 0.69))
    g.color_control("C3", "Bottom Band", (0.13, 0.17, 0.29))
    g.color_control("C4", "Type Colour", (0.63, 0.04, 0.03))
    e = g.lin("paint", 3, 24, 88, 108)
    ew = g.env("warm", 4, 18, 98, 112)
    et = g.env("title", 13, 28, 90, 106)
    warm = g.custom([g.src], "r1*(1+.07*n1)", "g1*(1+.0*n1)", "b1*(1-.12*n1)", "a1", nums=[ew], prefix="Warm")
    big = g.noise(10, 1.5, 0.0, 4.5, 8.0)
    speck = g.noise(10, 1.9, -0.02, 44)
    yy = "(y+(getr2b(x,y)-.5)*.34+(getr3b(x,y)-.5)*.09)"
    band = "if(%s>.66,0,if(%s>.33,1,2))" % (yy, yy)
    rag = "clamp((n1*1.35-%s)*26,0,1)*if(n1>.001,1,0)" % yy
    flecks = "if(getr3b(x,y)>.66,1,0)"
    bands = g.custom([g.color("C1"), big, speck], "i1", "i1", "i1", "1", ints=["1"], prefix="Unused") if False else None
    top = g.fill("C1")
    mid = g.fill("C2")
    low = g.fill("C3")
    paint = g.custom([top, mid, low],
                     "if(i1>.62,r1,if(i1>.17,r2,r3))", "if(i1>.62,g1,if(i1>.17,g2,g3))",
                     "if(i1>.62,b1,if(i1>.17,b2,b3))", "1",
                     ints=["y+(abs((sin(floor(x*9)*3.1)*437.5)%1)-.5)*0"], prefix="Flag")
    paint = g.custom([paint, big, speck],
                     "getr1b(x,i1)", "getg1b(x,i1)", "getb1b(x,i1)", "1",
                     ints=["clamp(y+(getr2b(x,y)-.5)*.42+(getr3b(x,y)-.5)*.16,.01,.99)"], prefix="Rough")
    paint = g.custom([paint, big, speck], "r1*i1*i3", "g1*i1*i3", "b1*i1*i3", "i3",
                     ints=[".86+getr3b(x,y)*.28", "y+(getr2b(x,y)-.5)*.3+(getr3b(x,y)-.5)*.14",
                           "clamp((n1*1.45-.12-i2)*22,0,1)*if(n1>.001,1,0)*.97"], nums=[e], prefix="Brush")
    out = g.over(warm, paint)
    out = g.over(out, g.cut(warm))
    for value, x in ((r1, "0.412"), (r2, "0.588")):
        out = faded(g, out, g.text(value, "0.105", x, "0.285", "DIN Condensed", "Bold", "C4"), et, 10)
    title = g.text(t, "0.385", "0.5", "0.175", "Arial Black", "Regular", "C4", label="Title Font")
    out = faded(g, out, title, et, 16)
    return faded(g, out, g.text(s, "0.07", "0.5", "0.092", "DIN Condensed", "Bold", "C4"), et, 8)


def poster_hero(g):
    t = g.text_control("T1", "Giant Character", "\u52dd")
    n = g.text_control("T2", "Side Name", "LINDA MILLS")
    s = g.text_control("T3", "Side Line", "IN THEATERS THIS SPRING")
    g.color_control("C1", "Poster Red", (0.80, 0.10, 0.09))
    g.color_control("C2", "Paper Colour", (0.875, 0.865, 0.86))
    g.color_control("C3", "Shadow Red", (0.20, 0.03, 0.08))
    e = g.env("paper", 3, 17, 101, 116)
    paper = g.custom([g.fill("C2"), g.noise(10, 1.3, 0.0, 12)], "r1*i1", "g1*i1", "b1*i1", "1",
                     ints=[".9+getr2b(x,y)*.2"], prefix="Stock")
    glyph = g.text(t, "0.6", "0.51", "0.47", "Hiragino Sans", "W8", "C1", label="Character Font",
                   grow="1.08-0.08*%s+0.03*Ctrl.P" % e)
    lines = g.noise(6, 1.8, 0.0, 2.0, 40.0)
    glyph = g.custom([glyph, g.color("C3"), lines], "i2*a1+(r1-i2*a1)*i1", "i3*a1+(g1-i3*a1)*i1",
                     "i4*a1+(b1-i4*a1)*i1", "a1",
                     ints=["clamp(y*1.9-.05+(getr3b(x,y)-.5)*.5,0,1)", "getr2b(.5,.5)", "getg2b(.5,.5)", "getb2b(.5,.5)"],
                     prefix="Shade")
    art = g.over(paper, glyph)
    mono = g.grade(g.src, "1", sat=0, con=1.12, bri=0.18)
    # red painted band across the face
    band = "clamp(1-abs((y-.47)+(x-.5)*.22+(getr2b(x,y)-.5)*.10)*9,0,1)^.4*.85"
    paint = g.custom([mono, g.noise(8, 1.6, 0.0, 9), g.color("C1")],
                     "r1*(1-i1+i1*getr3b(.5,.5)*1.25)", "g1*(1-i1+i1*getg3b(.5,.5))",
                     "b1*(1-i1+i1*getb3b(.5,.5))", "a1", ints=[band], prefix="War")
    art = g.over(art, g.cut(paint))
    out = g.mix(g.src, art, e)
    ev = g.env("side", 9, 22, 99, 110)
    out = faded(g, out, g.text(n, "0.115", "0.085", "0.50", "DIN Condensed", "Bold", "C3", angle=90), ev, 8)
    return faded(g, out, g.text(s, "0.135", "0.918", "0.50", "DIN Condensed", "Bold", "C3", angle=-90), ev, 8)


def night_terror(g):
    t = g.text_control("T1", "Title", "HORROR")
    l = g.text_control("T2", "Left Word", "WEIRD")
    r = g.text_control("T3", "Right Word", "FICTION")
    g.color_control("C1", "Title Colour", (0.93, 0.07, 0.15))
    e = g.env("dread", 0, 6, 116, 119)
    et = g.env("title", 1, 16, 117, 119)
    mono = g.grade(g.src, "1", sat=0.0, con=1.25, bri=0.05)
    mono = g.custom([mono], "r1*.86", "g1*.88", "b1*.81", "a1", prefix="Dim")
    body = g.blur(g.xform(g.cut(mono), "1.22", "0.5", "0.44"), "34+12*sin(Ctrl.tick*2.3)", "8")
    # ghost trail: scaled and slid copies of the soft silhouette, pulsing
    w = "(.035+.022*sin(n1*9))"
    r_ = ("max(getr1b(x,y),max(getr1b(x+%s,y-.01)*.8,max(getr1b(x-%s,y+.004)*.75,max(getr1b((x-.5)*.9+.5,(y-.1)*.9+.1)*.62,"
          "getr1b((x-.5)*.8+.5+%s,(y-.1)*.82+.1)*.45))))" % (w, w, w))
    trail = g.custom([body], r_, r_.replace("getr1b", "getg1b"), r_.replace("getr1b", "getb1b"), "1",
                     nums=["Ctrl.tf/Ctrl.fps"], prefix="Echo")
    flick = "1-.18*abs((sin(n1*12.9898)*43758.5453)%1)"
    trail = g.custom([trail], "r1*i1", "g1*i1", "b1*i1", "1", ints=[flick], nums=["Ctrl.tick"], prefix="Flick")
    out = g.mix(g.src, trail, e)
    main = g.text(t, "0.31", "0.5", "0.502", "Arial Black", "Regular", "C1", label="Title Font")
    main = g.glow(main, "10", "C1", "0.7")
    out = faded(g, out, main, et, 9)
    for value, x in ((l, "0.225"), (r, "0.782")):
        out = faded(g, out, g.text(value, "0.068", x, "0.502", "Arial Black", "Regular", "C1"), et, 6)
    return g.grain(out, "%s*0.08" % e, 1000)


def static_dossier(g):
    t = g.text_control("T1", "Title", "SPY DRAMA")
    s = g.text_control("T2", "Label", "MOTION PICTURE")
    g.color_control("C1", "Backdrop Colour", (0.165, 0.175, 0.195))
    g.color_control("C2", "Title Colour", (0.93, 0.93, 0.92))
    e = g.env("wall", 1, 9, 109, 118)
    et = g.env("title", 1, 9, 110, 118)
    el = g.env("label", 7, 18, 102, 114)
    wall = g.custom([g.fill("C1"), g.noise(9, 1.5, 0.0, 5), g.src],
                    "r1*i1+i2", "g1*i1+i2", "b1*i1+i2", "1",
                    ints=[".75+getr2b(x,y)*.5", "(%s-.5)*.11" % (H % "floor(x*640)*12.9898+floor(y*360)*78.233+n1*4.1")],
                    nums=["Ctrl.tick"], prefix="Wall")
    out = g.mix(g.src, g.vignette(wall, "0.8"), e)
    title = g.text(t, "0.76", "0.5", "0.60", "DIN Condensed", "Bold", "C2", label="Title Font", h=0.25)
    title = g.glow(title, "22", "C2", "0.5")
    out = faded(g, out, title, et, 22)
    subj = g.grade(g.src, e, sat=0.92, con=1.12, bri=-0.015)
    subj = g.custom([subj], "r1*i1", "g1*i1", "b1*i1", "a1", ints=["1-.16*n1*if((y*h/3)%2<1,1,0)"], nums=[e], prefix="Lines")
    out = g.over(out, g.cut(subj))
    plate = g.box("Black_", "0.665+Ctrl.MPosX", "0.665+Ctrl.MPosX+0.215*%s" % el, "0.445+Ctrl.MPosY",
                  "0.505+Ctrl.MPosY", "0.92") if False else None
    g.color_control("C3", "Label Plate", (0.035, 0.035, 0.035))
    plate = g.box("C3", "0.668+Ctrl.MPosX", "0.668+Ctrl.MPosX+0.214*%s" % el, "0.448+Ctrl.MPosY",
                  "0.506+Ctrl.MPosY", "iif(%s>0.001,0.94,0)" % el)
    label = g.text(s, "0.17", "0.775", "0.477", "DIN Condensed", "Bold", "C2", angle=-3)
    label = g.custom([label], "r1*i1", "g1*i1", "b1*i1", "a1*i1", ints=["clamp((.668+n2+.214*n1-x)*90,0,1)"],
                     nums=[el, "Ctrl.MPosX"], prefix="Reveal")
    out = g.over(g.over(out, plate), label)
    return g.grain(out, "%s*0.07" % e, 900)


def amber_dusk(g):
    t = g.text_control("T1", "Title", "ART FILM")
    s = g.text_control("T2", "Subtitle", "DRAMA MOTION PICTURE")
    g.color_control("C1", "Title Gold", (0.96, 0.71, 0.22))
    g.color_control("C2", "Sun Tint", (1.0, 0.60, 0.26))
    e = g.env("sun", 3, 34, 100, 119)
    et = g.env("title", 0, 9, 108, 119)
    lens = g.env("lens", 6, 30, 100, 119)
    tint = g.color("C2")
    warm = g.custom([g.src, tint],
                    "r1+(clamp(r1*(1+getr2b(.5,.5)*.28),0,1)-r1)*n1", "g1+(g1*(.70+getg2b(.5,.5)*.42)-g1)*n1",
                    "b1+(b1*(.42+getb2b(.5,.5)*.6)-b1)*n1", "a1", nums=["%s*0.72" % e], prefix="Dusk")
    soft = g.blur(warm, "%s*22" % lens)
    edge = "clamp((((x-.5)*1.15)^2+((y-.55)*1.0)^2-.035)*5,0,1)"
    bg = g.custom([warm, soft], "r1+(r2-r1)*i1", "g1+(g2-g1)*i1", "b1+(b2-b1)*i1", "a1", ints=[edge], prefix="Edges")
    title = g.text(t, "0.475", "0.5", "0.335", "DIN Condensed", "Bold", "C1", label="Title Font", h=0.21)
    title = g.glow(title, "18", "C2", "0.55")
    flick = "if(n1>.999,1,n1*if(abs((sin(n2*12.9898+floor(x*26)*7.1)*43758.5453)%1)<n1*1.4,1,.2))"
    title = g.custom([title], "r1*i1", "g1*i1", "b1*i1", "a1*i1", ints=[flick], nums=[et, "Ctrl.tick"], prefix="Flick")
    out = g.over(bg, title, "0.96")
    out = g.over(out, g.cut(warm))
    out = g.over(out, title, "%s*0.3" % et)
    sub = g.text(s, "0.16", "0.5", "0.122", "Futura", "Medium", "White", spacing=1.05)
    out = faded(g, out, sub, et, 8)
    return g.vignette(out, "%s*0.35" % e)


def signal_break(g):
    t = g.text_control("T1", "Title", "SCI-FI")
    s = g.text_control("T2", "Small Word", "FEATURE")
    g.color_control("C1", "Type Colour", (0.98, 0.92, 0.82))
    g.color_control("C2", "Storm Shadow", (0.055, 0.045, 0.095))
    g.color_control("C3", "Storm Highlight", (0.74, 0.30, 0.17))
    e = g.env("storm", 9, 33, 100, 116)
    on = g.lin("type", 2, 18, 103, 117)
    bg = g.grade(g.src, e, sat=0.18, con=2.1, bri=-0.3, lo="C2", hi="C3")
    bg = g.custom([bg], "r1*i1", "g1*i1", "b1*i1", "a1", ints=["1-n1*.42*clamp((y-.35)*1.7,0,1)"], nums=[e], prefix="Sky")
    subj = g.grade(g.src, e, sat=1.04, con=1.1, bri=-0.055)
    out = g.over(bg, g.cut(subj))
    title = g.text(t, "0.43", "0.5", "0.18", "Futura", "Bold", "C1", spacing=1.06, label="Title Font", h=0.12)
    small = g.text(s, "0.1", "0.57", "0.088", "Futura", "Bold", "C1", spacing=1.08)
    word = g.over(title, small)
    word = g.wipe(word, on, "right", 0.001)
    out = g.over(out, word)
    # horizontal tearing while the title types on and off
    amt = "max(n1*(1-n1),0)*2.5"
    row = "floor(y*46)"
    shift = "if(%s>.83,(%s-.5)*.06,0)*%s" % (H % (row + "*12.9898+n2*5.3"), H % (row + "*4.7+n2"), amt)
    return g.custom([out], "getr1d(x+i1+.003*%s,y)" % amt, "getg1d(x+i1,y)", "getb1d(x+i1-.003*%s,y)" % amt, "1",
                    ints=[shift], nums=[on, "Ctrl.tick"], prefix="Tear")


def cracked_pane(g):
    t = g.text_control("T1", "Title", "CRIME FILM")
    g.color_control("C1", "Title Colour", (0.95, 0.60, 0.04))
    e = g.env("grade", 8, 24, 96, 110)
    et = g.env("title", 9, 20, 101, 113)
    ec = g.env("crack", 14, 24, 100, 112)
    bg = g.grade(g.src, e, sat=0.95, con=1.1, bri=-0.02)
    shade = "1-n1*clamp((x-.55)*1.2+(y-.5)*.9,0,.62)"
    bg = g.custom([bg], "r1*i1", "g1*i1", "b1*i1", "a1", ints=[shade], nums=[e], prefix="Shade")
    title = g.text(t, "0.84", "0.5", "0.49", "DIN Condensed", "Bold", "C1", label="Title Font", h=0.31)
    title = g.mul_noise(title, g.noise(8, 2.0, 0.0, 30), thresh=0.16, soft=0.25, amt="0.45")
    out = faded(g, bg, title, et, 16)
    out = g.over(out, g.cut(bg))
    # crack lines radiating from one impact point; the glass shifts the picture either side
    def seg(ax, ay, bx, by):
        dx, dy = bx - ax, by - ay
        t_ = "clamp(((x-%.3f)*%.3f+(y-%.3f)*%.3f)/%.4f,0,1)" % (ax, dx, ay, dy, dx * dx + dy * dy)
        return ("sqrt((x-%.3f-(%.3f)*%s)^2+((y-%.3f-(%.3f)*%s)*h/w)^2)" % (ax, dx, t_, ay, dy, t_))
    jx = "(x+(getr2b(x,y)-.5)*.012)"
    lines = [seg(0.985, 0.34, 0.86, 0.43), seg(0.86, 0.43, 0.70, 0.56), seg(0.70, 0.56, 0.55, 0.60),
             seg(0.86, 0.43, 0.83, 0.20), seg(0.31, 0.86, 0.33, 0.66)]
    d = "min(%s,min(%s,min(%s,min(%s,%s))))" % tuple(l.replace("x-", jx + "-").replace("(x+(getr2b(x,y)-.5)*.012)-.012)", "x)") for l in lines)
    glint = "(.35+.65*%s)" % (H % "floor(x*90)*12.9898+floor(y*50)*7.3")
    side = "if((x-.86)*.13+(y-.43)*.155>0,1,0)*clamp(1-%s*14,0,1)" % "i1"
    return g.custom([out, g.noise(8, 1.0, 0.0, 14)],
                    "getr1d(x+i2*.006,y-i2*.01)+i3*.55", "getg1d(x+i2*.006,y-i2*.01)+i3*.54",
                    "getb1d(x+i2*.006,y-i2*.01)+i3*.5", "1",
                    ints=[d, side.replace("x-.86", "x-.86").replace("i1", "i1") + "*n1",
                          "clamp(1-i1*w*.55,0,1)*%s*n1" % glint], nums=[ec], prefix="Crack")


def scarlet_reel(g):
    t = g.text_control("T1", "Title", "THRILLER")
    heads = [("T2", "STARRING\nJAMES ROWAN"), ("T3", "STORY BY\nMICHAEL EVANS"),
             ("T4", "EXECUTIVE PRODUCER\nJESS BROOKE"), ("T5", "VFX\nJOHN YOUNG")]
    hrefs = [g.text_control(c, "Credit %d" % (i + 1), d, 2) for i, (c, d) in enumerate(heads)]
    tag = g.text_control("T6", "Tagline", "A CINEMATIC STORY WITH A CLEAN STYLE FOR ANY PROJECT")
    g.color_control("C1", "Deep Red", (0.13, 0.0, 0.01))
    g.color_control("C2", "Bright Red", (0.76, 0.07, 0.10))
    g.color_control("C3", "Type Colour", (0.91, 0.89, 0.86))
    e = g.env("red", 4, 21, 102, 118)
    ef = g.env("film", 7, 18, 106, 118)
    rev = g.lin("title", 13, 30, 104, 119)
    bg = g.grade(g.src, e, sat=0.0, con=0.95, bri=-0.02, lo="C1", hi="C2")
    bg = g.custom([bg, g.noise(9, 1.6, 0.0, 8)], "r1*i1", "g1*i1", "b1*i1", "a1",
                  ints=["1+(getr2b(x,y)-.5)*.5*n1"], nums=[e], prefix="Stain")
    title = g.text(t, "0.95", "0.5", "0.46", "DIN Condensed", "Bold", "C3", label="Title Font", h=0.52)
    nz = g.noise(8, 2.6, 0.0, 13)
    title = g.custom([title, nz], "r1*i1", "g1*i1", "b1*i1", "a1*i1",
                     ints=["clamp((n1*1.5-.1-getr2b(x,y))*14,0,1)*(1-.16*if(getr2b(x*3%1,y*3%1)>.68,1,0))"],
                     nums=[rev], prefix="Erode")
    out = g.over(bg, title)
    subj = g.grade(g.src, e, sat=0.0, con=1.02, bri=0.035)
    out = g.over(out, g.cut(subj))
    # film-strip perforations along both edges
    strip = "max(if(y<.062,1,0),if(y>.938,1,0))"
    hole = "if(abs((x*52)%1-.5)<.27,1,0)*max(if(abs(y-.031)<.019,1,0),if(abs(y-.969)<.019,1,0))"
    out = g.custom([out, g.color("C1")],
                   "r1+(getr2b(.5,.5)*.45-r1)*i1*n1+i2*.34*n1", "g1+(getg2b(.5,.5)-g1)*i1*n1",
                   "b1+(getb2b(.5,.5)-b1)*i1*n1", "a1", ints=[strip, hole], nums=[ef], prefix="Reel")
    ec = g.env("credits", 16, 30, 98, 110)
    for i, value in enumerate(hrefs):
        x = "%.3f" % (0.155 + i * 0.23)
        out = faded(g, out, g.text(value, "0.125", x, "0.862", "DIN Condensed", "Bold", "C3",
                                   sizer="STARRING\nJAMES ROWAN"), ec, 8)
    return faded(g, out, g.text(tag, "0.54", "0.5", "0.105", "DIN Condensed", "Bold", "C3"), ec, 6)
