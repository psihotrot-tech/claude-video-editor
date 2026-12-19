"""Zamena pozadine iza osobe.

- metoda "zeleno": snimak pred zelenim (ili plavim) platnom — FFmpeg chromakey, brzo i precizno.
- metoda "ai": bilo koji snimak — Robust Video Matting (AI model za video, bez treperenja ivica).
- metoda "auto": sama izabere (ako su uglovi kadra zeleni/plavi → "zeleno", inače "ai").

Nova pozadina: boja ("#1a1a2e"), slika, video (ponavlja se), "zamuceno" (zamućena originalna pozadina)
ili --providno (samo osoba, .mov sa providnom pozadinom za preklapanje).
"""
import hashlib
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np

from .util import ROOT, VeError, ffmpeg, info, kind, log, rel, resolve, tc, tool, work_dir

MODEL_URL = "https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx"
MODEL = ROOT / "modeli" / "rvm_mobilenetv3_fp32.onnx"


def _even(x):
    return max(2, int(round(x / 2)) * 2)


def _hex(c):
    h = str(c).lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.uint8)


def _is_color(spec):
    s = str(spec)
    return s.startswith("#") and len(s.lstrip("#")) in (3, 6)


def _session():
    try:
        import onnxruntime as ort
    except ImportError:
        raise VeError("Nedostaje onnxruntime. Pokreni ponovo instaliraj.cmd.")
    if not MODEL.exists():
        MODEL.parent.mkdir(parents=True, exist_ok=True)
        log("Preuzimam AI model za odvajanje osobe (15 MB, samo prvi put)...")
        tmp = MODEL.with_suffix(".part")
        urllib.request.urlretrieve(MODEL_URL, tmp)
        tmp.replace(MODEL)
    avail = ort.get_available_providers()
    prov = [p for p in ("CUDAExecutionProvider", "DmlExecutionProvider") if p in avail] + ["CPUExecutionProvider"]
    so = ort.SessionOptions()
    so.log_severity_level = 3
    return ort.InferenceSession(str(MODEL), sess_options=so, providers=prov)


def _frame(src, t, W, H):
    r = subprocess.run([tool("ffmpeg"), "-v", "error", "-ss", f"{t:.3f}", "-i", str(src), "-frames:v", "1",
                        "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       stdout=subprocess.PIPE, check=True)
    return np.frombuffer(r.stdout, np.uint8)[: W * H * 3].reshape(H, W, 3)


def _screen_color(src, t, W, H):
    """Ako su uglovi kadra izrazito zeleni ili plavi, vrati tu boju (snimak pred platnom)."""
    f = _frame(src, t, W, H).astype(int)
    ph, pw = max(2, H // 12), max(2, W // 12)
    pts = np.concatenate([f[:ph, :pw].reshape(-1, 3), f[:ph, -pw:].reshape(-1, 3),
                          f[-ph:, :pw].reshape(-1, 3), f[-ph:, -pw:].reshape(-1, 3)])
    r, g, b = np.median(pts, axis=0)
    if g > r + 40 and g > b + 25:
        return "0x%02X%02X%02X" % (int(r), int(g), int(b))
    if b > r + 40 and b > g + 25:
        return "0x%02X%02X%02X" % (int(r), int(g), int(b))
    return None


def _bg_input(spec, W, H, fps, dur):
    """FFmpeg ulaz i filter za novu pozadinu (za metodu „zeleno")."""
    if _is_color(spec):
        return ["-f", "lavfi", "-i", f"color=c=0x{str(spec).lstrip('#')}:s={W}x{H}:r={fps}:d={dur:.3f}"], \
            f"null"
    p = resolve(spec)
    if not p.exists():
        raise VeError(f"Pozadina ne postoji: {spec}")
    cover = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={fps},format=yuv420p"
    if kind(p) == "image":
        return ["-loop", "1", "-framerate", str(fps), "-t", f"{dur:.3f}", "-i", str(p)], cover
    return ["-stream_loop", "-1", "-t", f"{dur:.3f}", "-i", str(p)], cover


class _BgReader:
    """Daje kadrove nove pozadine (RGB, H×W) za AI metodu."""

    def __init__(self, spec, W, H, fps):
        self.W, self.H, self.proc, self.const, self.blur = W, H, None, None, False
        if spec == "zamuceno":
            self.blur = True
        elif _is_color(spec):
            self.const = np.empty((H, W, 3), np.uint8)
            self.const[:] = _hex(spec)
        else:
            p = resolve(spec)
            if not p.exists():
                raise VeError(f"Pozadina ne postoji: {spec}")
            cover = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
            if kind(p) == "image":
                self.const = _frame_any(p, cover, W, H)
            else:
                self.proc = subprocess.Popen(
                    [tool("ffmpeg"), "-v", "error", "-stream_loop", "-1", "-i", str(p), "-vf", f"{cover},fps={fps}",
                     "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)

    def get(self, orig):
        if self.blur:
            import cv2
            small = cv2.resize(orig, (max(2, self.W // 10), max(2, self.H // 10)), interpolation=cv2.INTER_AREA)
            small = cv2.GaussianBlur(small, (0, 0), 3)
            return cv2.resize(small, (self.W, self.H), interpolation=cv2.INTER_LINEAR)
        if self.const is not None:
            return self.const
        buf = self.proc.stdout.read(self.W * self.H * 3)
        return np.frombuffer(buf, np.uint8).reshape(self.H, self.W, 3)

    def close(self):
        if self.proc:
            self.proc.kill()


def _frame_any(p, vf, W, H):
    r = subprocess.run([tool("ffmpeg"), "-v", "error", "-i", str(p), "-frames:v", "1", "-vf", vf,
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, check=True)
    return np.frombuffer(r.stdout, np.uint8)[: W * H * 3].reshape(H, W, 3).copy()


def zameni(src, pozadina="zamuceno", od=0.0, do=None, metoda="auto", izlaz=None, providno=False, brzo=False):
    src = resolve(src)
    m = info(src)
    if m["vrsta"] != "video":
        raise VeError("Zamena pozadine radi samo za video snimke.")
    a = max(0.0, float(od or 0))
    b = min(float(do or m["trajanje"]), m["trajanje"])
    dur = b - a
    if dur <= 0.05:
        raise VeError("Prazan deo snimka (proveri od/do).")
    fps = m["fps"] if 10 <= (m["fps"] or 0) <= 60 else 30
    k = min(1.0, 1920 / max(m["sirina"], m["visina"]))
    W, H = _even(m["sirina"] * k), _even(m["visina"] * k)
    if providno:
        pozadina = "providno"
    if metoda == "auto":
        metoda = "zeleno" if _screen_color(src, a + min(0.5, dur / 2), W, H) else "ai"
    key = hashlib.md5(json.dumps([rel(src), a, b, str(pozadina), metoda, brzo, MODEL.name]).encode()).hexdigest()[:10]
    ext = ".mov" if pozadina == "providno" else ".mp4"
    out = resolve(izlaz) if izlaz else work_dir(src) / f"pozadina_{key}{ext}"
    if out.exists() and not izlaz:
        log(f"Pozadina već zamenjena ranije: {rel(out)}")
        return out
    out.parent.mkdir(parents=True, exist_ok=True)
    log(f"Zamena pozadine ({'zeleno platno' if metoda == 'zeleno' else 'AI odvajanje osobe'}): "
        f"{rel(src)} {tc(a)}–{tc(b)}, {W}x{H}, nova pozadina: {pozadina}")
    t0 = time.time()
    if metoda == "zeleno":
        _green(src, a, dur, W, H, fps, pozadina, out)
    else:
        _ai(src, a, dur, W, H, fps, pozadina, out, brzo)
    log(f"Gotovo za {time.time() - t0:.0f} s: {rel(out)}")
    return out


def _green(src, a, dur, W, H, fps, pozadina, out):
    col = _screen_color(src, a + min(0.5, dur / 2), W, H) or "0x00B140"
    key = (f"scale={W}:{H},fps={fps},format=yuva444p,chromakey={col}:0.13:0.07,"
           f"despill=type={'blue' if col[6:8] > col[4:6] else 'green'}")
    base = ["-ss", f"{a:.3f}", "-t", f"{dur:.3f}", "-i", str(src)]
    if pozadina == "providno":
        ffmpeg(base + ["-filter_complex", f"[0:v]{key},format=yuva444p10le[v]", "-map", "[v]", "-map", "0:a?",
                       "-c:v", "prores_ks", "-profile:v", "4444", "-c:a", "pcm_s16le", str(out)])
        return
    if pozadina == "zamuceno":
        g = (f"[0:v]split[o][f];[o]scale={W // 8}:{H // 8},boxblur=8:2,scale={W}:{H},fps={fps}[bg];"
             f"[f]{key}[fg];[bg][fg]overlay=shortest=1,format=yuv420p[v]")
        extra = []
    else:
        extra, bgf = _bg_input(pozadina, W, H, fps, dur)
        g = f"[1:v]{bgf}[bg];[0:v]{key}[fg];[bg][fg]overlay=shortest=1,format=yuv420p[v]"
    ffmpeg(base + extra + ["-filter_complex", g, "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-crf", "17",
                           "-preset", "fast", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.3f}", str(out)])


def _ai(src, a, dur, W, H, fps, pozadina, out, brzo):
    import cv2
    sess = _session()
    # model radi na manjoj slici (brže), maska se zatim uveća na punu rezoluciju
    lim = 640 if brzo else 960
    s = min(1.0, lim / max(W, H))
    mw, mh = _even(W * s), _even(H * s)
    dr = np.array([min(1.0, 384 / max(mw, mh)) if brzo else min(1.0, 512 / max(mw, mh))], np.float32)
    rec = [np.zeros((1, 1, 1, 1), np.float32)] * 4
    n_total = max(1, int(round(dur * fps)))

    dec = subprocess.Popen([tool("ffmpeg"), "-v", "error", "-ss", f"{a:.3f}", "-t", f"{dur:.3f}", "-i", str(src),
                            "-vf", f"scale={W}:{H},fps={fps}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    alpha_out = pozadina == "providno"
    enc_args = [tool("ffmpeg"), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba" if alpha_out else "rgb24",
                "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                "-ss", f"{a:.3f}", "-t", f"{dur:.3f}", "-i", str(src), "-map", "0:v", "-map", "1:a?"]
    if alpha_out:
        enc_args += ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-c:a", "pcm_s16le"]
    else:
        enc_args += ["-c:v", "libx264", "-crf", "17", "-preset", "fast", "-pix_fmt", "yuv420p",
                     "-c:a", "aac", "-b:a", "192k"]
    enc_args += ["-shortest", str(out)]
    enc = subprocess.Popen(enc_args, stdin=subprocess.PIPE)
    bg = None if alpha_out else _BgReader(pozadina, W, H, fps)
    fs = W * H * 3
    i, t0 = 0, time.time()
    try:
        while True:
            buf = dec.stdout.read(fs)
            if len(buf) < fs:
                break
            frame = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
            small = cv2.resize(frame, (mw, mh), interpolation=cv2.INTER_AREA) if s < 1 else frame
            x = (small.astype(np.float32) / 255.0).transpose(2, 0, 1)[None]
            fgr, pha, *rec = sess.run(None, {"src": x, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2],
                                             "r4i": rec[3], "downsample_ratio": dr})
            al = pha[0, 0]
            if s < 1:
                al = cv2.resize(al, (W, H), interpolation=cv2.INTER_LINEAR)
            al = np.clip(al, 0, 1)
            if alpha_out:
                rgba = np.dstack([frame, (al * 255).astype(np.uint8)])
                enc.stdin.write(rgba.tobytes())
            else:
                b = bg.get(frame).astype(np.float32)
                al3 = al[..., None]
                comp = frame.astype(np.float32) * al3 + b * (1 - al3)
                enc.stdin.write(comp.astype(np.uint8).tobytes())
            i += 1
            if i % 10 == 0 or i == n_total:
                sp = i / max(1e-6, time.time() - t0)
                rest = max(0, n_total - i) / max(sp, 1e-6)
                sys.stdout.write(f"\r  {i}/{n_total} kadrova  ({sp:.1f} kadr/s, još oko {int(rest // 60)}:{int(rest % 60):02d})")
                sys.stdout.flush()
    finally:
        if bg:
            bg.close()
        try:
            enc.stdin.close()
        except OSError:
            pass
        dec.kill()
        enc.wait()
    log("")
    if enc.returncode != 0 or not out.exists():
        raise VeError("Kodiranje videa sa novom pozadinom nije uspelo.")
