"""Pronalaženje ritma muzike i automatski plan montaže snimaka u ritmu."""
import subprocess
from pathlib import Path

import numpy as np

from .util import (IMAGE_EXT, VIDEO_EXT, VeError, info, log, rel, resolve, save_json, tc, tool, work_dir)


def _pcm(src, sr=22050):
    p = subprocess.run([tool("ffmpeg"), "-v", "error", "-i", str(resolve(src)), "-ac", "1", "-ar", str(sr),
                        "-f", "f32le", "-"], stdout=subprocess.PIPE, check=True)
    return np.frombuffer(p.stdout, dtype=np.float32), sr


def beats(src, sacuvaj=True):
    y, sr = _pcm(src)
    if len(y) < sr:
        raise VeError("Muzika je prekratka za pronalaženje ritma.")
    n, hop = 2048, 512
    frames = 1 + (len(y) - n) // hop
    idx = np.arange(n)[None, :] + hop * np.arange(frames)[:, None]
    win = np.hanning(n).astype(np.float32)
    spec = np.abs(np.fft.rfft(y[idx] * win, axis=1))
    spec = np.log1p(spec * 10)
    flux = np.maximum(0, np.diff(spec, axis=0)).sum(axis=1)
    flux = np.concatenate([[0], flux])
    flux = flux - np.convolve(flux, np.ones(16) / 16, mode="same")
    env = np.maximum(flux, 0)
    env /= env.max() + 1e-9
    fps = sr / hop
    # tempo: autokorelacija, prednost oko 120 BPM
    ac = np.correlate(env, env, mode="full")[len(env) - 1:]
    lags = np.arange(len(ac))
    bpm = 60 * fps / np.maximum(lags, 1)
    valid = (bpm >= 60) & (bpm <= 190)
    weight = np.exp(-0.5 * (np.log2(np.maximum(bpm, 1) / 120) / 0.9) ** 2)
    score = np.where(valid, ac * weight, 0)
    lag = int(np.argmax(score))
    period = lag
    tempo = 60 * fps / period
    # dinamičko programiranje (Ellis 2007)
    N = len(env)
    cum = env.copy()
    back = -np.ones(N, dtype=int)
    for i in range(N):
        lo, hi = i - int(period * 2), i - int(period / 2)
        if hi <= 0:
            continue
        lo = max(lo, 0)
        cand = np.arange(lo, hi)
        pen = -100 * (np.log((i - cand) / period)) ** 2
        sc = cum[cand] + pen
        j = int(np.argmax(sc))
        cum[i] = env[i] + sc[j]
        back[i] = cand[j]
    tail = np.arange(max(0, N - int(period)), N)
    i = int(tail[np.argmax(cum[tail])])
    bt = []
    while i >= 0:
        bt.append(i)
        i = back[i]
    bt = np.array(bt[::-1]) * hop / sr
    dur = len(y) / sr
    # jačina po taktu: za izbor jačeg udarca (prvi u taktu)
    strength = [float(env[min(N - 1, int(t * fps))]) for t in bt]
    best_off, best = 0, -1
    for off in range(4):
        sc = sum(strength[off::4])
        if sc > best:
            best, best_off = sc, off
    data = {"src": rel(resolve(src)), "bpm": round(float(tempo), 1), "trajanje": round(dur, 3),
            "udarci": [round(float(t), 3) for t in bt],
            "jaki_udarci": [round(float(t), 3) for t in bt[best_off::4]]}
    if sacuvaj:
        p = save_json(work_dir(src) / "ritam.json", data)
        log(f"Tempo: {data['bpm']} BPM, udaraca: {len(bt)}, trajanje {tc(dur)}. Sačuvano: {rel(p)}")
    return data


def montage_plan(klipovi, muzika, svaki=2, format_="16:9", trajanje=None, prelaz=None, izlaz=None, zvuk_klipova=0.0):
    """Seče snimke iz fascikle u ritmu muzike: novi kadar na svakih N udaraca."""
    folder = resolve(klipovi)
    files = sorted([p for p in folder.iterdir() if p.suffix.lower() in VIDEO_EXT | IMAGE_EXT]) \
        if folder.is_dir() else [folder]
    if not files:
        raise VeError(f"Nema video snimaka ni slika u {rel(folder)}")
    bt = beats(muzika)
    cuts = bt["udarci"][::max(1, int(svaki))]
    end = min(float(trajanje) if trajanje else bt["trajanje"], bt["trajanje"])
    cuts = [c for c in cuts if c < end] + [end]
    if cuts[0] > 0.05:
        cuts = [0.0] + cuts
    metas = {f: info(f) for f in files}
    used = {f: 0.0 for f in files}
    segs = []
    T = 0.3 if prelaz else 0.0
    last = len(cuts) - 2
    for k in range(len(cuts) - 1):
        d = cuts[k + 1] - cuts[k]
        if d < 0.15:
            continue
        d += T if k < last else 0.0  # prelaz „pojede" T sekundi, pa produžimo kadar da rezovi ostanu na udarcu
        f = files[k % len(files)]
        m = metas[f]
        if m["vrsta"] == "image":
            segs.append({"src": rel(f), "trajanje": round(d, 3), "kenburns": True})
            continue
        L = m["trajanje"]
        # sledeći neiskorišćeni deo snimka, preskačući prvih 0.5 s (drmanje)
        a = max(0.5 if L > 3 else 0.0, used[f])
        if a + d > L:
            a = max(0.0, (L - d) / 2)
        if d > L:
            d2 = L
            segs.append({"src": rel(f), "in": 0.0, "out": round(L, 3), "brzina": round(L / d, 3),
                         "jacina": zvuk_klipova})
            continue
        segs.append({"src": rel(f), "in": round(a, 3), "out": round(a + d, 3), "jacina": zvuk_klipova})
        used[f] = a + d + 0.5
    plan = {"izlaz": izlaz or f"izlaz/montaza_{Path(muzika).stem}.mp4", "format": format_, "fps": 30,
            "segmenti": segs, "muzika": {"src": rel(resolve(muzika)), "jacina": 1.0, "stisavanje": False,
                                         "pojava": 0, "nestanak": 2.0},
            "glasnoca": True}
    if prelaz:
        plan["prelaz"] = {"tip": prelaz, "trajanje": T}
    p = save_json(Path(resolve("rad")) / "montaza_plan.json", plan)
    log(f"Plan montaže: {len(segs)} kadrova iz {len(files)} fajlova, {tc(end)}, rez na svaka {svaki} udarca.")
    log(f"Sačuvano: {rel(p)}")
    return plan
