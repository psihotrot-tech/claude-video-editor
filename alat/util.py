"""Zajednički pomoćni alati: putanje, pokretanje ffmpeg-a, čitanje podataka o fajlu."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IN = ROOT / "ulaz"
WORK = ROOT / "rad"
OUT = ROOT / "izlaz"
FONTS = ROOT / "fonts"

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass


class VeError(Exception):
    pass


def log(msg=""):
    print(msg, flush=True)


def tool(name):
    p = shutil.which(name)
    if not p:
        raise VeError(f"Program '{name}' nije pronađen. Pokreni instalaciju (instaliraj.cmd) pa otvori novi terminal.")
    return p


def run(args, cwd=None, capture=False):
    """Pokreće program; kod greške prikazuje kraj izlaza i prekida."""
    args = [str(a) for a in args]
    r = subprocess.run(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        tail = "\n".join((r.stderr or r.stdout or "").strip().splitlines()[-25:])
        raise VeError(f"Komanda nije uspela: {Path(args[0]).name} ...\n{tail}")
    return r if capture else None


def ffmpeg(args, cwd=None, capture=False):
    return run([tool("ffmpeg"), "-hide_banner", "-y", *args], cwd=cwd, capture=capture)


def resolve(p):
    """Putanja relativna u odnosu na koren projekta (ili apsolutna)."""
    p = Path(p)
    if not p.is_absolute():
        cand = Path.cwd() / p
        p = cand if cand.exists() else ROOT / p
    return p.resolve()


def rel(p):
    p = Path(p).resolve()
    try:
        return p.relative_to(ROOT).as_posix()
    except ValueError:
        return p.as_posix()


def probe(path):
    path = resolve(path)
    if not path.exists():
        raise VeError(f"Fajl ne postoji: {path}")
    r = run([tool("ffprobe"), "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path], capture=True)
    return json.loads(r.stdout)


IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif", ".tif", ".tiff"}
AUDIO_EXT = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg", ".opus", ".wma"}
VIDEO_EXT = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v", ".mts", ".m2ts", ".wmv", ".3gp"}


def kind(path):
    e = Path(path).suffix.lower()
    if e in IMAGE_EXT:
        return "image"
    if e in AUDIO_EXT:
        return "audio"
    return "video"


def info(path):
    """Kratak opis fajla: trajanje, dimenzije, fps, rotacija, da li ima zvuk."""
    d = probe(path)
    v = next((s for s in d["streams"] if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")), None)
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    dur = float(d["format"].get("duration") or (v or {}).get("duration") or 0)
    out = {"fajl": rel(resolve(path)), "vrsta": kind(path), "trajanje": round(dur, 3), "zvuk": bool(a)}
    if v:
        w, h = int(v.get("width", 0)), int(v.get("height", 0))
        rot = 0
        for sd in v.get("side_data_list", []) or []:
            if "rotation" in sd:
                rot = int(float(sd["rotation"]))
        rot = int(v.get("tags", {}).get("rotate", rot) or rot)
        if abs(rot) % 180 == 90:
            w, h = h, w
        fr = v.get("avg_frame_rate") or v.get("r_frame_rate") or "0/1"
        try:
            n, m = fr.split("/")
            fps = round(float(n) / float(m), 3) if float(m) else 0
        except Exception:
            fps = 0
        out.update({"sirina": w, "visina": h, "fps": fps, "kodek": v.get("codec_name")})
    return out


def work_dir(src):
    d = WORK / Path(src).stem
    d.mkdir(parents=True, exist_ok=True)
    return d


def save_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    return path


def load_json(path):
    return json.loads(Path(resolve(path)).read_text(encoding="utf-8"))


def tc(s):
    """Sekunde -> mm:ss.cc"""
    s = max(0.0, float(s))
    return f"{int(s // 60):02d}:{s % 60:05.2f}"
