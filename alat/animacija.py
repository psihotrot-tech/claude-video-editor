"""Pokretanje Remotion animacija (naslovi, donja traka, slajdovi, animirani titlovi)."""
import json
import shutil

from .util import ROOT, VeError, log, rel, resolve, run, save_json, tool, WORK

KOMPOZICIJE = ["Naslov", "DonjaTraka", "Slajdovi", "Titlovi", "Brojka"]


def render_animation(kompozicija, props=None, izlaz=None, providno=False, browser=None):
    rdir = ROOT / "remotion"
    if not (rdir / "node_modules").exists():
        raise VeError("Remotion nije instaliran. Pokreni instalaciju (instaliraj.cmd).")
    if kompozicija not in KOMPOZICIJE:
        raise VeError(f"Nepoznata kompozicija '{kompozicija}'. Dostupne: {', '.join(KOMPOZICIJE)}")
    props = props or {}
    if isinstance(props, str):
        p = resolve(props) if props.strip().endswith(".json") else None
        props = json.loads(p.read_text(encoding="utf-8")) if p else json.loads(props)
    pf = save_json(WORK / "_anim" / f"{kompozicija}_props.json", props)
    ext = ".mov" if providno else ".mp4"
    out = resolve(izlaz) if izlaz else WORK / "animacije" / f"{kompozicija}{ext}"
    if providno and out.suffix != ".mov":
        out = out.with_suffix(".mov")
    out.parent.mkdir(parents=True, exist_ok=True)
    npx = tool("npx")
    args = [npx, "remotion", "render", "src/index.ts", kompozicija, str(out), f"--props={pf}", "--log=error"]
    if providno:
        args += ["--codec=prores", "--prores-profile=4444", "--pixel-format=yuva444p10le", "--image-format=png"]
    if browser:
        args += [f"--browser-executable={browser}"]
    log(f"Remotion: {kompozicija}{' (providna pozadina)' if providno else ''} ...")
    run(args, cwd=rdir)
    log(f"Gotovo: {rel(out)}")
    return out
