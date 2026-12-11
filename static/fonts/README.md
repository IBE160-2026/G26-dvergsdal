# Fonter

Nettsiden henter skriftene fra egen server, aldri fra Google Fonts eller andre (PRD 3.2, AD-15, UX-DR2). Begge familiene er lisensiert under SIL Open Font License 1.1, og lisensen ligger ved siden av filene.

| Fil | Familie | Kilde | Lisens |
|---|---|---|---|
| `imperial-script-400.woff2` | Imperial Script, regular (bare navnene «Rikke & Valdemar») | [ImperialScript-Regular.ttf](https://github.com/google/fonts/blob/7af0d90b4d532ffa4b041937b560c6df4e7b1e95/ofl/imperialscript/ImperialScript-Regular.ttf) | [imperial-script-OFL.txt](imperial-script-OFL.txt) |
| `eb-garamond-roman.woff2` | EB Garamond, rett, variabel vekt 400–800 | [EBGaramond[wght].ttf](https://github.com/google/fonts/blob/7af0d90b4d532ffa4b041937b560c6df4e7b1e95/ofl/ebgaramond/EBGaramond%5Bwght%5D.ttf) | [eb-garamond-OFL.txt](eb-garamond-OFL.txt) |
| `eb-garamond-italic.woff2` | EB Garamond, kursiv, variabel vekt 400–800 | [EBGaramond-Italic[wght].ttf](https://github.com/google/fonts/blob/7af0d90b4d532ffa4b041937b560c6df4e7b1e95/ofl/ebgaramond/EBGaramond-Italic%5Bwght%5D.ttf) | [eb-garamond-OFL.txt](eb-garamond-OFL.txt) |

Kildene er hentet fra [google/fonts](https://github.com/google/fonts) på commit `7af0d90b4d532ffa4b041937b560c6df4e7b1e95` (18. november 2026). EB Garamond er variable fonter, så én fil per stil dekker både 400 (brødtekst) og 600 (etiketter og uthevinger).

## Slik ble filene laget

Kommandoene under er for bash. På Windows kjøres de i Git Bash, som følger med Git for Windows. Kjør dem i en tom mappe utenfor repoet.

Hent kildefilene fra den låste commiten:

```bash
SRC=https://raw.githubusercontent.com/google/fonts/7af0d90b4d532ffa4b041937b560c6df4e7b1e95/ofl
curl -fL -o ImperialScript-Regular.ttf "$SRC/imperialscript/ImperialScript-Regular.ttf"
curl -fL -o "EBGaramond[wght].ttf" "$SRC/ebgaramond/EBGaramond%5Bwght%5D.ttf"
curl -fL -o "EBGaramond-Italic[wght].ttf" "$SRC/ebgaramond/EBGaramond-Italic%5Bwght%5D.ttf"
sha256sum ImperialScript-Regular.ttf "EBGaramond[wght].ttf" "EBGaramond-Italic[wght].ttf"
```

`sha256sum` skal gi disse verdiene:

| Kildefil | SHA-256 |
|---|---|
| `ImperialScript-Regular.ttf` | `fa040ae596cde82559c3bcf056ac216a94efa904b848382ab85740d38df4bab7` |
| `EBGaramond[wght].ttf` | `ef9512f92f6d579e5dc75af59a5a4b1b8b47d2eda89e00b954d44520e5369027` |
| `EBGaramond-Italic[wght].ttf` | `bba2c4499c93c9612b90b9825d32b07da52fce2fe57562a1eb6b833553f93c4e` |

Filene er så kuttet ned til latinske tegn (med æ, ø og å, «», ·, –, … og pilen ←) og lagret som WOFF2.

- **Imperial Script** beholder alle OpenType-funksjonene.
- **EB Garamond** beholder bare funksjonene siden bruker (hastighet runde 2, 11. desember 2026, [spec-hastighet-runde-2.md](../../.docs/implementation-artifacts/spec-hastighet-runde-2.md)). Det er nettleserens faste (blant annet kerning, ligaturer og aksenter), linjetall (`lnum`), tabelltall (`tnum`) og kapitéler (`smcp`, `c2sc`). Gammeldagse tall (`onum`, `pnum`) brukes ikke, men beholdes som margin, fordi de koster lite. Snirkler, stilsett og andre alternative tegn som siden aldri bruker, er tatt ut. Testen `test_body_fonts_keep_the_features_the_css_uses` sjekker at funksjonene siden bruker, fortsatt finnes.
- **Størrelsene** gikk fra 113 820 til 63 600 byte for den rette og fra 129 464 til 68 528 byte for kursiven.
- **Kontrollert:** sidene ble tegnet likt før og etter, piksel for piksel, i Edge og WebKit, med bildene skjult.
- **Imperial Script ble ikke endret:** uten hinting ble kantene på navnene litt annerledes, og med hinting ble filen ikke mindre.

Kommandoene kjøres i samme mappe:

```bash
UNICODES="U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2190-2193,U+2212,U+2215,U+FEFF,U+FFFD"
uvx --from "fonttools[woff]==4.68.0" --with brotli==1.2.1 pyftsubset ImperialScript-Regular.ttf --unicodes="$UNICODES" --layout-features='*' --flavor=woff2 --output-file=imperial-script-400.woff2
uvx --from "fonttools[woff]==4.68.0" --with brotli==1.2.1 pyftsubset "EBGaramond[wght].ttf" --unicodes="$UNICODES" --layout-features+=lnum,tnum,onum,pnum,smcp,c2sc --flavor=woff2 --output-file=eb-garamond-roman.woff2
uvx --from "fonttools[woff]==4.68.0" --with brotli==1.2.1 pyftsubset "EBGaramond-Italic[wght].ttf" --unicodes="$UNICODES" --layout-features+=lnum,tnum,onum,pnum,smcp,c2sc --flavor=woff2 --output-file=eb-garamond-italic.woff2
```

Med fonttools 4.68.0 og brotli 1.2.1 ga dette filene som ligger her:

| Fil | Størrelse | SHA-256 |
|---|---|---|
| `imperial-script-400.woff2` | 35 584 byte | `000f14b10faa5a8e7cb82e6a3b0b1cf77f1fceaa64e9db1f49e4473e26535b0b` |
| `eb-garamond-roman.woff2` | 63 600 byte | `fa5c8ea2fc86bac534e6cd869e857ed6794fb4c341043e14eef94a0b0e1a06b2` |
| `eb-garamond-italic.woff2` | 68 528 byte | `8019c9ede3e4c8404bfa17fcf7019e40c63cb2d602606360c8062f9a9e1424f5` |

En annen versjon av fonttools eller brotli kan gi andre byte, selv om fontene er like. Tegnområdet er det samme som Google Fonts bruker for «latin», pluss pilene U+2190–2193 (for «← Tilbake til invitasjonen»). Imperial Script har ingen pil, men den brukes bare til navnene. Trenger siden en ny OpenType-funksjon (for eksempel `font-variant-ligatures: discretionary-ligatures` eller et stilsett), må den legges til i `--layout-features+=` og filene lages på nytt. Ellers faller nettleseren tilbake til vanlige tegn uten å si fra.
