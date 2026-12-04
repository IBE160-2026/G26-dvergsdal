# Story 4.4: The couple fills in or changes any household's answer

**Status:** Done
**Covers:** FR-39, FR-63, AD-3, AD-7, AD-9, AD-10, AD-18, AD-19

## Intent

Rikke can help a household by using the same answer form guests use, including after the deadline. The shared form keeps its guest behavior and only changes the mount, author, and consent controls for the couple.

## Sources and constraints

- Acceptance criteria: `.docs/planning-artifacts/epics.md`, Story 4.4.
- Keep service writes in `wedding/services/answers.py`; every admin write calls `require_couple(actor)`.
- Mount the shared RSVP form from the dashboard without making `dashboard` import `wedding.rsvp` or `guests`.
- Preserve revision checks, one-time submission handling, total validation, and atomicity from Stories 2.6c and 4.2.
- Couple answers bypass only the guest deadline. They do not create, change, or withdraw consent.
- The consent display comes from stored consent events and is read-only. Allergy data may be edited only where current stored consent is given.

## Decisions

- Extract the pure per-step field-context builders from the 1,528-line RSVP view module into `wedding/rsvp/field_context.py` before adding the second mount. Split the shared flow into `wedding/rsvp/views/` modules behind the `wedding.rsvp.views` facade, and keep each URL mount in its adapter (`guests/views.py` and `config/admin_rsvp.py`); this keeps the dashboard import boundary intact while avoiding a second copy of the form flow.
- Persist the couple user as the author of an admin answer, with a nullable user relation on `HouseholdAnswer`; display the fixed public label «Rikke og Valdemar», never a username.
- Use the existing sent answer as the couple form's initial draft. Render consent as text rather than editable controls, and have the service derive consent from stored events rather than trust submitted consent fields.
- Call `mark_changed` only when an existing answer's normalized content actually changes. A couple's first answer does not set `changed_at`.
- Re-render a couple-form POST after CSRF failure using the shared form's recovery path, so submitted choices remain visible without writing a draft.

## Acceptance and verification

1. A couple can open `/admin/husstand/<id>/svar/` from Gjester, with the current answer prefilled, and can complete a first answer or override after the deadline.
2. Helpers can open the form read-only only if the dashboard page is exposed to them; every attempted write is refused by the service. Anonymous users follow the existing login flow.
3. The respondent line reads «Jeg er Rikke og Valdemar» and has no «Bytt». Guest receipts identify a couple-authored send as «Sendt av Rikke og Valdemar».
4. The allergy step shows stored consent read-only. Allergy changes for people without current stored consent are refused or discarded by the service; no new consent event is written. People with stored consent can have allergy data updated.
5. A real override calls `mark_changed`; a first couple answer does not. A revision conflict in either direction writes nothing and shows the Story 4.2 notice, with a guest's conflict naming the couple label.
6. Tests prove `require_couple` rejects a helper, guest sends remain deadline-locked, couple sends bypass the deadline, and existing idempotency/total/revision guards still hold.
7. A CSRF failure on a couple-form step returns 403, shows the posted choices and a focused notice, and writes nothing; the total endpoint handles a household with no members without crashing.

## Implementation and verification plan

- First extract the context builders and run RSVP plus import-boundary tests.
- Extend `send_answer` for `AdminActor` inside the existing transaction; add an author migration and unit tests for authorization, deadline, consent preservation, revision, idempotency, totals, and `changed_at`.
- Add the couple route adapter and shared CSRF recovery, keep the dashboard-to-RSVP import boundary, and test URL access, first answers, persisted edits, read-only consent, helper POST denial, and guest-visible author wording.
- Run focused tests, full pytest, Ruff check and format, and djLint. Add a manual test row for couple override and helper denial.

## Open follow-up

- No separate product follow-up identified yet. Record any issue found during implementation in `deferred-work.md` and the session log.

## Review triage

- **Quality check 2026-11-28:** Re-ran the 4.4/4.5 focused regression suite (174 passed) from the clean `28c4425` checkout, and ran Ruff, djLint and `makemigrations --check`; no regression was found. MT-104 remains the browser check to run manually.
- **Accepted and patched:** cover first answers and saved edits through the couple route; assert allergy controls follow stored consent; exercise helper POST denial and CSRF recovery; handle an empty household in the running-total endpoint.
- **Rejected as already covered:** `total()` is wrapped by `admin_required`, which applies `never_cache` to its responses.
- **Out of scope for this story:** `sensitive_post_parameters` on `total()` is unnecessary because that endpoint only receives attendance, overnight and meal choices, not allergy notes.

## Acceptance review (2026-11-29)

1. Gjester and the household detail both link to the shared mount in [config/admin_rsvp.py](../../config/admin_rsvp.py). [test_admin_rsvp.py](../../tests/test_admin_rsvp.py) covers prefilled answers, a first answer and an edit after the deadline.
2. The logged-out request goes to login. Helpers read the answer via `_read_answer` and cannot post to the answer or total routes. The tests exercise these entry points and the direct service rejects a helper.
3. The prefilled view test checks the respondent label and absence of «Bytt». The send tests verify that the receipt names «Rikke og Valdemar» and that the account is recorded as author.
4. The route tests check that consent controls are absent and allergy controls follow stored consent. [test_answers_service.py](../../tests/test_answers_service.py) checks allowed allergy edits, refusal without consent and preservation of history.
5. Service tests verify `changed_at` for first and changed answers and refusal without writes for both directions of a stale revision. The shared [send view](../../wedding/rsvp/views/send.py) and [notice builder](../../wedding/rsvp/conflict.py) connect that refusal to the user-facing text.
6. Service tests cover the couple permission, guest lock, couple override, replay, current total and stale revision. HTTP coverage independently exercises the couple mount after the deadline.
7. Route tests check the restored POST values, focused 403 notice, no write and 204 total response for an empty household.

**P2 · Conflict notice coverage.** Add HTTP regression cases for a guest send followed by the couple's stale send, and a couple override followed by a stale guest send while the guest route is open. Follow the redirect and assert the actual notice, the public couple label and unchanged answer and revision. The current two tests assert the service exception and stored author. In the guest case the service test uses a closed deadline, so it cannot establish what the open guest route renders.

MT-104 records a browser pass for the couple flow. Its historical helper GET expectation predates Story 6.1. Use MT-111 and the current route tests for read-only helper GET, and retain the write-refusal checks.

## Follow-up from deferred work · 2026-11-29

- [x] **When next extending admin RSVP tests · P3.** *(Done 2026-12-04 in [the first-member follow-up](spec-7-4-placeholder-guard-and-4-4-first-member.md); a roster changed under an existing draft stays for when the draft logic changes.)* The test for a couple-recorded first answer covers draft creation at revision 0 indirectly. Add a precise assertion for the first-member fallback in a multi-member household when touching this test; cover the merge with a changed roster if the draft logic changes. [DW-32](deferred-work.md#dw-32)
- [ ] **Before local user testing · P2.** Exercise both guest↔couple conflicts at the HTTP boundary. Assert the relevant sender/wording, the displayed differences and unchanged persisted answer/version after the refused submission. Runtime wording exists; the tests remain. [DW-57](deferred-work.md#dw-57)
