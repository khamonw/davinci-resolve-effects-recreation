"""Small engine that writes DaVinci Resolve (Fusion) effect macros.

All timing is given as frame numbers on a 5 second / 24 fps reference clip.
Longer clips keep the same intro and outro speed; shorter clips compress it.
"""


import json
import os

_MPATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "metrics.json")


def metrics():
    if os.path.exists(_MPATH):
        with open(_MPATH, encoding="utf-8") as fh:
            return json.load(fh)
    return {}


WANTED = {}


class E(str):
    """A Fusion simple expression."""


class FuID(str):
    pass


class Ref:
    def __init__(self, op, out="Output"):
        self.op, self.out = op, out


def lit(v):
    if isinstance(v, bool):
        return "1" if v else "0"
    if isinstance(v, (int, float)):
        return repr(round(v, 6))
    return '"' + str(v).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def inp(v):
    if isinstance(v, Ref):
        return 'Input { SourceOp = "%s", Source = "%s", }' % (v.op, v.out)
    if isinstance(v, E):
        return "Input { Expression = %s, }" % lit(str(v))
    if isinstance(v, FuID):
        return "Input { Value = FuID { %s }, }" % lit(str(v))
    if isinstance(v, tuple):
        return "Input { Value = { %s, %s }, }" % (lit(v[0]), lit(v[1]))
    return "Input { Value = %s, }" % lit(v)


class Graph:
    def __init__(self, name):
        self.name = name
        self.tools = []
        self.count = 0
        self.hidden = []          # (id, expression)
        self.texts = []           # (id, label, default, lines)
        self.colors = []          # (id, label, rgb)
        self.font_targets = []    # (node, label)
        self.options = []         # (id, label, choices)
        self.amounts = []         # (id, label, default, low, high)
        self.envs = {}
        self._colornodes = {}
        self._base()

    # ------------------------------------------------------------ plumbing
    def node(self, kind, prefix=None, **inputs):
        self.count += 1
        name = "%s%d" % (prefix or kind, self.count)
        self.tools.append((name, kind, inputs))
        return Ref(name)

    def fixed(self, name, kind, **inputs):
        self.tools.append((name, kind, inputs))
        return Ref(name)

    def hide(self, cid, expr):
        self.hidden.append((cid, expr))
        return "Ctrl." + cid

    def text_control(self, cid, label, default, lines=1):
        self.texts.append((cid, label, default, lines))
        return "Ctrl." + cid

    def color_control(self, cid, label, rgb):
        self.colors.append((cid, label, rgb))
        return cid

    def option(self, cid, label, choices):
        self.options.append((cid, label, choices))
        return "Ctrl." + cid

    def amount(self, cid, label, default, lo, hi):
        self.amounts.append((cid, label, default, lo, hi))
        return "Ctrl." + cid

    # ------------------------------------------------------------ timing
    def _base(self):
        h = self.hide
        h("fps", 'max(1,comp:GetPrefs("Comp.FrameFormat.Rate"))')
        h("dur", "max(1,comp.RenderEnd-comp.RenderStart)")
        h("tf", "max(0,time-comp.RenderStart)")
        h("kk", "min(1,(Ctrl.dur+1)/(Ctrl.fps*5))")
        h("F", "Ctrl.tf*24/Ctrl.fps*Ctrl.Speed/Ctrl.kk")
        h("G", "iif(Ctrl.AnOut>0.5,119-(Ctrl.dur-Ctrl.tf)*24/Ctrl.fps*Ctrl.Speed/Ctrl.kk,-1000)")
        h("P", "min(1,Ctrl.tf/Ctrl.dur)")
        h("tick", "floor(Ctrl.tf*12/Ctrl.fps)")
        h("ww", "self.Input.Width")
        h("hh", "self.Input.Height")
        h("vs", "iif(Ctrl.hh>Ctrl.ww,1.5,1)")
        h("MPosX", "Ctrl.TxPos.X-0.5")
        h("MPosY", "Ctrl.TxPos.Y-0.5")

    def env(self, name, a, b, c=None, d=None):
        """0 -> 1 between reference frames a..b, back to 0 between c..d."""
        if name in self.envs:
            return self.envs[name]
        r = "min(1,max(0,(Ctrl.F-%s)/%s))" % (a, max(0.01, b - a))
        if c is not None:
            r = "min(%s,1-min(1,max(0,(Ctrl.G-%s)/%s)))" % (r, c, max(0.01, d - c))
        self.hide("r_" + name, r)
        v = self.hide("e_" + name, "Ctrl.r_%s*Ctrl.r_%s*(3-2*Ctrl.r_%s)" % (name, name, name))
        self.envs[name] = v
        return v

    def lin(self, name, a, b, c=None, d=None):
        self.env(name, a, b, c, d)
        return "Ctrl.r_" + name

    # ------------------------------------------------------------ source and matte
    def _base_nodes(self):
        ctrl = Ref("Ctrl")
        self.src = self.custom([ctrl], "r1", "g1", "b1", "1", prefix="Src")
        fast = self.node("DepthMap", "DepthFast", Input=self.src, Mode=FuID("Faster"), DepthMapPreview=1)
        best = self.node("DepthMap", "DepthBest", Input=self.src, Mode=FuID("Better"), DepthMapPreview=1)
        dsw = self.node("Switch", "DepthSw", NumberOfInputs=2, Source=E("Ctrl.MHQ"), Input0=fast, Input1=best)
        key = "clamp((%s-n1)/max(.005,n2)+.5,0,1)"
        nums = ["Ctrl.MThr", "Ctrl.MSoft"]
        kd = self.custom([dsw], key % "r1", key % "r1", key % "r1", key % "r1", nums=nums, prefix="KeyDepth")
        ka = self.custom([ctrl], "a1", "a1", "a1", "a1", prefix="KeyAlpha")
        magic = self.node("MagicMask", "MagicMask", Input=self.src)
        km = self.custom([magic], "a1", "a1", "a1", "a1", prefix="KeyMagic")
        sw = self.node("Switch", "MaskSw", NumberOfInputs=3, Source=E("Ctrl.MSrc"), Input0=kd, Input1=ka, Input2=km)
        grow = self.node("ErodeDilate", "MaskGrow", Input=sw, XAmount=E("Ctrl.MGrow*0.001"))
        fea = self.node("Blur", "MaskFeather", Input=grow, XBlurSize=E("Ctrl.MFea"))
        inv = "if(n1>0.5,1-r1,r1)*if(n2>0,clamp((x-n2)*30+.5,0,1),1)*if(n3<1,clamp((n3-x)*30+.5,0,1),1)"
        self.mask = self.custom([fea], inv, inv, inv, inv, nums=["Ctrl.MInv", "Ctrl.MLeft", "Ctrl.MRight"],
                                prefix="Matte")

    # ------------------------------------------------------------ operators
    def custom(self, images, r, g, b, a, nums=(), ints=(), setups=(), prefix="Px"):
        kw = {"RedExpression": r, "GreenExpression": g, "BlueExpression": b, "AlphaExpression": a}
        for i, n in enumerate(nums, 1):
            kw["NumberIn%d" % i] = E(n)
        for i, x in enumerate(ints, 1):
            kw["Intermediate%d" % i] = x
        for i, x in enumerate(setups, 1):
            kw["Setup%d" % i] = x
        for i, im in enumerate(images, 1):
            kw["Image%d" % i] = im
        assert len(nums) <= 8 and len(ints) <= 8 and len(images) <= 3, self.name
        # pixel formulas have no and / or: a formula using them silently gives black
        for text in (r, g, b, a) + tuple(ints):
            assert " or " not in text and " and " not in text, (self.name, text)
        return self.node("Custom", prefix, **kw)

    def color(self, cid):
        """A tiny flat image of a user colour, for sampling inside pixel tools."""
        if cid not in self._colornodes:
            self._colornodes[cid] = self.node(
                "Background", "Col", UseFrameFormatSettings=0, Width=32, Height=32,
                TopLeftRed=E("Ctrl.%sr" % cid), TopLeftGreen=E("Ctrl.%sg" % cid),
                TopLeftBlue=E("Ctrl.%sb" % cid), TopLeftAlpha=1)
        return self._colornodes[cid]

    def grade(self, img, amt, sat=0.0, con=1.0, bri=0.0, lo=None, hi=None):
        """Desaturate / contrast / two-colour tint, faded in by `amt`."""
        ints = ["(.299*r1+.587*g1+.114*b1)", "(i1-.5)*n3+.5+n4"]
        if lo:
            out = ["%s1+(get%s2b(.5,.5)+(get%s3b(.5,.5)-get%s2b(.5,.5))*clamp(i2,0,1)+(%s1-i1)*n2-%s1)*n1"
                   % (c, c, c, c, c, c) for c in "rgb"]
            images = [img, self.color(lo), self.color(hi)]
        else:
            out = ["%s1+(clamp(i2+(%s1-i1)*n2,0,1)-%s1)*n1" % (c, c, c) for c in "rgb"]
            images = [img]
        return self.custom(images, out[0], out[1], out[2], "a1", ints=ints,
                           nums=[amt, str(sat), str(con), str(bri)], prefix="Grade")

    def full(self, layer):
        """The same layer, covering the whole frame (needed before moving pixels around)."""
        return self.custom([self.src, layer], "r2", "g2", "b2", "a2", prefix="Full")

    def cut(self, img, mask=None):
        """Premultiplied cut-out of img through the matte."""
        return self.custom([img, mask or self.mask], "r1*r2", "g1*r2", "b1*r2", "r2", prefix="Cut")

    def over(self, bg, fg, blend=None):
        kw = dict(Background=bg, Foreground=fg, PerformDepthMerge=0)
        if blend is not None:
            kw["Blend"] = E(blend)
        return self.node("Merge", "Over", **kw)

    def mix(self, a, b, amt):
        return self.node("Dissolve", "Mix", Background=a, Foreground=b, Mix=E(amt))

    def blur(self, img, x, y=None):
        kw = dict(Input=img, XBlurSize=E(x))
        if y is not None:
            kw.update(LockXY=0, YBlurSize=E(y))
        return self.node("Blur", "Blur", **kw)

    def xform(self, img, size="1", cx="0.5", cy="0.5", angle=None, flip=False, edges=None):
        kw = dict(Input=img, Size=E(size), Center=E("Point(%s,%s)" % (cx, cy)))
        if angle is not None:
            kw["Angle"] = E(angle)
        if flip:
            kw["FlipHoriz"] = 1
        if edges:
            kw["Edges"] = edges
        return self.node("Transform", "Move", **kw)

    def dilate(self, mask, amt):
        return self.node("ErodeDilate", "Grow", Input=mask, XAmount=E(amt))

    def noise(self, detail=6, contrast=2.0, bright=0.0, xs=4.0, ys=None, seethe="0"):
        kw = dict(UseFrameFormatSettings=0, Width=E("Ctrl.ww"), Height=E("Ctrl.hh"),
                  Detail=detail, Contrast=contrast, Brightness=bright, XScale=xs, Seethe=E(seethe))
        if ys is not None:
            kw.update(LockXY=0, YScale=ys)
        return self.node("FastNoise", "Noise", **kw)

    def default_of(self, value):
        if value.startswith("="):
            return "M"
        if value.startswith("Ctrl."):
            cid = value.split(".")[1]
            return [d for c, _, d, _ in self.texts if c == cid][0]
        return value

    def text(self, value, width, cx, cy, font="Helvetica Neue", style="Bold", color="White",
             spacing=1.0, line=1.0, angle=0, align=0, fit=True, label=None, move=("0", "0"),
             grow="1", h=None, sizer=None, wide=None):
        """A Text+ layer on transparency. value: a control reference or literal.
        width: share of the frame width the default wording covers.
        h: optional share of the frame height its letters should cover."""
        sample = sizer or self.default_of(value)
        key = json.dumps([font, style, sample, spacing, line])
        WANTED[key] = True
        mw, mh = metrics().get(key, (5.0, 1.0))
        size = "%.5f" % (float(width) / mw)
        stretch = None if h is None else float(h) / (float(size) * mh)
        cr = {"White": ("1", "1", "1"), "Black": ("0", "0", "0")}.get(color)
        if cr is None:
            cr = ("Ctrl.%sr" % color, "Ctrl.%sg" % color, "Ctrl.%sb" % color)
        x = "%s+Ctrl.MPosX+(%s)" % (cx, move[0]) if fit else "%s+(%s)" % (cx, move[0])
        y = "%s+Ctrl.MPosY+(%s)" % (cy, move[1]) if fit else "%s+(%s)" % (cy, move[1])
        kw = dict(
            UseFrameFormatSettings=0, Width=E("Ctrl.ww"), Height=E("Ctrl.hh"), Depth=2,
            StyledText=E(value[1:]) if value.startswith("=") else (E(value) if value.startswith("Ctrl.") else value),
            Size=E("%s*Ctrl.TxSiz*Ctrl.vs*(%s)" % (size, grow)),
            CharacterSpacing=spacing, LineSpacing=line,
            Center=E("Point(%s,%s)" % (x, y)),
            VerticalJustificationNew=3, HorizontalJustificationNew=3,
            HorizontalLeftCenterRight=align, VerticalTopCenterBottom=0,
            Red1=E(cr[0]), Green1=E(cr[1]), Blue1=E(cr[2]), Alpha1=1,
            Font=font, Style=style)
        if angle:
            kw.update(LayoutRotation=1, AngleZ=angle)
        ref = self.node("TextPlus", "Text", **kw)
        if label:
            self.font_targets.append((ref.op, label))
        if stretch is not None or wide is not None:
            pivot = E("Point(%s,%s)" % (x, y))
            ref = self.node("Transform", "Tall", Input=ref, UseSizeAndAspect=0, XSize=wide or 1.0,
                            YSize=round(stretch or 1.0, 4), Center=E("Point(0.5,0.5)"), Pivot=pivot)
        return ref

    def fill(self, cid, alpha="1"):
        a = self.color(cid)
        return self.custom([self.src, a], "getr2b(.5,.5)*n1", "getg2b(.5,.5)*n1", "getb2b(.5,.5)*n1", "n1",
                           nums=[alpha], prefix="Fill")

    def mul_noise(self, layer, noise, thresh=0.35, soft=0.25, amt="1"):
        """Distress: punch holes into a premultiplied layer."""
        k = "(1-n1*(1-clamp((getr2b(x,y)-%s)/%s,0,1)))" % (thresh, soft)
        return self.custom([layer, noise], "r1*i1", "g1*i1", "b1*i1", "a1*i1", ints=[k], nums=[amt], prefix="Worn")

    def gain(self, layer, amt):
        return self.custom([layer], "r1*n1", "g1*n1", "b1*n1", "a1*n1", nums=[amt], prefix="Fade")

    def glow(self, layer, size, cid, amt="1"):
        """Coloured halo of a premultiplied layer, placed underneath it."""
        b = self.blur(layer, size)
        halo = self.custom([b, self.color(cid)], "getr2b(.5,.5)*i1", "getg2b(.5,.5)*i1", "getb2b(.5,.5)*i1", "i1",
                           ints=["clamp(a1*1.6*n1,0,1)"], nums=[amt], prefix="Halo")
        return self.over(halo, layer)

    def wipe(self, layer, prog, direction="right", soft=0.02):
        """Reveal a premultiplied layer as prog goes 0 -> 1."""
        pos = {"right": "x", "left": "(1-x)", "up": "y", "down": "(1-y)"}[direction]
        k = "clamp((n1*(1+%s)-%s)/%s,0,1)" % (soft, pos, soft)
        return self.custom([layer], "r1*i1", "g1*i1", "b1*i1", "a1*i1", ints=[k], nums=[prog], prefix="Wipe")

    def letters(self, layer, prog, count, width, cx="0.5"):
        """Reveal letter-wide columns in a scattered order (prog 0 -> 1)."""
        cell = "floor((x-(%s-n4/2)-n3)/(n4/max(1,n2)))" % cx
        h = "abs((sin(i1*12.9898+4.1)*43758.5453)%1)"
        k = "clamp((n1*1.25-i2)*5,0,1)"
        return self.custom([layer], "r1*i3", "g1*i3", "b1*i3", "a1*i3", ints=[cell, h, k],
                           nums=[prog, count, "Ctrl.MPosX", width], prefix="Letters")

    def grain(self, img, amt, size=900):
        h = "(abs((sin(floor(x*%d)*12.9898+floor(y*%d*h/w)*78.233+n2*37.719)*43758.5453)%%1)-.5)" % (size, size)
        return self.custom([img], "r1+i1*n1*a1", "g1+i1*n1*a1", "b1+i1*n1*a1", "a1", ints=[h],
                           nums=["(%s)*Ctrl.Grain" % amt, "Ctrl.tf"], prefix="Grain")

    def vignette(self, img, amt):
        k = "1-n1*clamp((((x-.5)^2+(y-.5)^2)-.08)*2.6,0,1)"
        return self.custom([img], "r1*i1", "g1*i1", "b1*i1", "a1", ints=[k], nums=[amt], prefix="Vig")

    def box(self, cid, x0, x1, y0, y1, alpha="1"):
        """Solid rectangle; edges are expressions in frame fractions."""
        k = "if(x>=n1,1,0)*if(x<n2,1,0)*if(y>=n3,1,0)*if(y<n4,1,0)*n5"
        return self.custom([self.src, self.color(cid)], "getr2b(.5,.5)*i1", "getg2b(.5,.5)*i1", "getb2b(.5,.5)*i1", "i1",
                           ints=[k], nums=[x0, x1, y0, y1, alpha], prefix="Box")

    # ------------------------------------------------------------ assembly
    def finish(self, img):
        img = self.grain(img, "0.02*min(1,Ctrl.r_any)")
        mixed = self.node("Dissolve", "MixFX", Background=Ref("Ctrl"), Foreground=img, Mix=E("Ctrl.Mix"))
        view = self.custom([self.mask], "r1", "r1", "r1", "1", prefix="MaskView")
        self.fixed("Out", "Switch", NumberOfInputs=2, Source=E("Ctrl.MView"), Input0=mixed, Input1=view)

    # ------------------------------------------------------------ writing
    def write(self):
        ui, inst = [], []
        idx = [0]

        def pub(source, **kw):
            idx[0] += 1
            extra = "".join("%s = %s, " % (k, lit(v)) for k, v in kw.items())
            inst.append('Input%d = InstanceInput { SourceOp = "Ctrl", Source = "%s", %s},' % (idx[0], source, extra))

        def control(cid, body):
            ui.append("%s = { %s ICS_ControlPage = \"Controls\", }," % (cid, body))

        def section(cid, label, n, closed=False):
            control(cid, 'LINKS_Name = %s, LINKID_DataType = "Number", INPID_InputControl = "LabelControl", '
                         'LBLC_DropDownButton = true, LBLC_NumInputs = %d, INP_Default = %d, INP_External = false, INP_Passive = true,'
                    % (lit(label), n, 0 if closed else 1))
            pub(cid)

        def slider(cid, label, default, lo, hi, integer=False):
            control(cid, 'LINKS_Name = %s, LINKID_DataType = "Number", INPID_InputControl = "SliderControl", '
                         'INP_Default = %s, INP_MinScale = %s, INP_MaxScale = %s, INP_Integer = %s,'
                    % (lit(label), default, lo, hi, "true" if integer else "false"))
            values[cid] = default
            pub(cid, Default=default)

        def check(cid, label, default):
            control(cid, 'LINKS_Name = %s, LINKID_DataType = "Number", INPID_InputControl = "CheckboxControl", '
                         'INP_Default = %d, INP_Integer = true, CBC_TriState = false,' % (lit(label), default))
            values[cid] = default
            pub(cid, Default=default)

        values, strings = {}, {}
        section("Sec1", "01  Text", len(self.texts))
        for cid, label, default, lines in self.texts:
            control(cid, 'LINKS_Name = %s, LINKID_DataType = "Text", INPID_InputControl = "TextEditControl", TEC_Lines = %d,'
                    % (lit(label), lines))
            strings[cid] = default
            pub(cid)

        seen = self.font_targets
        section("Sec2", "02  Style", 3 + 3 * len(self.colors) + 2 * len(seen) + len(self.options) + len(self.amounts))
        for cid, label, default, lo, hi in self.amounts:
            slider(cid, label, default, lo, hi)
        for cid, label, choices in self.options:
            adds = " ".join("{ CCS_AddString = %s }," % lit(c) for c in choices)
            control(cid, 'LINKS_Name = %s, LINKID_DataType = "Number", INPID_InputControl = "ComboControl", '
                         'INP_Default = 0, INP_Integer = true, %s' % (lit(label), adds))
            values[cid] = 0
            pub(cid, Default=0)
        slider("TxSiz", "Text Size", 1, 0.4, 1.8)
        control("TxPos", 'LINKS_Name = "Text Position", LINKID_DataType = "Point", INPID_InputControl = "OffsetControl", '
                         'INPID_PreviewControl = "CrosshairControl", INP_DefaultX = 0.5, INP_DefaultY = 0.5,')
        pub("TxPos")
        for group, (node, label) in enumerate(seen, 1):
            for src in ("Font", "Style"):
                idx[0] += 1
                inst.append('Input%d = InstanceInput { SourceOp = "%s", Source = "%s", Name = %s, ControlGroup = %d, },'
                             % (idx[0], node, src, lit(label), 200 + group))
        for gi, (cid, label, rgb) in enumerate(self.colors, 1):
            for j, ch in enumerate("rgb"):
                control(cid + ch, 'LINKS_Name = %s, LINKID_DataType = "Number", INPID_InputControl = "ColorControl", '
                                  'IC_ControlGroup = %d, IC_ControlID = %d, INP_Default = %s, INP_MinScale = 0, INP_MaxScale = 1,'
                        % (lit(label if j == 0 else ch), 100 + gi, j, rgb[j]))
                values[cid + ch] = rgb[j]
                pub(cid + ch, ControlGroup=100 + gi, Default=rgb[j])
        slider("Grain", "Film Grain", 1, 0, 3)

        section("Sec3", "03  Animation", 3)
        slider("Speed", "Animation Speed", 1, 0.5, 2)
        check("AnOut", "Animate Out", 1)
        slider("Mix", "Effect Mix", 1, 0, 1)

        section("Sec4", "04  Subject Cut-out", 10)
        control("MSrc", 'LINKS_Name = "Mask Source", LINKID_DataType = "Number", INPID_InputControl = "ComboControl", '
                        'INP_Default = 0, INP_Integer = true, { CCS_AddString = "AI Depth" }, { CCS_AddString = "Clip Alpha" }, '
                        '{ CCS_AddString = "Magic Mask" },')
        values["MSrc"] = 0
        pub("MSrc", Default=0)
        check("MHQ", "High Quality Depth", 0)
        slider("MThr", "Mask Threshold", 0.55, 0, 1)
        slider("MSoft", "Mask Softness", 0.08, 0, 0.5)
        slider("MGrow", "Shrink / Grow", 0, -10, 10)
        slider("MFea", "Mask Feather", 0.6, 0, 6)
        slider("MLeft", "Trim Mask From Left", 0, 0, 1)
        slider("MRight", "Trim Mask From Right", 1, 0, 1)
        check("MInv", "Invert Mask", 0)
        check("MView", "View Mask", 0)

        expr = "0"
        for v in self.envs.values():
            expr = "max(%s,%s)" % (expr, v)
        hidden = self.hidden + [("r_any", expr)]
        for cid, ex in hidden:
            ui.append('%s = { LINKS_Name = "%s", LINKID_DataType = "Number", INPID_InputControl = "SliderControl", '
                      'IC_Visible = false, INP_External = false, ICS_ControlPage = "Engine", },' % (cid, cid))

        ctrl_inputs = []
        for cid, v in values.items():
            ctrl_inputs.append("%s = Input { Value = %s, }," % (cid, lit(v)))
        ctrl_inputs.append("TxPos = Input { Value = { 0.5, 0.5 }, },")
        for cid, v in strings.items():
            ctrl_inputs.append("%s = Input { Value = %s, }," % (cid, lit(v)))
        for cid, ex in hidden:
            ctrl_inputs.append("%s = Input { Expression = %s, }," % (cid, lit(ex)))

        out = ["{", "Tools = ordered() {", "%s = GroupOperator {" % self.name,
               "CtrlWZoom = false, NameSet = true,", 'CustomData = { HelpPage = "", },',
               "Inputs = ordered() {",
               'MainInput1 = InstanceInput { SourceOp = "Ctrl", Source = "Input", },']
        out += inst
        out += ["},", "Outputs = {", 'Output1 = InstanceOutput { SourceOp = "Out", Source = "Output", },', "},",
                "ViewInfo = GroupInfo { Pos = { 0, 0 }, },", "Tools = ordered() {",
                "Ctrl = Transform {", "NameSet = true,", "Inputs = {"]
        out += ctrl_inputs
        out += ["},", "ViewInfo = OperatorInfo { Pos = { 0, 0 } },", "UserControls = ordered() {"] + ui + ["},", "},"]
        for i, (name, kind, inputs) in enumerate(self.tools, 1):
            out.append("%s = %s {" % (name, kind))
            out.append("NameSet = true,")
            out.append("Inputs = {")
            for k, v in inputs.items():
                key = k if "." not in k else '["%s"]' % k
                out.append("%s = %s," % (key, inp(v)))
            out.append("},")
            out.append("ViewInfo = OperatorInfo { Pos = { %d, %d } }," % (110 * (i % 10), 66 * (i // 10 + 1)))
            out.append("},")
        out += ["},", "},", "},", 'ActiveTool = "%s"' % self.name, "}"]
        return "\n".join(out) + "\n"


def build(name, recipe):
    g = Graph(name)
    g._base_nodes()
    final = recipe(g)
    g.finish(final)
    return g.write()
