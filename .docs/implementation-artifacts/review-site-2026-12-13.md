# Site review before submission, 2026-12-13

Rikke asked for it before leaving for eight hours, two days before submission, verbatim: «Når du er ferdig med denne oppgaven kjør en grundig gjennomgang av nettsiden. Det er straks frist og jeg ønkser at alt er så bra som mulig.»

Claude ran the review alone and fixed what was technical. Anything that changes the look or the wording Rikke chose is listed for her under «For Rikke» and left unchanged, because DESIGN.md wins (AGENTS.md).

## What was checked, and how

| Check | How | Result |
|---|---|---|
| A fresh install, following README only | New git worktree: `uv sync --locked`, `migrate`, `seed_testdata`, `runserver` | Works with no extra steps |
| Every guest and admin page at 320, 390, 768 and 1280 px | Playwright in Edge, 24 addresses per width (96 page loads), with reduced motion | No console errors, no failed requests, no sideways scrolling. The only overflow was Django's own debug 404 page, which the live site never shows |
| Accessibility rules | axe-core (`axe-playwright-python`) at 390 and 1280 px, 48 runs | No violations |
| Error pages as on the live site | `DEBUG=false`, `collectstatic`, axe and overflow at 320 and 1280 px | No violations, nothing missing |
| Impeccable's detector | `impeccable detect` on eight pages at 390 and 1280 px | Two findings, both false: the place line's 0.08em tracking is short uppercase text that Rikke chose (2026-11-21), and «low contrast» on a legend is the detector reading the green page behind the paper sheet, not the cream sheet the text sits on |
| Keyboard | Tab through the envelope, the front page and the first RSVP step | Every stop has a 3 px focus ring. Enter on the envelope opens it, and focus lands on the invitation when the animation ends (about 7 s) |
| The whole RSVP as Mona | Each step sent empty first, then filled in, through «Se over svarene» and «Send svaret» | Each empty step names the field and the person. The answer is saved, and the receipt and the totals are right |
| Admin forms with empty and wrong input | Playwright and Django's test client | Three places showed Django's own messages (below, fixed) |
| The counts on Oversikt | Checked by hand against the test data | 14 guests, 7 households and the bed, meal, allergy and payment sums all add up |
| Text the guests read | All visible text on the front page, the three info pages, the privacy page and G1 | No spelling errors found. The placeholders on «Praktisk informasjon» remain (below) |
| Dead code and leftovers | `vulture`, and searches for TODO, FIXME, `console.log`, `print` and commented-out code | Nothing. Vulture's hits are Django entry points (views, settings, management commands) |
| Dependencies | `pip-audit` on the locked packages | Django 6.1.3 had seven known vulnerabilities. Fixed by upgrading to 6.1.4 (PR #161) |
| The live site and the demo | `curl` on the live front page, the demo pages and the demo login | All 200. The demo's answer deadline was 10 January 2027, not 1 March 2027 as README says (below, fixed) |

## Fixed

- **Django 6.1.4** (PR #161): a security release within 6.1. Afterwards `pip-audit` finds no known vulnerabilities.
- **The demo's deadline** is back to Monday 1 March 2027, set under Innstillinger as README describes. The demo was reset on 2026-12-11, and `seed_testdata` gives only 30 days, so the form would have locked on 10 January 2027, possibly during grading.
- **README** (PR #160): five screenshots in `docs/skjermbilder/`, and the status box updated from 4 to 13 December. The old box still listed the phone and screen-reader tests as remaining, though most were done.
- **Empty «Legg til husstand»** said «Vennligst send inn minst 1 skjema.», Django's own text about forms. Now it says «Legg til minst én person.». A tampered count above eight says «En husstand kan ha høyst 8 personer.» (`dashboard/household_edit.py`).
- **An empty payment, an empty price and an empty or unknown move target** said «Feltet er påkrevet.» or «Velg et gyldig valg». Now they say «Velg om betalingen er mottatt eller tilbakebetalt.», «Skriv beløpet i hele kroner.», «Skriv en pris i hele kroner, eller 0.» and «Velg husstanden personen skal flyttes til.». `tests/test_admin_form_messages.py` fails if any of these forms shows Django's own message again.
- `issues.md`: «dobbel kolon i tellesidens overskrifter» was already fixed (none of the 28 count pages has two colons). «samkjøre dagsbeskrivelsene i `DAYS`» no longer applies, because `DAYS` holds only the day and the date, and the pop-up shows the programme itself. Both are closed.

## For Rikke (not changed)

1. **Placeholders on «Praktisk informasjon».** The page still shows [adresse], [antall minutter], [transport til og fra kirka], [antall timer], [rute], [veibeskrivelse], [kollektivtransport og eventuell skyss], [parkeringsinformasjon], [antrekk] and [turmål], and «Vår historie» shows [stilling]. Only Rikke knows these. Without them, the grader sees an unfinished page. README says they are deliberate, but filling in the ones that are known (the church, the drive from Bergen, parking) would help criterion 2.
2. **«For de som ønsker å komme tidligere»** on the programme page. Strict Bokmål has «for dem som» after a preposition. This is Rikke's wording, so it is unchanged.
3. **`/favicon.ico` and `/apple-touch-icon.png`** still redirect to an address with a slash and then give 404 (open since 2026-12-06). Pages that should have an icon declare it themselves, and G1 has none on purpose, so guests see no difference. Left as it is.
