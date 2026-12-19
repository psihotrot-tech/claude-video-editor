---
name: zamena-pozadine
description: Zamena ili zamućenje pozadine iza osobe u videu — sa zelenim platnom ili bez njega (AI odvaja osobu). Koristi kad korisnik kaže "promeni pozadinu", "skloni pozadinu", "zameni pozadinu slikom/bojom/videom", "zamuti pozadinu", "green screen", "remove background", "izdvoji osobu".
---

# Zamena pozadine

Komanda: `./ve pozadina ulaz/<snimak> --pozadina <nova> [--od S --do S] [--metoda auto|zeleno|ai] [--providno] [--brzo]`

- `--pozadina`: boja (`"#1d3557"`), slika (`ulaz/kancelarija.jpg`), video koji se ponavlja (`ulaz/grad.mp4`) ili `zamuceno` (originalna pozadina, zamućena — „portret" izgled).
- `--metoda auto` sama prepozna zeleno/plavo platno (brzo, FFmpeg); inače koristi AI (Robust Video Matting, radi na procesoru oko 5–15 kadrova u sekundi — za 1 min snimka računaj 2–6 min).
- `--providno` → `.mov` sa samo osobom, za `preklapanja` preko drugog videa ili animacije.
- `--brzo` → brže, malo grublje ivice (dobro za probu).

Postupak:
1. Ako korisnik nije rekao koju pozadinu, pitaj ili predloži 2–3 (boja brenda, zamućena, njegova slika iz `ulaz/`).
2. Probaj prvo kratak deo: `./ve pozadina ulaz/x.mp4 --pozadina ... --od 0 --do 5 --brzo`, pa `./ve pregled rad/x/pozadina_*.mp4 --n 4` i pogledaj ivice (kosa, ruke, ramena).
3. Za ceo video u okviru montaže stavi `"pozadina": "..."` u segmente plana — render sam zameni pozadinu samo za delove koji ostaju (štedi vreme), a titlovi i rezovi rade normalno. Brzi pregled (`--pregled`) koristi brži režim.
4. Napomene za korisnika: najbolji rezultat je kad je osoba jasno odvojena od pozadine i dobro osvetljena; predmeti koje osoba drži ponekad delimično nestanu; sa zelenim platnom ivice su najčistije.
