"""Effects 01-10. Each recipe returns the finished picture."""

HN = "Helvetica Neue"


def faded(g, bg, layer, e, blur=18):
    """Bring a layer in out of focus, sharpening as it appears."""
    return g.over(bg, g.blur(layer, "(1-%s)*%s" % (e, blur)), e)


def frontline(g):
    t = g.text_control("T1", "Title", "ACTION\nMOVIE", 2)
    n1 = g.text_control("T2", "Name Left", "JORDAN REYES")
    n2 = g.text_control("T3", "Name Right", "SAM OKAFOR")
    g.color_control("C1", "Title Colour", (0.66, 0.66, 0.66))
    e = g.env("grade", 9, 24, 96, 112)
    et = g.env("title", 8, 26, 94, 108)
    bg = g.grade(g.src, e, sat=0, con=1.08, bri=-0.045)
    bg = g.blur(bg, "%s*4" % e)
    title = g.text(t, "0.855", "0.5", "0.485", "Arial Black", "Regular", "C1", line=0.92,
                   label="Title Font", grow="1.04-0.04*%s+0.03*Ctrl.P" % et, h=0.47)
    title = g.blur(title, "3+(1-%s)*40" % et, "1.6+(1-%s)*4" % et)
    out = g.over(bg, title, "%s*0.88" % et)
    subj = g.grade(g.src, e, sat=0, con=1.3, bri=-0.01)
    out = g.over(out, g.cut(subj))
    for value, x in ((n1, "0.29"), (n2, "0.71")):
        out = faded(g, out, g.text(value, "0.09", x, "0.885", HN, "Medium", spacing=1.1), et, 8)
    return g.vignette(out, "%s*0.5" % e)


def archive_slide(g):
    t = g.text_control("T1", "Title", "THRILLER")
    g.color_control("C1", "Title Colour", (0.76, 0.17, 0.11))
    g.color_control("C2", "Card Colour", (0.085, 0.082, 0.055))
    ef = g.env("frame", 0, 8, 111, 119)
    ebw = g.env("mono", 2, 10, 104, 116)
    esb = g.env("sepia", 3, 13, 102, 114)
    rev = g.lin("letters", 2, 18, 102, 118)
    photo = g.grade(g.src, ebw, sat=0.03, con=1.05, bri=0.03)
    title = g.text(t, "0.76", "0.5", "0.47", "DIN Condensed", "Bold", "C1", label="Title Font", h=0.37)
    title = g.letters(title, rev, "string.len(Ctrl.T1.Value)", "0.76*Ctrl.TxSiz")
    title = g.mul_noise(title, g.noise(8, 1.6, 0.0, 38), thresh=0.2, soft=0.2, amt="0.32")
    photo = g.over(photo, title)
    # rounded card window: inset from the frame edges
    sd = ("sqrt(max(abs(x-.5)*w-(.5-.079*n1-.02)*w,0)^2+max(abs(y-.5)*h-(.5*h-.036*n1*h-.02*w),0)^2)-.02*w")
    card = g.custom([photo, g.color("C2"), g.noise(7, 1.3, 0.0, 9)],
                    "r1*i2+getr2b(.5,.5)*(.82+getr3b(x,y)*.36)*(1-i2)",
                    "g1*i2+getg2b(.5,.5)*(.82+getr3b(x,y)*.36)*(1-i2)",
                    "b1*i2+getb2b(.5,.5)*(.82+getr3b(x,y)*.36)*(1-i2)", "1",
                    ints=[sd, "if(n1>0.001,clamp(.5-i1/2,0,1),1)"], nums=[ef], prefix="Card")
    subj = g.grade(g.src, esb, sat=0.12, con=1.04, bri=0.01)
    out = g.over(card, g.cut(subj))
    dust = ("if(abs((sin(floor(x*240)*12.9898+floor(y*135)*78.233+n2*3.7)*43758.5453)%1)>.9997,.5,0)*n1")
    return g.custom([out], "r1+i1*(1-r1)", "g1+i1*(1-g1)", "b1+i1*(1-b1)", "a1", ints=[dust],
                    nums=[ef, "Ctrl.tick"], prefix="Dust")


def ensemble(g):
    t1 = g.text_control("T1", "Small Title", "SPY")
    t2 = g.text_control("T2", "Big Title", "DRAMA")
    c1 = g.text_control("T3", "Cast Line 1", "JESS VALE   \u00b7   CHARLIE WARD   \u00b7   APRIL NOOR")
    c2 = g.text_control("T4", "Cast Line 2", "NICO HART   \u00b7   JUNE ADE   \u00b7   JAMES ROWE")
    g.color_control("C1", "Strike Colour", (0.86, 0.05, 0.12))
    g.color_control("C2", "Accent Colour", (0.32, 0.03, 0.07))
    e = g.env("panels", 1, 17, 101, 117)
    et = g.env("title", 3, 14, 104, 116)
    base = g.grade(g.src, e, sat=0.72, con=1.06, bri=-0.02)
    out = base
    # four supporting panels: the same take at other moments, crops and mirror images
    panels = ((0.00, 0.205, 1.12, False, 14), (0.205, 0.40, 1.22, True, -10),
              (0.60, 0.795, 1.18, False, 22), (0.795, 1.0, 1.10, True, -18))
    for i, (x0, x1, zoom, flip, shift) in enumerate(panels):
        ep = g.env("p%d" % i, 1 + abs(2 - i - (i > 1)) * 3, 13 + i, 101, 117)
        late = g.node("TimeStretcher", "Offset", Input=g.src, SourceTime=E("min(comp.RenderEnd,max(comp.RenderStart,time+(%d)))" % shift),
                      InterpolateBetweenFrames=0)
        mid = (x0 + x1) / 2.0
        cx = "%.4f" % (mid if not flip else mid)
        pic = g.xform(late, "%s" % zoom, cx, "0.5-%.3f+(1-%s)*%s" % ((zoom - 1) * 0.4, ep, "0.06" if i % 2 else "-0.06"),
                      flip=flip, edges=2)
        pic = g.grade(pic, "1", sat=0.55, con=1.1, bri=(0.02 if i % 2 == 0 else -0.04))
        window = g.custom([pic], "r1*i1", "g1*i1", "b1*i1", "i1",
                          ints=["if(x>=%.3f,1,0)*if(x<%.3f,1,0)*n1" % (x0, x1)], nums=[ep], prefix="Panel")
        out = g.over(out, window)
    below = g.option("Panels", "Side Panels Show", ("This clip", "Clips on tracks below"))
    hole = ("1-n1*n2*max(if(x<.405,1,0),if(x>=.595,1,0))*(1-geta2b(x,y))")
    out = g.custom([out, g.cut(base)], "r1*i1", "g1*i1", "b1*i1", "a1*i1", ints=[hole],
                   nums=["iif(%s>0.5,1,0)" % below, e], prefix="Hole")
    bar = g.box("C2", "0.425", "0.575", "0", "1", "%s*0.75" % e)
    out = g.over(out, bar)
    out = g.over(out, g.cut(base))
    shade = "1-n1*clamp((.52-y)*2.1,0,.92)"
    out = g.custom([out], "r1*i1", "g1*i1", "b1*i1", "a1", ints=[shade], nums=[e], prefix="Shade")
    small = g.text(t1, "0.055", "0.5", "0.48", "DIN Condensed", "Bold")
    out = faded(g, out, small, et, 14)
    big = g.text(t2, "0.345", "0.5", "0.315", "DIN Condensed", "Bold", spacing=1.04, label="Title Font", h=0.19)
    out = faded(g, out, big, et, 20)
    strike = g.box("C1", "0.5-0.175*%s" % et, "0.5+0.175*%s" % et, "0.308+Ctrl.MPosY", "0.323+Ctrl.MPosY", et)
    out = g.over(out, strike)
    ec = g.env("cast", 10, 26, 96, 108)
    for value, y in ((c1, "0.125"), (c2, "0.098")):
        out = faded(g, out, g.text(value, "0.215", "0.5", y, "DIN Condensed", "Bold"), ec, 6)
    return out


def diner_marquee(g):
    t = g.text_control("T1", "Giant Word", "FILM")
    g.color_control("C1", "Letter Colour", (0.03, 0.028, 0.024))
    e = g.env("warm", 6, 24, 100, 117)
    ew = g.env("word", 5, 30, 98, 117)
    warm = g.custom([g.src], "r1+(clamp(r1*1.14+.02,0,1)-r1)*n1", "g1+(clamp(g1*1.02+.012,0,1)-g1)*n1",
                    "b1+(b1*.82-b1)*n1", "a1", nums=[e], prefix="Warm")
    bg = g.blur(warm, "%s*9" % e)
    word = g.text(t, "0.94", "0.5", "0.5", "Impact", "Regular", "C1", spacing=1.02, label="Word Font",
                  move=("0", "(1-%s)*0.98" % ew), h=0.98)
    bg = g.over(bg, word, "iif(%s>0.001,1,0)" % ew)
    out = g.vignette(g.over(bg, g.cut(warm)), "%s*0.3" % e)
    edge = "1-n1*max(max(if(x<.011,1,0),if(x>.989,1,0)),max(if(y<.022,1,0),if(y>.978,1,0)))"
    return g.custom([out], "r1*i1", "g1*i1", "b1*i1", "a1", ints=[edge], nums=[ew], prefix="Border")


def red_rain(g):
    t = g.text_control("T1", "Title", "HORROR  FILM")
    s = g.text_control("T2", "Subtitle", "HORROR MOTION PICTURE FEATURE\u2026")
    g.color_control("C1", "Title Colour", (0.66, 0.015, 0.02))
    e = g.env("night", 1, 17, 101, 113)
    et = g.env("title", 7, 24, 100, 110)
    drip = g.lin("drip", 14, 110)
    bg = g.grade(g.src, e, sat=0.22, con=0.82, bri=-0.19)
    bg = g.blur(bg, "%s*7" % e)
    subj = g.grade(g.src, e, sat=0.28, con=0.92, bri=-0.13)
    title = g.text(t, "0.78", "0.5", "0.53", "Impact", "Regular", "C1", spacing=1.02, label="Title Font", h=0.23)
    rough = g.noise(9, 1.0, 0.0, 26)
    title = g.custom([g.full(title), rough], "getr1b(i1,i2)", "getg1b(i1,i2)", "getb1b(i1,i2)", "geta1b(i1,i2)",
                     ints=["x+(getr2b(x,y)-.5)*.007", "y+(getr2b(y,x)-.5)*.012"], prefix="Ragged")
    # drips: each narrow column pulls the lettering downwards by its own length
    ln = "(.008+.075*abs((sin(floor(x*190)*12.9898)*43758.5453)%1)^3)*n1*(.35+.65*n2)"
    a = ("max(geta1b(x,y),max(geta1b(x,y+i1*.2),max(geta1b(x,y+i1*.4),max(geta1b(x,y+i1*.6)*.92,"
         "max(geta1b(x,y+i1*.8)*.8,geta1b(x,y+i1)*.62)))))")
    title = g.custom([title], "n3*i2", "n4*i2", "n5*i2", "i2", ints=[ln, a],
                     nums=["1", drip, "Ctrl.C1r", "Ctrl.C1g", "Ctrl.C1b"], prefix="Drip")
    out = faded(g, bg, title, et, 26)
    out = g.over(out, g.cut(subj))
    sub = g.gain(g.text(s, "0.27", "0.5", "0.12", "DIN Condensed", "Bold", "C1"), "1.45")
    out = faded(g, out, sub, et, 10)
    er = g.env("rain", 3, 16, 101, 114)
    u = "(x*170+y*26)"
    h = "abs((sin(floor(i1)*12.9898)*43758.5453)%1)"
    st = "if((y*1.7+Tm*1.9+i2*7)%1<.085,1,0)*if(i2>.74,1,0)*clamp(1-abs(i1%1-.5)*5,0,1)*n1*.3"
    out = g.custom([out], "r1+i3*.75", "g1+i3*.8", "b1+i3*.9", "a1",
                   ints=[u, h, st.replace("Tm", "n2")], nums=[er, "Ctrl.tf/Ctrl.fps"], prefix="Rain")
    return g.vignette(out, "%s*0.9" % e)


def dust_away(g):
    t = g.text_control("T1", "Title", "PICTURE")
    s = g.text_control("T2", "Credit Line", "DIRECTED BY  ALEX NOVAK     STARRING  RIO SANTOS     IN CINEMAS NOW")
    g.color_control("C1", "Sky Shadow", (0.62, 0.43, 0.06))
    g.color_control("C2", "Sky Highlight", (0.99, 0.80, 0.24))
    g.color_control("C3", "Title Colour", (0.95, 0.94, 0.88))
    eb = g.env("sky", 5, 22, 101, 115)
    ep = g.env("dust", 2, 18, 106, 119)
    et = g.env("title", 9, 24)
    eo = g.env("leave", 0, 1, 104, 117)
    bg = g.grade(g.src, eb, sat=0.0, con=0.72, bri=0.02, lo="C1", hi="C2")
    bg = g.custom([bg, g.noise(8, 1.4, 0.0, 3.2)], "r1*i1", "g1*i1", "b1*i1", "a1",
                  ints=["1+(getr2b(x,y)-.5)*.34*n1"], nums=[eb], prefix="Cloud")
    soft = g.blur(g.mask, "34")
    grain_n = g.noise(10, 3.2, -0.05, 70, seethe="Ctrl.tf*0.015")
    # erode the silhouette edge, then throw the same grains out to the upper left
    body = g.custom([g.grade(g.src, eb, sat=1.12, con=1.08), g.mask, soft],
                    "r1*i2", "g1*i2", "b1*i2", "i2",
                    ints=["abs((sin(floor(x*330)*12.9898+floor(y*186)*78.233)*43758.5453)%1)",
                          "r2*if(i1<n1*clamp((1-getr3b(x,y))*1.7,0,1)*clamp((.68-x)*2.5,.12,1),0,1)"], nums=[ep], prefix="Erode")
    specks = g.custom([g.src, soft, grain_n],
                      "getr1b(i2,i3)*i5", "getg1b(i2,i3)*i5", "getb1b(i2,i3)*i5", "i5",
                      ints=["getr3b(x*1.7%1,(y*1.7+n2*.04)%1)",
                            "x+(.012+.045*i1)*n1",
                            "y-(.01+.05*i1)*n1",
                            "getr2b(i2,i3)",
                            "if(i4>.42,1,0)*if(getr3b((x+n2*.03)%1,(y-n2*.05+1)%1)>.66+.2*(1-i4),1,0)*(1-getr2b(x,y))*n1*clamp((.66-x)*3,0,1)*clamp((x-.16)*5,0,1)"],
                      nums=[ep, "Ctrl.tf/Ctrl.fps"], prefix="Specks")
    out = g.over(g.over(bg, specks), body)
    title = g.text(t, "0.56", "0.5", "0.28", "DIN Condensed", "Bold", "C3", label="Title Font",
                   move=("0", "-(1-%s)*0.13+(1-%s)*0.24" % (et, eo)), h=0.28)
    title = g.mul_noise(title, g.noise(9, 2.0, 0.0, 22), thresh=0.2, soft=0.3, amt="0.7")
    title = g.blur(title, "(2-%s-%s)*4" % (et, eo), "(2-%s-%s)*75" % (et, eo))
    out = g.over(out, title, "%s*%s" % (et, eo))
    line = g.text(s, "0.52", "0.5", "0.865", "DIN Condensed", "Bold", "C3")
    return faded(g, out, line, "(%s*%s)" % (et, eo), 12)


def cutout_gazette(g):
    t = g.text_control("T1", "Headline", "Coming\nof\nage", 3)
    s = g.text_control("T2", "Scrawl", "STOR-Y")
    g.color_control("C1", "Ink Red", (0.80, 0.08, 0.14))
    g.color_control("C2", "Paper Colour", (0.83, 0.82, 0.78))
    e = g.env("paper", 2, 9, 108, 117)
    eg = g.env("grade", 2, 14, 106, 118)
    er = g.lin("ring", 4, 20, 108, 116)
    bg = g.custom([g.src], "r1*(1-.10*n1)", "g1+(g1*1.02-g1)*n1", "b1*(1+.05*n1)", "a1", nums=[eg], prefix="Teal")
    paper = newsprint(g, "C2")
    head = g.text(t, "0.335", "0.5", "0.56", "Baskerville", "SemiBold", "Black", line=0.9, label="Headline Font")
    paper = g.over(paper, g.gain(head, "0.86"))
    dx, dy = "(x-.5-n2)*w/h", "(y-.745-n3)"
    ring = ("clamp(1-abs(sqrt((%s/.215)^2+(%s/.085)^2)-1)*7,0,1)*if((atan2(%s,%s)/6.2831+.5+.12*x)%%1<n1,1,0)"
            % (dx, dy, dy, dx))
    paper = g.custom([paper, g.color("C1")], "r1+(getr2b(.5,.5)-r1)*i1", "g1+(getg2b(.5,.5)-g1)*i1",
                     "b1+(getb2b(.5,.5)-b1)*i1", "1", ints=[ring], nums=[er, "Ctrl.MPosX", "Ctrl.MPosY"], prefix="Ring")
    scrawl = g.text(s, "0.34", "0.5", "0.25", "Marker Felt", "Thin", "C1", angle=9, label="Scrawl Font")
    paper = g.over(paper, scrawl)
    # silhouette, slightly larger than the person, with a pale torn edge
    big = g.blur(g.dilate(g.mask, "0.006"), "1.5")
    edge = g.noise(8, 2.0, 0.0, 30)
    sil = g.custom([big, edge], "i1", "i1", "i1", "i1",
                   ints=["clamp((getr1b(x+(getr2b(x,y)-.5)*.012,y+(getr2b(y,x)-.5)*.012)-.5)*9+.5,0,1)"], prefix="Torn")
    # the sheet lands from the top-left with a folded corner leading it
    diag = "(x*.62+(1-y))"
    front = "(n1*2.0-.05)"
    paper_a = "r2*clamp((%s-%s)*90,0,1)" % (front, diag)
    curl = "r2*if(%s>=%s,1,0)*if(%s<%s+.17,1,0)*if(n1<.999,1,0)*if(n1>.001,1,0)" % (diag, front, diag, front)
    layer = g.custom([paper, sil], "r1*i1+.78*i2", "g1*i1+.775*i2", "b1*i1+.755*i2", "clamp(i1+i2,0,1)",
                     ints=[paper_a, curl], nums=[e], prefix="Sheet")
    return g.over(bg, layer)


def newsprint(g, paper_cid):
    """A sheet of small newspaper columns."""
    words = ("tonight city report police witness said after the river record late morning council vote studio "
             "story open letter market north quiet crowd film season years ago found again door light").split()
    lines, k = [], 0
    for row in range(62):
        cur = ""
        while len(cur) < 26:
            cur += words[(k * 7 + row) % len(words)] + " "
            k += 1
        if row % 17 == 5:
            cur = cur.upper()
        lines.append(cur[:27])
    col = g.text("\n".join(lines), "0.122", "0.5", "0.5", "Times New Roman", "Regular", "Black",
                 line=0.93, fit=False, grow="1/Ctrl.TxSiz/Ctrl.vs")
    u = "(x*8)%1"
    ink = "geta3b(.5+(i1-.5)*.128,(y+floor(x*8)*.373)%1)"
    rule = "if(abs(i1-.02)<.006,.5,0)"
    return g.custom([g.noise(8, 1.0, 0.0, 14), g.color(paper_cid), col],
                    "getr2b(.5,.5)*i4*(1-i5)", "getg2b(.5,.5)*i4*(1-i5)", "getb2b(.5,.5)*i4*(1-i5)", "1",
                    ints=[u, ink, rule, ".9+getr1b(x,y)*.2", "clamp(i2*.9+i3,0,1)"], prefix="Press")


def front_page(g):
    t = g.text_control("T1", "Masthead", "Thriller")
    g.color_control("C1", "Paper Colour", (0.55, 0.53, 0.47))
    w = g.lin("wipe", 0, 15, 103, 119)
    paper = newsprint(g, "C1")
    head = g.text(t, "0.63", "0.5", "0.80", "Rockwell", "Bold", "Black", label="Masthead Font")
    head = g.mul_noise(head, g.noise(9, 2.2, 0.0, 30), thresh=0.18, soft=0.3, amt="0.55")
    paper = g.over(paper, g.gain(head, "0.82"))
    paper = g.vignette(paper, "0.6")
    torn = g.noise(6, 2.4, 0.0, 3.0, 9.0)
    subj = g.grade(g.src, "1", sat=0.06, con=1.08, bri=-0.02)
    subj = g.custom([subj], "r1*1.04", "g1*1.0", "b1*.9", "a1", prefix="Sepia")
    rim = g.blur(g.dilate(g.mask, "0.0042"), "0.8")
    white = g.custom([rim], ".84*r1", ".82*r1", ".75*r1", "r1", prefix="Rim")
    page = g.over(g.over(paper, white), g.cut(subj))
    k = "clamp((n1*1.3-getr3b(x,y)-.02)*40,0,1)*if(n1>.001,1,0)"
    return g.custom([g.src, page, torn], "r1+(r2-r1)*i1", "g1+(g2-g1)*i1", "b1+(b2-b1)*i1", "1",
                    ints=[k], nums=[w], prefix="Rip")


def violet_pulse(g):
    t = g.text_control("T1", "Title", "CRIME")
    names = [("T2", "JOHN\nYOUNG"), ("T3", "LINDA\nMILLS"), ("T4", "JAMES\nROWAN"),
             ("T5", "JANE\nSTONE"), ("T6", "JESS\nBROOKE")]
    nrefs = [g.text_control(cid, "Name %d" % (i + 1), d, 2) for i, (cid, d) in enumerate(names)]
    g.color_control("C1", "Deep Colour", (0.025, 0.012, 0.07))
    g.color_control("C2", "Light Colour", (0.55, 0.42, 0.92))
    g.color_control("C3", "Title Colour", (0.93, 0.90, 1.0))
    g.color_control("C4", "Background Light", (0.17, 0.09, 0.34))
    e = g.env("violet", 3, 22, 101, 115)
    et = g.env("title", 3, 21, 102, 116)
    bg = g.grade(g.src, e, sat=0.0, con=0.8, bri=-0.12, lo="C1", hi="C4")
    subj = g.grade(g.src, e, sat=0.08, con=1.2, bri=0.03, lo="C1", hi="C2")
    title = g.text(t, "0.74", "0.5", "0.51", "Arial Black", "Regular", "C3", label="Title Font", h=0.29)
    title = g.glow(title, "42", "C2", "1.3")
    out = faded(g, bg, title, et, 30)
    out = g.over(out, g.cut(subj))
    out = g.over(out, title, "%s*0.16" % et)
    out = g.grain(out, "%s*0.09" % e, 1100)
    out = g.vignette(out, "%s*0.7" % e)
    for i, value in enumerate(nrefs):
        x = "%.3f" % (0.087 + i * 0.207)
        name = g.text(value, "0.044", x, "0.885", "DIN Condensed", "Bold", "C3", line=0.95, sizer="JAMES\nROWAN")
        out = faded(g, out, g.gain(name, "1.25"), et, 8)
    return out


def pencil_gallery(g):
    t = g.text_control("T1", "Title", "Arthouse")
    s = g.text_control("T2", "Subtitle", "Science Fiction Film")
    y1 = g.text_control("T3", "Year Top", "2025")
    y2 = g.text_control("T4", "Year Bottom", "1975")
    g.color_control("C1", "Paper Colour", (0.81, 0.79, 0.69))
    g.color_control("C2", "Ink Colour", (0.17, 0.15, 0.11))
    e = g.env("paper", 2, 19, 101, 115)
    et = g.lin("title", 3, 22, 101, 113)
    mono = g.grade(g.src, "1", sat=0, con=1.0)
    soft = g.blur(mono, "9")
    # pencil look: colour-dodge of the picture against its own blur
    pencil = ("clamp(clamp(r1/max(.04,r2),0,1)^5*(.48+.52*clamp(r1*1.55,0,1))+r1*.2,0,1)")
    ink = g.custom([mono, soft, g.color("C2")],
                   "getr3b(.5,.5)+(1-getr3b(.5,.5))*i1", "getg3b(.5,.5)+(1-getg3b(.5,.5))*i1",
                   "getb3b(.5,.5)+(1-getb3b(.5,.5))*i1", "1", ints=[pencil], prefix="Pencil")
    grainy = g.noise(10, 1.0, 0.0, 55)
    # paper, with a faint trace of the set, thin circle and margin rules
    ring = "clamp(1-abs(sqrt(((x-.5)*w/h)^2+(y-.52)^2)-.47)*h*.7,0,1)*.16"
    rules = "if(abs(x-.072)*w<1,.22,0)+if(abs(x-.928)*w<1,.22,0)+if(abs(y-.175)*h<1,.14,0)"
    paper = g.custom([ink, g.color("C1"), grainy],
                     "getr2b(.5,.5)*i3*(1-i4)", "getg2b(.5,.5)*i3*(1-i4)", "getb2b(.5,.5)*i3*(1-i4)", "1",
                     ints=[ring, rules, "(.95+getr3b(x,y)*.1)*(1-(1-r1)*.10)", "clamp(i1+i2,0,1)"], prefix="Sheet")
    face = g.custom([ink, paper], "r2*(1-(1-r1)*.72)*1.04", "g2*(1-(1-g1)*.72)*1.04", "b2*(1-(1-b1)*.72)*1.04", "1", prefix="Press")
    soft_mask = g.blur(g.mask, "7")
    subj = g.cut(face, soft_mask)
    art = g.over(paper, subj)
    out = g.mix(g.src, art, e)
    title = g.text(t, "0.70", "0.5", "0.565", "Bodoni 72", "Bold", "C2", label="Title Font", h=0.25)
    title = g.wipe(g.blur(title, "(1-%s)*12" % et), et, "right", 0.25)
    out = g.over(out, title)
    sub = g.text(s, "0.15", "0.365", "0.272", "Didot", "Italic", "C2")
    es = g.env("sub", 10, 26, 98, 110)
    out = faded(g, out, sub, es, 8)
    for value, x, y, ang in ((y1, "0.047", "0.835", 90), (y2, "0.047", "0.165", 90),
                             (y2, "0.953", "0.835", -90), (y1, "0.953", "0.165", -90)):
        out = faded(g, out, g.text(value, "0.032", x, y, "Didot", "Regular", "C2", angle=ang, fit=False), es, 6)
    return out
