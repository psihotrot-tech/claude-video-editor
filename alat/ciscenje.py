"""Pronalaženje tišina i poštapalica i pravljenje plana za čišćenje snimka."""
import re

from .util import ffmpeg, info, log, rel, resolve, save_json, tc, work_dir, WORK
from .transkript import load_transcript

# Samo „čiste" poštapalice; reči kao „ovaj", „znači", „like" Claude procenjuje iz konteksta.
POSTAPALICE = {"um", "umm", "uh", "uhh", "uhm", "hmm", "hm", "mm", "mmm", "mhm", "er", "erm", "ah", "eh",
               "ee", "eee", "eeee", "aa", "aaa", "aaaa", "ə", "ммм", "еее", "ааа", "ем", "хм"}


def detect_silences(src, db=-35.0, min_dur=0.5):
    src = resolve(src)
    r = ffmpeg(["-i", src, "-vn", "-af", f"silencedetect=noise={db}dB:d={min_dur}", "-f", "null", "-"], capture=True)
    out, start = [], None
    for line in r.stderr.splitlines():
        m = re.search(r"silence_start: (-?[\d.]+)", line)
        if m:
            start = max(0.0, float(m.group(1)))
        m = re.search(r"silence_end: ([\d.]+)", line)
        if m and start is not None:
            out.append((round(start, 3), round(float(m.group(1)), 3)))
            start = None
    if start is not None:
        out.append((round(start, 3), info(src)["trajanje"]))
    return out


def merge(iv, gap=0.0):
    iv = sorted(iv)
    res = []
    for a, b in iv:
        if res and a <= res[-1][1] + gap:
            res[-1][1] = max(res[-1][1], b)
        else:
            res.append([a, b])
    return res


def cleanup_plan(src, db=-35.0, min_sil=0.45, pad=0.12, postapalice=True, format_="izvorni", izlaz=None):
    src = resolve(src)
    meta = info(src)
    dur = meta["trajanje"]
    sil = detect_silences(src, db, min_sil)
    removes = []
    for a, b in sil:
        a2 = a + pad if a > 0.01 else 0.0
        b2 = b - pad if b < dur - 0.01 else dur
        if b2 - a2 > 0.08:
            removes.append([a2, b2])
    n_fill = 0
    tr = load_transcript(src) if postapalice else None
    if tr:
        for w in tr["reci"]:
            norm = re.sub(r"[^\wəа-яђјљњћџ]", "", w["w"].lower())
            if norm in POSTAPALICE:
                removes.append([max(0, w["s"] - 0.03), min(dur, w["e"] + 0.03)])
                n_fill += 1
    removes = merge(removes, 0.05)
    keep, cur = [], 0.0
    for a, b in removes:
        if a - cur >= 0.2:
            keep.append({"src": rel(src), "in": round(cur, 3), "out": round(a, 3)})
        cur = max(cur, b)
    if dur - cur >= 0.2:
        keep.append({"src": rel(src), "in": round(cur, 3), "out": round(dur, 3)})
    new_dur = sum(k["out"] - k["in"] for k in keep)
    stem = src.stem
    plan = {
        "izlaz": izlaz or f"izlaz/{stem}_montirano.mp4",
        "format": format_,
        "fps": 30,
        "segmenti": keep,
        "titlovi": None,
        "glasnoca": True,
    }
    p = save_json(work_dir(src) / "plan.json", plan)
    log(f"Original: {tc(dur)}  ->  posle čišćenja: {tc(new_dur)}  (ušteda {tc(dur - new_dur)})")
    log(f"Uklonjeno tišina: {len(sil)}, poštapalica: {n_fill}{'' if tr else ' (nema transkripta — samo tišine)'}")
    log(f"Plan: {rel(p)}  ({len(keep)} delova)")
    return plan
