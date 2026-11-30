# Story 4.3: The answer locks at the deadline

**Status:** Complete
**Covers:** FR-42, SM-11, AD-11, UX-DR10 (locked), UX-DR33

## Intent

After the RSVP deadline, guests can read the answer their household sent, but cannot change it. The couple can still help later through Story 4.4. Guests who have not answered see the deadline and the couple's contact details instead of a form button.

## Sources and constraints

- Acceptance criteria: .docs/planning-artifacts/epics.md, Story 4.3.
- Deadline rule: wedding/rules/deadline.py::is_past_deadline; it closes at 00:00 Europe/Oslo on the day after the deadline date. Reuse it everywhere.
- Architecture: ARCHITECTURE-SPINE.md, AD-11. Only guest answer submissions are locked. Payment reports, consent withdrawal, information pages and couple services remain available.
- Experience: EXPERIENCE.md, G9 and “Locked after deadline”; keep the answer view read-only and retain access to allowed guest flows.
- Existing wedding/fixtures/expected.toml already contains four hand-counted lock moments. Add automated assertions for those rows without changing their values.

## Decisions

- Keep the existing service rule: a new guest answer submission after the deadline is refused, including an identical-content resend. A repeat of the same submission id remains idempotent because it is recognized before the deadline check (AD-20). This avoids silently introducing a new write path at the lock boundary.
- Reuse the read-only receipt data and route for G9. Change its presentation only after the deadline; a first receipt before the deadline remains unchanged.
- The consent-withdrawal and payment-report services are owned by Stories 7.2 and 5.1 and do not exist yet. Preserve the AD-11 exception and add their after-deadline regression tests in those stories.

## Acceptance criteria

1. When a guest attempts a new send after the deadline, no answer, revision, consent or submission row is written. The browser is sent to the household's read-only answer view, and the draft cookie is deleted.
2. An answered household's status block after the deadline links with “Se hele svaret”. Its target shows the stored answer, the total, “Fristen gikk ut <weekday date> kl. 23:59” and the couple's phone numbers. It has no answer-edit form or “Se eller endre svar” action.
3. An answered household opening any RSVP step after the deadline reaches that same read-only view. The route remains safe for GET and HEAD and does not write.
4. An unanswered household after the deadline sees “Svarfristen gikk ut <date> · Ring oss” in the hero and a deadline message plus the couple's contacts in the RSVP sheet, instead of the answer button.
5. The deadline behavior is tested immediately before and after Oslo midnight, including the four rows already in expected.toml; keep the expected values hand-authored and unchanged.
6. Document a manual browser path for both answered and unanswered locked states, including restoring test data, and update README status/run instructions.

## Implementation and verification plan

- Keep deadline decisions in the existing pure rule and write guard. Update the guest views and templates only for the locked states.
- Add view tests for the answered and unanswered front pages, locked answer view, expired form redirects, cookie deletion and rejected post-deadline send.
- Teach tests/test_expected_results.py to read the lock table and assert each case through the deadline rule.
- Update .docs/implementation-artifacts/sprint-status.yaml, docs/manual-test-plan.md, README.md and deferred-work.md.
- Verified: focused tests (76 passed), full pytest suite (1709 passed), Ruff check, Ruff format check and djLint (55 templates, no changes needed). No browser or Playwright runtime was available in this environment; MT-103 is documented for a manual browser run.

## Open follow-up

- Stories 5.1 and 7.2 must prove that payment reports and consent withdrawal remain available after the deadline, respectively, once those write services exist.
