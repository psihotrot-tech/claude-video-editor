"""Prepoznavanje govora (faster-whisper) sa vremenom svake reči."""
import os
import sys
from pathlib import Path

from .util import VeError, ffmpeg, info, log, rel, resolve, save_json, tc, work_dir
from .pismo import preslovi

SLAVIC = {"sr", "hr", "bs", "me", "sh"}


def _cuda_dlls():
    """Na Windowsu pip paketi nvidia-* donose DLL-ove koje treba prijaviti."""
    if os.name != "nt":
        return
    try:
        import site
        for sp in site.getsitepackages():
            for sub in ("nvidia/cublas/bin", "nvidia/cudnn/bin"):
                p = Path(sp) / sub
                if p.exists():
                    os.add_dll_directory(str(p))
                    os.environ["PATH"] = str(p) + os.pathsep + os.environ.get("PATH", "")
    except Exception:
        pass


def _load_model(model, device):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        raise VeError("faster-whisper nije instaliran. Pokreni instalaciju (instaliraj.cmd).")
    _cuda_dlls()
    if device == "auto":
        try:
            import ctranslate2
            device = "cuda" if ctranslate2.get_cuda_device_count() > 0 else "cpu"
        except Exception:
            device = "cpu"
    if not model:
        model = "large-v3-turbo" if device == "cuda" else "small"
    log(f"Model: {model} na {'grafičkoj kartici' if device == 'cuda' else 'procesoru'} (prvi put se preuzima)")
    try:
        return WhisperModel(model, device=device, compute_type="float16" if device == "cuda" else "int8"), model
    except Exception as e:
        if device == "cuda":
            log(f"Grafička kartica nije uspela ({e}); prelazim na procesor.")
            return _load_model(None if model == "large-v3-turbo" else model, "cpu")
        raise


def transcribe(src, jezik="auto", model=None, pismo="latinica", uredjaj="auto"):
    src = resolve(src)
    meta = info(src)
    wd = work_dir(src)
    wav = wd / "zvuk16k.wav"
    log(f"Izdvajam zvuk iz {meta['fajl']} ({tc(meta['trajanje'])})")
    ffmpeg(["-i", src, "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", "-map_metadata", "-1",
            "-fflags", "+bitexact", "-flags:a", "+bitexact", wav])

    m, model_name = _load_model(model, uredjaj)
    lang = None if jezik in (None, "auto") else jezik
    import wave
    import numpy as np
    with wave.open(str(wav), "rb") as wf:
        audio = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    segments, inf = m.transcribe(audio, language=lang, word_timestamps=True, vad_filter=True,
                                 beam_size=5, condition_on_previous_text=False)
    detected = inf.language
    conv = pismo if detected in SLAVIC else None
    segs, words = [], []
    total = max(inf.duration, 0.01)
    for s in segments:
        ws = []
        for w in s.words or []:
            t = w.word.strip()
            if conv:
                t = preslovi(t, conv)
            if not t:
                continue
            ww = {"w": t, "s": round(w.start, 3), "e": round(w.end, 3), "p": round(w.probability, 3)}
            ws.append(ww)
            words.append(ww)
        text = preslovi(s.text.strip(), conv) if conv else s.text.strip()
        segs.append({"s": round(s.start, 3), "e": round(s.end, 3), "t": text, "words": ws})
        sys.stdout.write(f"\r  {min(100, s.end / total * 100):5.1f}%")
        sys.stdout.flush()
    log("")
    try:
        wav.unlink()
    except OSError:
        pass

    data = {"src": rel(src), "jezik": detected, "model": model_name, "trajanje": meta["trajanje"],
            "segmenti": segs, "reci": words}
    jp = save_json(wd / "transkript.json", data)
    (wd / "transkript.srt").write_text(_srt(segs), encoding="utf-8")
    lines = [f"[{tc(s['s'])} - {tc(s['e'])}] {s['t']}" for s in segs]
    (wd / "transkript.txt").write_text(
        f"# {rel(src)} | jezik: {detected} | {len(words)} reči\n" + "\n".join(lines) + "\n", encoding="utf-8")
    log(f"Jezik: {detected}. Segmenata: {len(segs)}, reči: {len(words)}.")
    log(f"Sačuvano: {rel(jp)}, {rel(wd / 'transkript.txt')}, {rel(wd / 'transkript.srt')}")
    return data


def _srt(segs):
    def t(x):
        ms = int(round(x * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    return "\n".join(f"{i}\n{t(s['s'])} --> {t(s['e'])}\n{s['t']}\n" for i, s in enumerate(segs, 1))


def load_transcript(src):
    """Transkript za dati izvorni fajl, ako postoji."""
    from .util import WORK
    p = WORK / Path(src).stem / "transkript.json"
    if p.exists():
        import json
        return json.loads(p.read_text(encoding="utf-8"))
    return None
