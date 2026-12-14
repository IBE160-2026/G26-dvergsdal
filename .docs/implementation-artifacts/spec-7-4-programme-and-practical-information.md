---
title: 'Programme and practical information with honest missing-detail markers'
type: 'feature'
created: '2026-11-29'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
context:
  - .docs/implementation-artifacts/epic-7-context.md
---

## Intent

**Problem:** The programme uses unverified clock times, while the practical page still has unfinished copy and no map destination. Guests need the known information presented clearly, with missing facts called out instead of guessed.

**Approach:** Finish both pages from the approved content draft, retain configured prices and known venue/ceremony details, and use concise square-bracket placeholders wherever the couple has not supplied a value. Add a venue map-search link and disclose its external destination on the privacy page.

**Boundaries & Constraints**

**Always:** Keep content in templates; use bokmål, existing approved order and design; never invent facts; keep prices sourced from settings; clearly label unknown values; ensure map links do not contain placeholders or guest-specific data.

**Never:** Add editable content fields, claim draft details are confirmed, or change the RSVP rules and page layout.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Unknown programme time | An event time has not been confirmed | Show `[tid]` as text, without a fabricated machine-readable time | N/A |
| Missing venue directions | Address, route, distance, or transport is unknown | Show a descriptive placeholder; map search uses only the known venue name | N/A |
| Configured meal prices | Settings contain meal prices | Programme and RSVP continue showing the same formatted prices | Existing settings behavior |

## Code Map

- `guests/templates/guests/programme.html` -- existing day sections, icons, timeline, dynamic meal prices; replace unverified fixed times and complete “Godt å vite” from the draft.
- `guests/templates/guests/practical.html` -- seven approved sections and jump links; replace draft markers with readable placeholders and add the map action.
- `guests/templates/guests/privacy_page.html` -- add the outbound Google Maps disclosure.
- `tests/test_programme_page.py`, `tests/test_practical_and_story_pages.py` -- currently pin times and mockup copy; update for explicit placeholders and completed content.
- `docs/manual-test-plan.md` -- append responsive and external-link verification.
- `.docs/planning-artifacts/ux/innhold/programmet-og-praktisk.md` -- source of known facts and missing fields; preserve its status as a draft.
- `.docs/planning-artifacts/prds/prd-aill-handle-it-2026-11-07/prd.md` -- record why visible placeholders remain.

## Tasks & Acceptance

**Execution:**
- [ ] Update the programme template and its tests for `[tid]`, complete optional activity and meal guidance, and keep prices dynamic.
- [ ] Complete the practical template with concise placeholders, ceremony/venue facts, a Google Maps search URL without guest data, and privacy disclosure.
- [ ] Update relevant tests, manual test plan, PRD change log, story acceptance criteria, and sprint status to record the user-approved deviation.
- [ ] Run targeted tests, full checks, and browser checks at the story's specified viewport sizes; record outcomes accurately.

**Acceptance Criteria:**
- Given the programme page, when opened, then all three days and agreed events render in order, unknown times read `[tid]`, voluntary activities and costs are explained, and meal prices match settings.
- Given the practical page, when opened, then its seven sections appear in the approved order, known facts are preserved, unknown facts have descriptive placeholders, and the map button opens a venue-only Google Maps search with `rel="noreferrer"`.
- Given the privacy page, when opened, then it explains that the map button leaves the site for Google Maps.
- Given any of the three pages, when inspected, then no unresolved `?`-style editorial note is shown and all external destinations contain no guest code.
- Given the pages at 360×560, 320×568 and 180×320, when rendered, then they have no horizontal scrolling and the checks are recorded in the manual test plan.

## Implementation Notes

- User instruction on 2026-11-29 explicitly authorizes visible `[tid]`-style placeholders; this supersedes Story 7.4's original ban on all guest-facing placeholders. The exception is limited to facts that cannot be established from repository sources.
- Replaced the mockup's unverified clock times with `[tid]`; retained Hardingasete's known periods, «fredag ettermiddag» and «søndag formiddag», as text spans.
- Completed the practical copy from the approved draft and Hardingasete Q1; unknown transport, address, duration, dress and nearby destination remain descriptive tokens.
- Added a Google Maps search for the known venue name (not an unverified address or guest URL) and explained the external service on the privacy page.
- Updated page and privacy tests; full suite passed (1,912). Edge confirmed no horizontal overflow at 360×560 and 320×568. The browser viewport tool bottoms out at 240 CSS px, so the planned 180 px check remains open; see MT-119.
- `uv run ruff check .` and full `djlint --check .` were rerun after formatting. Full-repository Ruff formatting still reports unrelated existing formatting differences in a historical migration and `wedding/rsvp/payment_forms.py`; changed Python files pass targeted Ruff checks.

## Design Notes

Use plain text placeholders such as `[tid]`, `[adresse]`, `[rute]`, `[buss]`, `[parkering]`, `[antall minutter]` and `[turmål]`. For an unknown event time, render a styled text span rather than an invalid `<time datetime>` value. Use a Google Maps search for the known venue name, never the `[adresse]` token.

## Verification

**Commands:**
- `uv run pytest tests/test_programme_page.py tests/test_practical_and_story_pages.py tests/test_info_pages.py` -- targeted pages pass.
- `uv run pytest` -- full suite passes.
- `uv run ruff check .` and `uv run djlint --check .` -- repository checks pass.
- `uv run ruff format --check tests/conftest.py tests/test_info_pages.py tests/test_practical_and_story_pages.py tests/test_programme_page.py tests/test_privacy_page.py` -- changed Python files are formatted.

## Follow-up · 2026-12-14

Rikke supplied the previously missing practical details: Strandebarm kirke is at Strandebarmsvegen 250, 5630 Strandebarm; it is about 11 km / 15 minutes by car from Hardingasete; guests leave for the church at 13.15, and the couple can arrange lifts with other guests. On 2026-12-14 she asked to omit the kilometre distance from the guest-facing page, name Strandebarm kirke explicitly, and label the street line «Adresse». The page therefore gives the approximate driving time only. Hardingasete's guest address is Tangavegen 131, 5620 Tørvikbygd; the drive from Bergen is about 1 hour 40 minutes and bus takes about 3 hours. Guest parking is free with EV charging. Saturday dress is smart wedding clothes. Rikke asked guests to contact the couple for a hike suggestion. Her job title remains open on purpose.

The page and content source now use those facts, the map link opens Google Maps directions to the exact venue address, and the placeholder guard no longer allows placeholders on Praktisk. The manual phone check MT-158 remains to be run after the updated page is deployed. Tests and deployment checks will run in the PR; none were run locally in this session.

**Manual checks:** Edge confirms no horizontal scroll at 360×560 and 320×568, plus the map destination and privacy disclosure. The browser viewport tool enforces a 240px CSS minimum, so the 180px check remains open and is recorded in MT-119.

## Review 2026-11-29

Gjennomgått mot Story 7.4 i [epics.md](../planning-artifacts/epics.md), i kriterienes rekkefølge, med Rikkes godkjente plassholdere fra 29. november.

| AC | Resultat | Grunnlag |
|---|---|---|
| 1. Program og praktiske opplysninger | Hovedsakelig oppfylt | `programme.html` følger rekkefølgen i utkastet, viser kjente hytteperioder, `[tid]`, frivillighet, utstyr og priser fra innstillinger. `practical.html` dekker sju FR-10-emner som sjekkes i `test_practical_and_story_pages.py`. Veiledningen om hvor hytteprisen finnes er falt ut av praktisk tekst. `test_prices_follow_the_settings` verifiserer programprisene. |
| 2. Tre skjermstørrelser | Oppfylt | Ny Playwright-kjøring i Edge 158 med fiktive testdata målte CSS-visningsflate og dokumentbredde etter at fontene var lastet. Begge infosidene og personvernsiden hadde HTTP 200 og `scrollWidth == innerWidth` ved 360 × 560, 320 × 568 og 180 × 320. MT-119 er oppdatert. |
| 3. Åpne felt i PRD | Delvis oppfylt | De best kjente periodene står som «Ettermiddag» og «Formiddag». PRD-endringsloggen forklarer plassholdervalget på overordnet nivå. De enkelte åpne opplysningene må listes eller lenkes eksplisitt fra endringsloggen. Se oppfølging nedenfor. |
| 4. Stedsadresse og kart | Godkjent midlertidig løsning verifisert | Kartknappen bruker `button--secondary` og en Google Maps-søkelenke med Hardingasete i Hardanger og `rel="noreferrer"`. `test_practical_map_link_and_one_person_copy` sjekker lenken, og personverntesten sjekker tjenesten og at gjesten går ut av invitasjonen. Endelig adresse avventer bekreftelse. |
| 5. Vern mot redaksjonelle markører | Delvis oppfylt, oppfylt 2026-12-04 med DW-37 (`tests/test_guest_page_placeholders.py`) | `tests/test_programme_page.py` og `tests/test_practical_and_story_pages.py` sjekker relevante program- og praktiskdeler for `[?`. Vår historie sammenlignes med godkjent tekst, inkludert `[stilling]`. Et samlet vern for øvrige gjestesider og tillatte plassholdere mangler. |

- **P2 – kildeavhengig innhold og konsistens.** Før de ekte invitasjonene må seremoniens tidspunkt holdes likt i begge malene når det blir bekreftet. Før åpne opplysninger enkeltvis i PRD-endringsloggen eller lenk til en presis liste i innholdsutkastet. Full gateadresse og veibeskrivelse avventer bekreftelse fra stedet eller paret, og sluttidene fra Hardingasete ventes tidlig i 2028. Hjelpeteksten om hvor hytteprisen står kan kompletteres uten å vente på disse faktaene.
- **P2 – testdekning for redaksjonelle markører.** *(Første halvdel gjort 2026-12-04: vernet dekker alle gjestesidene og malene, se [oppfølgingen](spec-7-4-placeholder-guard-and-4-4-first-member.md) og DW-37. Programmet mot dagssammendragene (DW-39) gjenstår.)* Utvid vernet til øvrige gjestesider, og bevar de eksplisitt godkjente plassholderne. Oppdater eller koble sammen programmet og dagssammendragene i svarflyten så bekreftede endringer kan testes samlet.

Testmodulene for programmet, praktisk informasjon, infosider og personvern bestod.

## Follow-up from deferred work · 2026-11-29

- [ ] **When the address is confirmed · P2.** Keep the existing Hardingasete search, no-referrer link and privacy note until an exact venue address is confirmed. Then update the destination and verify no invitation code is passed to the map service. [DW-11](deferred-work.md#dw-11)
- [ ] **Before hand-in and when facts are confirmed · P2.** Track each unconfirmed programme fact in the PRD, use deliberate placeholders and consistent singular/plural wording, and update the ceremony time in both places from the same approved fact. Do not substitute mockup times for missing factual details. [DW-12](deferred-work.md#dw-12)
- [x] **Before hand-in · P2.** *(Done 2026-12-04 in [the placeholder guard](spec-7-4-placeholder-guard-and-4-4-first-member.md); remove a token from `APPROVED` in `tests/test_guest_page_placeholders.py` when its fact is filled in.)* Extend the placeholder guard to guest pages beyond the two updated pages. Preserve `[stilling]` on Vår historie and the specific markers approved on 29 November for the programme and practical page; remove only the corresponding exceptions as facts are confirmed. [DW-37](deferred-work.md#dw-37)
- [ ] **Known facts before hand-in · P2.** Align the RSVP `DAYS` descriptions with facts already confirmed in the programme and verify the day names, dates and descriptions together. Add the remaining details once programme copy is confirmed. [DW-39](deferred-work.md#dw-39)
- [ ] **When content is confirmed · P2.** Fill schedule, address and transport from the approved content source. Apply the existing 10 December fallback to unresolved times. Treat content confirmation as independent of hosting. [DW-88](deferred-work.md#dw-88)
