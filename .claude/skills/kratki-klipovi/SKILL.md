---
name: kratki-klipovi
description: Pravljenje kratkih vertikalnih klipova (TikTok, Instagram Reels, YouTube Shorts) iz dužeg videa — pronalazi najzanimljivije trenutke, seče ih na 9:16, centrira lice, dodaje animirane titlove i naslov. Koristi kad korisnik traži "klipove", "shorts", "reels", "tiktok", "najbolje delove", "viralne momente", "highlights".
---

# Kratki klipovi

1. `./ve info` i `./ve transkript ulaz/<snimak>`. Pročitaj ceo `transkript.txt`.
2. Izaberi momente (podrazumevano 3, ili koliko korisnik traži), svaki 20–60 s (ili koliko traži):
   - počinje **jakom prvom rečenicom** (udica u prve 2 s: pitanje, iznenađenje, smela tvrdnja, broj);
   - ima jednu zaokruženu misao, priču ili savet i završava se prirodno (kraj rečenice);
   - razumljiv je bez ostatka videa;
   - smešno, emotivno, korisno ili kontroverzno ima prednost.
   Za svaki: početak, kraj, ocena 1–10 i jedna rečenica zašto. Pokaži korisniku spisak pre izvoza (osim ako je rekao „samo uradi").
3. Za svaki klip napravi `rad/<snimak>/klip_N.json`:
   ```json
   {"izlaz": "izlaz/<snimak>_klip_N.mp4", "format": "9:16", "fps": 30,
    "segmenti": [{"src": "ulaz/<snimak>", "in": 0, "out": 0, "fokus_x": "auto"}],
    "titlovi": {"stil": "tiktok", "reci_po_redu": 3},
    "natpisi": [{"tekst": "KRATAK NASLOV-UDICA", "pocetak": 0, "kraj": 3, "pozicija": "gore", "velicina": 0.9}],
    "glasnoca": true}
   ```
   - Unutar klipa izbaci tišine duže od ~0.4 s (više segmenata iz istog izvora) — kratki klipovi moraju biti brzi.
   - Naslov-udica: 2–6 reči, velikim slovima, na jeziku snimka.
   - Ako na snimku nema lica (ekran, pejzaž) koristi `"uklapanje": "zamuceno"` umesto `fokus_x`.
4. Brzi pregled jednog klipa (`--pregled`), proveri sliku iz `./ve pregled` (lice u kadru? titlovi ne prekrivaju lice?), pa izvezi sve: `./ve render rad/<snimak>/klip_*.json`.
5. `./ve provera` za svaki i javi spisak fajlova sa trajanjem i naslovom.
