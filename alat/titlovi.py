"""Pravljenje titlova (ASS) iz reči sa vremenima — stilovi kao na TikToku ili klasični."""
import re

DEFAULT = {
    "stil": "tiktok",          # tiktok | klasicni | jednarec
    "pozicija": "dole",        # dole | sredina | gore
    "font": "Montserrat ExtraBold",
    "velicina": 1.0,           # množilac
    "boja": "#FFFFFF",
    "isticanje": "#FFE14D",    # boja trenutne reči
    "obrub": "#000000",
    "velika_slova": True,
    "reci_po_redu": 3,
}


def _ass_color(hexc, alpha=0):
    h = hexc.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = h[0:2], h[2:4], h[4:6]
    return f"&H{alpha:02X}{b}{g}{r}".upper()


def _t(x):
    x = max(0.0, x)
    cs = int(round(x * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def _clean(w, upper, keep_punct):
    w = w.replace("{", "(").replace("}", ")").replace("\\", "/")
    if not keep_punct:
        w = re.sub(r"[.,;:„“”\"«»]+", "", w)
    return w.upper() if upper else w


def _chunks(words, n, maxgap=0.45):
    cur = []
    for w in words:
        if cur and (len(cur) >= n or w["s"] - cur[-1]["e"] > maxgap or re.search(r"[.!?]$", cur[-1]["w"])):
            yield cur
            cur = []
        cur.append(w)
    if cur:
        yield cur


def build_ass(words, W, H, opts=None, segments=None):
    o = dict(DEFAULT)
    o.update({k: v for k, v in (opts or {}).items() if v is not None})
    stil = o["stil"]
    short = min(W, H)
    vertical = H > W
    base = {"tiktok": 0.085, "jednarec": 0.11, "klasicni": 0.052}.get(stil, 0.08)
    size = int(short * base * float(o["velicina"]) * (1.0 if vertical or stil == "klasicni" else 0.85))
    align = {"dole": 2, "sredina": 5, "gore": 8}.get(o["pozicija"], 2)
    marg_v = int(H * (0.22 if vertical and align == 2 else 0.08))
    if align == 8:
        marg_v = int(H * 0.12)
    outline = max(2, int(size * (0.09 if stil != "klasicni" else 0.07)))
    shadow = max(1, int(size * 0.04))
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,{o['font']},{size},{_ass_color(o['boja'])},{_ass_color(o['isticanje'])},{_ass_color(o['obrub'])},{_ass_color('#000000', 0x70)},0,0,0,0,100,100,0,0,1,{outline},{shadow},{align},{int(W * 0.07)},{int(W * 0.07)},{marg_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    hl = _ass_color(o["isticanje"])
    up = bool(o["velika_slova"]) and stil != "klasicni"
    if stil == "klasicni":
        for line in _lines(words, 42):
            txt = " ".join(_clean(w["w"], False, True) for w in line)
            if len(txt) > 42:
                mid = len(line) // 2
                txt = " ".join(_clean(w["w"], False, True) for w in line[:mid]) + "\\N" + \
                      " ".join(_clean(w["w"], False, True) for w in line[mid:])
            ev.append((line[0]["s"], line[-1]["e"] + 0.15, txt))
    elif stil == "jednarec":
        for i, w in enumerate(words):
            end = words[i + 1]["s"] if i + 1 < len(words) and words[i + 1]["s"] - w["e"] < 0.4 else w["e"] + 0.15
            ev.append((w["s"], end, "{\\fscx80\\fscy80\\t(0,90,\\fscx100\\fscy100)}" + _clean(w["w"], up, False)))
    else:
        n = max(1, int(o["reci_po_redu"]))
        chunks = list(_chunks(words, n))
        for ci, ch in enumerate(chunks):
            nxt = chunks[ci + 1][0]["s"] if ci + 1 < len(chunks) else ch[-1]["e"] + 0.5
            ch_end = min(nxt, ch[-1]["e"] + 0.5)
            for i, w in enumerate(ch):
                s = ch[0]["s"] if i == 0 else w["s"]
                e = ch[i + 1]["s"] if i + 1 < len(ch) else ch_end
                if e <= s:
                    continue
                parts = []
                for j, x in enumerate(ch):
                    t = _clean(x["w"], up, False)
                    if j == i:
                        parts.append(f"{{\\c{hl}\\fscx108\\fscy108}}{t}{{\\r}}")
                    else:
                        parts.append(t)
                pop = "{\\fscx92\\fscy92\\t(0,80,\\fscx100\\fscy100)}" if i == 0 else ""
                ev.append((s, e, pop + " ".join(parts)))
    body = "\n".join(f"Dialogue: 0,{_t(s)},{_t(e)},Main,,0,0,0,,{t}" for s, e, t in ev if e > s)
    return head + body + "\n"


def _lines(words, maxc):
    cur, ln = [], 0
    for w in words:
        if cur and (ln + len(w["w"]) > maxc * 1.6 or w["s"] - cur[-1]["e"] > 0.7
                    or re.search(r"[.!?]$", cur[-1]["w"])):
            yield cur
            cur, ln = [], 0
        cur.append(w)
        ln += len(w["w"]) + 1
    if cur:
        yield cur
