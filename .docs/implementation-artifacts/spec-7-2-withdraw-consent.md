---
title: 'Story 7.2: Withdraw consent'
type: 'feature'
created: '2026-11-29'
status: 'done'
route: 'dispatch'
context:
  - '{project-root}/.docs/planning-artifacts/epics.md'
---

<frozen-after-approval reason="Rikke delegated continuation through the planned stories">

## Intent

**Problem:** A guest needs to withdraw stored allergy consent through the same private link after sending an answer, including after the deadline.

**Approach:** Show the withdrawable guests on the privacy page and answer receipt. Confirm the selected guest. Delete their stored allergy information, record the withdrawal, bump the household revision and flag the change. Stop any earlier draft from reusing the withdrawn information.

## Boundaries & Constraints

**Always:** Scope both the writer and the target to the household resolved by the private link. Keep an attributed withdrawal event and idempotent submission. Preserve the household's answer and other guests' facts. Apply the fictional withdrawal through the service during seed.

</frozen-after-approval>

## Code Map

- `wedding/services/consent.py`, `wedding/models.py` and the migration implement the transactional withdrawal and its audit facts.
- `wedding/selectors.py` selects eligible guests and identifies withdrawals after a draft revision. `wedding/rsvp/withdrawal.py` clears only the affected draft fields.
- `wedding/rsvp/views/send.py` applies the draft rule before adopting a newer revision.
- The guest privacy and answer views provide confirmation, success feedback and the current eligible list.
- `seed_testdata` applies Synne's withdrawal through the service. The administrator tests compare the seed to the hand-worked numbers directly.

## Tasks & Acceptance

- [x] Given a private link, show only guests in its household with allergy information stored under active consent.
- [x] Given a confirmed withdrawal, delete that guest's allergy information, append a withdrawal, raise the revision and flag the household as changed. Keep other guests' information.
- [x] Given an expired deadline or prior draft, still permit withdrawal and prevent the stale draft from restoring the allergy.
- [x] Given the standard seed, verify Synne's withdrawal and the administrator's allergy numbers against the existing expected results.

## Implementation Notes

- Withdrawals are keyed to the resulting household revision. This lets stale drafts discard the affected guest's stored allergy text even after a later genuine consent, while preserving draft entries from other guests.
- The confirmation records a one-use submission. Retrying one after fresh consent returns the earlier withdrawal and leaves the newly permitted data intact.
- The allergy step submits the revision it displayed. If the same browser has acquired a newer draft since a withdrawal, the older page's fields for that person are still excluded. Other guests' edits and new information already present in the current draft are preserved. The HTTP regression covers a stale tab, a newer cookie and an actual final submission.

## Review 2026-11-29

Gjennomgått mot Story 7.2 i [epics.md](../planning-artifacts/epics.md), i kriterienes rekkefølge.

| AC | Resultat | Grunnlag |
|---|---|---|
| 1. Hvem kan trekke samtykket | Oppfylt | `withdrawable_guests` velger gjester i husstanden med lagret allergiopplysning og aktivt samtykke. `rsvp/includes/withdrawal.html` gjenbrukes på begge sidene og viser tomtilstanden. `test_withdrawal_is_available_from_privacy_and_the_receipt` sjekker begge innganger. Testen av tilbaketrekking etter fristen forventer også Sigmund med «Ingen allergier eller matbehov». |
| 2. Bekreftelse, sletting og avgrensning | Delvis oppfylt | `wedding/services/consent.py` låser husstanden og sletter bare den valgte personens allergiopplysninger. Tjenesten oppretter samtykkehendelsen og oppdaterer revisjonen og endringsmarkøren i samme transaksjon. HTTP-testen dekker suksessmeldingen, tjenestetestene dekker hendelse, markør, ny innsending og avslag på en person fra en annen husstand. Se P1 for manglende dialog. |
| 3. Etter svarfristen | Oppfylt i tjenestetest | Gjesteruta i `guests/privacy.py` kaller den samme tjenesten uavhengig av svarfrist. `test_withdrawal_after_deadline_affects_only_the_selected_person_and_sets_the_marker` setter fristen til i går og verifiserer sletting, revisjon, markør og at svaret står. |
| 4. Admin og gamle kladder | Oppfylt i kode og delvis i ende-til-ende-test | Tjenesten oppdaterer `changed_at`, og husstandssiden i admin viser «Endret» når den er satt. Fasit-testen verifiserer allergilisten. `tests/test_consent_withdrawal.py` dekker revisjonskonflikt, gammel allergifane med ny kladd, endelig innsending og gjenoppretting etter CSRF-feil. En samlet nettlesertest fra gjestens sletting til begge adminvisningene gjenstår. |
| 5. Synne i testdata og fasit | Oppfylt | `wedding/management/commands/seed_testdata.py` leser tilbaketrekkingen fra testdata og bruker `withdraw_consent`. `test_every_guest_has_the_status_and_allergy_state_of_expected_toml` og adminfasiten sjekker resultatet på direkte innlastede testdata. |

- **P1 – første klikk sletter.** *(Løst 2026-11-30 i [spec-7-2-confirm-withdrawal-dialog.md](spec-7-2-confirm-withdrawal-dialog.md), commit `8e1ed85`.)* `wedding/rsvp/templates/rsvp/includes/withdrawal.html` bruker «Trekk samtykket for …» som en direkte POST-knapp på begge gjestesidene. Det mangler et bekreftelsestrinn med navn, fokus på «Avbryt» og den eksplisitte handlingen «Slett allergiopplysningene». Den eksisterende HTTP-testen sender direkte POST og vil passere ved en utilsiktet sletting fra brukergrensesnittet. Legg inn bekreftelse, test at avbrudd bevarer opplysningene, og test bekreftet sletting fra begge inngangene før bruk med gjester.

Gjennomgangen kjørte `tests/test_consent_withdrawal.py` og `tests/test_expected_results.py` med bestått resultat. Nettleserverifisering av dialogen avhenger av at den bygges.

## Follow-up from deferred work · 2026-11-29

- [x] **Before course hand-in · P3.** *(Done 2026-11-30, PR #63.)* Update the expected-results README passage to describe the current seeded withdrawal and remove the obsolete fixture claim. The withdrawal and fixture removal are already covered by `test_seed_testdata.py`. [DW-59](deferred-work.md#dw-59) Checked again 2026-12-04 in [a follow-up](spec-7-2-readme-seeded-consent-note.md), which also added a note to the manual test plan.
