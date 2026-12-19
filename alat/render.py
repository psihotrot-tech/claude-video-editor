"""Izvoz videa iz plana (plan.json) pomoću FFmpeg-a."""
import math
import shutil
from pathlib import Path

from .util import (FONTS, OUT, ROOT, WORK, VeError, ffmpeg, info, kind, load_json, log, rel, resolve,
                   save_json, tc)
from .titlovi import build_ass, _ass_color, _t

FORMATI = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080), "4:5": (1080, 1350),
           "4k": (3840, 2160), "720p": (1280, 720)}
XFADE = {"pretapanje": "fade", "fade": "fade", "crno": "fadeblack", "belo": "fadewhite", "levo": "slideleft",
         "desno": "slideright", "gore": "slideup", "brisanje": "wipeleft", "krug": "circleopen",
         "zum": "zoomin", "zamucenje": "hblur", "piksel": "pixelize", "dissolve": "dissolve"}


def _even(x):
    return max(2, int(round(x / 2)) * 2)


def _size(plan, preview):
    fmt = str(plan.get("format", "izvorni")).lower()
    if fmt in FORMATI:
        W, H = FORMATI[fmt]
    elif "x" in fmt:
        W, H = (int(v) for v in fmt.split("x"))
    else:
        src = next((s["src"] for s in plan["segmenti"] if s.get("src") and kind(s["src"]) == "video"), None)
        if not src:
            W, H = FORMATI["16:9"]
        else:
            m = info(src)
            W, H = m["sirina"], m["visina"]
            if max(W, H) > 3840:
                k = 3840 / max(W, H)
                W, H = W * k, H * k
    if preview:
        k = min(1.0, 960 / max(W, H))
        W, H = W * k, H * k
    return _even(W), _even(H)


def _atempo(sp):
    f = []
    while sp > 2.0:
        f.append("atempo=2.0")
        sp /= 2.0
    while sp < 0.5:
        f.append("atempo=0.5")
        sp /= 0.5
    if abs(sp - 1) > 1e-3:
        f.append(f"atempo={sp:.5f}")
    return f


def _segment(s, i, W, H, fps, fit_default, preview, path):
    """Pravi jedan pripremljen deo (iste dimenzije, fps i format zvuka)."""
    args, vin = [], "0:v"
    speed = float(s.get("brzina", 1.0))
    jac = float(s.get("jacina", 1.0))
    has_audio = False
    if s.get("pozadina") and "src" in s and kind(s["src"]) == "video":
        from .pozadina import zameni
        m0 = info(s["src"])
        a0 = max(0.0, float(s.get("in", 0)))
        b0 = min(float(s.get("out", m0["trajanje"])), m0["trajanje"])
        novi = zameni(s["src"], s["pozadina"], a0, b0, s.get("pozadina_metoda", "auto"), brzo=preview)
        s = {k: v for k, v in s.items() if k != "pozadina"}
        s.update({"src": rel(novi), "in": 0.0, "out": round(b0 - a0, 3)})
    if "src" not in s:
        dur = float(s.get("trajanje", 2.0))
        color = str(s.get("boja", "#000000")).replace("#", "0x")
        args += ["-f", "lavfi", "-i", f"color=c={color}:s={W}x{H}:r={fps}:d={dur}"]
        k = "color"
    else:
        src = resolve(s["src"])
        k = kind(src)
        if k == "audio":
            raise VeError(f"Segment {i}: zvučni fajl ide u 'muzika', ne u 'segmenti' ({s['src']}).")
        if k == "image":
            dur = float(s.get("trajanje", 3.0))
            args += ["-loop", "1", "-framerate", str(fps), "-t", f"{dur:.3f}", "-i", src]
        else:
            m = info(src)
            a = max(0.0, float(s.get("in", 0)))
            b = min(float(s.get("out", m["trajanje"])), m["trajanje"])
            if b - a < 0.04:
                raise VeError(f"Segment {i}: 'out' mora biti veće od 'in' ({a} -> {b}).")
            dur = (b - a) / speed
            args += ["-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", src]
            has_audio = m["zvuk"] and not s.get("bez_zvuka") and jac > 0
    if not has_audio:
        args += ["-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]

    fit = s.get("uklapanje", fit_default)
    zoom = float(s.get("zum", 1.0))
    fx, fy = s.get("fokus_x", 0.5), float(s.get("fokus_y", 0.5))
    if fx == "auto" and k == "video":
        from .fokus import focus_x
        fx = focus_x(s["src"], float(s.get("in", 0)), float(s.get("out", 0)) or None)
    fx = 0.5 if fx == "auto" else float(fx)
    zw, zh = _even(W * zoom), _even(H * zoom)

    pre = [f"setpts=(PTS-STARTPTS)/{speed}" if k == "video" and speed != 1 else "setpts=PTS-STARTPTS"]
    g = []
    if k == "color":
        g.append(f"[{vin}]{','.join(pre)}[sc]")
    elif fit == "ceo":
        g.append(f"[{vin}]{','.join(pre)},scale={W}:{H}:force_original_aspect_ratio=decrease,"
                 f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=black[sc]")
    elif fit == "zamuceno":
        g.append(f"[{vin}]{','.join(pre)},split[a][b];"
                 f"[a]scale={W // 4}:{H // 4}:force_original_aspect_ratio=increase,crop={W // 4}:{H // 4},"
                 f"boxblur=10:2,scale={W}:{H},eq=brightness=-0.06[bg];"
                 f"[b]scale={zw}:{zh}:force_original_aspect_ratio=decrease[fg];"
                 f"[bg][fg]overlay=(W-w)/2:(H-h)/2[sc]")
    else:  # isecanje
        g.append(f"[{vin}]{','.join(pre)},scale={zw}:{zh}:force_original_aspect_ratio=increase,"
                 f"crop={W}:{H}:'max(0,min(iw-{W},iw*{fx:.4f}-{W}/2))':'max(0,min(ih-{H},ih*{fy:.4f}-{H}/2))'[sc]")
    post = []
    if k == "image" and s.get("kenburns", True):
        frames = max(1, int(dur * fps))
        amt = float(s.get("kenburns_jacina", 0.12))
        z = f"1+{amt}*on/{frames}" if s.get("kenburns") != "udalji" else f"1+{amt}-{amt}*on/{frames}"
        post.append(f"scale={W * 2}:{H * 2},zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
                    f":d=1:s={W}x{H}:fps={fps}")
    ek = s.get("korekcija")
    if ek:
        post.append(f"eq=brightness={float(ek.get('svetlina', 0))}:contrast={float(ek.get('kontrast', 1))}"
                    f":saturation={float(ek.get('zasicenost', 1))}:gamma={float(ek.get('gama', 1))}")
    if s.get("crno_belo"):
        post.append("hue=s=0")
    if s.get("filter"):
        post.append(str(s["filter"]))
    post += [f"fps={fps}", "format=yuv420p", "setsar=1"]
    fi, fo = float(s.get("pojava", 0)), float(s.get("nestanak", 0))
    if fi > 0:
        post.append(f"fade=t=in:st=0:d={fi}")
    if fo > 0:
        post.append(f"fade=t=out:st={max(0, dur - fo):.3f}:d={fo}")
    g.append(f"[sc]{','.join(post)}[v]")

    ain = "0:a" if has_audio else "1:a"
    af = ["asetpts=PTS-STARTPTS"] + (_atempo(speed) if has_audio else [])
    if has_audio and jac != 1:
        af.append(f"volume={jac}")
    af += ["aresample=48000", "aformat=sample_fmts=s16:channel_layouts=stereo",
           f"afade=t=in:st=0:d={max(fi, 0.012)}", f"afade=t=out:st={max(0, dur - max(fo, 0.012)):.3f}:d={max(fo, 0.012)}",
           "apad"]
    g.append(f"[{ain}]{','.join(af)}[a]")
    enc = ["-c:v", "libx264", "-preset", "ultrafast" if preview else "fast", "-crf", "16" if not preview else "24"]
    ffmpeg(args + ["-filter_complex", ";".join(g), "-map", "[v]", "-map", "[a]", *enc, "-pix_fmt", "yuv420p",
                   "-r", str(fps), "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", "-t", f"{dur:.3f}", path])
    return dur


def _join(parts, tmp, trans, fps, preview):
    joined = tmp / "spojeno.mkv"
    T = float(trans.get("trajanje", 0.5)) if trans else 0
    tip = XFADE.get(str(trans.get("tip", "")).lower(), trans.get("tip")) if trans else None
    if not tip or tip == "nema" or len(parts) < 2 or T <= 0:
        lst = tmp / "spisak.txt"
        lst.write_text("".join(f"file '{p.name}'\n" for p, _ in parts), encoding="utf-8")
        ffmpeg(["-f", "concat", "-safe", "0", "-i", lst.name, "-c", "copy", joined.name], cwd=tmp)
        return joined, 0.0
    T = min(T, min(d for _, d in parts) / 2.2)
    args, g = [], []
    for p, _ in parts:
        args += ["-i", p.name]
    vprev, aprev, acc = "0:v", "0:a", parts[0][1]
    for k in range(1, len(parts)):
        off = acc - T
        g.append(f"[{vprev}][{k}:v]xfade=transition={tip}:duration={T:.3f}:offset={off:.3f}[v{k}]")
        g.append(f"[{aprev}][{k}:a]acrossfade=d={T:.3f}[a{k}]")
        vprev, aprev = f"v{k}", f"a{k}"
        acc += parts[k][1] - T
    ffmpeg(args + ["-filter_complex", ";".join(g), "-map", f"[{vprev}]", "-map", f"[{aprev}]",
                   "-c:v", "libx264", "-preset", "ultrafast" if preview else "fast", "-crf", "16",
                   "-pix_fmt", "yuv420p", "-r", str(fps), "-c:a", "pcm_s16le", joined.name], cwd=tmp)
    return joined, T


def _caption_words(plan, starts, T):
    """Reči iz transkripata izvornih fajlova, preračunate na vreme gotovog videa."""
    from .transkript import load_transcript, transcribe
    opts = plan["titlovi"]
    words, cache = [], {}
    for (seg, st, d) in starts:
        if "src" not in seg or kind(seg["src"]) != "video":
            continue
        key = seg["src"]
        if key not in cache:
            tr = load_transcript(resolve(key))
            if not tr:
                log(f"Nema transkripta za {key} — pravim ga sada.")
                tr = transcribe(key, jezik=opts.get("jezik", "auto"), pismo=opts.get("pismo", "latinica"))
            cache[key] = tr
        a = float(seg.get("in", 0))
        b = float(seg.get("out", cache[key]["trajanje"]))
        sp = float(seg.get("brzina", 1))
        for w in cache[key]["reci"]:
            mid = (w["s"] + w["e"]) / 2
            if a <= mid < b:
                s2 = st + (max(w["s"], a) - a) / sp
                e2 = st + (min(w["e"], b) - a) / sp
                words.append({"w": w["w"], "s": round(s2, 3), "e": round(max(e2, s2 + 0.05), 3)})
    words.sort(key=lambda w: w["s"])
    for i in range(len(words) - 1):  # bez preklapanja
        if words[i]["e"] > words[i + 1]["s"]:
            words[i]["e"] = words[i + 1]["s"]
    return words


def _natpisi_ass(natpisi, W, H):
    """Jednostavni natpisi (naslov, ime...) bez Remotion-a."""
    lines = []
    for n in natpisi:
        poz = {"gore": 8, "sredina": 5, "dole": 2, "dole-levo": 1, "gore-levo": 7}.get(n.get("pozicija", "sredina"), 5)
        size = int(min(W, H) * 0.09 * float(n.get("velicina", 1)))
        col = _ass_color(n.get("boja", "#FFFFFF"))
        fad = int(float(n.get("pojava", 0.3)) * 1000)
        style = f"{{\\an{poz}\\fs{size}\\c{col}\\fad({fad},{fad})\\bord{max(2, size // 14)}}}"
        txt = str(n["tekst"]).replace("\n", "\\N").replace("{", "(").replace("}", ")")
        lines.append(f"Dialogue: 1,{_t(float(n['pocetak']))},{_t(float(n['kraj']))},Main,,0,0,0,,{style}{txt}")
    return "\n".join(lines) + "\n"


def render(plan_path, preview=False, keep=False):
    plan_path = resolve(plan_path)
    plan = load_json(plan_path)
    segs = plan.get("segmenti") or []
    if not segs:
        raise VeError("Plan nema nijedan segment.")
    W, H = _size(plan, preview)
    fps = int(plan.get("fps", 30))
    fmt = str(plan.get("format", "izvorni")).lower()
    fit_default = plan.get("uklapanje") or ("isecanje" if fmt != "izvorni" else "ceo")
    out = resolve(plan.get("izlaz") or f"izlaz/{plan_path.stem}.mp4")
    if not out.is_absolute() or not str(out).startswith(str(ROOT)):
        pass
    if preview:
        out = out.with_name(out.stem + "_pregled" + out.suffix)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = WORK / "_render" / out.stem
    if tmp.exists():
        shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)

    log(f"Izvoz: {len(segs)} delova, {W}x{H}, {fps} fps{' (brzi pregled)' if preview else ''}")
    parts = []
    for i, s in enumerate(segs):
        p = tmp / f"d{i:04d}.mkv"
        d = _segment(s, i, W, H, fps, fit_default, preview, p)
        parts.append((p, d))
        if len(segs) > 4:
            print(f"\r  pripremljeno {i + 1}/{len(segs)}", end="", flush=True)
    if len(segs) > 4:
        log("")
    trans = plan.get("prelaz")
    joined, T = _join(parts, tmp, trans, fps, preview)
    starts, acc = [], 0.0
    for k, ((_, d), seg) in enumerate(zip(parts, segs)):
        starts.append((seg, acc, d))
        acc += d - (T if k < len(parts) - 1 else 0)
    total = acc

    # --- završni prolaz: titlovi, natpisi, preklapanja, muzika, glasnoća ---
    args = ["-i", joined.name]
    vf = "[0:v]"
    g = []
    vchain = []
    ass = ""
    if plan.get("titlovi"):
        words = _caption_words(plan, starts, T)
        if words:
            ass = build_ass(words, W, H, plan["titlovi"])
            log(f"Titlovi: {len(words)} reči, stil {plan['titlovi'].get('stil', 'tiktok')}")
        else:
            log("Titlovi: nema prepoznatih reči u izabranim delovima.")
    if plan.get("natpisi"):
        if not ass:
            ass = build_ass([], W, H, plan.get("titlovi") or {})
        ass += _natpisi_ass(plan["natpisi"], W, H)
    if ass:
        (tmp / "titlovi.ass").write_text(ass, encoding="utf-8")
        shutil.copytree(FONTS, tmp / "fonts", dirs_exist_ok=True)
        vchain.append("subtitles=titlovi.ass:fontsdir=fonts")
    cur = "vbase"
    g.append(f"{vf}{','.join(vchain) or 'null'}[{cur}]")
    n_in = 1
    for j, ov in enumerate(plan.get("preklapanja") or []):
        src = resolve(ov["src"])
        st = float(ov.get("pocetak", 0))
        if kind(src) == "image":
            args += ["-loop", "1", "-framerate", str(fps), "-t", f"{float(ov.get('trajanje', 3)):.3f}", "-i", src]
        else:
            args += ["-i", src]
        sc = ""
        if ov.get("sirina"):
            sc = f",scale={_even(W * float(ov['sirina']))}:-2"
        elif preview or kind(src) == "image":
            sc = f",scale='min(iw,{W})':'min(ih,{H})':force_original_aspect_ratio=decrease"
        fade = ""
        if kind(src) == "image" and float(ov.get("pojava", 0.3)) > 0:
            fdur = float(ov.get("pojava", 0.3))
            fade = f",fade=t=in:st=0:d={fdur}:alpha=1,fade=t=out:st={float(ov.get('trajanje', 3)) - fdur}:d={fdur}:alpha=1"
        g.append(f"[{n_in}:v]format=yuva420p{sc}{fade},setpts=PTS-STARTPTS+{st}/TB[o{j}]")
        x = ov.get("x", "(W-w)/2")
        y = ov.get("y", "(H-h)/2")
        g.append(f"[{cur}][o{j}]overlay=x={x}:y={y}:eof_action=pass[c{j}]")
        cur = f"c{j}"
        n_in += 1
    g.append(f"[{cur}]format=yuv420p[vout]")

    a = "0:a"
    mus = plan.get("muzika")
    if mus:
        msrc = resolve(mus["src"])
        args += ["-stream_loop", "-1", "-ss", f"{float(mus.get('od', 0)):.3f}", "-i", msrc]
        st = float(mus.get("pocetak", 0))
        mlen = max(0.1, total - st)
        mf = [f"atrim=0:{mlen:.3f}", "asetpts=PTS-STARTPTS", "aresample=48000",
              "aformat=sample_fmts=fltp:channel_layouts=stereo", f"volume={float(mus.get('jacina', 0.25))}"]
        if float(mus.get("pojava", 0.5)) > 0:
            mf.append(f"afade=t=in:st=0:d={float(mus.get('pojava', 0.5))}")
        fo = float(mus.get("nestanak", 2.0))
        if fo > 0:
            mf.append(f"afade=t=out:st={max(0, mlen - fo):.3f}:d={fo}")
        if st > 0:
            mf.append(f"adelay={int(st * 1000)}:all=1")
        g.append(f"[{n_in}:a]{','.join(mf)}[m]")
        g.append("[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo,asplit[vo][sc]")
        if mus.get("stisavanje", True):
            g.append("[m][sc]sidechaincompress=threshold=0.025:ratio=12:attack=20:release=400[md]")
        else:
            g.append("[sc]anullsink;[m]anull[md]")
        g.append("[vo][md]amix=inputs=2:duration=first:normalize=0[mix]")
        a = "mix"
        n_in += 1
    af = []
    if plan.get("glasnoca", True):
        af.append("loudnorm=I=-14:TP=-1.5:LRA=11")
    af += ["aresample=48000"]
    g.append(f"[{a}]{','.join(af)}[aout]")
    enc = ["-c:v", "libx264", "-preset", "veryfast" if preview else "medium", "-crf", "26" if preview else "18",
           "-pix_fmt", "yuv420p", "-r", str(fps)]
    ffmpeg(args + ["-filter_complex", ";".join(g), "-map", "[vout]", "-map", "[aout]", *enc,
                   "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{total:.3f}", str(out)], cwd=tmp)
    if not keep:
        shutil.rmtree(tmp, ignore_errors=True)
    log(f"Gotovo: {rel(out)}  ({tc(total)}, {W}x{H})")
    return out
