"""ve — alat za automatsku montažu. Pokreni:  ./ve pomoc"""
import argparse
import json
import sys

from .util import VeError, log


def main(argv=None):
    ap = argparse.ArgumentParser(prog="ve", description="Automatska montaža videa (FFmpeg + Whisper + Remotion).")
    sp = ap.add_subparsers(dest="cmd")

    p = sp.add_parser("info", help="podaci o fajlu (trajanje, dimenzije, zvuk)")
    p.add_argument("fajlovi", nargs="+")

    p = sp.add_parser("transkript", help="prepoznaj govor sa vremenom svake reči")
    p.add_argument("fajl")
    p.add_argument("--jezik", default="auto", help="auto | sr | en | hr ...")
    p.add_argument("--model", default=None, help="tiny | base | small | medium | large-v3 | large-v3-turbo")
    p.add_argument("--pismo", default="latinica", help="latinica | cirilica (za srpski)")
    p.add_argument("--uredjaj", default="auto", help="auto | cpu | cuda")

    p = sp.add_parser("tisine", help="pronađi tišine")
    p.add_argument("fajl")
    p.add_argument("--db", type=float, default=-35)
    p.add_argument("--min", type=float, default=0.5)

    p = sp.add_parser("ciscenje", help="napravi plan bez tišina i poštapalica")
    p.add_argument("fajl")
    p.add_argument("--db", type=float, default=-35, help="prag tišine u dB (tiše od ovoga = tišina)")
    p.add_argument("--min", type=float, default=0.45, help="najkraća tišina koja se seče (s)")
    p.add_argument("--pad", type=float, default=0.12, help="koliko vazduha ostaviti oko reči (s)")
    p.add_argument("--format", default="izvorni")
    p.add_argument("--bez-postapalica", action="store_true")

    p = sp.add_parser("render", help="izvezi video iz plana (plan.json)")
    p.add_argument("planovi", nargs="+")
    p.add_argument("--pregled", action="store_true", help="brzi pregled u maloj rezoluciji")
    p.add_argument("--zadrzi", action="store_true", help="ne briši privremene fajlove")

    p = sp.add_parser("titlovi", help="brzo: dodaj titlove na ceo snimak")
    p.add_argument("fajl")
    p.add_argument("--stil", default="tiktok", help="tiktok | klasicni | jednarec")
    p.add_argument("--format", default="izvorni")
    p.add_argument("--jezik", default="auto")
    p.add_argument("--pozicija", default=None)
    p.add_argument("--izlaz", default=None)

    p = sp.add_parser("ritam", help="pronađi tempo i udarce u muzici")
    p.add_argument("fajl")

    p = sp.add_parser("montaza", help="plan montaže snimaka u ritmu muzike")
    p.add_argument("klipovi", help="fascikla sa snimcima/slikama")
    p.add_argument("--muzika", required=True)
    p.add_argument("--svaki", type=int, default=2, help="rez na svakih N udaraca")
    p.add_argument("--format", default="16:9")
    p.add_argument("--trajanje", type=float, default=None)
    p.add_argument("--prelaz", default=None)

    p = sp.add_parser("pregled", help="slika sa kadrovima iz snimka (za vizuelnu proveru)")
    p.add_argument("fajl")
    p.add_argument("--n", type=int, default=12)
    p.add_argument("--kolone", type=int, default=4)
    p.add_argument("--od", type=float, default=None)
    p.add_argument("--do", type=float, default=None)
    p.add_argument("--izlaz", default=None)

    p = sp.add_parser("provera", help="kontrola gotovog videa (glasnoća, crni kadrovi)")
    p.add_argument("fajl")

    p = sp.add_parser("fokus", help="gde je lice u kadru (za vertikalni isečak)")
    p.add_argument("fajl")
    p.add_argument("--od", type=float, default=0)
    p.add_argument("--do", type=float, default=None)

    p = sp.add_parser("animacija", help="Remotion animacija: Naslov, DonjaTraka, Slajdovi, Titlovi, Brojka")
    p.add_argument("kompozicija")
    p.add_argument("--props", default="{}", help="JSON tekst ili putanja do .json fajla")
    p.add_argument("--izlaz", default=None)
    p.add_argument("--providno", action="store_true", help="providna pozadina (.mov) za preklapanje")
    p.add_argument("--browser", default=None, help=argparse.SUPPRESS)

    p = sp.add_parser("pozadina", help="zameni pozadinu iza osobe (zeleno platno ili AI)")
    p.add_argument("fajl")
    p.add_argument("--pozadina", default="zamuceno", help='boja "#1a1a2e", slika, video ili "zamuceno"')
    p.add_argument("--od", type=float, default=0)
    p.add_argument("--do", type=float, default=None)
    p.add_argument("--metoda", default="auto", help="auto | zeleno | ai")
    p.add_argument("--providno", action="store_true", help="samo osoba, providna pozadina (.mov)")
    p.add_argument("--brzo", action="store_true", help="brže, malo grublje ivice")
    p.add_argument("--izlaz", default=None)

    sp.add_parser("pomoc", help="kratko uputstvo")

    a = ap.parse_args(argv)
    try:
        if a.cmd in (None, "pomoc"):
            ap.print_help()
        elif a.cmd == "info":
            from .util import info
            for f in a.fajlovi:
                log(json.dumps(info(f), ensure_ascii=False))
        elif a.cmd == "transkript":
            from .transkript import transcribe
            transcribe(a.fajl, a.jezik, a.model, a.pismo, a.uredjaj)
        elif a.cmd == "tisine":
            from .ciscenje import detect_silences
            from .util import tc
            s = detect_silences(a.fajl, a.db, a.min)
            for x, y in s:
                log(f"{tc(x)} - {tc(y)}  ({y - x:.2f} s)")
            log(f"Ukupno: {len(s)} tišina, {sum(y - x for x, y in s):.1f} s")
        elif a.cmd == "ciscenje":
            from .ciscenje import cleanup_plan
            cleanup_plan(a.fajl, a.db, a.min, a.pad, not a.bez_postapalica, a.format)
        elif a.cmd == "render":
            from .render import render
            for pl in a.planovi:
                render(pl, a.pregled, a.zadrzi)
        elif a.cmd == "titlovi":
            from pathlib import Path
            from .render import render
            from .transkript import load_transcript, transcribe
            from .util import info, rel, resolve, save_json, work_dir
            src = resolve(a.fajl)
            if not load_transcript(src):
                transcribe(src, a.jezik)
            m = info(src)
            plan = {"izlaz": a.izlaz or f"izlaz/{src.stem}_titlovi.mp4", "format": a.format,
                    "segmenti": [{"src": rel(src), "in": 0, "out": m["trajanje"], "fokus_x": "auto"}],
                    "titlovi": {"stil": a.stil, **({"pozicija": a.pozicija} if a.pozicija else {})}, "glasnoca": True}
            render(save_json(work_dir(src) / "plan_titlovi.json", plan))
        elif a.cmd == "ritam":
            from .ritam import beats
            beats(a.fajl)
        elif a.cmd == "montaza":
            from .ritam import montage_plan
            montage_plan(a.klipovi, a.muzika, a.svaki, a.format, a.trajanje, a.prelaz)
        elif a.cmd == "pregled":
            from .provera import contact_sheet
            contact_sheet(a.fajl, a.n, a.kolone, a.od, getattr(a, "do"), a.izlaz)
        elif a.cmd == "provera":
            from .provera import check
            check(a.fajl)
        elif a.cmd == "fokus":
            from .fokus import focus_x
            log(f"fokus_x = {focus_x(a.fajl, a.od, getattr(a, 'do')):.3f}")
        elif a.cmd == "pozadina":
            from .pozadina import zameni
            zameni(a.fajl, a.pozadina, a.od, getattr(a, "do"), a.metoda, a.izlaz, a.providno, a.brzo)
        elif a.cmd == "animacija":
            from .animacija import render_animation
            render_animation(a.kompozicija, a.props, a.izlaz, a.providno, a.browser)
    except VeError as e:
        print(f"GREŠKA: {e}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        sys.exit(130)
    except Exception as e:  # kratka poruka umesto dugog ispisa; VE_DEBUG=1 za ceo ispis
        import os
        if os.environ.get("VE_DEBUG"):
            raise
        print(f"GREŠKA ({type(e).__name__}): {e}", file=sys.stderr)
        print("Za detalje pokreni ponovo sa VE_DEBUG=1.", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
