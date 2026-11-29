---
title: 'Story 7.2: Withdraw consent'
type: 'feature'
created: '2026-11-29'
status: 'in-review'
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

