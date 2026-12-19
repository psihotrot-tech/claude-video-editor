---
name: animacije
description: Animirani naslovi, donje trake sa imenom, slajdovi sa objašnjenjem, animirane brojke i titlovi pomoću Remotion-a, kao i ceo video bez kamere (objašnjenje, promo, najava). Koristi kad korisnik traži "animaciju", "animirani naslov", "intro", "outro", "donju traku", "lower third", "objašnjenje u koracima", "motion graphics", "promo video bez snimaka".
---

# Animacije (Remotion)

Komanda: `./ve animacija <Kompozicija> --props '<JSON>' [--providno] [--izlaz rad/animacije/ime.mp4]`
Na Windowsu u PowerShell-u je lakše props zapisati u fajl: `--props rad/props.json`.

Zajedničke opcije u props: `sirina`, `visina` (npr. 1080 i 1920 za 9:16), `fps`, `trajanje` (s), `pozadina` (boja ili `"providno"`), `boja` (akcenat), `tekstBoja`.

| Kompozicija | Props | Upotreba |
|---|---|---|
| `Naslov` | `tekst`, `podnaslov` | uvod, naslovna kartica, poglavlja |
| `DonjaTraka` | `ime`, `uloga`, `strana` (levo/desno) | ime sagovornika — uvek `--providno` i preko videa kao `preklapanja` |
| `Slajdovi` | `slajdovi: [{naslov, tekst}]`, `poSlajdu` (s) | koraci, saveti, objašnjenja, promo |
| `Brojka` | `od`, `do`, `prefiks`, `sufiks`, `opis`, `decimala` | statistika, cena, rezultat |
| `Titlovi` | `reci: [{w, s, e}]`, `recPoRedu`, `pozicija` (0–1) | raskošniji animirani titlovi kao `--providno` preklapanje |

Postupak:
1. Napravi animaciju u formatu gotovog videa (iste `sirina`/`visina`).
2. Sa pozadinom (`Naslov`, `Slajdovi`, `Brojka`) → ubaci kao segment u plan: `{"src": "rad/animacije/Naslov.mp4"}`.
   Providno (`--providno`, .mov) → ubaci u `preklapanja` sa `pocetak`.
3. Pogledaj rezultat `./ve pregled rad/animacije/<ime>.mp4 --n 6` pre ubacivanja.
4. Za ceo video bez kamere: niz animacija kao segmenti + muzika iz `ulaz/` + `"prelaz": {"tip": "pretapanje"}`.

Nova vrsta animacije: napravi novu komponentu u `remotion/src/`, registruj je u `remotion/src/Root.tsx` (sa `calculateMetadata={meta(...)}`), dodaj naziv u `KOMPOZICIJE` u `alat/animacija.py`. Korisnik može da pregleda i menja animacije u pregledaču: `cd remotion && npm run studio`.
Remotion je besplatan za pojedince i firme do 3 zaposlena; veće firme trebaju licencu (remotion.dev/license).
