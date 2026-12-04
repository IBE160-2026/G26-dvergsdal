# Pretest-polish del 3: nivå 2-dialoger og sorteringstesten fra 5.3

## 2026-12-04 kl. 20:13 — Rikke

### Oppgave
Orkestratoren (målet for økta: «Gjør det du kan gjøre, så gjør vi det som trenger meg») ga denne underagenten punktet: «pretest-polish-storyen (`spec-pretest-polish.md`), del 2: 1. Dialogen på nivå 2 med JavaScript for å registrere en betaling og angre en eldre betaling (utsatt fra 5.2 …). 2. Dialogen på nivå 2 med JavaScript for å flytte en gjest (utsatt fra 8.1 …). 3. Sorteringstesten fra 5.3 P3 … Uten JavaScript skal alt virke som i dag (nivå 1). Fokus: åpne på «Avbryt», Escape/Avbryt gir fokus tilbake til knappen, og resultatet får fokus.» Fordi «del 2» allerede var brukt av en annen spec, heter dette del 3.

### Plan
- `bmad-build`, lett løype (ingen migrering, ingen sletting av data): [spec-pretest-polish-tier-2-dialogs.md](../../.docs/implementation-artifacts/spec-pretest-polish-tier-2-dialogs.md), godkjent av Claude på fullmakten.
- Følge mønsteret fra `household-removal.js` og `withdrawal-confirm.js`: serversiden er nivå 1, ett felles skript gjør panelet om til en modal `alertdialog`.
- Tre reviewere (Blind Hunter, Edge Case Hunter, Verification Gap), Playwright i Edge med og uten JavaScript (MT-131).

### Resultat
- Commits: spec `3ca3249`, kode og tester `d32ffe6`, MT-131 `bf4c703`, ruff `4e1a1e4`, rettelser etter gjennomgang `2c3c127`, dokumenter `09b22a1`.
- Nytt `static/js/admin-confirm-dialog.js`, brukt av bekreftelsen av betaling, angring av eldre betaling og flytting. «Avbryt» har fokus ved åpning, og «Avbryt», Escape og klikk utenfor gir fokus tilbake til «Se over», til «Angre registreringen» på samme rad eller til flytte-lenken. Resultatet («Registrert: …», «Betalingen er angret.», gjentatt bekreftelse) er et varsel med fokus, høyst ett per side.
- Angre-bekreftelsen har fått «Avbryt» og viser hva som er mottatt og statusen etterpå (`PaymentPosition.after_undo`). En angring som tjenesten ville avvist, fordi en refusjon fortsatt må dekkes, avvises nå i selve dialogen.
- Sorteringstesten fra 5.3 P3: `test_not_paid_sorts_before_a_fully_refunded_nothing_to_pay_row`. Den feiler når rekkefølgen byttes.
- Testpakken ga 2183 bestått og 4 hoppet over før gjennomgangen. ruff, djLint og `makemigrations --check` er rene. MT-131 er bestått med Playwright mot Edge ved 360 × 560, med og uten JavaScript.
- Feil KI laget og fant selv i nettleseren: «Avbryt» pekte på `…/betaling/#se-over`. Bekreftelsen var postet til samme adresse, så nettleseren byttet bare fragment og ble stående på bekreftelsen, også uten JavaScript. Rettet med `?avbrutt=1`.
- Hva reviewerne fant, og hva som ble gjort:

  | Funn | Hvem fant det | Utfall |
  |---|---|---|
  | `?avbrutt=1` virket bare én gang. Et nytt skjema sendt fra den avbrutte adressen havnet på lenkens egen adresse, og da satt brukeren fast i dialogen. | Edge Case Hunter | Godtatt. Alle skjemaene på betalingssiden har fått `action` uten spørring. |
  | Escape rett etter «Registrer betalingen» kunne lagre betalingen mens siden så avbrutt ut. | Edge Case Hunter | Godtatt. Skriptet slutter å avbryte når skjemaet er sendt. |
  | Angre-bekreftelsen kunne vise et negativt beløp. | Edge Case Hunter | Godtatt. Slike angringer avvises i dialogen. |
  | Dialogen manglet kant i tvungne farger. Det gjaldt også den eksisterende innstillingsdialogen. | Edge Case Hunter | Godtatt. Kanten er lagt til. |
  | Dialogen hadde ingen CSS. | Blind Hunter | Avvist, med bevis: CSS-en finnes i `site.css`. |
  | Varsel kunne få fokus to ganger. | Blind Hunter | Avvist: feilvarselet vises bare ved POST. |
  | Krav om en automatisk JavaScript-test. | Blind Hunter | Avvist: prosjektet har ingen JS-testløper, og dialogskriptene sjekkes i MT-rader. |

  Hele triageloggen står i specen.
- Avvik fra EXPERIENCE.md, ført som datert merknad der: resultatmeldingen er et fokusert varsel uten `role="status"`. Varselregelen fra 1.4a forbyr en live-region som finnes når siden lastes.
- Lukket i [issues.md](issues.md): betalingsdialogen, flyttedialogen og sorteringstesten (tre punkter fra 2026-12-03). Utsatt-oppføringene for 5.2 og 8.1/6.2 i `deferred-work.md` er satt til ferdige. P3 i 5.3-specen og sjekklisten i pretest-polish-specen er oppdatert.

### Åpne punkter
- Ny oppføring DW-112 i `deferred-work.md`: å gå tilbake etter en bekreftet betaling og sende skjemaet på nytt gir forhåndsvisningen en ny engangs-id. Neste bekreftelse lagrer da en betaling til. Dette er eldre enn dialogene og ikke bekreftet i nettleser. (Ikke et Rikke-punkt.)
- Skjermleser (NVDA/VoiceOver) på de nye dialogene er ikke sjekket. Det hører til Rikkes enhetssjekker i pretest-polish-storyen og står som eget punkt i issues.md.
