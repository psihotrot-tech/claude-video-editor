"""Pregled kadrova (slika sa sličicama) i provera gotovog videa."""
import re

from .util import ffmpeg, info, log, rel, resolve, save_json, tc, work_dir


def contact_sheet(src, n=12, kolone=4, od=None, do=None, izlaz=None):
    """Pravi jednu sliku sa N kadrova, da Claude (ili ti) vidi šta je u snimku."""
    src = resolve(src)
    m = info(src)
    a = float(od or 0)
    b = float(do or m["trajanje"])
    n = max(1, int(n))
    kol = min(int(kolone), n)
    red = (n + kol - 1) // kol
    times = [a + (b - a) * (i + 0.5) / n for i in range(n)]
    out = resolve(izlaz) if izlaz else work_dir(src) / f"pregled_{int(a)}-{int(b)}.jpg"
    w = 480 if m.get("sirina", 16) >= m.get("visina", 9) else 270
    if m["vrsta"] == "image":
        ffmpeg(["-i", src, "-vf", f"scale={w * 2}:-2", "-frames:v", "1", out])
    else:
        import shutil, tempfile
        from pathlib import Path
        td = Path(tempfile.mkdtemp(prefix="ve_"))
        try:
            for i, t in enumerate(times):
                ffmpeg(["-ss", f"{min(t, m['trajanje'] - 0.05):.3f}", "-i", src, "-frames:v", "1",
                        "-vf", f"scale={w}:-2", "-q:v", "3", td / f"f{i:03d}.jpg"])
            got = sorted(td.glob("f*.jpg"))
            for i, f in enumerate(got):
                f.rename(td / f"k{i:03d}.jpg")
            ffmpeg(["-framerate", "1", "-i", td / "k%03d.jpg", "-vf",
                    f"tile={kol}x{red}:padding=6:margin=6:color=0x202020", "-frames:v", "1", "-q:v", "3", out])
        finally:
            shutil.rmtree(td, ignore_errors=True)
    log(f"Slika: {rel(out)}")
    log("Kadrovi (redom, sleva nadesno, odozgo nadole): " + ", ".join(tc(t) for t in times))
    return out


def check(src):
    """Kontrola kvaliteta: trajanje, dimenzije, glasnoća, tišina i crni kadrovi."""
    src = resolve(src)
    m = info(src)
    r = ffmpeg(["-i", src, "-af", "ebur128=peak=true", "-vf", "blackdetect=d=0.5:pix_th=0.08",
                "-f", "null", "-"], capture=True)
    err = r.stderr
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    peak = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", err)
    black = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", err)
    res = dict(m)
    res["glasnoca_lufs"] = float(I[-1]) if I else None
    res["vrh_dbfs"] = float(peak[-1]) if peak else None
    res["crni_delovi"] = [[float(a), float(b)] for a, b in black]
    log(f"{res['fajl']}: {tc(m['trajanje'])}, {m.get('sirina')}x{m.get('visina')}, {m.get('fps')} fps")
    if res["glasnoca_lufs"] is not None:
        ok = -16.5 <= res["glasnoca_lufs"] <= -12
        log(f"Glasnoća: {res['glasnoca_lufs']} LUFS ({'u redu za mreže' if ok else 'van preporuke -14 LUFS'}), vrh {res['vrh_dbfs']} dBFS")
    if res["crni_delovi"]:
        log("Crni delovi: " + ", ".join(f"{tc(a)}-{tc(b)}" for a, b in res["crni_delovi"]))
    else:
        log("Crni delovi: nema")
    return res
