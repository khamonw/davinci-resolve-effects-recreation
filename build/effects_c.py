"""Effects 21-30."""

from effects_a import HN, faded
from fxlib import E

H = "abs((sin(%s)*43758.5453)%%1)"


def afterimage(g):
    s = g.text_control("T1", "Small Word", "FOUND")
    t = g.text_control("T2", "Title", "FOOTAGE FILM")
    tg = g.text_control("T3", "Tagline", "ARTHOUSE HORROR MOTION PICTURE FEATURE\u2026")
    g.color_control("C1", "Type Colour", (0.97, 0.36, 0.05))
    g.color_control("C2", "Shadow Tone", (0.055, 0.065, 0.05))
    g.color_control("C3", "Light Tone", (0.98, 0.80, 0.65))
    e = g.env("tone", 5, 22, 99, 113)
    sp = g.env("spread", 7, 30, 108, 119)
    et = g.env("title", 9, 24, 96, 110)
    tone = g.grade(g.src, e, sat=0.06, con=1.3, bri=0.1, lo="C2", hi="C3")
    wall = g.custom([tone, g.color("C2")], "r1+(getr2b(.5,.5)-r1)*i1", "g1+(getg2b(.5,.5)-g1)*i1",
                    "b1+(getb2b(.5,.5)-b1)*i1", "a1", ints=["n1*clamp(x*1.25-.1,0,.8)"], nums=[e], prefix="Fall")
    ghost = g.cut(tone)
    # trail of fading copies stepping to the left
    step = "n1*.058*(1+.12*n2)"

    def layer(c, ch):
        out = "get%s1b(x+S*5,y)*.30" % ch
        for k, a in ((4, .44), (3, .58), (2, .74), (1, .9)):
            out = "get%s1b(x+S*%d,y)*%s+(%s)*(1-geta1b(x+S*%d,y)*%s)" % (ch, k, a, out, k, a)
        return out.replace("S", "i1")
    trail = g.custom([ghost], layer("r", "r"), layer("g", "g"), layer("b", "b"), layer("a", "a"),
                     ints=[step], nums=[sp, "sin(Ctrl.tf/Ctrl.fps*2)"], prefix="Trail")
    out = g.over(wall, trail, sp)
    out = g.over(out, ghost)
    small = g.text(s, "0.052", "0.5", "0.275", "DIN Condensed", "Bold", "C1")
    out = faded(g, out, small, et, 8)
    title = g.text(t, "0.34", "0.5", "0.172", "DIN Condensed", "Bold", "C1", label="Title Font")
    out = faded(g, out, title, et, 26)
    tline = g.text(tg, "0.3", "0.5", "0.852", "DIN Condensed", "Bold", "C1")
    et2 = g.env("tag", 4, 16, 95, 108)
    out = faded(g, out, tline, et2, 10)
    return g.grain(out, "%s*0.09" % e, 820)


def skyline_within(g):
    t = g.text_control("T1", "Title", "ART FICTION")
    c1 = g.text_control("T2", "Credit Line 1", "DIRECTOR PAT JOHNS    SCREENPLAY JOHN YOUNG    MUSIC DONALD ROSS")
    c2 = g.text_control("T3", "Credit Line 2", "CINEMATOGRAPHY JANE SMITH    PRODUCED BY MICHAEL EVANS")
    g.color_control("C1", "Signal Red", (1.0, 0.10, 0.02))
    g.color_control("C2", "Deep Red", (0.16, 0.0, 0.0))
    g.color_control("C3", "Title Colour", (0.92, 0.92, 0.91))
    e = g.lin("city", 2, 19, 103, 118)
    eg = g.env("grey", 8, 30, 98, 114)
    et = g.env("title", 27, 46, 92, 106)
    dark = g.lin("dim", 34, 90)
    bg = g.grade(g.src, eg, sat=0.0, con=1.1, bri=-0.19)
    bg = g.blur(bg, "%s*5" % eg)
    title = g.text(t, "0.75", "0.5", "0.47", "DIN Condensed", "Bold", "C3", spacing=1.04, label="Title Font", h=0.27)
    title = g.mul_noise(title, g.noise(9, 2.2, 0.0, 26), thresh=0.2, soft=0.25, amt="0.6")
    out = faded(g, bg, title, et, 26)
    # procedural skyline: rows of towers with lit windows, drawn inside the person
    col = "floor(x*39)"
    col2 = "floor(x*63+.5)"
    tall = (".13+.34*%s^1.6+if(%s==19,.24,0)+if(abs((x*39)%%1-.5)<.07,1,0)*if(%s>.55,.08,0)"
            % (H % (col + "*12.9898"), col, H % (col + "*3.17")))
    near = ".07+.19*%s" % (H % (col2 + "*7.233"))
    win = "if((x*310)%1<.6,1,0)*if((y*130)%1<.55,1,0)*if(" + H % "floor(x*310)*12.9898+floor(y*130)*78.233" + ">.38,1,0)"
    city = "if(y<i2,.12+.68*%s,if(y<i1,.04+.42*%s,-1))" % (win.replace("\\", ""), win)
    # i4: brightness of the sky above the roofs
    sky = "clamp(1-n2*clamp((y-.48)*2.2,0,1),0,1)"
    k = "if(i3<0,i4,i3)*(.55+.55*(.299*r1+.587*g1+.114*b1))"
    fill = g.custom([g.src, g.color("C1"), g.color("C2")],
                    "getr3b(.5,.5)+(getr2b(.5,.5)-getr3b(.5,.5))*i5",
                    "getg3b(.5,.5)+(getg2b(.5,.5)-getg3b(.5,.5))*i5",
                    "getb3b(.5,.5)+(getb2b(.5,.5)-getb3b(.5,.5))*i5", "1",
                    ints=[tall, near, city, sky, k], nums=["1", dark], prefix="City")
    inside = g.cut(fill)
    natural = g.cut(g.src)
    nz = g.noise(7, 2.2, 0.0, 6, seethe="Ctrl.tf*0.01")
    person = g.custom([natural, inside, nz], "r1+(r2-r1)*i1", "g1+(g2-g1)*i1", "b1+(b2-b1)*i1", "a1",
                      ints=["clamp((n1*1.5-.1-getr3b(x,y)*.9-(y*.25))*6,0,1)*if(n1>.001,1,0)"], nums=[e], prefix="Seep")
    out = g.over(out, person)
    below = g.option("Fill", "Inside The Figure", ("Built-in skyline", "Clips on tracks below"))
    out = g.custom([out, person], "r1*(1-i1)", "g1*(1-i1)", "b1*(1-i1)", "a1*(1-i1)",
                   ints=["n1*n2*a2"], nums=["iif(%s>0.5,1,0)" % below, e], prefix="Hole")
    ec = g.env("credits", 38, 55, 90, 102)
    for value, y in ((c1, "0.085"), (c2, "0.060")):
        out = faded(g, out, g.text(value, "0.36", "0.5", y, "DIN Condensed", "Bold", "C3"), ec, 6)
    return out


def red_corner(g):
    a = g.text_control("T1", "Title", "ACTION FEATURE")
    b = g.text_control("T2", "Line Below", "IN CINEMAS THIS FALL")
    big = g.text_control("T3", "Ghost Words", "TO THE WIN")
    l = g.text_control("T4", "Credit Left", "STARRING\nJOHN YOUNG", 2)
    r = g.text_control("T5", "Credit Right", "DIRECTOR\nMICHAEL EVANS", 2)
    g.color_control("C1", "Fight Red", (1.0, 0.02, 0.04))
    g.color_control("C2", "Shadow Red", (0.28, 0.0, 0.015))
    g.color_control("C3", "Backdrop", (0.055, 0.045, 0.045))
    es = g.env("tint", 2, 24, 94, 116)
    eb = g.env("black", 17, 32, 90, 106)
    ebar = g.env("bar", 8, 24, 94, 112)
    et = g.env("title", 9, 24, 98, 112)
    bg = g.grade(g.src, es, sat=0.75, con=1.02, bri=-0.02)
    wall = g.custom([g.fill("C3"), g.noise(10, 2.0, 0.0, 16)], "r1*i1", "g1*i1", "b1*i1", "1",
                    ints=[".6+getr2b(x,y)*.8"], prefix="Wall")
    out = g.mix(bg, wall, eb)
    ghost = g.text(big, "0.85", "0.5", "0.47", "DIN Condensed", "Bold", "C2", label="Title Font")
    out = g.over(out, ghost, "%s*0.45" % eb)
    bar = g.box("C1", "0.395", "0.605", "1-%s" % ebar, "1.01", "%s*0.82" % ebar)
    bar = g.custom([bar], "r1*i1", "g1*i1", "b1*i1", "a1*i1", ints=[".45+.55*y"], prefix="Fade")
    out = g.over(out, bar)
    bright = g.amount("Figure", "Figure Brightness", 0.4, -0.5, 1.5)
    subj = g.grade(g.src, es, sat=0.0, con=1.8, bri=bright, lo="C2", hi="C1")
    out = g.over(out, g.cut(subj))
    plate = g.box("C2", "0.335", "0.96", "0", "0.245", "%s*0.5" % et)
    out = g.over(out, plate)
    title = g.text(a, "0.33", "0.5", "0.205", "DIN Condensed", "Bold", "C1", move=("-(1-%s)*0.12" % et, "0"))
    out = faded(g, out, title, et, 16)
    line = g.text(b, "0.25", "0.5", "0.118", "DIN Condensed", "Bold", "C1", move=("(1-%s)*0.12" % et, "0"))
    out = faded(g, out, line, et, 10)
    echo = g.text(b, "0.25", "0.5", "0.085", "DIN Condensed", "Bold", "C1")
    out = g.over(out, echo, "%s*0.3" % et)
    ec = g.env("sides", 20, 32, 90, 102)
    for value, x in ((l, "0.20"), (r, "0.80")):
        out = faded(g, out, g.text(value, "0.092", x, "0.845", "DIN Condensed", "Bold", "C1"), ec, 8)
    return g.grain(out, "%s*0.06" % es, 900)


def tall_order(g):
    t = g.text_control("T1", "Tall Title", "HISTORICAL")
    d = g.text_control("T2", "Script Word", "Drama")
    s = g.text_control("T3", "Name Line", "STARRING JESSICA BROOKE")
    g.color_control("C1", "Title Red", (1.0, 0.14, 0.035))
    g.color_control("C2", "Script Yellow", (0.99, 0.76, 0.17))
    e = g.env("grade", 2, 18, 104, 119)
    rev = g.lin("letters", 0, 19, 101, 119)
    es = g.env("script", 8, 21, 104, 115)
    bg = g.grade(g.src, e, sat=0.55, con=1.02, bri=-0.045)
    title = g.text(t, "0.97", "0.5", "0.53", "DIN Condensed", "Bold", "C1", label="Title Font", h=0.49)
    title = g.letters(title, rev, "string.len(Ctrl.T1.Value)", "0.97*Ctrl.TxSiz")
    out = g.over(bg, title)
    subj = g.grade(g.src, e, sat=0.9, con=1.05)
    out = g.over(out, g.cut(subj))
    script = g.text(d, "0.34", "0.5", "0.30", "SignPainter", "HouseScript", "C2", angle=4, label="Script Font")
    script = g.wipe(script, es, "right", 0.08)
    out = g.over(out, script)
    name = g.text(s, "0.21", "0.5", "0.115", "DIN Condensed", "Bold", "C2")
    return faded(g, out, name, es, 8)


def crimson_house(g):
    t = g.text_control("T1", "Title", "THRILLER")
    u = g.text_control("T2", "Second Line", "MOVIE")
    w = g.text_control("T3", "Top Credit", "WRITTEN BY\nCHARLES WILLIAMS", 2)
    c = g.text_control("T4", "Bottom Line", "COMING SOON")
    g.color_control("C1", "Black Red", (0.025, 0.0, 0.0))
    g.color_control("C2", "Blood Red", (0.56, 0.015, 0.015))
    g.color_control("C3", "Type Colour", (0.90, 0.88, 0.86))
    e = g.env("blood", 1, 24, 93, 117)
    eg = g.env("ghost", 9, 28, 92, 110)
    et = g.env("title", 12, 30, 92, 108)
    bg = g.grade(g.src, e, sat=0.0, con=1.2, bri=-0.16, lo="C1", hi="C2")
    bg = g.custom([bg, g.noise(6, 1.8, 0.0, 2.6, seethe="Ctrl.tf*0.006")], "r1*i1", "g1*i1", "b1*i1", "a1",
                  ints=["1+(getr2b(x,y)-.55)*1.1*n1"], nums=[e], prefix="Smoke")
    # a second, larger exposure of the person looming at the upper right
    big_pic = g.xform(g.src, "1.75", "0.70", "0.30", edges=2)
    big_mask = g.xform(g.mask, "1.75", "0.70", "0.30")
    face = g.grade(big_pic, "1", sat=0.0, con=1.3, bri=-0.02, lo="C1", hi="C2")
    soft = g.blur(big_mask, "26")
    face = g.custom([face, soft], "r1*i1", "g1*i1", "b1*i1", "i1",
                    ints=["r2*clamp((y-.18)*2.2,0,1)*n1*(.55+.45*clamp(x*1.8-.4,0,1))"], nums=[eg], prefix="Ghost")
    out = g.over(bg, face)
    title = g.text(t, "0.29", "0.52", "0.50", "DIN Condensed", "Bold", "C3", label="Title Font")
    out = faded(g, out, title, et, 18)
    second = g.text(u, "0.09", "0.52", "0.405", "DIN Condensed", "Bold", "C3")
    es = g.env("second", 18, 32, 88, 102)
    out = faded(g, out, second, es, 10)
    subj = g.grade(g.src, e, sat=0.0, con=1.35, bri=-0.21, lo="C1", hi="C2")
    out = g.over(out, g.cut(subj))
    ec = g.env("credits", 24, 46, 84, 98)
    out = faded(g, out, g.text(w, "0.14", "0.5", "0.85", "DIN Condensed", "Bold", "C3"), ec, 6)
    out = faded(g, out, g.text(c, "0.055", "0.5", "0.115", "DIN Condensed", "Bold", "C3"), ec, 4)
    return g.vignette(out, "%s*1.1" % e)


def field_notes(g):
    t = g.text_control("T1", "Title", "DOCUMENTARY")
    top = g.text_control("T2", "Top Credit", "A FILM BY APRIL DAVIS")
    block = g.text_control("T3", "Credit Block",
                           "NORTH STUDIOS PRESENTS A FILM  \u00b7  2025  \u00b7  ALL RIGHTS RESERVED\n"
                           "JANE DOE   DONALD ROSS   EDITOR LINDA MILLS   EDITOR JAMES ROWAN\n"
                           "PRODUCTION DESIGNER PAT SMITH   EXECUTIVE PRODUCERS JOHN DOE, JANE SMITH\n"
                           "CASTING BY NICK WADE   EFFECTS SUPERVISOR JAMES ROWAN", 4)
    g.color_control("C1", "Paper Colour", (0.955, 0.955, 0.95))
    g.color_control("C2", "Glow Green", (0.45, 1.0, 0.50))
    g.color_control("C3", "Shade Violet", (0.40, 0.30, 0.58))
    g.color_control("C4", "Title Dark", (0.19, 0.19, 0.22))
    e = g.env("page", 5, 23, 99, 114)
    et = g.env("title", 7, 22, 98, 110)
    ed = g.lin("drip", 8, 60)
    paper = g.custom([g.fill("C1"), g.color("C2"), g.color("C3")],
                     "r1+(getr2b(.5,.5)-r1)*i1+(getr3b(.5,.5)-r1)*i2",
                     "g1+(getg2b(.5,.5)-g1)*i1+(getg3b(.5,.5)-g1)*i2",
                     "b1+(getb2b(.5,.5)-b1)*i1+(getb3b(.5,.5)-b1)*i2", "1",
                     ints=["clamp(1-sqrt(((x-.5)*2.5)^2+((y-.94)*1.7)^2),0,1)",
                           "clamp(1-sqrt(((x-.5)*2.3)^2+((y-.06)*2.6)^2),0,1)*.95"], prefix="Blobs")
    paper = g.custom([paper, g.noise(10, 1.2, 0.0, 26)], "r1*i1", "g1*i1", "b1*i1", "1",
                     ints=[".96+getr2b(x,y)*.08"], prefix="Stock")
    title = g.text(t, "0.78", "0.5", "0.50", "DIN Condensed", "Bold", "White", label="Title Font", h=0.25)
    title = g.custom([title, g.color("C2"), g.color("C4")],
                     "(getr3b(.5,.5)+(getr2b(.5,.5)*.45-getr3b(.5,.5))*i1)*a1",
                     "(getg3b(.5,.5)+(getg2b(.5,.5)*.9-getg3b(.5,.5))*i1)*a1",
                     "(getb3b(.5,.5)+(getb2b(.5,.5)*.45-getb3b(.5,.5))*i1)*a1", "a1",
                     ints=["clamp((y-.43)*7.5,0,1)"], prefix="Ramp")
    art = faded(g, paper, title, et, 14)
    mono = g.grade(g.src, "1", sat=0.0, con=1.2, bri=0.0)
    body = g.cut(mono)
    ln = "(.03+.30*(%s)^3)*n1" % (H % "floor(x*120)*12.9898")
    a = "max(geta1b(x,y),max(geta1b(x,y+i1*.33),max(geta1b(x,y+i1*.66)*.7,geta1b(x,y+i1)*.4)))"
    fade = "clamp(y*3.2-.12,0,1)"
    drip = g.custom([body], "getr1b(x,y)*i2+(i1*0+.28)*i4", "getg1b(x,y)*i2+.22*i4", "getb1b(x,y)*i2+.40*i4",
                    "clamp(geta1b(x,y)*i2+i4,0,1)",
                    ints=[ln, fade, "if(y<.34,%s,geta1b(x,y))" % a, "clamp(i3-geta1b(x,y)*i2,0,1)*clamp(y*9,0,1)*.75"],
                    nums=[ed], prefix="Drip")
    art = g.over(art, drip)
    out = g.mix(g.src, art, e)
    ec = g.env("credits", 8, 22, 99, 110)
    out = faded(g, out, g.text(top, "0.2", "0.5", "0.745", "DIN Condensed", "Bold", "C4", spacing=1.2), ec, 8)
    return faded(g, out, g.text(block, "0.45", "0.5", "0.215", "DIN Condensed", "Bold", "C4", line=1.05), ec, 8)


def cross_strike(g):
    t = g.text_control("T1", "Title", "ACTION")
    names = g.text_control("T2", "Top Names", "JAMES ROWAN          NICK WADE          DONALD ROSS          JESS BROOKE")
    c1 = g.text_control("T3", "Credit Line 1", "DIRECTOR: DONALD ROSS   PRODUCER: LINDA MILLS   MUSIC: MICHAEL EVANS")
    c2 = g.text_control("T4", "Credit Line 2", "SPECIAL EFFECTS: JANE DOE   VFX: JOHN YOUNG   STUNTS: JANE SMITH")
    g.color_control("C1", "Type Colour", (0.93, 0.93, 0.92))
    e = g.env("wedges", 2, 14, 101, 117)
    et = g.env("title", 3, 15, 103, 115)
    grade = g.grade(g.src, e, sat=1.05, con=1.14, bri=-0.02)
    mono = g.grade(g.src, "1", sat=0.0, con=1.25, bri=0.07)
    left = g.xform(mono, "1.9", "0.62", "0.42", angle="-14", edges=2)
    right = g.xform(mono, "2.1", "0.36", "0.62", angle="17", flip=True, edges=2)
    # two wedges slide in from the sides and cross behind the person
    edge = "(.035+abs(y-.5)*.55)"
    kl = "clamp((%s-(1-n1)*.4-x)*w*.6,0,1)" % edge
    kr = "clamp((x-(1-%s+(1-n1)*.4))*w*.6,0,1)" % edge
    line = "clamp(1-abs(x-%s+(1-n1)*.4)*w*.4,0,1)+clamp(1-abs(x-(1-%s)-(1-n1)*.4)*w*.4,0,1)" % (edge, edge)
    out = g.custom([grade, left, right],
                   "r1+(r2-r1)*i1+(r3-r1)*i2+i3*.2", "g1+(g2-g1)*i1+(g3-g1)*i2+i3*.2",
                   "b1+(b2-b1)*i1+(b3-b1)*i2+i3*.2", "1", ints=[kl, kr, "(%s)*n1" % line], nums=[e], prefix="Wedge")
    out = g.over(out, g.cut(grade))
    title = g.text(t, "0.36", "0.5", "0.235", "Arial Black", "Regular", "C1", spacing=1.02, label="Title Font")
    title = g.mul_noise(title, g.noise(8, 2.0, 0.0, 34), thresh=0.14, soft=0.2, amt="0.4")
    out = faded(g, out, title, et, 14)
    ec = g.env("credits", 9, 22, 100, 112)
    for value, y in ((c1, "0.150"), (c2, "0.115")):
        out = faded(g, out, g.gain(g.text(value, "0.56", "0.5", y, "DIN Condensed", "Bold", "C1"), "0.72"), ec, 6)
    return faded(g, out, g.gain(g.text(names, "0.70", "0.5", "0.9", "DIN Condensed", "Bold", "C1"), "0.7"), ec, 6)


def walk_on(g):
    t = g.text_control("T1", "Title", "COMEDY")
    s = g.text_control("T2", "Subtitle", "AWKWARD HUMOR")
    top = g.text_control("T3", "Top Names", "PATRICIA JOHNS    |    MICHAEL EVANS    |    APRIL DAVIS")
    c1 = g.text_control("T4", "Credit Line 1", "PRODUCER DONALD ROSS  STORY JANE SMITH  VFX CHARLES WILL")
    c2 = g.text_control("T5", "Credit Line 2", "MUSIC LINDA MILLS  CASTING NICK WADE")
    g.color_control("C1", "Type Colour", (0.99, 0.72, 0.27))
    a = g.lin("titlein", 26, 60)
    b = g.lin("titleout", 100, 114)
    ec = g.env("credits", 14, 26, 100, 112)
    title = g.text(t, "0.56", "0.5", "0.535", "Arial Black", "Regular", "C1", label="Title Font")
    title = g.wipe(title, a, "right", 0.06)
    sub = g.text(s, "0.31", "0.5", "0.40", "Arial Black", "Regular", "C1")
    sub = g.wipe(sub, "min(1,max(0,%s*1.3-.3))" % a, "right", 0.06)
    both = g.over(title, sub)
    both = g.custom([both], "r1*i1", "g1*i1", "b1*i1", "a1*i1", ints=["clamp((x-(n1*1.1-.05))*25+1,0,1)*0+if(x>n1*1.1-.04,1,0)"],
                    nums=[b], prefix="Leave")
    out = g.over(g.src, both)
    out = g.over(out, g.cut(g.src))
    out = faded(g, out, g.text(top, "0.385", "0.5", "0.862", "Arial Black", "Regular", "C1"), ec, 6)
    for value, y, wide in ((c1, "0.085", "0.56"), (c2, "0.050", "0.31")):
        out = faded(g, out, g.text(value, wide, "0.5", y, "Arial Black", "Regular", "C1"), ec, 6)
    return out


def side_banner(g):
    t = g.text_control("T1", "Vertical Title", "FEATURE")
    a = g.text_control("T2", "Small Word", "APOCALYPTIC")
    b = g.text_control("T3", "Second Word", "FICTION DRAMA")
    g.color_control("C1", "Title Red", (0.76, 0.17, 0.15))
    g.color_control("C2", "Poster Black", (0.085, 0.08, 0.08))
    g.color_control("C3", "Poster White", (0.90, 0.90, 0.89))
    es = g.env("mono", 0, 5, 112, 119)
    drop = g.env("drop", 4, 22, 104, 118)
    block = g.env("block", 5, 17, 105, 117)
    et = g.env("title", 6, 24, 102, 115)
    mono = g.grade(g.src, es, sat=0.0, con=1.18, bri=0.035)
    black = g.custom([g.fill("C2"), g.noise(10, 2.4, 0.0, 30)], "r1+i1", "g1+i1", "b1+i1", "1",
                     ints=["if(getr2b(x,y)>.82,.035,0)"], prefix="Stock")
    out = g.over(mono, g.wipe(black, drop, "down", 0.001))
    white = g.box("C3", "0.622", "0.822", "0", "0.47*%s" % block, "1")
    out = g.over(out, white)
    # set flat, then turned a quarter so it runs up the frame
    title = g.text(t, "0.56", "0.5", "0.5", "DIN Condensed", "Bold", "C1", label="Title Font", h=0.55, fit=False)
    title = g.xform(title, "1", "0.405+Ctrl.MPosX", "0.5+Ctrl.MPosY-(1-%s)*1.15" % et, angle="90")
    out = g.over(out, title, "iif(%s>0.001,1,0)" % et)
    es2 = g.env("words", 12, 28, 92, 104)
    out = faded(g, out, g.text(a, "0.125", "0.088", "0.50", "Futura", "Medium", "C3", spacing=1.5, angle=90), es2, 6)
    out = faded(g, out, g.text(b, "0.146", "0.135", "0.50", "DIN Condensed", "Bold", "C3", angle=90), es2, 8)
    rim = g.blur(g.dilate(g.mask, "0.0028"), "1.0")
    halo = g.custom([rim], ".62*r1*n1", ".62*r1*n1", ".62*r1*n1", "r1*n1", nums=[es], prefix="Rim")
    out = g.over(out, halo)
    return g.over(out, g.cut(mono))


def cast_shadows(g):
    t = g.text_control("T1", "Title", "DRAMA")
    g.color_control("C1", "Aura Red", (0.66, 0.0, 0.02))
    g.color_control("C2", "Title Colour", (0.86, 0.86, 0.85))
    e = g.lin("collage", 2, 32, 90, 112)
    ea = g.env("aura", 2, 18, 100, 119)
    et = g.env("title", 13, 30, 90, 110)
    em = g.env("mono", 6, 24, 94, 116)
    base = g.grade(g.src, em, sat=0.7, con=1.05, bri=-0.02)
    # collage of large ghosted close-ups behind the person
    mono = g.grade(g.src, "1", sat=0.0, con=1.3, bri=0.13)
    a = g.xform(mono, "2.0", "0.86", "0.30", edges=2)
    b = g.xform(mono, "1.8", "0.14", "0.34", flip=True, edges=2)
    collage = g.custom([a, b], "if(x<.36,r2,if(x>.66,r1,max(r1,r2)*.6))", "if(x<.36,g2,if(x>.66,g1,max(g1,g2)*.6))",
                       "if(x<.36,b2,if(x>.66,b1,max(b1,b2)*.6))", "1", prefix="Collage")
    nz = g.noise(9, 2.3, 0.0, 4.5)
    out = g.custom([base, collage, nz], "r1+(r2-r1)*i1", "g1+(g2-g1)*i1", "b1+(b2-b1)*i1", "1",
                   ints=["clamp((n1*1.45-.12-getr3b(x,y))*5,0,1)*if(n1>.001,1,0)*.92"], nums=[e], prefix="Splat")
    below = g.option("Faces", "Side Faces Show", ("This clip", "Clips on tracks below"))
    out = g.custom([out], "r1*i1", "g1*i1", "b1*i1", "a1*i1", ints=["1-n1*n2*max(if(x<.30,1,0),if(x>=.70,1,0))"],
                   nums=["iif(%s>0.5,1,0)" % below, e], prefix="Hole")
    title = g.text(t, "0.75", "0.5", "0.46", "DIN Condensed", "Bold", "C2", label="Title Font", h=0.42)
    out = g.over(out, faded_layer(g, title, et), "%s*0.82" % et)
    glow = g.blur(g.dilate(g.mask, "0.012"), "38")
    halo = g.custom([glow, g.color("C1")], "getr2b(.5,.5)*i1", "getg2b(.5,.5)*i1", "getb2b(.5,.5)*i1", "i1",
                    ints=["clamp(r1*1.2,0,1)*n1*.75"], nums=[ea], prefix="Aura")
    out = g.over(out, halo)
    subj = g.grade(g.src, em, sat=0.05, con=1.2, bri=-0.02)
    out = g.over(out, g.cut(subj))
    return g.vignette(out, "%s*0.9" % em)


def faded_layer(g, layer, e, blur=16):
    return g.blur(layer, "(1-%s)*%s" % (e, blur))
