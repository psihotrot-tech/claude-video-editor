---
name: montaza-govora
description: Čišćenje snimka u kome neko priča u kameru (YouTube, podkast, predavanje, vlog) — seče tišine, poštapalice, ponovljene i pogrešne rečenice, dodaje titlove i ujednačava zvuk. Koristi kad korisnik kaže "očisti", "iseci pauze", "izbaci greške", "dodaj titlove", "montiraj ovaj razgovor", "remove silences", "jump cuts".
---

# Montaža govora

1. `./ve info ulaz/<snimak>` i `./ve transkript ulaz/<snimak> --jezik sr|en` (ako jezik nije poznat: `--jezik auto`).
2. Pročitaj ceo `rad/<snimak>/transkript.txt`.
3. `./ve ciscenje ulaz/<snimak>` → `rad/<snimak>/plan.json` (već bez tišina i eee/mmm/um/uh).
   - Previše „sečen" govor: povećaj `--pad 0.18` ili `--min 0.7`. Ostale tišine: smanji `--db -30` (bučna prostorija) ili `--db -40` (tiha).
4. Dopuni plan ručno iz `transkript.json` (vremena reči):
   - **Ponovljeni pokušaji** („Danas ću... ne. Danas ću vam pokazati...") → izbaci raniji pokušaj, zadrži poslednji ceo.
   - **Lažni počeci i prekinute rečenice** → izbaci.
   - Poštapalice koje alat ne hvata automatski („ovaj", „znači", „kao", „like", „you know", „so") — izbaci samo kad su očigledno višak.
   - Seci 0.05–0.12 s pre prve reči i posle poslednje reči dela koji ostaje.
   - Segmente koji se dodiruju spoji u jedan.
5. Dodaj u plan po potrebi: `"titlovi": {"stil": "tiktok"}` (ili `klasicni` za duže, ozbiljnije sadržaje), `"glasnoca": true`, povremeni `"zum": 1.12` na svakom drugom ili trećem segmentu (dinamika „jump cut" kao kod jutjubera), muziku sa `"stisavanje": true, "jacina": 0.12`.
6. Reci korisniku: trajanje pre/posle, šta je izbačeno (npr. „3 ponovljene rečenice, 41 pauza").
7. `./ve render rad/<snimak>/plan.json --pregled` → `./ve pregled izlaz/<...>_pregled.mp4 --n 12` → pogledaj sliku.
8. `./ve render rad/<snimak>/plan.json` → `./ve provera izlaz/<...>.mp4` → javi rezultat.

Ako korisnik traži i vertikalnu verziju: kopiraj plan, promeni `izlaz`, `"format": "9:16"`, dodaj `"fokus_x": "auto"` na segmente.
