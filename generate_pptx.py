#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
بناء العرض التقديمي التفاعلي المتكامل: «استوديو بصمة حوار — درس آداب الحوار»
المادة: الدراسات الاجتماعية · الصف الأول المتوسط · الوحدة الثامنة: الحوار · الدرس 34 (ص 246-248)
يتضمن:
- 36 شريحة تفاعلية مصممة بهوية استوديو البودكاست (التوتي الملكي، البنفسجي الإبداعي، النعناعي، والذهبي)
- حركات دخول وتوكيد متنوعة، وانتقالات شرائح، وأزرار تفاعلية بالنقر (OOXML interactiveSeq triggers)
- أصوات مدمجة (جرس انتهاء المؤقت + نغمة الإجابة الصحيحة + نغمة التنبيه اللطيفة)
- شريط مراحل الحصة الخمس في الأعلى + ملصق الشاهد/الاستراتيجية في زاوية كل شريحة + ملاحظات المعلمة (Notes) بالعربية RTL
"""

import os, re, math, wave, struct
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.dml import MSO_LINE
from pptx.opc.package import Part
from pptx.opc.packuri import PackURI
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from lxml import etree

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
SND_DIR = HERE / "sounds_tmp"
OUT_PPTX = HERE / "عرض_درس_آداب_الحوار_التفاعلي.pptx"

SITE_URL = "https://a38881326-dev.github.io/adab-alhiwar/"
VIDEO_URL = "https://www.youtube.com/watch?v=eE72RyCvx0s"

# لوحة ألوان «استوديو بصمة حوار» الجذابة لعمر 14 سنة
BERRY_DARK = "500724"
BERRY      = "9D174D"
BERRY_MID  = "BE185D"
BERRY_SOFT = "FDF2F8"
BERRY_LINE = "F9A8D4"

VIOLET_DARK = "2E1065"
VIOLET      = "6D28D9"
VIOLET_MID  = "7C3AED"
VIOLET_SOFT = "F5F3FF"
VIOLET_LINE = "C4B5FD"

MINT_DARK  = "065F46"
MINT       = "0D9488"
MINT_SOFT  = "F0FDFA"
MINT_LINE  = "5EEAD4"
GREEN_OK   = "059669"
GREEN_SOFT = "DCFCE7"

GOLD_DARK  = "92400E"
GOLD       = "F59E0B"
GOLD_LIGHT = "FDE68A"
GOLD_SOFT  = "FFFBEB"

RED_ERR    = "E11D48"
RED_SOFT   = "FFE4E6"

INK        = "1E1B4B"
SLATE      = "475569"
WHITE      = "FFFFFF"
BG_ROSE    = "FDF8FC"
BG_LAV     = "F6F3FF"
BG_MINTY   = "F2FBF9"

SW, SH = 13.333, 7.5
PHASES = [
    ("١. الافتتاح والتشخيص", "٥ د"),
    ("٢. الهوك والتهيئة", "٨ د"),
    ("٣. نبني المفاهيم ونلعب", "١٥ د"),
    ("٤. ورش التمايز", "٨ د"),
    ("٥. التقويم والغلق", "٨ د"),
]

NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"
NS_P = "http://schemas.openxmlformats.org/presentationml/2006/main"
NS_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def rgb(hex_str):
    h = hex_str.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


# =========================================================================
# توليد المؤثرات الصوتية المدمجة (WAV) بدون أي تبعيات خارجية
# =========================================================================
def build_wav_files():
    SND_DIR.mkdir(exist_ok=True)

    def write_wav(path, notes, rate=22050):
        frames = []
        for freq, dur, amp in notes:
            n = int(rate * dur)
            for i in range(n):
                t = i / rate
                env = math.exp(-3.5 * t / dur)
                val = amp * env * (math.sin(2 * math.pi * freq * t) + 0.35 * math.sin(2 * math.pi * freq * 2.0 * t))
                frames.append(int(max(-1.0, min(1.0, val)) * 28000))
        with wave.open(str(path), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(rate)
            wf.writeframes(b"".join(struct.pack("<h", x) for x in frames))

    write_wav(SND_DIR / "chime.wav", [(523.25, 0.10, 0.45), (659.25, 0.10, 0.45), (783.99, 0.12, 0.45), (1046.5, 0.28, 0.5)])
    write_wav(SND_DIR / "bell.wav", [(880, 0.45, 0.5), (1174.66, 0.55, 0.5), (1567.98, 0.75, 0.45)])
    write_wav(SND_DIR / "try.wav", [(330, 0.14, 0.35), (277, 0.22, 0.35)])


# =========================================================================
# نموذج العناصر والحركات التفاعلية (OOXML Timing + Interactive Triggers)
# =========================================================================
class El:
    def __init__(self, kind, x, y, w, h, **kw):
        self.kind, self.x, self.y, self.w, self.h = kind, x, y, w, h
        g = kw.get
        self.fill = g("fill")
        self.line = g("line")
        self.shape = g("shape", "round")
        text = g("text")
        if text is not None and g("paras") is None:
            lines = str(text).split("\n")
            self.paras = [[(ln, g("bold", False))] for ln in lines]
        else:
            self.paras = g("paras", [])
        self.size = g("size", 18)
        self.color = g("color", INK)
        self.bold = g("bold", False)
        self.align = g("align", "r")
        self.anchor = g("anchor", "m")
        self.img = g("img")
        self.link = g("link")
        self.goto = g("goto")
        self.shadow = g("shadow", False)
        self.name = g("name", kind)
        self.ltr = g("ltr", False)
        self.alpha = g("alpha")
        self.dash = g("dash", False)
        self.contain = g("contain", False)
        self.line_w = g("line_w", 1.75)


class Fx:
    def __init__(self, el, eff="float", trig="click", delay=0.0, dur=None, snd=None):
        self.el, self.eff, self.trig, self.delay, self.dur, self.snd = el, eff, trig, delay, dur, snd


def set_run(r, size, bold, color, ltr=False):
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = rgb(color)
    r.font.name = "Arial"
    rPr = r._r.get_or_add_rPr()
    rPr.set("lang", "en-US" if ltr else "ar-SA")
    etree.SubElement(rPr, f"{{{NS_A}}}cs").set("typeface", "Arial")


def add_shadow(shape):
    eff = etree.SubElement(shape._element.spPr, f"{{{NS_A}}}effectLst")
    sh = etree.SubElement(eff, f"{{{NS_A}}}outerShdw", blurRad="68000", dist="32000", dir="5400000", algn="t", rotWithShape="0")
    c = etree.SubElement(sh, f"{{{NS_A}}}srgbClr", val=INK)
    etree.SubElement(c, f"{{{NS_A}}}alpha", val="22000")


def write_el(slide, e, keys):
    x, y, w, h = Inches(e.x), Inches(e.y), Inches(e.w), Inches(e.h)
    if e.kind == "img":
        p = ASSETS / e.img
        if p.exists():
            iw, ih = Image.open(p).size
            if e.contain:
                sc = min(e.w / iw, e.h / ih)
                nw, nh = iw * sc, ih * sc
                shp = slide.shapes.add_picture(str(p), Inches(e.x + (e.w - nw) / 2), Inches(e.y + (e.h - nh) / 2), Inches(nw), Inches(nh))
            else:
                shp = slide.shapes.add_picture(str(p), x, y, w, h)
                ia, ba = iw / ih, e.w / e.h
                if ia > ba + 1e-3:
                    shp.crop_left = shp.crop_right = (1 - ba / ia) / 2
                elif ia < ba - 1e-3:
                    shp.crop_top = shp.crop_bottom = (1 - ia / ba) / 2
            shp.name = e.name
        else:
            shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
            shp.fill.solid(); shp.fill.fore_color.rgb = rgb(VIOLET_SOFT)
            shp.line.color.rgb = rgb(VIOLET_LINE)
    else:
        st = MSO_SHAPE.OVAL if e.shape == "oval" else (MSO_SHAPE.ROUNDED_RECTANGLE if e.shape == "round" else MSO_SHAPE.RECTANGLE)
        shp = slide.shapes.add_shape(st, x, y, w, h)
        if e.shape == "round":
            shp.adjustments[0] = 0.14 if e.h < 1.2 else 0.05
        if e.fill:
            shp.fill.solid()
            shp.fill.fore_color.rgb = rgb(e.fill)
            if e.alpha:
                clr = shp._element.spPr.find(f".//{{{NS_A}}}solidFill/{{{NS_A}}}srgbClr")
                etree.SubElement(clr, f"{{{NS_A}}}alpha", val=str(int(e.alpha * 1000)))
        else:
            shp.fill.background()
        if e.line:
            shp.line.color.rgb = rgb(e.line)
            shp.line.width = Pt(e.line_w if not e.dash else 2.2)
            if e.dash:
                shp.line.dash_style = MSO_LINE.DASH
        else:
            shp.line.fill.background()
        if e.shadow and e.fill:
            add_shadow(shp)
        shp.name = e.name
        tf = shp.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = Inches(0.11)
        tf.margin_top = tf.margin_bottom = Inches(0.05)
        tf.vertical_anchor = {"m": MSO_ANCHOR.MIDDLE, "t": MSO_ANCHOR.TOP}[e.anchor]
        for i, runs in enumerate(e.paras or []):
            para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            para.alignment = {"r": PP_ALIGN.RIGHT, "c": PP_ALIGN.CENTER, "l": PP_ALIGN.LEFT}[e.align]
            para._p.get_or_add_pPr().set("rtl", "0" if e.ltr else "1")
            for t, b in runs:
                r = para.add_run()
                r.text = t
                set_run(r, e.size, bool(b or e.bold), e.color, e.ltr)
                if e.link and ("http://" in t or "https://" in t):
                    r.hyperlink.address = e.link
                    set_run(r, e.size, True, e.color, True)
    if e.link:
        shp.click_action.hyperlink.address = e.link
    keys[id(e)] = shp
    return shp


ENTR = {"appear": (1, 0), "fade": (10, 0), "wipeR": (22, 2), "wipeL": (22, 8), "fly_r": (2, 2), "fly_l": (2, 8), "fly_t": (2, 1),
        "float": (42, 0), "zoom": (53, 16), "split": (16, 21)}
EMPH = {"pulse": (6, 0), "teeter": (32, 0), "spin": (8, 0), "tint_g": (7, 0), "tint_r": (7, 0)}
EXIT = {"out": (1, 0), "fadeout": (10, 0), "wipeout": (22, 2)}
DUR = {"appear": 0, "fade": 450, "wipeR": 450, "wipeL": 450, "fly_r": 450, "fly_l": 450, "fly_t": 500, "float": 450, "zoom": 450,
       "split": 450, "out": 0, "fadeout": 450, "wipeout": 500, "pulse": 450, "teeter": 420, "spin": 900, "tint_g": 450, "tint_r": 450}


class Ids:
    def __init__(self):
        self.n = 2
    def __call__(self):
        self.n += 1
        return self.n


def eff_xml(nid, spid, fx, node, snd_rids):
    eff = fx.eff
    dur = fx.dur if fx.dur else DUR[eff]
    delay = int(fx.delay * 1000)
    cid = nid()
    tgt = f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'

    def setv(val, at=0):
        return (f'<p:set><p:cBhvr><p:cTn id="{nid()}" dur="1" fill="hold"><p:stCondLst><p:cond delay="{at}"/></p:stCondLst></p:cTn>'
                f'{tgt}<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>'
                f'<p:to><p:strVal val="{val}"/></p:to></p:set>')

    def aeff(flt, tr="in"):
        return (f'<p:animEffect transition="{tr}" filter="{flt}"><p:cBhvr><p:cTn id="{nid()}" dur="{dur}"/>{tgt}</p:cBhvr></p:animEffect>')

    def anim(attr, frm, to):
        def val(v):
            return f'<p:fltVal val="{v}"/>' if re.fullmatch(r'[\d.]+', v) else f'<p:strVal val="{v}"/>'
        return (f'<p:anim calcmode="lin" valueType="num"><p:cBhvr additive="base"><p:cTn id="{nid()}" dur="{dur}" fill="hold"/>'
                f'{tgt}<p:attrNameLst><p:attrName>{attr}</p:attrName></p:attrNameLst></p:cBhvr><p:tavLst>'
                f'<p:tav tm="0"><p:val>{val(frm)}</p:val></p:tav><p:tav tm="100000"><p:val>{val(to)}</p:val></p:tav></p:tavLst></p:anim>')

    if eff in EXIT:
        cls, (pid, sub) = "exit", EXIT[eff]
        if eff == "out":
            body = setv("hidden")
        elif eff == "fadeout":
            body = aeff("fade", "out") + setv("hidden", dur - 1)
        else:
            body = aeff("wipe(left)", "out") + setv("hidden", dur - 1)
    elif eff in EMPH:
        cls, (pid, sub) = "emph", EMPH[eff]
        if eff == "pulse":
            body = (f'<p:animScale><p:cBhvr><p:cTn id="{nid()}" dur="{dur}" autoRev="1" fill="hold"/>{tgt}</p:cBhvr>'
                    f'<p:by x="115000" y="115000"/></p:animScale>')
        elif eff == "teeter":
            body = (f'<p:animRot by="260000"><p:cBhvr><p:cTn id="{nid()}" dur="140" autoRev="1" repeatCount="3000" fill="hold"/>'
                    f'{tgt}<p:attrNameLst><p:attrName>r</p:attrName></p:attrNameLst></p:cBhvr></p:animRot>')
        elif eff == "spin":
            body = (f'<p:animRot by="21600000"><p:cBhvr><p:cTn id="{nid()}" dur="{dur}" fill="hold"/>'
                    f'{tgt}<p:attrNameLst><p:attrName>r</p:attrName></p:attrNameLst></p:cBhvr></p:animRot>')
        else:
            col = "A7F3D0" if eff == "tint_g" else "FECDD3"
            body = (f'<p:animClr clrSpc="rgb" dir="cw"><p:cBhvr override="childStyle"><p:cTn id="{nid()}" dur="{dur}" fill="hold"/>'
                    f'{tgt}<p:attrNameLst><p:attrName>fillcolor</p:attrName></p:attrNameLst></p:cBhvr>'
                    f'<p:to><a:srgbClr val="{col}"/></p:to></p:animClr>'
                    f'<p:set><p:cBhvr><p:cTn id="{nid()}" dur="{dur}" fill="hold"/>{tgt}<p:attrNameLst><p:attrName>fill.type</p:attrName>'
                    f'</p:attrNameLst></p:cBhvr><p:to><p:strVal val="solid"/></p:to></p:set>')
    else:
        cls = "entr"
        pid, sub = ENTR[eff]
        if eff == "appear":
            body = setv("visible")
        elif eff == "fade":
            body = setv("visible") + aeff("fade")
        elif eff == "wipeR":
            body = setv("visible") + aeff("wipe(right)")
        elif eff == "wipeL":
            body = setv("visible") + aeff("wipe(left)")
        elif eff == "fly_r":
            body = setv("visible") + anim("ppt_x", "1+#ppt_w/2", "#ppt_x") + anim("ppt_y", "#ppt_y", "#ppt_y")
        elif eff == "fly_l":
            body = setv("visible") + anim("ppt_x", "0-#ppt_w/2", "#ppt_x") + anim("ppt_y", "#ppt_y", "#ppt_y")
        elif eff == "fly_t":
            body = setv("visible") + anim("ppt_x", "#ppt_x", "#ppt_x") + anim("ppt_y", "0-#ppt_h/2", "#ppt_y")
        elif eff == "float":
            body = setv("visible") + anim("ppt_y", "#ppt_y+.08", "#ppt_y") + aeff("fade")
        elif eff == "zoom":
            body = setv("visible") + anim("ppt_w", "0", "#ppt_w") + anim("ppt_h", "0", "#ppt_h") + aeff("fade")
        else:
            body = setv("visible") + aeff("barn(inVertical)")

    if fx.snd and fx.snd in snd_rids:
        rid, nm = snd_rids[fx.snd]
        body += (f'<p:audio><p:cMediaNode vol="100000"><p:cTn id="{nid()}" display="0"><p:stCondLst><p:cond delay="indefinite"/>'
                 f'<p:cond evt="onBegin" delay="0"><p:tn val="{cid}"/></p:cond></p:stCondLst><p:endCondLst>'
                 f'<p:cond evt="onStopAudio" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:endCondLst></p:cTn>'
                 f'<p:tgtEl><p:sndTgt r:embed="{rid}" name="{nm}"/></p:tgtEl></p:cMediaNode></p:audio>')

    return (f'<p:par><p:cTn id="{cid}" presetID="{pid}" presetClass="{cls}" presetSubtype="{sub}" fill="hold" '
            f'grpId="{1 if cls == "emph" else 0}" nodeType="{node}"><p:stCondLst><p:cond delay="{delay}"/></p:stCondLst>'
            f'<p:childTnLst>{body}</p:childTnLst></p:cTn></p:par>')


def chains_xml(nid, entries, outer_cond, bld, snd_rids):
    clicks = []
    for e in entries:
        t = e[1].trig
        if t == "click":
            clicks.append({"auto": False, "chains": [[e]]})
        elif not clicks:
            clicks.append({"auto": True, "chains": [[e]]})
        elif t == "after":
            clicks[-1]["chains"].append([e])
        else:
            clicks[-1]["chains"][-1].append(e)
    body = ""
    for c in clicks:
        cond = outer_cond if not c["auto"] else outer_cond + '<p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond>'
        oid = nid()
        ch, T = "", 0
        for ci, chain in enumerate(c["chains"]):
            cid = nid()
            inner, mx = "", 0
            for ei, (spid, fx, has_txt) in enumerate(chain):
                node = ("clickEffect" if (ci == 0 and not c["auto"]) else "afterEffect") if ei == 0 else "withEffect"
                inner += eff_xml(nid, spid, fx, node, snd_rids)
                mx = max(mx, (fx.dur or DUR[fx.eff]) + int(fx.delay * 1000))
                grp = 1 if fx.eff in EMPH else 0
                if has_txt and (spid, grp) not in bld:
                    bld.append((spid, grp))
            ch += (f'<p:par><p:cTn id="{cid}" fill="hold"><p:stCondLst><p:cond delay="{T}"/></p:stCondLst>'
                   f'<p:childTnLst>{inner}</p:childTnLst></p:cTn></p:par>')
            T += mx
        body += (f'<p:par><p:cTn id="{oid}" fill="hold"><p:stCondLst>{cond}</p:stCondLst><p:childTnLst>{ch}</p:childTnLst></p:cTn></p:par>')
    return body


def timing_xml(tl, trigs, spid_of, snd_rids):
    nid = Ids()
    bld = []
    main = [(spid_of(f.el), f, f.el.kind != "img") for f in tl]
    body = chains_xml(nid, main, '<p:cond delay="indefinite"/>', bld, snd_rids) if main else ""
    inter = ""
    for t_el, fxs in trigs:
        sp = spid_of(t_el)
        ents = [(spid_of(f.el), f, f.el.kind != "img") for f in fxs]
        ents[0][1].trig = "click"
        ch = chains_xml(nid, ents, '<p:cond delay="0"/>', bld, snd_rids)
        sid = nid()
        inter += (f'<p:seq concurrent="1" nextAc="seek"><p:cTn id="{sid}" restart="whenNotActive" fill="hold" evtFilter="cancelBubble" '
                  f'nodeType="interactiveSeq"><p:stCondLst><p:cond evt="onClick" delay="0"><p:tgtEl><p:spTgt spid="{sp}"/></p:tgtEl></p:cond>'
                  f'</p:stCondLst><p:endSync evt="end" delay="0"><p:rtn val="all"/></p:endSync><p:childTnLst>{ch}</p:childTnLst></p:cTn>'
                  f'<p:nextCondLst><p:cond evt="onClick" delay="0"><p:tgtEl><p:spTgt spid="{sp}"/></p:tgtEl></p:cond></p:nextCondLst></p:seq>')
    bl = "".join(f'<p:bldP spid="{s}" grpId="{g}" animBg="1"/>' for s, g in bld)
    bl = f"<p:bldLst>{bl}</p:bldLst>" if bl else ""
    mainseq = (f'<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" '
               f'nodeType="mainSeq"><p:childTnLst>{body}</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" '
               f'delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" '
               f'delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>') if body else ""
    xml = (f'<p:timing xmlns:p="{NS_P}" xmlns:a="{NS_A}" xmlns:r="{NS_R}"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" '
           f'nodeType="tmRoot"><p:childTnLst>{mainseq}{inter}</p:childTnLst></p:cTn></p:par>'
           f'</p:tnLst>{bl}</timing>'.replace("</timing>", "</p:timing>"))
    return etree.fromstring(xml)


def transition_xml(name):
    p15 = {"peel": "peelOff", "curl": "pageCurlDouble"}
    if name in p15:
        xml = (f'<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" xmlns:p="{NS_P}">'
               f'<mc:Choice xmlns:p15="http://schemas.microsoft.com/office/powerpoint/2012/main" '
               f'xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" Requires="p15">'
               f'<p:transition spd="med" p14:dur="1100"><p15:prstTrans prst="{p15[name]}"/></p:transition></mc:Choice>'
               f'<mc:Fallback><p:transition spd="med"><p:fade/></p:transition></mc:Fallback></mc:AlternateContent>')
    else:
        inner = {"fade": "<p:fade/>", "wipe": '<p:wipe dir="r"/>', "push": '<p:push dir="l"/>',
                 "cover": '<p:cover dir="r"/>', "split": '<p:split orient="horz" dir="out"/>'}.get(name, "<p:fade/>")
        xml = f'<p:transition xmlns:p="{NS_P}" spd="med">{inner}</p:transition>'
    return etree.fromstring(xml)


# =========================================================================
# قوالب مساعدة موحدة لشرائح استوديو بصمة حوار
# =========================================================================
def make_chrome(phase_idx, title_text, sticker_text, time_badge="١ د", dark=False):
    els = []
    # شريط مراحل الحصة الخمس أعلى الشريحة
    w = SW / 5
    for i, (nm, tm) in enumerate(PHASES):
        active = (i == phase_idx)
        fill_c = GOLD if active else (BERRY if i % 2 == 0 else VIOLET)
        txt_c = INK if active else WHITE
        els.append(El("box", SW - (i + 1) * w, 0, w, 0.36, shape="rect",
                      fill=fill_c, line=WHITE, line_w=0.8,
                      text=f"{nm} ({tm})" if active else nm,
                      size=11.5 if active else 10.5, bold=True, color=txt_c, align="c"))

    # شريط العنوان وملصق الشاهد/الاستراتيجية والزمن
    els.append(El("box", 0.4, 0.48, 8.65, 0.72,
                  fill=VIOLET_DARK if dark else WHITE,
                  line=GOLD if dark else BERRY_LINE, shadow=True,
                  text=title_text, size=20, bold=True,
                  color=GOLD_LIGHT if dark else BERRY, align="r"))

    els.append(El("box", 9.18, 0.48, 2.85, 0.72,
                  fill=BERRY_SOFT if not dark else BERRY,
                  line=BERRY_LINE if not dark else GOLD_LIGHT, shadow=True,
                  text=sticker_text, size=11.5, bold=True,
                  color=BERRY if not dark else WHITE, align="c"))

    els.append(El("box", 12.12, 0.48, 0.82, 0.72,
                  fill=GOLD_SOFT if not dark else GOLD,
                  line=GOLD, shadow=True,
                  text=f"⏱️\n{time_badge}", size=11, bold=True,
                  color=GOLD_DARK if not dark else INK, align="c"))

    # شريط سفلي أنيق
    els.append(El("box", 0.4, 7.08, 12.53, 0.30,
                  fill=VIOLET_DARK if dark else WHITE,
                  line=VIOLET_LINE if not dark else BERRY_LINE,
                  text="🎙️ استوديو بصمة حوار · الدراسات الاجتماعية (أول متوسط) · الوحدة الثامنة: الحوار · الدرس ٣٤: آداب الحوار (ص ٢٤٦–٢٤٨)",
                  size=9.5, bold=True, color=GOLD_LIGHT if dark else SLATE, align="c"))
    return els


def add_timer_bar(els, trigs, x, y, w, seconds, label="⏱️ انقري لبدء المؤقت الصوتي"):
    btn = El("box", x, y, 2.55, 0.52, fill=GOLD, line=GOLD_DARK, shadow=True,
             text=label, size=13, bold=True, color=INK, align="c")
    track = El("box", x + 2.68, y + 0.08, w - 2.68, 0.36, fill="E2E8F0", line="94A3B8",
               text="", size=10)
    bar = El("box", x + 2.68, y + 0.08, w - 2.68, 0.36, fill=MINT, line=MINT_DARK,
             text=f"الزمن الجاري ({seconds // 60} د)...", size=11, bold=True, color=WHITE, align="c")
    done = El("box", x + 2.68, y + 0.08, w - 2.68, 0.36, fill=BERRY, line=GOLD,
              text="🔔 انتهى زمن النشاط يا مبدعات الحوار!", size=12, bold=True, color=WHITE, align="c")
    els.extend([track, bar, done, btn])
    # إخفاء رسالة الانتهاء مبدئياً، وعند النقر على الزر يتناقص الشريط ثم يرن الجرس!
    trigs.append((btn, [
        Fx(btn, "pulse", "click"),
        Fx(bar, "wipeout", "with", dur=seconds * 1000),
        Fx(done, "zoom", "after", snd="bell")
    ]))
    return done  # يُخفى مبدئياً في tl إذا رغبتِ أو يظهر بالنقر


# =========================================================================
# بناء الشرائح الـ 36 المتكاملة للدرس
# =========================================================================
def build_all_slides():
    deck = []

    def add(bg, trans, els, tl=None, trigs=None, notes=""):
        deck.append({
            "bg": bg,
            "trans": trans,
            "els": els,
            "tl": tl or [],
            "trigs": trigs or [],
            "notes": notes
        })

    # ------------------------------------------------------------------
    # شريحة 1: الغلاف السينمائي الترحيبي (بوابة استوديو بصمة حوار)
    # ------------------------------------------------------------------
    els, tl, trigs = [], [], []
    els.append(El("box", 0.45, 0.45, 12.43, 6.6, fill="3B0764", line=GOLD, line_w=2.5, shadow=True))
    els.append(El("img", 0.75, 0.85, 4.35, 5.8, img="host-layan.jpg"))
    badge = El("box", 5.4, 0.85, 7.1, 0.58, fill=BERRY_MID, line=GOLD_LIGHT,
               text="🔴 بث تفاعلي مباشر · الوحدة الثامنة: الحوار · الدرس الرابع والثلاثون (ص ٢٤٦–٢٤٨)",
               size=13.5, bold=True, color=WHITE, align="c")
    title = El("box", 5.4, 1.62, 7.1, 1.55, fill="2E1065", line=BERRY_LINE,
               text="برنامج «بصمة حوار» 🎙️✨\nآداب الحوار وأساليب الإقناع الراقي",
               size=28, bold=True, color=GOLD_LIGHT, align="c")
    sub = El("box", 5.4, 3.30, 7.1, 1.12, fill=WHITE, line=VIOLET_LINE,
             text="مادة الدراسات الاجتماعية · الصف الأول المتوسط\nمع المذيعة «ليان» ونجمات الصف المبدعات!",
             size=15.5, bold=True, color=INK, align="c")
    web_btn = El("box", 5.4, 4.58, 7.1, 1.08, fill=GOLD, line=WHITE, line_w=2.5, shadow=True,
                 paras=[
                     [("🌐 اضغطي هنا لفتح الموقع التفاعلي المباشر للدرس:", True)],
                     [(SITE_URL, True)],
                 ],
                 size=15, bold=True, color=INK, align="c", link=SITE_URL)
    vid_btn = El("box", 8.95, 5.82, 3.55, 0.78, fill=MINT, line=WHITE, shadow=True,
                 text="🎬 فيديو قناة عين للدرس", size=14, bold=True, color=WHITE, align="c", link=VIDEO_URL)
    tip = El("box", 5.4, 5.82, 3.38, 0.78, fill="500724", line=GOLD_LIGHT,
             text="💡 عرض تفاعلي بالنقر والأصوات!",
             size=13, bold=True, color=WHITE, align="c")
    els.extend([badge, title, sub, web_btn, vid_btn, tip])
    tl.extend([Fx(badge, "fly_t", "auto"), Fx(title, "zoom", "after"), Fx(sub, "float", "after"),
               Fx(web_btn, "zoom", "after"), Fx(vid_btn, "float", "after"), Fx(tip, "float", "with")])
    add("1E1B4B", "curl", els, tl, trigs,
        f"المرحلة ١: الافتتاح (١ د) — البند ٤ (التوافق مع الخطة الزمنية: الوحدة ٨، الدرس ٣٤).\n"
        f"🌐 رابط الموقع التفاعلي المباشر على الشريحة الأولى: {SITE_URL}\n"
        "🗣️ ماذا تقول المعلمة: يا هلا بنجمات أول متوسط في استوديو بصمة حوار! اليوم حلقتنا استثنائية والمايك الذهبي بانتظار صاحبات الحجة الراقية.")

    # ------------------------------------------------------------------
    # شريحة 2: الآية الكريمة والمنطلق الرباني للحوار
    # ------------------------------------------------------------------
    els = make_chrome(0, "📖 خير بداية: المنطلق القرآني لأدب الحوار", "🔗 تكامل مع الدراسات الإسلامية", "١ د")
    tl, trigs = [], []
    verse = El("box", 0.8, 1.55, 11.7, 2.25, fill=BERRY_SOFT, line=BERRY_MID, line_w=2.5, shadow=True,
               text="قال الله تعالى:\n﴿ادْعُ إِلَىٰ سَبِيلِ رَبِّكَ بِالْحِكْمَةِ وَالْمَوْعِظَةِ الْحَسَنَةِ ۖ وَجَادِلْهُم بِالَّتِي هِيَ أَحْسَنُ﴾\n[سورة النحل: ١٢٥]",
               size=24, bold=True, color=BERRY_DARK, align="c")
    q_btn = El("box", 2.5, 4.1, 8.3, 0.85, fill=VIOLET, line=VIOLET_DARK, shadow=True,
               text="🤔 تأمّلي ثم انقري هنا: بمَ وصف الله سبحانه طريقة الحوار والجدال في الآية الكريمة؟",
               size=16, bold=True, color=WHITE, align="c")
    a_box = El("box", 1.3, 5.18, 10.7, 1.5, fill=GREEN_SOFT, line=GREEN_OK, line_w=2.2, shadow=True,
               text="✔ بالحكمة، والموعظة الحسنة، والمجادلة (بالتي هي أحسن) قولاً وأسلوباً وتواضعاً؛ فالكلمة الطيبة مفتاح القلوب!",
               size=17, bold=True, color=MINT_DARK, align="c")
    els.extend([verse, q_btn, a_box])
    tl.extend([Fx(verse, "zoom", "auto"), Fx(q_btn, "float", "after"), Fx(a_box, "appear", "click")])
    trigs.append((q_btn, [Fx(q_btn, "pulse", "click"), Fx(a_box, "float", "with", snd="chime")]))
    add(BG_ROSE, "fade", els, tl, trigs,
        "الافتتاح — تكامل مع الدراسات الإسلامية.\n"
        "👧 دور الطالبة: تقرأ طالبة مجيدة الآية الكريمة جهرياً، وتجيب زميلتها عن سؤال التأمل ثم تنقر المعلمة على السؤال لإظهار الإجابة.")

    # ------------------------------------------------------------------
    # شريحة 3: دعاء لجنودنا البواسل (ثابت إلزامي في كل عرض)
    # ------------------------------------------------------------------
    els = make_chrome(0, "🇸🇦 دعاء لجنودنا البواسل المرابطين على الثغور", "💚 البند ١١: القيم والانتماء الوطني", "٣٠ ث")
    tl, trigs = [], []
    dua = El("box", 1.1, 1.75, 11.1, 3.3, fill=MINT_SOFT, line=MINT, line_w=2.5, shadow=True,
             text="🤲 اللهم احفظ وطننا المملكة العربية السعودية وولاة أمرنا،\nوانصر جنودنا البواسل المرابطين على الحدود والثغور،\nوسدّد رميهم، واحفظهم بحفظك، وأدم علينا نعمة الأمن والأمان واللُّحمة الوطنية.",
             size=23, bold=True, color=MINT_DARK, align="c")
    amen = El("box", 4.5, 5.4, 4.3, 0.9, fill=GOLD, line=GOLD_DARK, shadow=True,
              text="🇸🇦 اللهم آمين · وطنٌ يجمعنا على الخير والحوار", size=16, bold=True, color=INK, align="c")
    els.extend([dua, amen])
    tl.extend([Fx(dua, "float", "auto"), Fx(amen, "zoom", "after")])
    add(BG_MINTY, "wipe", els, tl, trigs,
        "ثابت وطني إلزامي: دعاء لجنودنا البواسل وتعزيز نعمة الأمن واللحمة الوطنية.")

    # ------------------------------------------------------------------
    # شريحة 4: ميثاق استوديو الحوار الصفي + نظام التحفيز (تفاعلي بالنقر)
    # ------------------------------------------------------------------
    els = make_chrome(0, "📜 ميثاق استوديو «بصمة حوار» ولوحة التحفيز", "🤝 البند ١١ و١٣: القوانين والتحفيز", "١ د")
    tl, trigs = [], []
    rules = [
        ("🎧 ١. أستمع بإنصات", "لا أقاطع المتحدثة حتى تتم فكرتها"),
        ("✋ ٢. أستأذن قبل الحديث", "أحترم دور زميلاتي في المايك"),
        ("🤍 ٣. أحترم جميع الآراء", "أناقش الفكرة بأدب وتواضع"),
        ("⏱️ ٤. ألتزم بوقت النشاط", "أنجز مهمتي مع مجموعتي بفاعلية"),
    ]
    for i, (rt_title, rt_sub) in enumerate(rules):
        x = 0.55 + (3 - i) * 3.12
        card_el = El("box", x, 1.55, 2.95, 2.8, fill=WHITE, line=VIOLET_LINE, line_w=2.2, shadow=True,
                     text=f"{rt_title}\n\n{rt_sub}\n\n(انقري للتعهد ✨)", size=15, bold=True, color=INK, align="c")
        ok_el = El("box", x + 0.25, 3.65, 2.45, 0.52, fill=GREEN_OK, line=MINT_DARK,
                   text="✔ تعهّدنا جميعاً!", size=13, bold=True, color=WHITE, align="c")
        els.extend([card_el, ok_el])
        tl.append(Fx(card_el, "float", "auto" if i == 0 else "after"))
        tl.append(Fx(ok_el, "appear", "click"))
        trigs.append((card_el, [Fx(card_el, "tint_g", "click"), Fx(ok_el, "zoom", "with", snd="chime")]))

    mot = El("box", 0.55, 4.75, 12.2, 1.95, fill=GOLD_SOFT, line=GOLD, line_w=2.2, shadow=True,
             text="🌟 نظام تحفيز «نجوم المايك الذهبي» في حصتنا:\n"
                  "🎙️ كل مشاركة ذكية أو نقد بنّاء = نجمة تألق · 🏅 أوسمة للمجموعات المتعاونة · 👑 شهادة «سفيرة الحوار المبدعة» في الختام!",
             size=16.5, bold=True, color=GOLD_DARK, align="c")
    els.append(mot)
    tl.append(Fx(mot, "float", "after"))
    add(BG_LAV, "fade", els, tl, trigs,
        "البندان ١١ و١٣: تتفق المعلمة مع الطالبات على ميثاق الاستوديو وتنقر على كل بطاقة لتضيء بالأخضر تعهداً بالالتزام، ثم توضح نظام النجوم والأوسمة.")

    # ------------------------------------------------------------------
    # شريحة 5: شريط الذكريات (مراجعة الدرس السابق 33: أركان الحوار)
    # ------------------------------------------------------------------
    els = make_chrome(0, "🎞️ شريط الذكريات — الدرس ٣٣ السابق: أركان الحوار", "📋 البند ١٥: تقويم تشخيصي قبلي", "١ د")
    tl, trigs = [], []
    q1 = El("box", 6.8, 1.55, 6.1, 2.35, fill=BERRY_SOFT, line=BERRY_MID, line_w=2, shadow=True,
            text="❓ السؤال التشخيصي (١):\nما الركنان الأساسيان اللذان يقوم عليهما أي حوار؟\n\n👆 (انقري على البطاقة بعد إجابة الطالبة)",
            size=17, bold=True, color=BERRY_DARK, align="c")
    a1 = El("box", 6.8, 4.15, 6.1, 2.45, fill=GREEN_SOFT, line=GREEN_OK, line_w=2.2, shadow=True,
            text="✔ الإجابة الصحيحة:\n١) طرفا الحوار (المتحاوران).\n٢) موضوع الحوار (القضية أو الفكرة).",
            size=18, bold=True, color=MINT_DARK, align="c")

    q2 = El("box", 0.45, 1.55, 6.05, 2.35, fill=VIOLET_SOFT, line=VIOLET_MID, line_w=2, shadow=True,
            text="❓ السؤال التشخيصي (٢):\nمن منطلقات الحوار وأسسه في الدرس السابق «الإنصاف»؛ فماذا يعني؟\n👆 (انقري على البطاقة للكشف)",
            size=16.5, bold=True, color=VIOLET_DARK, align="c")
    a2 = El("box", 0.45, 4.15, 6.05, 2.45, fill=GREEN_SOFT, line=GREEN_OK, line_w=2.2, shadow=True,
            text="✔ الإجابة الصحيحة:\nإعطاء الحق لصاحبه، والاعتراف بصحة رأي الطرف الآخر إذا قام على دليل صحيح!",
            size=17.5, bold=True, color=MINT_DARK, align="c")
    els.extend([q1, q2, a1, a2])
    tl.extend([Fx(q1, "fly_r", "auto"), Fx(q2, "fly_l", "after"), Fx(a1, "appear", "click"), Fx(a2, "appear", "click")])
    trigs.append((q1, [Fx(q1, "pulse", "click"), Fx(a1, "zoom", "with", snd="chime")]))
    trigs.append((q2, [Fx(q2, "pulse", "click"), Fx(a2, "zoom", "with", snd="chime")]))
    add(BG_ROSE, "push", els, tl, trigs,
        "البندان ٣ و١٥: تقويم تشخيصي للدرس ٣٣ (أركان الحوار ص ٢٤٢–٢٤٥). تستخدم المعلمة الأعواد المثلجة للاختيار العشوائي ثم تنقر على كل سؤال لكشف الإجابة.")

    # ------------------------------------------------------------------
    # شريحة 6: استراتيجية «أرسلي سؤالاً» (تقويم الأقران)
    # ------------------------------------------------------------------
    els = make_chrome(0, "🤝 تقويم الأقران: استراتيجية «أرسلي سؤالاً»", "⚖️ البند ٣ و١٦: المعلمة الصغيرة وتقويم الأقران", "١ د")
    tl, trigs = [], []
    els.append(El("img", 9.3, 1.55, 3.55, 5.1, img="host-layan.jpg"))
    box_q = El("box", 0.5, 1.55, 8.5, 2.6, fill=WHITE, line=BERRY_MID, line_w=2.2, shadow=True,
               text="🎤 دور «المعلمة الصغيرة»:\nوجّهي هذا السؤال لإحدى زميلاتكِ بالأعواد المثلجة:\n«هل يكفي وجود طرفين وموضوع لنجاح الحوار إذا غاب الاحترام والآداب بينهما؟ ولماذا؟»",
               size=18, bold=True, color=INK, align="r")
    btn_rev = El("box", 2.2, 4.4, 5.2, 0.72, fill=BERRY_MID, line=BERRY_DARK, shadow=True,
                 text="💡 انقري لكشف خلاصة تقويم الأقران", size=15, bold=True, color=WHITE, align="c")
    box_a = El("box", 0.5, 5.3, 8.5, 1.4, fill=GREEN_SOFT, line=GREEN_OK, line_w=2, shadow=True,
               text="✔ لا يكفي أبداً! فلا بد أن يقوم الحوار على (آداب محددة) تضمن تحقيق نتائجه واحترام جميع الأطراف!",
               size=16.5, bold=True, color=MINT_DARK, align="c")
    els.extend([box_q, btn_rev, box_a])
    tl.extend([Fx(box_q, "float", "auto"), Fx(btn_rev, "float", "after"), Fx(box_a, "appear", "click")])
    trigs.append((btn_rev, [Fx(btn_rev, "pulse", "click"), Fx(box_a, "float", "with", snd="chime")]))
    add(BG_LAV, "fade", els, tl, trigs,
        "البندان ٣ و١٦: تقويم الأقران وربط مباشر بمدخل الدرس الجديد.")

    # ------------------------------------------------------------------
    # شريحة 7: الهوك التشويقي (المشهد المقسوم: فوضى الموجات مقابل الحوار الهادئ)
    # ------------------------------------------------------------------
    els = make_chrome(1, "🔴 إنذار الاستوديو! لماذا توقّف «المايك الذهبي» فجأة؟!", "🔥 الخطّاف التشويقي (قراءة صور ومشكلة)", "١.٥ د", dark=True)
    tl, trigs = [], []
    pic = El("img", 0.55, 1.38, 7.65, 5.45, img="hook-chaos-vs-calm.jpg")
    story = El("box", 8.4, 1.38, 4.5, 3.55, fill="500724", line=GOLD, line_w=2, shadow=True,
               text="📢 حدث قبل قليل في استوديو المدرسة!\n\nاجتمع فريقان من طالبات أول متوسط لاختيار مشروع الفصل:\n• الفريق الأيسر: تعالت أصواتهنّ وتقاطعن وتوقّف البث!\n• الفريق الأيمن: خرجت حلقتهنّ بأروع صورة!\n\n🔍 قارني بين المشهدين: ما الذي صنع الفرق؟",
               size=15, bold=True, color=WHITE, align="r")
    hook_btn = El("box", 8.4, 5.15, 4.5, 1.65, fill=GOLD, line=WHITE, shadow=True,
                  text="⚡ انقلي للشريحة التالية لنشخّص\nالمداخلات الصوتية الأربع التي عطّلت المايك!",
                  size=15, bold=True, color=INK, align="c")
    els.extend([pic, story, hook_btn])
    tl.extend([Fx(pic, "zoom", "auto"), Fx(story, "fly_l", "after"), Fx(hook_btn, "pulse", "after")])
    add("1E1B4B", "peel", els, tl, trigs,
        "المرحلة ٢: التهيئة والخطّاف الافتتاحي (البندان ١٠ و١٤).\n"
        "🗣️ ماذا تقول المعلمة: طالعوا هالمشهدين يا بنات! نفس العمر ونفس الحماس، لكن المايك تعطل في جهة واشتغل بجمال في الجهة الثانية.. تتوقعون ليش؟")

    # ------------------------------------------------------------------
    # شريحة 8: لعبة الهوك التفاعلية (تشخيص الموجات الأربع واستنتاج العنوان)
    # ------------------------------------------------------------------
    els = make_chrome(1, "🎚️ شخّصي الموجات الصوتية الأربع لإعادة تشغيل المايك!", "🎮 تعلم باللعب + استنتاج العنوان", "١.٥ د", dark=True)
    tl, trigs = [], []
    waves = [
        ("🎙️ مداخلة (١) ريم:\n«ما قرأت شيئاً عن الموضوع، بس أبغى أجادلكم!»", "✔ الخلل: غياب (العلم بقضية الحوار) قبل النقاش!"),
        ("🎙️ مداخلة (٢) دانة:\n«اتركوا الهدف الأساسي وخلونا نختار لون الشرائط أول!»", "✔ الخلل: انشغلت بالفروع قبل (الأصول والأهم)!"),
        ("🎙️ مداخلة (٣) شهد:\n«سمعت إشاعة بلا مصدر ولازم تصدقوني بدون دليل!»", "✔ الخلل: غياب (الصدق والدليل والبرهان المقنع)!"),
        ("🎙️ مداخلة (٤) لجين:\n«(بصراخ): مستحيل أغير رأيي، المهم كلامي أنا يفوز!»", "✔ الخلل: غياب (الموضوعية وأخلاق الحوار واعتدال الصوت)!"),
    ]
    for i, (wq, wa) in enumerate(waves):
        col_x = 6.75 if i % 2 == 0 else 0.45
        row_y = 1.38 + (i // 2) * 2.05
        w_card = El("box", col_x, row_y, 6.15, 1.02, fill="500724", line=BERRY_LINE, shadow=True,
                    text=wq + "  (انقري للتشخيص 🔍)", size=13, bold=True, color=WHITE, align="r")
        a_card = El("box", col_x, row_y + 1.06, 6.15, 0.82, fill=MINT_DARK, line=GOLD_LIGHT, shadow=True,
                    text=wa, size=13.5, bold=True, color=GOLD_LIGHT, align="c")
        els.extend([w_card, a_card])
        tl.append(Fx(w_card, "float", "auto" if i == 0 else "after"))
        tl.append(Fx(a_card, "appear", "click"))
        trigs.append((w_card, [Fx(w_card, "pulse", "click"), Fx(a_card, "zoom", "with", snd="chime")]))

    title_btn = El("box", 3.4, 5.55, 6.5, 0.62, fill=GOLD, line=WHITE, shadow=True,
                   text="🔓 اكتمل الشحن ١٠٠٪! انقري لكشف عنوان درسنا اليوم", size=15, bold=True, color=INK, align="c")
    title_rev = El("box", 1.8, 6.22, 9.7, 0.72, fill=GREEN_OK, line=GOLD_LIGHT, line_w=2.2, shadow=True,
                   text="🌟 الدرس الرابع والثلاثون: «آداب الحوار» (كتاب الطالبة ص ٢٤٦)", size=18, bold=True, color=WHITE, align="c")
    els.extend([title_btn, title_rev])
    tl.extend([Fx(title_btn, "float", "after"), Fx(title_rev, "appear", "click")])
    trigs.append((title_btn, [Fx(title_btn, "pulse", "click"), Fx(title_rev, "zoom", "with", snd="bell")]))
    add("2E1065", "fade", els, tl, trigs,
        "تشخّص الطالبات المداخلات الأربع بالنقر على كل بطاقة، ثم يستنتجن عنوان الدرس (آداب الحوار).")

    # ------------------------------------------------------------------
    # شريحة 9: التساؤل الافتتاحي للكتاب ص 246 نصاً
    # ------------------------------------------------------------------
    els = make_chrome(1, "❓ التساؤل المفتاحي في كتابكِ (ص ٢٤٦)", "💭 استراتيجية: العصف الذهني", "١ د")
    tl, trigs = [], []
    els.append(El("img", 0.5, 1.45, 4.0, 5.35, img="book-p246.png", contain=True))
    q_book = El("box", 4.75, 1.55, 8.1, 2.55, fill=BERRY_SOFT, line=BERRY_MID, line_w=2.2, shadow=True,
                text="نص مدخل الدرس في الكتاب (ص ٢٤٦):\n\n«الحوار وسيلة تواصل بين الناس؛ ولذلك لا بد أن يقوم على آداب محددة تضمن تحقيق نتائجه واحترام جميع الأطراف، فما أبرز تلك الآداب؟ وما أهم أساليب الحوار؟»",
                size=17.5, bold=True, color=BERRY_DARK, align="r")
    reveal_b = El("box", 6.2, 4.35, 5.3, 0.72, fill=VIOLET, line=VIOLET_DARK, shadow=True,
                  text="💡 انقري بعد العصف الذهني لكشف الخارطة العامة", size=14.5, bold=True, color=WHITE, align="c")
    ans_b = El("box", 4.75, 5.25, 8.1, 1.5, fill=GREEN_SOFT, line=GREEN_OK, line_w=2, shadow=True,
               text="✔ سنتعرّف اليوم على (٦ آداب رئيسة للحوار) و(٣ أساليب مميزة للحوار) تجعل حوارنا مقنعاً ومثمراً!",
               size=16.5, bold=True, color=MINT_DARK, align="c")
    els.extend([q_book, reveal_b, ans_b])
    tl.extend([Fx(q_book, "fly_l", "auto"), Fx(reveal_b, "float", "after"), Fx(ans_b, "appear", "click")])
    trigs.append((reveal_b, [Fx(reveal_b, "pulse", "click"), Fx(ans_b, "zoom", "with", snd="chime")]))
    add(BG_ROSE, "wipe", els, tl, trigs,
        "قراءة السؤال الافتتاحي من الكتاب ص ٢٤٦ واستثارة توقعات الطالبات.")

    # ------------------------------------------------------------------
    # شريحة 10: الصف المقلوب وفيديو قناة عين الرسمي
    # ------------------------------------------------------------------
    els = make_chrome(1, "🎬 محطة الصف المقلوب — فيديو قناة عين التعليمية", "📺 البند ٧: دمج التعلم الإلكتروني", "١ د")
    tl, trigs = [], []
    vid_frame = El("box", 6.55, 1.5, 6.35, 4.15, fill="0F172A", line=VIOLET_MID, line_w=3, shadow=True,
                   text="▶️ اضغطي هنا لتشغيل فيديو درس «آداب الحوار»\nمن قناة عين الرسمية مباشرة!\n\n(أو أدرجي المقطع المقتطع ٤٠ ثانية داخل هذا الإطار)",
                   size=17, bold=True, color=GOLD_LIGHT, align="c", link=VIDEO_URL)
    vid_link_pill = El("box", 7.5, 5.82, 4.45, 0.68, fill=MINT, line=MINT_DARK, shadow=True,
                       text="🔗 فتح الفيديو على يوتيوب بنقرة واحدة", size=14, bold=True, color=WHITE, align="c", link=VIDEO_URL)
    q_vid = El("box", 0.45, 1.5, 5.85, 2.5, fill=VIOLET_SOFT, line=VIOLET_MID, line_w=2, shadow=True,
               text="🎯 سؤال الصف المقلوب ومهمة المشاهدة:\n\nما النوعان اللذان يشتمل عليهما (العِلم) في آداب الحوار كما ورد في شرح قناة عين؟\n\n👆 (انقري على السؤال لكشف الإجابة)",
               size=16.5, bold=True, color=VIOLET_DARK, align="r")
    a_vid = El("box", 0.45, 4.25, 5.85, 2.25, fill=GREEN_SOFT, line=GREEN_OK, line_w=2, shadow=True,
               text="✔ الإجابة النموذجية:\n١) العلم بقضية الحوار (الإلمام بالموضوع).\n٢) العلم بالشخص المقابل ومكانته العلمية.",
               size=17, bold=True, color=MINT_DARK, align="r")
    els.extend([vid_frame, vid_link_pill, q_vid, a_vid])
    tl.extend([Fx(vid_frame, "zoom", "auto"), Fx(vid_link_pill, "float", "after"), Fx(q_vid, "fly_r", "after"), Fx(a_vid, "appear", "click")])
    trigs.append((q_vid, [Fx(q_vid, "pulse", "click"), Fx(a_vid, "float", "with", snd="chime")]))
    add(BG_LAV, "fade", els, tl, trigs,
        f"البند ٧ (الصف المقلوب ودمج التعلم الإلكتروني): الرابط المدمج هو {VIDEO_URL} من قناة عين. في الحصة يُعرض مقطع مركّز أقل من دقيقة.")

    # ------------------------------------------------------------------
    # شريحة 11: القراءة الصامتة الموجهة بمهمة + مؤقت دقيقتين بصوت جرس
    # ------------------------------------------------------------------
    els = make_chrome(1, "📚 هيا نقرأ لنتعلم! — قراءة صامتة موجهة (ص ٢٤٦–٢٤٧)", "📖 البند ٩: القراءة الصامتة بمهمة", "٢ د")
    tl, trigs = [], []
    els.append(El("img", 9.6, 1.45, 3.3, 4.35, img="book-p246.png", contain=True))
    els.append(El("img", 6.2, 1.45, 3.3, 4.35, img="book-p247.png", contain=True))
    task_b = El("box", 0.45, 1.45, 5.5, 2.3, fill=MINT_SOFT, line=MINT, line_w=2, shadow=True,
                text="📖 مهمتكِ أثناء القراءة الصامتة (دقيقتان):\nافتحي كتابكِ ص ٢٤٦–٢٤٧، وضعي خطاً تحت:\n١) العناوين الستة لأبرز آداب الحوار.\n٢) أساليب الحوار الثلاثة في المخطط ص ٢٤٧.",
                size=16, bold=True, color=MINT_DARK, align="r")
    q_sil = El("box", 0.45, 3.92, 5.5, 0.72, fill=BERRY_MID, line=BERRY_DARK, shadow=True,
               text="💡 انقري بعد انتهاء القراءة لكشف حصاد القراءة", size=14, bold=True, color=WHITE, align="c")
    a_sil = El("box", 0.45, 4.8, 5.5, 1.0, fill=GREEN_SOFT, line=GREEN_OK, shadow=True,
               text="✔ ٦ آداب: (العلم، التدرج، الصدق والدليل، الموضوعية، الوضوح، التزام الأخلاق) + ٣ أساليب: (وصفي، استنتاجي، استفهامي).",
               size=13, bold=True, color=MINT_DARK, align="r")
    els.extend([task_b, q_sil, a_sil])
    done_timer = add_timer_bar(els, trigs, 0.45, 6.15, 12.45, 120, "⏱️ ابدئي مؤقت الدقيقتين")
    tl.extend([Fx(task_b, "float", "auto"), Fx(q_sil, "float", "after"), Fx(a_sil, "appear", "click"), Fx(done_timer, "appear", "click")])
    trigs.append((q_sil, [Fx(q_sil, "pulse", "click"), Fx(a_sil, "zoom", "with", snd="chime")]))
    add(BG_MINTY, "wipe", els, tl, trigs,
        "البندان ٢ و٩: قراءة صامتة بمهمة محددة مع مؤقت تفاعلي يرنّ جرسه عند انتهاء الدقيقتين.")

    # ------------------------------------------------------------------
    # شريحة 12: جدول التعلم الذاتي KWL (بعد القراءة الصامتة وقبل الأهداف!)
    # ------------------------------------------------------------------
    els = make_chrome(1, "🗂️ جدول التعلم الذاتي (KWL) — قبل انطلاق الشرح", "📊 البند ١٦: التقويم الذاتي", "١ د")
    tl, trigs = [], []
    cols = [
        ("🧠 ماذا أعرف سابقاً؟ (K)", BERRY_SOFT, BERRY_MID, BERRY_DARK,
         "• الحوار وسيلة تواصل بين الناس.\n• يقوم الحوار على طرفين وموضوع محدد.\n• الاحترام والإنصاف من أسس الحوار."),
        ("❓ ماذا أريد أن أعرف؟ (W)", VIOLET_SOFT, VIOLET_MID, VIOLET_DARK,
         "• ما أبرز آداب الحوار الستة؟\n• ما المقصود بالموضوعية والتدرج؟\n• كيف أفرّق بين أساليب الحوار الثلاثة؟"),
        ("🌟 ماذا تعلّمتُ؟ (L)", GOLD_SOFT, GOLD, GOLD_DARK,
         "⏳ سنملأ هذا العمود معاً في نهاية حصتنا\nبعد إتقان جميع الأهداف وتحدي المايك الذهبي!"),
    ]
    for i, (hd, bgc, lnc, txc, body_txt) in enumerate(cols):
        x = 0.45 + (2 - i) * 4.22
        hd_el = El("box", x, 1.5, 4.0, 0.85, fill=lnc, line=lnc, shadow=True,
                   text=hd, size=17, bold=True, color=WHITE if i < 2 else INK, align="c")
        bd_el = El("box", x, 2.48, 4.0, 4.2, fill=bgc, line=lnc, line_w=2, shadow=True,
                   text=body_txt, size=16, bold=True, color=txc, align="r")
        els.extend([hd_el, bd_el])
        tl.extend([Fx(hd_el, "fly_t", "auto" if i == 0 else "after"), Fx(bd_el, "float", "click" if i < 2 else "after")])
    add(BG_ROSE, "split", els, tl, trigs,
        "القاعدة الذهبية للمنهجية: جدول KWL يأتي بعد القراءة الصامتة وقبل إظهار الأهداف مباشرة.")

    # ------------------------------------------------------------------
    # شريحة 13: أهداف الدرس الموحدة (تظهر تدريجياً بالنقر)
    # ------------------------------------------------------------------
    els = make_chrome(1, "🎯 أهداف رحلتنا في درس «آداب الحوار»", "🎯 البند ٥: نواتج تعلم موحدة وقابلة للقياس", "١ د")
    tl, trigs = [], []
    goals = [
        ("١", "أن توضّح الطالبة المقصود بالعلم في الحوار ونوعيه (العلم بقضية الحوار، والعلم بالشخص المقابل).", BERRY_SOFT, BERRY_MID),
        ("٢", "أن تستنتج الطالبة أثر التدرج والصدق والدليل والموضوعية والوضوح في نجاح الحوار وقبول الأفكار.", VIOLET_SOFT, VIOLET_MID),
        ("٣", "أن تصنّف الطالبة أخلاق الحوار الخمسة وتميّز نقدياً بين السلوك البنّاء والسلوك المفسد للحوار.", MINT_SOFT, MINT),
        ("٤", "أن تقارن الطالبة بين أساليب الحوار الثلاثة (الوصفي، والاستنتاجي، والاستفهامي) وتطبّقها في مواقف واقعية.", GOLD_SOFT, GOLD),
    ]
    for i, (num, gtxt, bgc, lnc) in enumerate(goals):
        y = 1.42 + i * 1.05
        g_el = El("box", 0.55, y, 12.2, 0.92, fill=bgc, line=lnc, line_w=2, shadow=True,
                  text=f"🎙️ الهدف ({num}): {gtxt}", size=16, bold=True, color=INK, align="r")
        els.append(g_el)
        tl.append(Fx(g_el, "fly_r", "click"))

    val_g = El("box", 0.55, 5.72, 12.2, 1.05, fill=GREEN_SOFT, line=GREEN_OK, line_w=2.5, shadow=True,
               text="💚 الهدف القيمي والوجداني: الاعتزاز بأخلاق الحوار الإسلامي والوطني كالتواضع وحسن الاستماع ونبذ التعصب في تعاملاتنا اليومية والرقمية.",
               size=15.5, bold=True, color=MINT_DARK, align="c")
    els.append(val_g)
    tl.append(Fx(val_g, "zoom", "click"))
    add(BG_LAV, "fade", els, tl, trigs,
        "البند ٥: تظهر الأهداف تدريجياً بالنقر، وتقرؤها الطالبات، وهي نفس الأهداف المقاسة في مسابقة المايك الذهبي الختامية.")

    # ------------------------------------------------------------------
    # شريحة 14: خارطة سير الدرس بالدقائق (45 دقيقة)
    # ------------------------------------------------------------------
    els = make_chrome(1, "⏱️ خارطة سير حصتنا التفاعلية (٤٥ دقيقة)", "⏱️ البند ٢: إدارة الوقت بكفاءة", "٣٠ ث")
    tl, trigs = [], []
    plan_steps = [
        ("١", "الافتتاح والتشخيص", "٥ دقائق", "آية · دعاء للجنود · الميثاق · شريط الذكريات", BERRY),
        ("٢", "الهوك والتهيئة", "٨ دقائق", "إنذار المايك · فيديو عين · قراءة صامتة · KWL · الأهداف", VIOLET),
        ("٣", "العرض والألعاب النقدية", "١٥ دقيقة", "الآداب الـ٦ · الأساليب الـ٣ · محكمة النقد · رؤية ٢٠٣٠ · الحساب", MINT),
        ("٤", "ورش التمايز الأربع", "٨ دقائق", "مذيعات · مصممات · كاتبات · مسرح محاوِرات", GOLD_DARK),
        ("٥", "التقويم الختامي والغلق", "٩ دقائق", "تقويم الكتاب ص٢٤٨ · المايك الذهبي · تذكرة الخروج · الشهادة", GREEN_OK),
    ]
    for i, (n, st_nm, st_tm, st_desc, col) in enumerate(plan_steps):
        x = 0.45 + (4 - i) * 2.52
        c_el = El("box", x, 1.75, 2.38, 4.75, fill=WHITE, line=col, line_w=2.5, shadow=True,
                  text=f"المرحلة ({n})\n\n{st_nm}\n\n⏱️ {st_tm}\n\n{st_desc}",
                  size=15, bold=True, color=INK, align="c")
        els.append(c_el)
        tl.append(Fx(c_el, "float", "auto" if i == 0 else "after"))
    add(BG_MINTY, "push", els, tl, trigs,
        "البند ٢ (إدارة الوقت): توضيح زمن كل مرحلة من مراحل الحصة الـ ٤٥ دقيقة.")

    # ------------------------------------------------------------------
    # شريحة 15: آداب الحوار (1): العِلْم بنوعيه (ص 246)
    # ------------------------------------------------------------------
    els = make_chrome(2, "🌟 أولاً: آداب الحوار — (١) العِلْم بنوعيه (ص ٢٤٦)", "🧩 استراتيجية: فكّر · زاوج · شارك", "٢ د")
    tl, trigs = [], []
    pic = El("img", 0.45, 1.42, 5.15, 5.38, img="etiquette-knowledge-truth.jpg")
    c_intro = El("box", 5.8, 1.42, 7.1, 0.88, fill=BERRY, line=BERRY_DARK, shadow=True,
                 text="١- العِلْم: يشتمل العلم في آداب الحوار على نوعين متكاملين:", size=17.5, bold=True, color=WHITE, align="r")
    t1 = El("box", 5.8, 2.45, 7.1, 1.35, fill=BERRY_SOFT, line=BERRY_MID, line_w=2, shadow=True,
            text="أ) العلم بقضية الحوار:\nوهو الإلمام بموضوع الحوار؛ ليتمكن المُحاوِر من النقاش وإثراء الحوار.",
            size=16, bold=True, color=BERRY_DARK, align="r")
    t2 = El("box", 5.8, 3.95, 7.1, 1.35, fill=VIOLET_SOFT, line=VIOLET_MID, line_w=2, shadow=True,
            text="ب) العلم بالشخص المقابل، ومكانته العلمية:\nليتمكن المُحاوِر من معرفة الطرف الآخر للحوار والاستعداد له.",
            size=16, bold=True, color=VIOLET_DARK, align="r")
    q_app = El("box", 5.8, 5.45, 7.1, 0.65, fill=GOLD, line=GOLD_DARK, shadow=True,
               text="🤔 تطبيق حياتي (انقري للكشف): كيف يختلف استعدادكِ لحوار طبيبة عن حوار أختكِ الصغيرة؟",
               size=13.5, bold=True, color=INK, align="c")
    a_app = El("box", 5.8, 6.16, 7.1, 0.72, fill=GREEN_SOFT, line=GREEN_OK, shadow=True,
               text="✔ مع الطبيبة أجهّز أسئلة علمية دقيقة لمكانتها العلمية، ومع أختي أبسّط العبارات لعمرها!",
               size=13.5, bold=True, color=MINT_DARK, align="c")
    els.extend([pic, c_intro, t1, t2, q_app, a_app])
    tl.extend([Fx(pic, "zoom", "auto"), Fx(c_intro, "fly_r", "after"), Fx(t1, "float", "click"),
               Fx(t2, "float", "click"), Fx(q_app, "float", "click"), Fx(a_app, "appear", "click")])
    trigs.append((q_app, [Fx(q_app, "pulse", "click"), Fx(a_app, "zoom", "with", snd="chime")]))
    add(BG_ROSE, "fade", els, tl, trigs,
        "تحقيق الهدف (١) — الكتاب ص ٢٤٦. تناقش الطالبات بثنائيات (فكر-زاوج-شارك) الفرق بين نوعي العلم ثم ينقرن على السؤال الحياتي.")

    # ------------------------------------------------------------------
    # شريحة 16: آداب الحوار (2) التدرج والبدء بالأهم + (3) الصدق والدليل (ص 246)
    # ------------------------------------------------------------------
    els = make_chrome(2, "🪜 آداب الحوار — (٢) التدرج والبدء بالأهم · (٣) الصدق والدليل", "🔗 تكامل مع المهارات الرقمية (البند ١٢)", "٢ د")
    tl, trigs = [], []
    ad2 = El("box", 6.75, 1.45, 6.15, 3.25, fill=WHITE, line=VIOLET_MID, line_w=2.2, shadow=True,
             text="٢- التدرج والبدء بالأهم (ص ٢٤٦):\n\n• التدرج مبدأ تربوي يعين على تحقيق الأهداف والغايات المنشودة.\n• يعطي النفس قبولاً للآراء والأفكار المطروحة.\n• 💎 القاعدة الحكيمة: أن يبدأ المُحاوِر (بالأصول ثم الفروع).",
             size=16.5, bold=True, color=INK, align="r")
    ad3 = El("box", 0.45, 1.45, 6.05, 3.25, fill=WHITE, line=MINT, line_w=2.2, shadow=True,
             text="٣- الصدق والدليل (ص ٢٤٦):\n\n• يعتمد المُحاوِر الناجح في حواره على الصدق، والأدلة، والبراهين المقنعة.\n• 🛡️ مهارة رقمية آمنة: أثبّت معلوماتي من المصادر الرسمية الموثوقة قبل الاستشهاد بها في أي حوار!",
             size=16.5, bold=True, color=INK, align="r")
    q_chk = El("box", 1.8, 4.95, 9.7, 0.78, fill=BERRY_MID, line=BERRY_DARK, shadow=True,
               text="🔍 تحدي الفهم (انقري للكشف): عند التخطيط لمبادرة مدرسية، هل نبدأ بهدف المبادرة أم بلون البطاقات؟ ولماذا؟",
               size=15, bold=True, color=WHITE, align="c")
    a_chk = El("box", 1.2, 5.88, 10.9, 0.95, fill=GREEN_SOFT, line=GREEN_OK, line_w=2, shadow=True,
               text="✔ نبدأ بهدف المبادرة لأنه (الأصل والأهم)، ثم نناقش لون البطاقات لأنه من (الفروع)؛ عملاً بمبدأ التدرج الحكيم!",
               size=15.5, bold=True, color=MINT_DARK, align="c")
    els.extend([ad2, ad3, q_chk, a_chk])
    tl.extend([Fx(ad2, "fly_r", "click"), Fx(ad3, "fly_l", "click"), Fx(q_chk, "float", "click"), Fx(a_chk, "appear", "click")])
    trigs.append((q_chk, [Fx(q_chk, "pulse", "click"), Fx(a_chk, "zoom", "with", snd="chime")]))
    add(BG_LAV, "wipe", els, tl, trigs,
        "تحقيق الهدف (٢) + البند ١٢ (المهارات الرقمية والبحث في مصادر موثوقة) — نص الكتاب ص ٢٤٦.")

    # ------------------------------------------------------------------
    # شريحة 17: آداب الحوار (4) الموضوعية + نموذج فراير التفاعلي
    # ------------------------------------------------------------------
    els = make_chrome(2, "⚖️ (٤) الموضوعية — استراتيجية نموذج فراير للمفاهيم", "🧩 استراتيجية: نموذج فراير + نقد اللا مثال", "١.٥ د")
    tl, trigs = [], []
    center_pill = El("box", 4.75, 3.65, 3.8, 0.95, fill=BERRY, line=GOLD, line_w=2.5, shadow=True,
                     text="💎 المفهوم:\nالموضوعية (ص ٢٤٦)", size=17, bold=True, color=WHITE, align="c")
    f1 = El("box", 6.85, 1.45, 6.05, 2.05, fill=VIOLET_SOFT, line=VIOLET_MID, line_w=2, shadow=True,
            text="📘 ١. التعريف (من الكتاب ص ٢٤٦):\nأن تكون الحقيقة هي الهدف، فليس المقصود من الحوار الانتصار للنفس.",
            size=16, bold=True, color=VIOLET_DARK, align="r")
    f2 = El("box", 0.45, 1.45, 6.05, 2.05, fill=MINT_SOFT, line=MINT, line_w=2, shadow=True,
            text="✨ ٢. الخصائص والمميزات:\nالإنصاف · قبول الدليل الصحيح من أي طرف · ترك الأحكام المسبقة · هدوء النفس.",
            size=15.5, bold=True, color=MINT_DARK, align="r")
    f3 = El("box", 6.85, 4.75, 6.05, 2.1, fill=GREEN_SOFT, line=GREEN_OK, line_w=2, shadow=True,
            text="✅ ٣. مثال دالّ:\nتتراجع طالبة عن رأيها بابتسامة وتواضع بعد أن قدّمت زميلتها دليلاً علمياً أصحّ.",
            size=15.5, bold=True, color=MINT_DARK, align="r")
    f4 = El("box", 0.45, 4.75, 6.05, 1.25, fill=RED_SOFT, line=RED_ERR, line_w=2, shadow=True,
            text="❌ ٤. لا مثال (انقري لنقده!):\nتصرّ طالبة على رأيها الخاطئ وترفض الأدلة حتى لا يقال إنها تراجعت!",
            size=14.5, bold=True, color=BERRY_DARK, align="r")
    f4_ans = El("box", 0.45, 6.08, 6.05, 0.78, fill=GOLD_SOFT, line=GOLD, shadow=True,
                text="🔍 نقد: جعلت الانتصار للنفس هدفاً بدل الحقيقة فوقعت في التعصب!",
                size=13.5, bold=True, color=GOLD_DARK, align="c")
    els.extend([f1, f2, f3, f4, f4_ans, center_pill])
    tl.extend([Fx(center_pill, "zoom", "auto"), Fx(f1, "float", "click"), Fx(f2, "float", "click"),
               Fx(f3, "float", "click"), Fx(f4, "float", "click"), Fx(f4_ans, "appear", "click")])
    trigs.append((f4, [Fx(f4, "pulse", "click"), Fx(f4_ans, "zoom", "with", snd="chime")]))
    add(BG_ROSE, "split", els, tl, trigs,
        "تعميق مفهوم الموضوعية ص ٢٤٦ بنموذج فراير، وتفعيل مهارة النقد على مربع (اللا مثال).")

    # ------------------------------------------------------------------
    # شريحة 18: لعبة محكمة الناقدة الحصيفة (1) — مهارات النقد والتفكير العليا (أزرار تفاعلية!)
    # ------------------------------------------------------------------
    els = make_chrome(2, "🕵️‍♀️ اللعبة (١): محكمة الناقدة الحصيفة — شخّصي المغالطة وصوّبيها!", "🧠 البند ١٠: التفكير الناقد وحل المشكلات", "١.٥ د")
    tl, trigs = [], []
    scen = El("box", 0.5, 1.45, 12.3, 1.55, fill=BERRY_SOFT, line=BERRY_MID, line_w=2.2, shadow=True,
              text="⚖️ القضية النقدية (١): أرادت سارة مناقشة أختها الصغيرة (٧ سنوات) في أهمية الادخار، فاستخدمت مصطلحات اقتصادية معقدة جداً فملّت أختها وتركت الحوار! — ما تشخيصكِ النقدي والحل الأرقى؟ (انقري على الخيار):",
              size=16, bold=True, color=BERRY_DARK, align="r")
    opt_w1 = El("box", 0.5, 3.22, 12.3, 0.82, fill=WHITE, line=VIOLET_LINE, line_w=2, shadow=True,
                text="أ) العيب من الأخت الصغيرة، وكان على سارة إلزامها بحفظ المصطلحات الصعبة بالقوة.", size=15.5, bold=True, color=INK, align="r")
    opt_c1 = El("box", 0.5, 4.18, 12.3, 0.82, fill=WHITE, line=VIOLET_LINE, line_w=2, shadow=True,
                text="ب) أغفلت سارة (العلم بالشخص المقابل) و(الوضوح)، والحل مخاطبتها بعبارات واضحة وقصة مشوقة تناسب عمرها.", size=15.5, bold=True, color=INK, align="r")
    opt_w2 = El("box", 0.5, 5.14, 12.3, 0.82, fill=WHITE, line=VIOLET_LINE, line_w=2, shadow=True,
                text="ج) إلغاء الحوار مع الصغار نهائياً وعدم مناقشتهم في أي موضوع مفيد.", size=15.5, bold=True, color=INK, align="r")

    fb_ok = El("box", 0.5, 6.12, 8.3, 0.78, fill=GREEN_SOFT, line=GREEN_OK, line_w=2.2, shadow=True,
               text="✔ أحسنتِ يا قاضية النقد! جمعتِ بين (العلم بالشخص المقابل ص٢٤٦) و(الوضوح والأسلوب الوصفي ص٢٤٧)!",
               size=14.5, bold=True, color=MINT_DARK, align="c")
    fb_no = El("box", 8.95, 6.12, 3.85, 0.78, fill=RED_SOFT, line=RED_ERR, line_w=2, shadow=True,
               text="✘ حاولي مرة أخرى وفكّري بعمر الطرف المقابل!", size=14, bold=True, color=RED_ERR, align="c")
    els.extend([scen, opt_w1, opt_c1, opt_w2, fb_ok, fb_no])
    tl.extend([Fx(scen, "float", "auto"), Fx(opt_w1, "fly_r", "after"), Fx(opt_c1, "fly_r", "after"), Fx(opt_w2, "fly_r", "after"),
               Fx(fb_ok, "appear", "click"), Fx(fb_no, "appear", "click")])
    trigs.append((opt_c1, [Fx(opt_c1, "tint_g", "click"), Fx(fb_ok, "zoom", "with", snd="chime")]))
    trigs.append((opt_w1, [Fx(opt_w1, "tint_r", "click"), Fx(opt_w1, "teeter", "with"), Fx(fb_no, "zoom", "with", snd="try")]))
    trigs.append((opt_w2, [Fx(opt_w2, "tint_r", "click"), Fx(opt_w2, "teeter", "with"), Fx(fb_no, "zoom", "with", snd="try")]))
    add(BG_LAV, "fade", els, tl, trigs,
        "لعبة محكمة الناقدة الحصيفة (تفاعلية بالكامل): النقر على الخيار الخاطئ يهز الزر باللون الوردي، والنقر على الصحيح يضيء بالأخضر مع صوت تشجيعي!")

    # ------------------------------------------------------------------
    # شريحة 19: لعبة محكمة الناقدة الحصيفة (2) — الأمانة في نقل الأفكار
    # ------------------------------------------------------------------
    els = make_chrome(2, "🕵️‍♀️ محكمة الناقدة الحصيفة — القضية النقدية (٢)", "🧠 البند ١٠: نقد تحريف الكلام والتعميم", "١ د")
    tl, trigs = [], []
    scen2 = El("box", 0.5, 1.45, 12.3, 1.55, fill=VIOLET_SOFT, line=VIOLET_MID, line_w=2.2, shadow=True,
               text="⚖️ القضية النقدية (٢): قالت مها في الحوار: «أقترح تقليل الألعاب الإلكترونية أيام الاختبارات»، فنقلت زميلتها كلامها قائلة: «مها تطالب بمنع الألعاب الإلكترونية طوال السنة نهائياً!» — انقدي تصرّف الزميلة:",
               size=16, bold=True, color=VIOLET_DARK, align="r")
    o2_c = El("box", 0.5, 3.22, 12.3, 0.85, fill=WHITE, line=MINT_LINE, line_w=2, shadow=True,
              text="أ) أخلّت بـ (الأمانة في نقل الأفكار) فحرّفت كلام مها وعمّمته بغير معناه؛ والواجب الاستماع بدقة ونقل الفكرة بأمانة.", size=15.5, bold=True, color=INK, align="r")
    o2_w1 = El("box", 0.5, 4.22, 12.3, 0.85, fill=WHITE, line=MINT_LINE, line_w=2, shadow=True,
               text="ب) تصرفها صحيح لأن المبالغة في نقل الكلام تجعل الحوار أكثر تشويقاً.", size=15.5, bold=True, color=INK, align="r")
    o2_w2 = El("box", 0.5, 5.22, 12.3, 0.85, fill=WHITE, line=MINT_LINE, line_w=2, shadow=True,
               text="ج) تردّ عليها مها برفع الصوت والصراخ أمام الجميع.", size=15.5, bold=True, color=INK, align="r")
    fb2_ok = El("box", 0.5, 6.18, 8.4, 0.75, fill=GREEN_SOFT, line=GREEN_OK, line_w=2.2, shadow=True,
                text="✔ نقد حصيف! الأمانة في نقل الأفكار وحسن الاستماع يحفظان الثقة والود بين المتحاورين (ص ٢٤٧).",
                size=14.5, bold=True, color=MINT_DARK, align="c")
    fb2_no = El("box", 9.05, 6.18, 3.75, 0.75, fill=RED_SOFT, line=RED_ERR, line_w=2, shadow=True,
                text="✘ فكّري مجدداً في أخلاق الحوار!", size=14, bold=True, color=RED_ERR, align="c")
    els.extend([scen2, o2_c, o2_w1, o2_w2, fb2_ok, fb2_no])
    tl.extend([Fx(scen2, "float", "auto"), Fx(o2_c, "fly_r", "after"), Fx(o2_w1, "fly_r", "after"), Fx(o2_w2, "fly_r", "after"),
               Fx(fb2_ok, "appear", "click"), Fx(fb2_no, "appear", "click")])
    trigs.append((o2_c, [Fx(o2_c, "tint_g", "click"), Fx(fb2_ok, "zoom", "with", snd="chime")]))
    trigs.append((o2_w1, [Fx(o2_w1, "tint_r", "click"), Fx(o2_w1, "teeter", "with"), Fx(fb2_no, "zoom", "with", snd="try")]))
    trigs.append((o2_w2, [Fx(o2_w2, "tint_r", "click"), Fx(o2_w2, "teeter", "with"), Fx(fb2_no, "zoom", "with", snd="try")]))
    add(BG_MINTY, "wipe", els, tl, trigs,
        "تمهيد استقصائي نقدي للأدب السادس (التزام أخلاق الحوار ص ٢٤٧).")

    # ------------------------------------------------------------------
    # شريحة 20: آداب الحوار (5) الوضوح + (6) التزام أخلاق الحوار الخمسة (ص 247)
    # ------------------------------------------------------------------
    els = make_chrome(2, "🌿 (٥) الوضوح · (٦) التزام أخلاق الحوار الخمسة (ص ٢٤٧)", "🔗 تكامل مع لغتي الخالدة", "٢ د")
    tl, trigs = [], []
    pic_m = El("img", 0.45, 1.42, 4.95, 5.4, img="etiquette-morals-listening.jpg")
    c_clear = El("box", 5.6, 1.42, 7.3, 1.55, fill=MINT_SOFT, line=MINT, line_w=2.2, shadow=True,
                 text="٥- الوضوح (ص ٢٤٧):\nإن حُسن التعبير وجودة العَرْض من عوامل نجاح الحوار؛ حيث يكون له الأثر الكبير في إيضاح الفكرة، وقبول الطرف الآخر لها.",
                 size=15.5, bold=True, color=MINT_DARK, align="r")
    c_mor_hd = El("box", 5.6, 3.12, 7.3, 0.65, fill=BERRY, line=BERRY_DARK, shadow=True,
                  text="٦- التزام أخلاق الحوار (الخمسة في كتابكِ ص ٢٤٧ — انقري لإظهارها):", size=15.5, bold=True, color=WHITE, align="r")
    els.extend([pic_m, c_clear, c_mor_hd])
    tl.extend([Fx(pic_m, "zoom", "auto"), Fx(c_clear, "fly_r", "click"), Fx(c_mor_hd, "float", "click")])

    morals = [
        ("🌸 ١. التواضع قولاً وعملاً", BERRY_SOFT, BERRY_MID),
        ("🎧 ٢. حسن الاستماع", MINT_SOFT, MINT),
        ("🛡️ ٣. الأمانة في نقل الأفكار", VIOLET_SOFT, VIOLET_MID),
        ("🔉 ٤. اعتدال الصوت", GOLD_SOFT, GOLD),
        ("🕊️ ٥. البعد عن التعصب للرأي", GREEN_SOFT, GREEN_OK),
    ]
    for i, (m_txt, bgc, lnc) in enumerate(morals):
        if i < 4:
            mx = 9.35 if i % 2 == 0 else 5.6
            my = 3.92 + (i // 2) * 0.95
            mw = 3.55
        else:
            mx, my, mw = 5.6, 5.85, 7.3
        m_el = El("box", mx, my, mw, 0.82, fill=bgc, line=lnc, line_w=2, shadow=True,
                  text=m_txt, size=15.5, bold=True, color=INK, align="c")
        els.append(m_el)
        tl.append(Fx(m_el, "zoom", "click"))
    add(BG_ROSE, "fade", els, tl, trigs,
        "تحقيق الهدفين (٢ و٣) — نص الكتاب ص ٢٤٧ كاملاً: الوضوح وأخلاق الحوار الخمسة.")

    # ------------------------------------------------------------------
    # شريحة 21: لعبة فرز البطاقات المروحية التفاعلية (يبني الحوار أم يفسده؟)
    # ------------------------------------------------------------------
    els = make_chrome(2, "🃏 اللعبة (٢): البطاقات المروحية — يبني الحوار أم يفسده؟", "🎮 البند ١٤: التعلم باللعب والتصنيف", "١.٥ د")
    tl, trigs = [], []
    cards_sort = [
        ("إصدار حكم مسبق قبل سماع الطرف الآخر", "🚫 مطبّ يفسد الحوار! (ينافي الموضوعية)", RED_SOFT, RED_ERR, "try"),
        ("الابتسامة اللطيفة واعتدال الصوت", "✅ سلوك يبني الحوار ويساعد على قبول الرأي!", GREEN_SOFT, GREEN_OK, "chime"),
        ("رفع الصوت لإجبار الآخرين على الاقتناع", "🚫 مطبّ يفسد الحوار! الصوت العالي لا يقنع", RED_SOFT, RED_ERR, "try"),
        ("دعم الفكرة بالدليل والبرهان الصادق", "✅ ركيزة أساسية للمحاور الناجح!", GREEN_SOFT, GREEN_OK, "chime"),
        ("التعصب للرأي ورفض الأدلة الواضحة", "🚫 يعيق الوصول للحقيقة ويهدم الحوار!", RED_SOFT, RED_ERR, "try"),
        ("التواضع قولاً وعملاً وحسن الإنصات", "✅ من أرقى أخلاق الحوار الإسلامي!", GREEN_SOFT, GREEN_OK, "chime"),
    ]
    for i, (front_t, back_t, bgc, lnc, snd_nm) in enumerate(cards_sort):
        cx = 0.45 + (2 - (i % 3)) * 4.22
        cy = 1.48 + (i // 3) * 2.7
        f_el = El("box", cx, cy, 4.0, 1.35, fill=WHITE, line=VIOLET_MID, line_w=2.2, shadow=True,
                  text=f"🃏 البطاقة ({i+1}):\n«{front_t}»\n(انقري لكشف التصنيف 👆)", size=14, bold=True, color=INK, align="c")
        b_el = El("box", cx, cy + 1.42, 4.0, 1.02, fill=bgc, line=lnc, line_w=2, shadow=True,
                  text=back_t, size=13.5, bold=True, color=INK, align="c")
        els.extend([f_el, b_el])
        tl.append(Fx(f_el, "float", "auto" if i == 0 else "after"))
        tl.append(Fx(b_el, "appear", "click"))
        trigs.append((f_el, [Fx(f_el, "pulse", "click"), Fx(b_el, "zoom", "with", snd=snd_nm)]))
    add(BG_LAV, "push", els, tl, trigs,
        "تختار المعلمة ٦ طالبات بالأعواد العشوائية، وتصنّف كل طالبة بطاقتها شفهياً ثم تنقر عليها لتنقلب وتظهر النتيجة!")

    # ------------------------------------------------------------------
    # شريحة 22: من أساليب الحوار الثلاثة (مخطط الكتاب ص 247 + أمثلة بالنقر)
    # ------------------------------------------------------------------
    els = make_chrome(2, "🎨 ثالثاً: من أساليب الحوار الثلاثة (مخطط الكتاب ص ٢٤٧)", "📊 البند ٥ و١٠: المقارنة والنمذجة", "٢ د")
    tl, trigs = [], []
    els.append(El("img", 0.45, 1.38, 12.43, 2.25, img="dialogue-styles-trio.jpg"))
    styles_data = [
        ("📖 ١. الأسلوب الوصفي", "الذي يقوم على سرد القصص، وضرب الأمثال.",
         "💬 مثال: سرد قصة حوار الملك عبدالعزيز -رحمه الله- أو ضرب مَثَل بخلية النحل.", BERRY_SOFT, BERRY_MID),
        ("💡 ٢. الأسلوب الاستنتاجي", "الذي يقوم على عرض القضية لإثارة الانتباه، وترك الاستنتاج للطرف الآخر.",
         "💬 مثال: عرض نتيجة فريقين (متحاور ومتخاصم) وترك استخلاص العبرة للسامعة!", VIOLET_SOFT, VIOLET_MID),
        ("❓ ٣. الأسلوب الاستفهامي", "الذي يقوم على الأسئلة.",
         "💬 مثال: «برأيكِ يا صديقتي، كيف تشعرين حين يُنصت إليكِ الطرف الآخر باهتمام؟»", MINT_SOFT, MINT),
    ]
    for i, (st_t, st_def, st_ex, bgc, lnc) in enumerate(styles_data):
        sx = 0.45 + (2 - i) * 4.22
        card_s = El("box", sx, 3.78, 4.0, 1.85, fill=bgc, line=lnc, line_w=2.2, shadow=True,
                    text=f"{st_t}\n\n«{st_def}»\n(انقري لمثال تطبيقي 🎙️)", size=14.5, bold=True, color=INK, align="c")
        ex_s = El("box", sx, 5.72, 4.0, 1.22, fill=WHITE, line=lnc, line_w=2, shadow=True,
                  text=st_ex, size=13, bold=True, color=SLATE, align="r")
        els.extend([card_s, ex_s])
        tl.append(Fx(card_s, "float", "click"))
        tl.append(Fx(ex_s, "appear", "click"))
        trigs.append((card_s, [Fx(card_s, "pulse", "click"), Fx(ex_s, "zoom", "with", snd="chime")]))
    add(BG_ROSE, "peel", els, tl, trigs,
        "تحقيق الهدف (٤) — مخطط الكتاب ص ٢٤٧ حرفياً مع صورة الأساليب الثلاثة وأمثلة تفاعلية بالنقر.")

    # ------------------------------------------------------------------
    # شريحة 23: لعبة رادار أساليب الحوار التفاعلية
    # ------------------------------------------------------------------
    els = make_chrome(2, "🎯 اللعبة (٣): رادار كاشف أساليب الحوار!", "🎮 البند ١٤: تطبيق الأساليب باللعب", "١.٥ د")
    tl, trigs = [], []
    radar_qs = [
        ("١) «تخيّلي بستاناً تتنوع أزهاره فيزداد جمالاً؛ وكذلك تنوع آرائنا بأدب يثري حوارنا!»", "وصفي", ["وصفي 📖", "استنتاجي 💡", "استفهامي ❓"], 0),
        ("٢) «عرضت المعلمة إحصائية تفوق الفرق المتحاورة بهدوء... ثم تركت للطالبات اكتشاف السر!»", "استنتاجي", ["وصفي 📖", "استنتاجي 💡", "استفهامي ❓"], 1),
        ("٣) «هل نبدأ نقاشنا بتحديد الأصل والهدف أولاً، أم ننشغل بالفروع الصغيرة؟»", "استفهامي", ["وصفي 📖", "استنتاجي 💡", "استفهامي ❓"], 2),
    ]
    for r_i, (rq_txt, ans_nm, opts, corr_i) in enumerate(radar_qs):
        ry = 1.48 + r_i * 1.82
        q_el = El("box", 5.25, ry, 7.65, 1.52, fill=WHITE, line=VIOLET_LINE, line_w=2, shadow=True,
                  text=rq_txt, size=14.5, bold=True, color=INK, align="r")
        els.append(q_el)
        tl.append(Fx(q_el, "fly_r", "auto" if r_i == 0 else "after"))
        for o_i, opt_label in enumerate(opts):
            ox = 0.45 + (2 - o_i) * 1.56
            btn_o = El("box", ox, ry + 0.15, 1.48, 0.65, fill=VIOLET_SOFT, line=VIOLET_MID, shadow=True,
                       text=opt_label, size=12.5, bold=True, color=VIOLET_DARK, align="c")
            els.append(btn_o)
            tl.append(Fx(btn_o, "float", "with"))
            if o_i == corr_i:
                ok_tag = El("box", 0.45, ry + 0.90, 4.6, 0.52, fill=GREEN_SOFT, line=GREEN_OK,
                            text=f"✔ رائع! أسلوب {ans_nm}", size=13, bold=True, color=MINT_DARK, align="c")
                els.append(ok_tag)
                tl.append(Fx(ok_tag, "appear", "click"))
                trigs.append((btn_o, [Fx(btn_o, "tint_g", "click"), Fx(ok_tag, "zoom", "with", snd="chime")]))
            else:
                trigs.append((btn_o, [Fx(btn_o, "tint_r", "click"), Fx(btn_o, "teeter", "with", snd="try")]))
    add(BG_MINTY, "fade", els, tl, trigs,
        "تحدي رادار الأساليب: تنقر الطالبة على نوع الأسلوب مباشرة على السبورة الذكية.")

    # ------------------------------------------------------------------
    # شريحة 24: ربط برؤية المملكة 2030 (نموذج الربع الخالي المعتمد حرفياً!)
    # ------------------------------------------------------------------
    els, tl, trigs = [], [], []
    # شريط المراحل في الأعلى
    w = SW / 5
    for i, (nm, tm) in enumerate(PHASES):
        active = (i == 2)
        els.append(El("box", SW - (i + 1) * w, 0, w, 0.36, shape="rect",
                      fill=GOLD if active else (BERRY if i % 2 == 0 else VIOLET), line=WHITE, line_w=0.8,
                      text=f"{nm} ({tm})" if active else nm, size=11, bold=True, color=INK if active else WHITE, align="c"))
    bg_pic = El("img", 0, 0.36, SW, SH - 0.36, img="vision2030-dialogue.jpg")
    green_pill = El("box", 6.25, 0.58, 6.68, 0.65, fill=GREEN_OK, line=WHITE, line_w=2, shadow=True,
                    text="🇸🇦 ربط برؤية ٢٠٣٠: مركز الملك عبدالعزيز للتواصل الحضاري — مجتمع حيوي",
                    size=14.5, bold=True, color=WHITE, align="c")
    logo_card = El("box", 0.45, 0.55, 2.25, 1.25, fill=WHITE, line=GOLD, shadow=True)
    logo_img = El("img", 0.62, 0.65, 1.9, 1.05, img="vision2030-logo.png", contain=True)
    bottom_bar = El("box", 0, 5.28, SW, 2.22, shape="rect", fill="064E3B", alpha=88, line=GOLD, line_w=2,
                    paras=[
                        [("ترتبط آداب الحوار وأساليبه ببناء مجتمع متسامح ومتلاحم يحترم التنوع ويقدّم الحجة الراقية.", True)],
                        [("🌟 برنامج «مجتمع حيوي» · مبادرات مركز الملك عبدالعزيز للتواصل الحضاري وتمكين الشباب", True)],
                        [("نفخر بوطننا الذي جعل الحوار الراقي والتعايش والتواصل الحضاري رسالةً سعوديةً مشرقةً للعالم!", True)],
                    ],
                    size=17, color=WHITE, align="c")
    els.extend([bg_pic, green_pill, logo_card, logo_img, bottom_bar])
    tl.extend([Fx(green_pill, "fly_r", "auto"), Fx(logo_card, "zoom", "with"), Fx(logo_img, "zoom", "with"), Fx(bottom_bar, "float", "click")])
    add("064E3B", "curl", els, tl, trigs,
        "شريحة ربط الرؤية الإلزامية (نموذج الربع الخالي ش٢٤): شعار رؤية ٢٠٣٠ في لوحة بيضاء أعلى اليسار، ملصق أخضر أعلى اليمين، وشريط سفلي بثلاثة أسطر يربط آداب الحوار بمركز الملك عبدالعزيز للتواصل الحضاري وبرنامج مجتمع حيوي.")

    # ------------------------------------------------------------------
    # شريحة 25: مهارة الحساب والأرقام (البند 9 الإلزامي)
    # ------------------------------------------------------------------
    els = make_chrome(2, "📊 استطلاع «بصمة حوار» الرقمي — احسبي واستنتجي!", "🔢 البند ٩: تنمية مهارة الحساب والأرقام", "١ د")
    tl, trigs = [], []
    intro_m = El("box", 0.5, 1.45, 12.3, 0.95, fill=GOLD_SOFT, line=GOLD, line_w=2, shadow=True,
                 text="أجرت المذيعة ليان تصويتاً على (٣٠ طالبة) في الصف الأول المتوسط حول أكثر أسلوب حواري يفضّلنه في الإذاعة الصباحية:",
                 size=16, bold=True, color=GOLD_DARK, align="r")
    s_b1 = El("box", 8.85, 2.58, 3.95, 1.35, fill=BERRY_SOFT, line=BERRY_MID, line_w=2, shadow=True,
              text="١٥ طالبة\nالأسلوب الوصفي 📖", size=19, bold=True, color=BERRY_DARK, align="c")
    s_b2 = El("box", 4.68, 2.58, 3.95, 1.35, fill=VIOLET_SOFT, line=VIOLET_MID, line_w=2, shadow=True,
              text="٩ طالبات\nالأسلوب الاستفهامي ❓", size=19, bold=True, color=VIOLET_DARK, align="c")
    s_b3 = El("box", 0.5, 2.58, 3.95, 1.35, fill=MINT_SOFT, line=MINT, line_w=2, shadow=True,
              text="؟ طالبات\nالأسلوب الاستنتاجي 💡", size=19, bold=True, color=MINT_DARK, align="c")
    q_m = El("box", 0.5, 4.12, 12.3, 0.68, fill=WHITE, line=VIOLET_LINE,
             text="🧮 احسبي ذهنياً: كم عدد طالبات «الأسلوب الاستنتاجي»؟ وما النسبة المئوية لـ «الأسلوب الوصفي» من الـ ٣٠ طالبة؟",
             size=15.5, bold=True, color=INK, align="c")
    m_c = El("box", 8.85, 4.95, 3.95, 0.82, fill=WHITE, line=MINT, line_w=2, shadow=True,
             text="٦ طالبات · ونسبة الوصفي ٥٠٪", size=15.5, bold=True, color=INK, align="c")
    m_w1 = El("box", 4.68, 4.95, 3.95, 0.82, fill=WHITE, line=MINT, line_w=2, shadow=True,
              text="١٠ طالبات · ونسبة الوصفي ٢٥٪", size=15.5, bold=True, color=INK, align="c")
    m_w2 = El("box", 0.5, 4.95, 3.95, 0.82, fill=WHITE, line=MINT, line_w=2, shadow=True,
              text="٤ طالبات · ونسبة الوصفي ٧٥٪", size=15.5, bold=True, color=INK, align="c")
    m_ans = El("box", 0.5, 5.95, 12.3, 0.92, fill=GREEN_SOFT, line=GREEN_OK, line_w=2.2, shadow=True,
               text="✔ حساب مبدع! ٣٠ − (١٥ + ٩) = ٦ طالبات للاستنتاجي · وبما أن ١٥ نصف الـ ٣٠ فنسبة الوصفي = ٥٠٪ تماماً!",
               size=16, bold=True, color=MINT_DARK, align="c")
    els.extend([intro_m, s_b1, s_b2, s_b3, q_m, m_c, m_w1, m_w2, m_ans])
    tl.extend([Fx(intro_m, "float", "auto"), Fx(s_b1, "zoom", "after"), Fx(s_b2, "zoom", "after"), Fx(s_b3, "zoom", "after"),
               Fx(q_m, "float", "after"), Fx(m_c, "float", "after"), Fx(m_w1, "float", "with"), Fx(m_w2, "float", "with"),
               Fx(m_ans, "appear", "click")])
    trigs.append((m_c, [Fx(m_c, "tint_g", "click"), Fx(m_ans, "zoom", "with", snd="chime")]))
    trigs.append((m_w1, [Fx(m_w1, "tint_r", "click"), Fx(m_w1, "teeter", "with", snd="try")]))
    trigs.append((m_w2, [Fx(m_w2, "tint_r", "click"), Fx(m_w2, "teeter", "with", snd="try")]))
    add(BG_LAV, "wipe", els, tl, trigs,
        "البند ٩ (مهارة الحساب والأرقام): طرح، جمع، ونسبة مئوية في سياق الدرس الفعلي.")

    # ------------------------------------------------------------------
    # شريحة 26: نشاط الذكاء الاصطناعي (تشغّله المعلمة من جهازها)
    # ------------------------------------------------------------------
    els = make_chrome(2, "🤖 نشاط الذكاء الاصطناعي: المحلل الذكي يختبر فطنتكِ!", "👩‍🏫 تشغّله المعلمة من جهازها (البند ٧)", "١ د", dark=True)
    tl, trigs = [], []
    safety = El("box", 0.5, 1.38, 12.3, 0.62, fill=GOLD, line=WHITE, shadow=True,
                text="🛡️ تنبيه الأمان الرقمي: أداة الذكاء الاصطناعي تُشغَّل بإشراف المعلمة ومن جهازها فقط.",
                size=14, bold=True, color=INK, align="c")
    c1 = El("box", 0.5, 2.15, 12.3, 0.78, fill="3B0764", line=VIOLET_LINE,
            text="🔹 الدليل الأول (انقري للدليل التالي): أنا بوصلة تحمي المحاور من الغرور والعناد أثناء النقاش.",
            size=16, bold=True, color=WHITE, align="r")
    c2 = El("box", 0.5, 3.05, 12.3, 0.78, fill="3B0764", line=VIOLET_LINE,
            text="🔹 الدليل الثاني: معي لا يهمّ مَن الفائز في الحوار، بل يهمّ أين الصواب والدليل!",
            size=16, bold=True, color=GOLD_LIGHT, align="r")
    c3 = El("box", 0.5, 3.95, 12.3, 0.78, fill="3B0764", line=GOLD,
            text="🔹 الدليل الثالث: عرّفني كتابكِ (ص ٢٤٦) بأن تكون «الحقيقة هي الهدف، فليس المقصود الانتصار للنفس»!",
            size=16, bold=True, color=MINT_LINE, align="r")

    ai_w1 = El("box", 8.85, 4.92, 3.95, 0.82, fill=WHITE, line=GOLD, text="الأسلوب الوصفي", size=16, bold=True, color=INK, align="c")
    ai_c  = El("box", 4.68, 4.92, 3.95, 0.82, fill=WHITE, line=GOLD, text="الموضوعية ⚖️", size=16, bold=True, color=INK, align="c")
    ai_w2 = El("box", 0.5,  4.92, 3.95, 0.82, fill=WHITE, line=GOLD, text="اعتدال الصوت", size=16, bold=True, color=INK, align="c")
    ai_ans = El("box", 0.5, 5.92, 12.3, 0.95, fill=MINT_DARK, line=GOLD_LIGHT, line_w=2,
                text="🤖 تحليل الذكاء الاصطناعي: إجابة دقيقة ١٠٠٪! إنها (الموضوعية) التي تجعل الوصول إلى الحقيقة غايتنا الأسمى!",
                size=16, bold=True, color=WHITE, align="c")
    els.extend([safety, c1, c2, c3, ai_w1, ai_c, ai_w2, ai_ans])
    tl.extend([Fx(safety, "fade", "auto"), Fx(c1, "fly_r", "click"), Fx(c2, "fly_r", "click"), Fx(c3, "fly_r", "click"),
               Fx(ai_w1, "float", "after"), Fx(ai_c, "float", "with"), Fx(ai_w2, "float", "with"), Fx(ai_ans, "appear", "click")])
    trigs.append((ai_c, [Fx(ai_c, "tint_g", "click"), Fx(ai_ans, "zoom", "with", snd="chime")]))
    trigs.append((ai_w1, [Fx(ai_w1, "tint_r", "click"), Fx(ai_w1, "teeter", "with", snd="try")]))
    trigs.append((ai_w2, [Fx(ai_w2, "tint_r", "click"), Fx(ai_w2, "teeter", "with", snd="try")]))
    add("1E1B4B", "fade", els, tl, trigs,
        "البند ٧ + أمان الخصوصية: تشغّل المعلمة النشاط من جهازها وتكشف الأدلة الثلاثة بالنقر.")

    # ------------------------------------------------------------------
    # شريحة 27: تفكير إبداعي وعليا — «السؤال المعكوس» و«ماذا لو؟»
    # ------------------------------------------------------------------
    els = make_chrome(2, "🔄 قمة التفكير الإبداعي: «السؤال المعكوس» و«ماذا لو؟»", "🧠 البند ١٠: مهارات التفكير العليا", "١ د")
    tl, trigs = [], []
    rq_box = El("box", 6.75, 1.5, 6.1, 2.75, fill=VIOLET_SOFT, line=VIOLET_MID, line_w=2.2, shadow=True,
                text="🔄 ١. استراتيجية «السؤال المعكوس»:\n\nالإجابة هي: «الأصول ثم الفروع».\nابتكري يا مبدعة سؤالين مختلفين تكون هذه إجابتهما!\n\n👆 (انقري على البطاقة لأمثلة ملهمة)",
                size=16.5, bold=True, color=VIOLET_DARK, align="r")
    rq_ans = El("box", 6.75, 4.45, 6.1, 2.25, fill=GREEN_SOFT, line=GREEN_OK, line_w=2, shadow=True,
                text="✨ أمثلة لأسئلتكنّ المبدعة:\n• بمَ يبدأ المحاور الحكيم عند تطبيق مبدأ التدرج؟\n• ما الترتيب الذي يمنح النفس قبولاً للأفكار المطروحة؟",
                size=15.5, bold=True, color=MINT_DARK, align="r")

    wi_box = El("box", 0.45, 1.5, 6.05, 2.75, fill=BERRY_SOFT, line=BERRY_MID, line_w=2.2, shadow=True,
                text="💭 ٢. تفكير ناقد «ماذا لو؟»:\n\nماذا لو غاب أدبا «الصدق والدليل» و«الأمانة في نقل الأفكار» عن حوارات الناس في وسائل الاتصال؟\n\n👆 (انقري على البطاقة للخلاصة)",
                size=16.5, bold=True, color=BERRY_DARK, align="r")
    wi_ans = El("box", 0.45, 4.45, 6.05, 2.25, fill=GREEN_SOFT, line=GREEN_OK, line_w=2, shadow=True,
                text="✨ لانتشرت الشائعات وسوء الفهم وضاعت الثقة وتفككت العلاقات؛ فآداب الحوار صمّام أمان المجتمع!",
                size=15.5, bold=True, color=MINT_DARK, align="r")
    els.extend([rq_box, wi_box, rq_ans, wi_ans])
    tl.extend([Fx(rq_box, "fly_r", "auto"), Fx(wi_box, "fly_l", "after"), Fx(rq_ans, "appear", "click"), Fx(wi_ans, "appear", "click")])
    trigs.append((rq_box, [Fx(rq_box, "pulse", "click"), Fx(rq_ans, "zoom", "with", snd="chime")]))
    trigs.append((wi_box, [Fx(wi_box, "pulse", "click"), Fx(wi_ans, "zoom", "with", snd="chime")]))
    add(BG_ROSE, "split", els, tl, trigs,
        "البند ١٠: تنمية الطلاقة الفكرية والتفكير التوقعي الناقد قبل الانتقال لورش التمايز.")

    # ------------------------------------------------------------------
    # شريحة 28: سلم تقدير العمل التعاوني (Rubric) قبل المجموعات
    # ------------------------------------------------------------------
    els = make_chrome(3, "📏 سلم تقدير العمل التعاوني (Rubric) قبل بدء الورش", "🤝 البند ١١ و١٦: معايير تقويم المجموعات", "١ د")
    tl, trigs = [], []
    rubrics = [
        ("🌟 مستوى ٤ (متألقة)", "مشاركة جميع العضوات بفاعلية، التزام تام بالأدوار والهدوء والوقت، وإجابة متقنة ومبتكرة.", GREEN_SOFT, GREEN_OK),
        ("✨ مستوى ٣ (متقنة)", "تعاون معظم العضوات، إجابة صحيحة مع التزام جيد بالوقت وآداب الحوار.", MINT_SOFT, MINT),
        ("🌱 مستوى ٢ (نامية)", "مشاركة بعض العضوات وتحتاج المجموعة لتذكير بتوزيع الأدوار أو إدارة الوقت.", GOLD_SOFT, GOLD),
        ("🤝 مستوى ١ (بحاجة لدعم)", "عمل فردي دون تشاور أو عدم إتمام المهمة في الوقت المحدد.", RED_SOFT, RED_ERR),
    ]
    for i, (r_hd, r_bd, bgc, lnc) in enumerate(rubrics):
        rx = 0.45 + (3 - i) * 3.15
        r_el = El("box", rx, 1.65, 2.98, 4.95, fill=bgc, line=lnc, line_w=2.5, shadow=True,
                  text=f"{r_hd}\n\n{r_bd}", size=16, bold=True, color=INK, align="c")
        els.append(r_el)
        tl.append(Fx(r_el, "float", "auto" if i == 0 else "after"))
    add(BG_MINTY, "push", els, tl, trigs,
        "ثابت إلزامي من تصحيحات المعلمة: عرض سلم تقدير العمل التعاوني بوضوح قبل انطلاق المجموعات.")

    # ------------------------------------------------------------------
    # شريحة 29: ورش إنتاج «بصمة حوار» الأربع (التمايز حسب الأنماط + مؤقت 5 دقائق)
    # ------------------------------------------------------------------
    els = make_chrome(3, "🎙️ ورش التمايز الأربع (مهمة واحدة مركّزة لكل فريق — ٥ د)", "🎨 البند ٦: استراتيجيات تراعي الفروق والأنماط", "٥ د")
    tl, trigs = [], []
    groups = [
        ("🎧 ١. استوديو المذيعات (سمعي)",
         "اقرأن حوار سلمى وهند القصير في الورقة، ثم أجبن عن الأسئلة الثلاثة حول الأدب والأسلوب المستخدم.", BERRY_SOFT, BERRY_MID),
        ("🎨 ٢. عدسة المصممات (بصري + جمل مساعدة)",
         "صنّفن البطاقات الست في عمودين: (آداب وأخلاق الحوار) و(أساليب الحوار الثلاثة).\n💡 مساعدة: الأساليب ٣ فقط (وصفي، استنتاجي، استفهامي)!", MINT_SOFT, MINT),
        ("✍️ ٣. منبر الكاتبات (كتابي / لغوي)",
         "اكتبن لافتة مدرسية من ٣ أسطر بعنوان «حواري يعكس رقيّي» تتضمن أدبين من آداب الحوار وأحد أساليبه.", VIOLET_SOFT, VIOLET_MID),
        ("🎭 ٤. مسرح المحاوِرات (حركي / تمثيل)",
         "مثّلن مشهداً من دقيقة: لقطة خاطئة (صوت مرتفع وحكم مسبق) ثم إعادة تمثيلها بالتواضع والدليل!", GOLD_SOFT, GOLD),
    ]
    for i, (gt, gd, bgc, lnc) in enumerate(groups):
        gx = 6.75 if i % 2 == 0 else 0.45
        gy = 1.42 + (i // 2) * 2.22
        g_el = El("box", gx, gy, 6.15, 2.05, fill=bgc, line=lnc, line_w=2.2, shadow=True,
                  text=f"{gt}\n{gd}", size=14.5, bold=True, color=INK, align="r")
        els.append(g_el)
        tl.append(Fx(g_el, "float", "auto" if i == 0 else "after"))

    done5 = add_timer_bar(els, trigs, 0.45, 6.02, 12.45, 300, "⏱️ ابدئي مؤقت ٥ دقائق 🔔")
    tl.append(Fx(done5, "appear", "click"))
    add(BG_LAV, "fade", els, tl, trigs,
        "البند ٦: المجموعات الأربع مسماة باسم النشاط الإذاعي فقط أمام الطالبات (المستويات في خطة المعلمة فقط)، ومهمة واحدة بسيطة وواضحة لكل نمط مع مؤقت ٥ دقائق بصوت جرس.")

    # ------------------------------------------------------------------
    # شريحة 30: عرض نواتج المجموعات ومفتاح التقويم التفاعلي
    # ------------------------------------------------------------------
    els = make_chrome(3, "🌟 حصاد ورش «بصمة حوار» وتقويم المجموعات", "✅ البند ١٦ و١٧: تقويم متمايز وتغذية راجعة", "٢ د")
    tl, trigs = [], []
    g_keys = [
        ("🎧 مفتاح «استوديو المذيعات» (انقري للكشف)", "✔ سلمى طبّقت: الأسلوب الاستفهامي + التدرج (البدء بالأصل) · هند طبّقت: حسن الاستماع + الدليل!"),
        ("🎨 مفتاح «عدسة المصممات» (انقري للكشف)", "✔ الآداب: (اعتدال الصوت، التواضع، الصدق والدليل) · الأساليب: (سرد القصص، طرح الأسئلة، ترك الاستنتاج)."),
        ("✍️ معيار «منبر الكاتبات» (انقري للكشف)", "✔ وضوح العبارة، سلامة اللغة، وتضمين أدبين من آداب الحوار مع توظيف أسلوب حواري مناسب."),
        ("🎭 معيار «مسرح المحاوِرات» (انقري للكشف)", "✔ إبراز الفرق الأدائي الواضح بين نفور الصوت المرتفع وقبول الحوار المتواضع المدعوم بالدليل!"),
    ]
    for i, (kt, ka) in enumerate(g_keys):
        ky = 1.45 + i * 1.35
        k_btn = El("box", 8.25, ky, 4.65, 1.15, fill=VIOLET, line=VIOLET_DARK, shadow=True,
                   text=kt, size=14.5, bold=True, color=WHITE, align="c")
        k_ans = El("box", 0.45, ky, 7.6, 1.15, fill=GREEN_SOFT, line=GREEN_OK, line_w=2, shadow=True,
                   text=ka, size=14, bold=True, color=MINT_DARK, align="r")
        els.extend([k_btn, k_ans])
        tl.append(Fx(k_btn, "fly_r", "auto" if i == 0 else "after"))
        tl.append(Fx(k_ans, "appear", "click"))
        trigs.append((k_btn, [Fx(k_btn, "pulse", "click"), Fx(k_ans, "wipeL", "with", snd="chime")]))
    add(BG_ROSE, "wipe", els, tl, trigs,
        "تعرض كل مجموعة منتجها وتنقر المعلمة على اسم المجموعة لإظهار التغذية الراجعة الفورية.")

    # ------------------------------------------------------------------
    # شريحة 31: حل تقويم الكتاب المدرسي ص 248 (السؤال 1 + السؤال 3)
    # ------------------------------------------------------------------
    els = make_chrome(4, "📖 تقويم الدرس الرابع والثلاثين — كتاب الطالبة ص ٢٤٨ (س١ + س٣)", "📝 حل أنشطة الكتاب بالنقر", "١.٥ د")
    tl, trigs = [], []
    els.append(El("img", 0.45, 1.45, 3.65, 5.35, img="book-p248.png", contain=True))
    bq1 = El("box", 4.3, 1.45, 8.6, 1.15, fill=BERRY_SOFT, line=BERRY_MID, line_w=2, shadow=True,
             text="س١ (ص ٢٤٨): ما أبرز آداب الحوار؟ (اذكري أربعة منها ثم انقري للتحقق 👆)",
             size=16.5, bold=True, color=BERRY_DARK, align="r")
    ba1 = El("box", 4.3, 2.7, 8.6, 1.22, fill=GREEN_SOFT, line=GREEN_OK, line_w=2, shadow=True,
             text="✔ ١- العِلْم · ٢- التدرج والبدء بالأهم · ٣- الصدق والدليل · ٤- الموضوعية\n(ومنها أيضاً: ٥- الوضوح · ٦- التزام أخلاق الحوار).",
             size=15.5, bold=True, color=MINT_DARK, align="r")

    bq3 = El("box", 4.3, 4.12, 8.6, 1.15, fill=VIOLET_SOFT, line=VIOLET_MID, line_w=2, shadow=True,
             text="س٣ (ص ٢٤٨): كيف يكون التواضع بالقول والفعل مفيداً للحوار في رأيكِ؟ (انقري للتحقق 👆)",
             size=16, bold=True, color=VIOLET_DARK, align="r")
    ba3 = El("box", 4.3, 5.38, 8.6, 1.42, fill=GREEN_SOFT, line=GREEN_OK, line_w=2, shadow=True,
             text="✔ يكسر حواجز العناد والتعصب، ويكسب محبة الطرف الآخر واحترامه (بانتقاء الألفاظ المهذبة، وخفض الصوت، والابتسامة، وحسن الاستماع) فتتهيأ القلوب لقبول الحق!",
             size=14.5, bold=True, color=MINT_DARK, align="r")
    els.extend([bq1, ba1, bq3, ba3])
    tl.extend([Fx(bq1, "fly_r", "auto"), Fx(bq3, "fly_r", "after"), Fx(ba1, "appear", "click"), Fx(ba3, "appear", "click")])
    trigs.append((bq1, [Fx(bq1, "pulse", "click"), Fx(ba1, "zoom", "with", snd="chime")]))
    trigs.append((bq3, [Fx(bq3, "pulse", "click"), Fx(ba3, "zoom", "with", snd="chime")]))
    add(BG_LAV, "fade", els, tl, trigs,
        "حل السؤالين الأول والثالث من تقويم الكتاب ص ٢٤٨ بدقة تامة بعد محاولة الطالبات.")

    # ------------------------------------------------------------------
    # شريحة 32: حل تقويم الكتاب ص 248 (السؤال 2: صح وخطأ أ - هـ بالكامل تفاعلياً!)
    # ------------------------------------------------------------------
    els = make_chrome(4, "📖 تقويم الكتاب ص ٢٤٨ — س٢: ضعي علامة (✓) أو (✗)", "✅ تحقق فوري بالنقر على كل فقرة", "١.٥ د")
    tl, trigs = [], []
    tf_items = [
        ("أ- من أخلاقيات الحوار احترام الطرف الآخر.", "✔ ( ✓ ) عبارة صحيحة", GREEN_SOFT, GREEN_OK),
        ("ب- من آداب الحوار إصدار حكم مسبق قبل الحوار.", "✘ ( ✗ ) خطأ — ينافي الموضوعية", RED_SOFT, RED_ERR),
        ("ج- رفع الصوت في أثناء الحوار يقنع الآخرين.", "✘ ( ✗ ) خطأ — اعتدال الصوت والدليل هما المقنعان", RED_SOFT, RED_ERR),
        ("د- الإقناع بالدليل غير مهم في الحوار.", "✘ ( ✗ ) خطأ — الدليل ركيزة المحاور الناجح", RED_SOFT, RED_ERR),
        ("هـ- الابتسامة تساعد على قبول الرأي في الحوار.", "✔ ( ✓ ) عبارة صحيحة", GREEN_SOFT, GREEN_OK),
    ]
    for i, (st_txt, ans_txt, bgc, lnc) in enumerate(tf_items):
        ty = 1.42 + i * 1.08
        st_el = El("box", 5.05, ty, 7.85, 0.92, fill=WHITE, line=VIOLET_LINE, line_w=2, shadow=True,
                   text=st_txt + "   (انقري للكشف 👆)", size=15.5, bold=True, color=INK, align="r")
        an_el = El("box", 0.45, ty, 4.4, 0.92, fill=bgc, line=lnc, line_w=2.2, shadow=True,
                   text=ans_txt, size=14.5, bold=True, color=INK, align="c")
        els.extend([st_el, an_el])
        tl.append(Fx(st_el, "fly_r", "auto" if i == 0 else "after"))
        tl.append(Fx(an_el, "appear", "click"))
        trigs.append((st_el, [Fx(st_el, "pulse", "click"), Fx(an_el, "zoom", "with", snd="chime")]))
    add(BG_MINTY, "push", els, tl, trigs,
        "مراجعة الفقرات الخمس (أ، ب، ج، د، هـ) من السؤال الثاني ص ٢٤٨ حرفياً وتصويب الخطأ شفهياً مع الطالبات.")

    # ------------------------------------------------------------------
    # شريحة 33: مسابقة «المايك الذهبي» الختامية — الأسئلة (1، 2، 3) على الأهداف!
    # ------------------------------------------------------------------
    els = make_chrome(4, "🏆 مسابقة «المايك الذهبي» الختامية — الجولة الأولى (الأهداف ١–٣)", "🎯 البند ١٥: تقويم ختامي يقيس الأهداف نفسها", "١.٥ د", dark=True)
    tl, trigs = [], []
    quiz1 = [
        ("س١: قراءة الطالبة عن موضوع الندوة وتعرّفها على مكانة ضيفتها العلمية يحقق:",
         "🎯 يقيس الهدف (١): توضيح العلم ونوعيه",
         ["العلم بنوعيه ✔", "الأسلوب الاستفهامي", "الحكم المسبق"], 0),
        ("س٢: البدء بالأصول ثم الفروع مع الدليل وجعل الحقيقة هدفاً يجمع بين:",
         "🎯 يقيس الهدف (٢): استنتاج أثر التدرج والدليل والموضوعية",
         ["الانتصار للنفس", "التدرج والصدق والموضوعية ✔", "الغموض والتعصب"], 1),
        ("س٣: أي ممارسة مما يلي تخالف «أخلاق الحوار الخمسة» في الدرس؟",
         "🎯 يقيس الهدف (٣): تصنيف أخلاق الحوار الخمسة",
         ["التواضع وحسن الاستماع", "الأمانة واعتدال الصوت", "رفع الصوت والتعصب للرأي ✔"], 2),
    ]
    for qi, (qt, gl, opts, ci) in enumerate(quiz1):
        qy = 1.42 + qi * 1.82
        q_card = El("box", 5.55, qy, 7.35, 1.55, fill="3B0764", line=GOLD, line_w=1.8, shadow=True,
                    text=f"{qt}\n({gl})", size=14, bold=True, color=WHITE, align="r")
        els.append(q_card)
        tl.append(Fx(q_card, "fly_r", "auto" if qi == 0 else "after"))
        for oi, op in enumerate(opts):
            clean_op = op.replace(" ✔", "")
            ox = 0.45 + (2 - oi) * 1.68
            ob = El("box", ox, qy + 0.12, 1.6, 1.28, fill=WHITE, line=VIOLET_LINE, shadow=True,
                    text=clean_op, size=12.5, bold=True, color=INK, align="c")
            els.append(ob)
            tl.append(Fx(ob, "float", "with"))
            if oi == ci:
                trigs.append((ob, [Fx(ob, "tint_g", "click"), Fx(ob, "pulse", "with", snd="chime")]))
            else:
                trigs.append((ob, [Fx(ob, "tint_r", "click"), Fx(ob, "teeter", "with", snd="try")]))
    add("1E1B4B", "fade", els, tl, trigs,
        "القاعدة الإلزامية للمنهجية: التقويم الختامي يقيس الأهداف نفسها بالضبط مع كتابة الهدف تحت كل سؤال.")

    # ------------------------------------------------------------------
    # شريحة 34: مسابقة «المايك الذهبي» الختامية — الجولة الثانية (الهدف 4 + الهدف القيمي)
    # ------------------------------------------------------------------
    els = make_chrome(4, "🏆 مسابقة «المايك الذهبي» — الجولة الحاسمة (الهدف ٤ + القيمي)", "🏅 تتويج نجمات الاستوديو", "١ د", dark=True)
    tl, trigs = [], []
    quiz2 = [
        ("س٤: عرض القضية لإثارة الانتباه وترك الاستنتاج للطرف الآخر هو تعريف:",
         "🎯 يقيس الهدف (٤): المقارنة بين أساليب الحوار الثلاثة",
         ["الأسلوب الاستنتاجي", "الأسلوب الوصفي", "الأسلوب الاستفهامي"], 0),
        ("س٥ (تفكير ناقد): ما رأيكِ في مقولة: «التواضع وخفض الصوت يضعفان موقف المحاور»؟",
         "💚 يقيس الهدف القيمي + التفكير الناقد",
         ["مقولة صحيحة دائماً", "خاطئة؛ التواضع يكسب الاحترام ويفتح القلوب للحق", "لا علاقة للأخلاق بالإقناع"], 1),
    ]
    for qi, (qt, gl, opts, ci) in enumerate(quiz2):
        qy = 1.48 + qi * 2.05
        q_card = El("box", 5.8, qy, 7.1, 1.75, fill="500724", line=GOLD, line_w=2, shadow=True,
                    text=f"{qt}\n({gl})", size=14.5, bold=True, color=WHITE, align="r")
        els.append(q_card)
        tl.append(Fx(q_card, "fly_r", "auto" if qi == 0 else "after"))
        for oi, op in enumerate(opts):
            ox = 0.45 + (2 - oi) * 1.75
            ob = El("box", ox, qy + 0.12, 1.68, 1.5, fill=WHITE, line=GOLD, shadow=True,
                    text=op, size=12.5, bold=True, color=INK, align="c")
            els.append(ob)
            tl.append(Fx(ob, "float", "with"))
            if oi == ci:
                trigs.append((ob, [Fx(ob, "tint_g", "click"), Fx(ob, "pulse", "with", snd="bell")]))
            else:
                trigs.append((ob, [Fx(ob, "tint_r", "click"), Fx(ob, "teeter", "with", snd="try")]))

    win_banner = El("box", 1.5, 5.75, 10.3, 1.05, fill=GOLD, line=WHITE, line_w=2.5, shadow=True,
                    text="🎉 مبارك لنجمات أول متوسط الفوز بالمايك الذهبي وتحقيق جميع أهداف الدرس بإتقان! 🏆🎙️",
                    size=17.5, bold=True, color=INK, align="c")
    els.append(win_banner)
    tl.append(Fx(win_banner, "zoom", "click", snd="bell"))
    add("2E1065", "curl", els, tl, trigs,
        "استكمال قياس الهدف الرابع والهدف القيمي، ثم النقر لإعلان التتويج بالمايك الذهبي.")

    # ------------------------------------------------------------------
    # شريحة 35: إتمام KWL + منبر الغلق المدمج (3 في 1) + تذكرة الخروج
    # ------------------------------------------------------------------
    els = make_chrome(4, "🎟️ الغلق التشاركي وتذكرة عبور استوديو «بصمة حوار»", "💌 البند ١٥ و١٧: بطاقة الخروج بتعليق مكتوب", "١.٥ د")
    tl, trigs = [], []
    kwl_l = El("box", 6.8, 1.45, 6.1, 2.35, fill=VIOLET_SOFT, line=VIOLET_MID, line_w=2, shadow=True,
               text="🌟 إتمام جدول (KWL) — ماذا تعلّمتُ اليوم؟\n• آداب الحوار الـ ٦ (العلم، التدرج، الصدق والدليل، الموضوعية، الوضوح، الأخلاق).\n• أساليب الحوار الـ ٣ (الوصفي، الاستنتاجي، الاستفهامي).",
               size=14.5, bold=True, color=VIOLET_DARK, align="r")
    ask_3 = El("box", 0.45, 1.45, 6.1, 2.35, fill=MINT_SOFT, line=MINT, line_w=2, shadow=True,
               text="🎤 منبر الغلق المدمج (٣ في ١):\n👭 اسألي زميلتكِ: أي أسلوب حواري ستجربينه اليوم؟\n🏫 اسألي فصلكِ: ما الخلق الذي نتعاهد عليه دائماً؟\n👩‍🏫 اسألي معلمتكِ: هل لديكِ أي استفسار قبل الختام؟",
               size=14.5, bold=True, color=MINT_DARK, align="r")
    exit_t = El("box", 0.45, 4.05, 12.45, 2.75, fill=BERRY_SOFT, line=BERRY_MID, line_w=2.5, dash=True, shadow=True,
                text="🎟️ تذكرة الخروج (اكتبيها في بطاقتكِ الموزعة):\n"
                     "❓ السؤال الختامي الصريح: اذكري أدبين من آداب الحوار وأسلوباً واحداً ستطبّقينه في حواركِ القادم، ولماذا؟\n"
                     "💡 جملة مساعدة: «سأحرص في حواري على ............ و............، وسأستخدم الأسلوب الـ............ لأنه ............»\n"
                     "📌 تُجمع البطاقات الآن لتكتب لكنّ المعلمة تعليقاً تشجيعياً وتعيدها في الحصة القادمة بإذن الله!",
                size=15.5, bold=True, color=BERRY_DARK, align="r")
    els.extend([kwl_l, ask_3, exit_t])
    tl.extend([Fx(kwl_l, "fly_r", "auto"), Fx(ask_3, "fly_l", "after"), Fx(exit_t, "zoom", "click")])
    add(BG_ROSE, "wipe", els, tl, trigs,
        "القاعدة الذهبية: دمج (اسألي زميلتكِ وفصلكِ ومعلمتكِ) في شريحة واحدة + بطاقة الخروج بسؤال صريح وجمل مساعدة وتغذية راجعة مكتوبة.")

    # ------------------------------------------------------------------
    # شريحة 36: الواجب المتمايز + المهمة الأدائية + الشهادة وكفارة المجلس
    # ------------------------------------------------------------------
    els = make_chrome(4, "🏡 الواجب المتمايز · المهمة الأدائية · مسك الختام", "👑 البند ٦ و١٣: التمايز المنزلي والتكريم", "١ د")
    tl, trigs = [], []
    hw = El("box", 5.25, 1.45, 7.65, 3.25, fill=WHITE, line=VIOLET_MID, line_w=2.2, shadow=True,
            text="🏡 اختاري مساراً واحداً في الواجب المتمايز:\n"
                 "🟢 المسار (١) أسري: أديري حواراً لطيفاً مع أسرتكِ بالأسلوب الاستفهامي ودوّني ٣ آداب التزمتنّ بها.\n"
                 "🟡 المسار (٢) رقمي موثوق: زوري موقع «مركز الملك عبدالعزيز للتواصل الحضاري» واكتبي ٤ أسطر عن إحدى مبادراته.\n"
                 "🔴 المسار (٣) إثرائي: اكتبي نص حلقة بودكاست قصيرة توظّف الأساليب الثلاثة كلها.\n"
                 "🌟 المهمة الأدائية: تصميم إنفوجرافيك «دستور المحاوِرة السعودية الواعية».",
            size=13.8, bold=True, color=INK, align="r")
    cert = El("box", 0.45, 1.45, 4.55, 3.25, fill=GOLD_SOFT, line=GOLD, line_w=3, shadow=True,
              text="👑 وسام مبهرتي اليوم\n\n«سفيرة الحوار الحضاري المبدعة»\n\nفخورة بكنّ يا نجمات الصف الأول المتوسط على رقيّ فكركنّ وحسن استماعكنّ!",
              size=16.5, bold=True, color=GOLD_DARK, align="c")
    kafara = El("box", 0.45, 4.95, 12.45, 1.85, fill=MINT_SOFT, line=MINT, line_w=2.2, shadow=True,
                text="🤍 سؤال معلّق للحياة: في أول نقاش يواجهكِ اليوم في البيت أو المدرسة.. أي بصمة حوارية ستتركين؟\n\n"
                     "«سبحانك اللهم وبحمدك، أشهد أن لا إله إلا أنت، أستغفرك وأتوب إليك»",
                size=16.5, bold=True, color=MINT_DARK, align="c")
    els.extend([hw, cert, kafara])
    tl.extend([Fx(hw, "fly_r", "auto"), Fx(cert, "zoom", "after", snd="chime"), Fx(kafara, "float", "click")])
    add(BG_LAV, "curl", els, tl, trigs,
        "الختام: لا محتوى جديد بعد التقويم الختامي؛ عرض الواجب المتمايز والمهمة الأدائية والتكريم وكفارة المجلس.")

    return deck


def main():
    build_wav_files()
    deck = build_all_slides()

    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)
    blank = prs.slide_layouts[6]

    snd_parts = {}
    for nm in ("chime", "bell", "try"):
        snd_parts[nm] = Part(PackURI(f"/ppt/media/{nm}.wav"), "audio/wav", prs.part.package, (SND_DIR / f"{nm}.wav").read_bytes())

    for idx, spec in enumerate(deck, 1):
        slide = prs.slides.add_slide(blank)
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = rgb(spec["bg"])

        keys = {}
        for e in spec["els"]:
            write_el(slide, e, keys)

        snd_rids = {}
        for nm, part in snd_parts.items():
            snd_rids[nm] = (slide.part.relate_to(part, RT.AUDIO), f"{nm}.wav")

        slide._element.append(transition_xml(spec["trans"]))
        if spec["tl"] or spec["trigs"]:
            spid_of = lambda el: keys[id(el)].shape_id
            slide._element.append(timing_xml(spec["tl"], spec["trigs"], spid_of, snd_rids))

        if spec["notes"]:
            slide.notes_slide.notes_text_frame.text = f"شريحة ({idx}) — {spec['notes']}"
            for para in slide.notes_slide.notes_text_frame.paragraphs:
                para._p.get_or_add_pPr().set("rtl", "1")

    prs.save(str(OUT_PPTX))
    print(f"SUCCESS: Saved {OUT_PPTX} with {len(prs.slides)} interactive slides ({OUT_PPTX.stat().st_size / (1024*1024):.2f} MB)")


if __name__ == "__main__":
    main()
