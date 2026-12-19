---
name: montaza-uz-muziku
description: Montaža više snimaka i fotografija u jedan video uz muziku, sa rezovima u ritmu (putovanja, venčanja, događaji, reklame, rekapi). Koristi kad korisnik kaže "spoji", "montiraj uz muziku", "napravi video od ovih snimaka", "travel video", "recap", "promo uz pesmu".
---

# Montaža uz muziku

1. Saznaj (ili pretpostavi i reci): koji snimci (fascikla u `ulaz/`), koja muzika, format (16:9 za YouTube, 9:16 za Reels/TikTok), dužina (podrazumevano dužina pesme, najviše 60 s za 9:16).
2. `./ve info` za sve fajlove. Za svaki snimak napravi `./ve pregled ulaz/.../x.mp4 --n 8` i **pogledaj slike** — oceni šta je lepo (kadar, svetlo, pokret), a šta mutno, mračno ili drmano.
3. `./ve ritam ulaz/<muzika>` (tempo i udarci) pa `./ve montaza ulaz/<fascikla> --muzika ulaz/<muzika> --format ... --svaki 2` za početni plan `rad/montaza_plan.json`.
   - `--svaki 1` za brze, energične pesme (>130 BPM: svaka 2–4), `--svaki 4` za spore i emotivne.
4. Uredi plan kao montažer:
   - redosled koji priča priču (dolazak → doživljaji → vrhunac → kraj; najjači kadar na početak i kraj);
   - za svaki segment izaberi najlepši deo snimka (`in`/`out` na osnovu pregleda) — trajanje segmenta ne menjaj, da rezovi ostanu na udarcu;
   - izbaci loše kadrove, ponavljaj dobre ako fali materijala;
   - usporeni snimci (`"brzina": 0.5`) za lepe trenutke, ubrzani za prelaze;
   - `"jacina": 0` za zvuk snimaka (samo muzika), ili 0.3 ako je ambijent važan;
   - opciono `"korekcija": {"kontrast": 1.08, "zasicenost": 1.15}` za ujednačen „look";
   - opciono naslov na početku (`./ve animacija Naslov ...` kao prvi segment ili `natpisi`);
   - muzika: `"nestanak": 2` na kraju; poslednji segment može imati `"nestanak": 1` (fade u crno).
5. `--pregled`, pogledaj `./ve pregled`, pa konačni `./ve render` i `./ve provera`.
