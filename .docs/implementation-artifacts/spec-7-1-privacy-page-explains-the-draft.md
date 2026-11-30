---
title: 'Story 7.1 follow-up: the privacy page explains the browser draft'
type: 'bugfix'
created: '2026-11-30'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/.docs/implementation-artifacts/epic-7-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** The privacy page says only that the draft is stored "midlertidig i en informasjonskapsel i nettleseren din". A guest is not told that the draft can hold allergy answers they have not consented to, that it can last up to 90 days, or what deletes it (DW-47, P1 before local user testing).

**Approach:** Replace the «Kladd» paragraph under «Hva vi lagrer, og hvorfor» with plain wording that matches the code:
- the draft lives only in a cookie in this browser on this device, and we do not store it before the answer is sent;
- it can hold allergies typed without consent;
- it is deleted, among other times, when the answer is sent, when the guest chooses «Nei, begynn på nytt», when the invitation is opened after the deadline, and otherwise 90 days after the last save (the cookie is re-signed on every save);
- anyone who opens the invitation in the same browser can see it, and it can hold allergies typed for other household members;
- a second, session-only cookie (`rsvp_visit`) holds no answer;
- allergies without consent are not stored with us when the answer is sent.

Add a test that pins the facts. Decided by Claude under Rikke's delegation (2026-11-30). The wording is plain bokmål in the page's existing voice.

</frozen-after-approval>

## Implementation Notes

- `guests/templates/guests/privacy_page.html`: the «Kladd» paragraph became `<div id="kladd">` with a lead sentence and a short list, which reads better on a phone than one long paragraph.
- `tests/test_privacy_page.py`: `test_the_draft_paragraph_matches_how_the_draft_is_kept` runs on the public page and the invitation page. Its docstring names the tests that cover the behaviour behind each sentence.
- The Intent was corrected during review, before the spec left `in-progress`: the 90 days run from the last save, and shared browsers and the second cookie were added.

## Review Triage Log

Blind Hunter (2026-11-30), oneshot review.

| # | Finding | Verdict | Evidence / route |
|---|---|---|---|
| 1 | «senest etter 90 dager» is wrong, since `write_draft` re-signs the cookie on every save | medium | `wedding/rsvp/draft.py` sets `max_age=MAX_AGE` on each write, and `signing.loads(max_age=…)` checks the latest signature. patch: «90 dager etter at du sist lagret noe i den» |
| 2 | The second cookie `rsvp_visit` is not mentioned | low | Direct correction for transparency. patch: one list item |
| 3 | Shared browsers can see the draft, including allergies for other members | medium | The draft is per browser and link path, and the respondent fills in allergies for others. patch: two statements |
| 4 | The list of deletion triggers reads as complete | low | The code also deletes the draft in other cases (e.g. a broken cookie). patch: «blant annet» |
| 5 | The test does not pin the server-behaviour sentence | low | The behaviour is tested by Story 2.6b. patch: the sentence is asserted, and the docstring names the covering tests |
| 6 | The test reads the template from disk and checks wording, not behaviour | low | Behaviour is covered by the 2.9 and 4.3 tests; the check only keeps the button label and the text in step. Rejected |
| 7 | `re.search(...).group(1)` fails badly when the block is missing | low | Direct correction. patch: assert the match first. The test also runs on the invitation page now |
| 8 | The spec is unfinished | false | It was in progress during review; finalized here |
| 9 | DW-47 and the 7.1 spec do not point to the fix | low | patch: status line in DW-47 and a pointer in `spec-7-1-the-privacy-page.md` |
| 10 | No session log for the decision | false | Logged in `.logs/rikke/930-…p1-personvern-og-tilgang.md` |
| 11 | `id="kladd"` is only a test hook | low | It is also a usable fragment target; no harm. Rejected |
| 12 | The paragraph is long and hard to scan | low | patch: lead sentence plus a list, like the section's other content |
