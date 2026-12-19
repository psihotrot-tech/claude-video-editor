# Tutorijal

Kratko uputstvo za sve što program ume. Ne treba ništa da znate o programiranju: Claude-u pišete običnim rečima, kao montažeru.

---

## 1. Osnove (važi za sve)

1. **Ubacite fajlove** u fasciklu **`ulaz`**: snimke, slike, muziku. Dajte im kratka imena, bez razmaka (`vlog.mp4`, `pesma.mp3`).
2. **Pokrenite** dvoklikom **`Pokreni Claude.cmd`**.
3. **Napišite** šta želite.
4. Claude kaže šta planira, napravi **brzi pregled** i proveri ga.
5. Gotov video je u fascikli **`izlaz`**.

Originali u `ulaz` se **nikad ne menjaju**.

**Ispravke:** posle pregleda samo napišite šta da promeni: *„sporije“*, *„titlovi veći“*, *„izbaci deo od 0:40 do 0:55“*.

---

## 2. Čišćenje govora (YouTube, podkast, predavanje)

Seče pauze, „eee“, „mmm“, ponovljene i pogrešne rečenice i ujednačava zvuk.

```
Očisti ulaz/vlog.mp4: iseci pauze, eee i ponovljene rečenice.
```

Dodatne želje:
- *„…i dodaj titlove“*
- *„…povremeno zumiraj na lice“*
- *„…ostavi malo više vazduha između rečenica“* (ako je previše isečeno)

---

## 3. Titlovi

Prave se iz govora, srpski ili engleski, latinicom ili ćirilicom.

```
Dodaj titlove na ulaz/video.mp4 u TikTok stilu.
```

| Stil | Kako izgleda |
|---|---|
| **tiktok** | 2–4 reči, trenutna reč obojena |
| **jedna reč** | jedna po jedna reč, velika |
| **klasični** | cele rečenice dole, kao na TV-u |

Možete birati i boju, veličinu, poziciju (*„gore“*, *„na sredini“*) i pismo (*„ćirilicom“*).
Ako titl ima pogrešnu reč: *„umesto 'zbima' piše 'svima'“*.

---

## 4. Kratki klipovi (TikTok, Reels, Shorts)

Iz dugog videa izvlači najbolje momente, seče ih vertikalno (9:16), prati lice i dodaje titlove i naslov.

```
Iz ulaz/podkast.mp4 izvuci 5 najzanimljivijih momenata od 30–45 sekundi za Reels.
```

Prvo dobijete spisak momenata sa objašnjenjem zašto su izabrani, a vi kažete koje da napravi.

---

## 5. Montaža uz muziku (putovanja, događaji, reklame)

Spaja više snimaka i slika, rezovi padaju na udarce pesme.

```
Napravi video od snimaka u ulaz/more uz ulaz/leto.mp3, 9:16, 30 sekundi.
```

Smernice:
- **dinamika:** *„rez na svaki udarac“* / *„smireno, duži kadrovi“*
- **prelazi:** *„obični rezovi“*, *„meko pretapanje“*, *„klizanje“*, *„krug“*
- **brzina:** *„uspori najlepše kadrove“*
- **boje:** *„toplije boje“*, *„crno-belo“*

Za više snimaka napravite fasciklu u `ulaz` (npr. `ulaz/more`) i stavite sve u nju.

---

## 6. Zamena pozadine

Iza osobe stavlja drugu pozadinu, sa zelenim platnom ili bez njega.

```
Zameni pozadinu iza mene u ulaz/ja.mp4 slikom ulaz/plaza.jpg.
```

| Nova pozadina | Kako tražite |
|---|---|
| boja | *„tamnoplava pozadina“* |
| slika | *„stavi ulaz/plaza.jpg kao pozadinu“* |
| video | *„stavi ulaz/oblaci.mp4 kao pozadinu“* (ponavlja se ako je kraći) |
| zamućena | *„zamuti pozadinu“* |

Traje nekoliko minuta za minut snimka. Najbolje je sa dobrim osvetljenjem i odećom koja se razlikuje od pozadine.

---

## 7. Animacije

| Animacija | Primer |
|---|---|
| **Naslov** | *„animirani naslov 'Leto 2026' na početku“* |
| **Traka sa imenom** | *„traka sa imenom 'Ana Petrović, reditelj' kad počne da priča“* |
| **Slajdovi** | *„objašnjenje u 4 koraka kako se pravi kafa“* |
| **Brojka** | *„animirana brojka 10.000+ korisnika“* |
| **Animirani titlovi** | *„raskošniji animirani titlovi“* |

Birate boje, tekst, trajanje i stil pojavljivanja (*„da iskoči“*, *„lagano da se pojavi“*).
Moguć je i **ceo video bez kamere**: *„napravi promo od 20 s samo od animacija, uz ulaz/muzika.mp3“*.

---

## 8. Formati

| Format | Za šta |
|---|---|
| **16:9** | YouTube, računar, TV |
| **9:16** | TikTok, Reels, Shorts |
| **1:1** | kvadrat za Instagram/Facebook objavu |
| **4:5** | Instagram objava (veća na telefonu) |

```
Napravi i verziju 9:16 istog videa.
```

---

## 9. Muzika i zvuk

- *„dodaj ulaz/pesma.mp3 tiho ispod govora“*: muzika se sama utiša dok neko priča.
- *„muzika da počne od refrena“*, *„da se lagano utiša na kraju“*.
- Glasnoća se uvek ujednači po standardu za društvene mreže (−14 LUFS).

---

## 10. Primer celog zahteva

```
Montiraj ulaz/intervju.mp4 za Reels:
- iseci pauze i greške
- pozadinu iza mene zameni slikom ulaz/kancelarija.jpg
- titlovi TikTok stil, žuta boja
- na početku traka sa imenom "Marko Ilić, trener"
- ispod tiho ulaz/muzika.mp3
- 9:16, najviše 60 sekundi
```

---

## Ako nešto ne radi

| Problem | Rešenje |
|---|---|
| „Claude Code nije instaliran“ | pokrenite **`instaliraj.cmd`** i sačekajte zeleno „Gotovo!“ |
| prepoznavanje govora je sporo | napišite *„koristi model medium“* (bez NVIDIA kartice) |
| lice nije u kadru u 9:16 | *„pomeri kadar levo“* ili *„koristi zamućenu pozadinu“* |
| ivice oko osobe su loše | *„probaj ponovo pozadinu, ivice oko kose su loše“* |
| treba vam nova verzija programa | preuzmite ZIP sa GitHub-a, raspakujte preko stare fascikle, pokrenite **`instaliraj.cmd`** |

**Šta program ne može:** da izmisli slike ili snimke koji ne postoje (sve mora da dođe iz vaših fajlova ili animacija) i da objavljuje na mreže umesto vas.
