# Automatska montaža videa sa Claude-om

Napišeš Claude-u šta želiš, a on sam montira video:

> „Očisti `intervju.mp4` od pauza i grešaka i dodaj titlove."
> „Napravi 3 klipa za TikTok iz `podkast.mp4`."
> „Montiraj snimke iz fascikle `putovanje` uz `pesma.mp3`, vertikalno, 30 sekundi."
> „Napravi animirani uvod sa naslovom *Leto u Beogradu*."

Ispod haube rade četiri besplatna programa:

| Program | Uloga |
|---|---|
| **Claude Code** | „montažer": razume šta tražiš, čita transkript, gleda kadrove, pravi plan montaže i proverava rezultat |
| **FFmpeg** | seče, spaja, menja format, dodaje titlove, muziku i prelaze, izvozi MP4 |
| **Whisper** (faster-whisper) | pretvara govor u tekst sa tačnim vremenom svake reči — srpski i engleski |
| **Remotion** | animirani naslovi, donje trake sa imenom, slajdovi, brojke |
| **Robust Video Matting** | AI model koji odvaja osobu od pozadine u videu (preuzima se sam, 15 MB) |

## Šta ume

- **Govor u kameru** (YouTube, podkast, predavanje): seče tišine, „eee/mmm", ponovljene i pogrešne rečenice; dodaje titlove; ujednačava zvuk na −14 LUFS.
- **Kratki klipovi** (TikTok, Reels, Shorts): pronalazi najbolje momente, seče 9:16, prati lice, animirani titlovi i naslov-udica.
- **Montaža uz muziku** (putovanja, događaji, reklame): rezovi u ritmu pesme, prelazi, usporavanje, korekcija boje.
- **Zamena pozadine**: iza osobe stavlja boju, sliku, drugi video ili zamućenu pozadinu — bez zelenog platna (AI), ili precizno sa zelenim platnom.
- **Animacije**: naslovi, donje trake, objašnjenja u koracima, animirane brojke — ili ceo video bez kamere.
- Titlovi latinicom ili ćirilicom, sa ispravnim slovima Š, Đ, Č, Ć, Ž.

## Instalacija (Windows 10/11)

1. Preuzmi ovaj repozitorijum: zeleno dugme **Code → Download ZIP**, pa raspakuj (npr. u `Dokumenti\montaza`).
   *(Ili, ako imaš Git: `git clone` adresa ovog repozitorijuma.)*
2. Dupli klik na **`instaliraj.cmd`**. Instalira FFmpeg, Python, Node.js, Git, Claude Code i sve pakete. Traje 5–15 minuta; ako Windows pita za dozvolu, klikni **Da**.
3. Potreban ti je Claude nalog sa planom Pro ili Max (ili API ključ). Prvi put kad pokreneš Claude, otvoriće se pregledač za prijavu.

Mac / Linux: `./instaliraj.sh`.

Ako imaš NVIDIA grafičku karticu, prepoznavanje govora je više puta brže — instalacija to sama prepozna.

## Korišćenje

Kratko uputstvo za sve opcije: **[TUTORIJAL.md](TUTORIJAL.md)**.

1. Ubaci snimke, muziku i slike u fasciklu **`ulaz`**.
2. Dupli klik na **`Pokreni Claude.cmd`**.
3. Napiši šta želiš, običnim rečima. Claude će reći šta planira, napraviti brzi pregled, proveriti ga i izvesti gotov video u fasciklu **`izlaz`**.

Primeri:

```
Očisti ulaz/vlog.mp4: iseci pauze, eee i ponovljene rečenice, dodaj titlove u TikTok stilu.
```
```
Iz ulaz/podkast.mp4 izvuci 5 najzanimljivijih momenata od 30-45 sekundi za Instagram Reels.
```
```
Napravi video od svih snimaka u ulaz/more uz ulaz/leto.mp3, 9:16, 30 sekundi, sa naslovom "Leto 2026".
```
```
Zameni pozadinu iza mene u ulaz/intervju.mp4 slikom ulaz/kancelarija.jpg i dodaj titlove.
```
```
Napravi objašnjenje u 4 koraka kako se pravi kafa, 16:9, sa muzikom ulaz/lagana.mp3.
```

Ništa u fascikli `ulaz` se ne menja — originali su uvek sačuvani.

## Ručno (bez Claude-a)

Alat `ve` možeš koristiti i sam iz terminala (`ve.cmd` u CMD/PowerShell-u, `./ve` u Git Bash-u):

```
ve.cmd transkript ulaz/vlog.mp4 --jezik sr
ve.cmd ciscenje ulaz/vlog.mp4
ve.cmd render rad/vlog/plan.json
ve.cmd titlovi ulaz/vlog.mp4 --stil tiktok --format 9:16
ve.cmd montaza ulaz/more --muzika ulaz/leto.mp3 --format 9:16 --trajanje 30
ve.cmd animacija Naslov --props "{\"tekst\":\"Leto 2026\"}"
ve.cmd pomoc
```

Plan montaže je običan JSON fajl (opis svih polja je u `CLAUDE.md`). Animacije možeš da pregledaš i menjaš u pregledaču: `cd remotion` pa `npm run studio`.

## Kako je složeno

```
CLAUDE.md                 uputstvo za Claude: postupak, komande, format plana
.claude/skills/           veštine: montaza-govora, kratki-klipovi, montaza-uz-muziku, animacije
.claude/settings.json     dozvole (Claude sme da pokreće alat bez stalnog pitanja; ne sme da menja ulaz/)
alat/                     Python alat „ve" (transkript, čišćenje, titlovi, izvoz, ritam, pregled, provera)
remotion/                 Remotion animacije (Naslov, DonjaTraka, Slajdovi, Titlovi, Brojka)
fonts/                    Montserrat (latinica i ćirilica)
ulaz/  rad/  izlaz/       tvoji snimci / radni fajlovi / gotovi video
```

## Rešavanje problema

- **„ffmpeg nije pronađen" ili „claude nije prepoznat"** — zatvori sve prozore i ponovo pokreni `instaliraj.cmd` (novi programi postanu vidljivi tek u novom prozoru).
- **Prepoznavanje govora je sporo** — bez grafičke kartice koristi se brži model `small`; za bolju tačnost reci Claude-u „koristi model medium".
- **Titl ima pogrešnu reč** — reci Claude-u koju; on ispravi transkript i ponovo izveze.
- **Lice nije u kadru u 9:16** — reci „pomeri kadar levo/desno" ili „koristi zamućenu pozadinu".

## Licence

Kod u ovom repozitorijumu: MIT. Korišćeni programi imaju svoje licence: FFmpeg (LGPL/GPL), faster-whisper (MIT) i Whisper modeli (MIT), OpenCV (Apache 2.0), Montserrat font (SIL OFL 1.1, `fonts/OFL.txt`), ONNX Runtime (MIT). Model Robust Video Matting (GPL-3.0) se ne nalazi u repozitorijumu, već se preuzima pri prvoj upotrebi sa njegove zvanične GitHub stranice.
**Remotion** je besplatan za pojedince, neprofitne organizacije i firme do 3 zaposlena; veće firme za komercijalnu upotrebu trebaju licencu — vidi [remotion.dev/license](https://www.remotion.dev/license).
